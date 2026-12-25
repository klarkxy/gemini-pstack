"""Replay the skill's JSON decisions with synthetic inputs, without Gemini or GitHub."""

from datetime import datetime, timedelta, timezone
import json
import re
import unittest
from pathlib import Path

REFERENCES = Path(__file__).resolve().parents[1] / "skills/pstack/references"


def tables(path):
    text = (REFERENCES / path).read_text(encoding="utf-8")
    return [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", text, re.S)]


POLICY, RECEIPT_PROOFS = tables("playbooks/review-loop.md")
DELIVERY, COMPLETION = tables("review-loop/publish.md")


def decide(rows, *facts):
    """Interpret ordered first-match rules, never default to a write."""
    return next(action for condition, action in rows if condition == "otherwise" or condition in facts)


def worker(event, age, *, current=True, lease=30):
    if not current:
        event = "superseded"
    elif age >= lease and event in {"active", "unknown"}:
        event = "expired"
    return POLICY["workers"][event]


def slots(live, used):
    return max(0, min(POLICY["max_in_flight"] - live, POLICY["turn_budget"] - used))


def select(ordered, count):
    """Input is in normal priority order, with (waiting_since, key) entries."""
    oldest = sorted(ordered)[:min(count, POLICY["oldest_slots"])]
    return (oldest + [entry for entry in ordered if entry not in oldest])[:count]


def parse_iso_utc(value):
    if not isinstance(value, str) or not value:
        return None
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def parse_json_value(raw, expected_type):
    if not isinstance(raw, str):
        return None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, expected_type) else None


def normalize_record(rec):
    if not isinstance(rec, dict):
        return None
    out = dict(rec)
    if "status" not in out and isinstance(out.get("state"), str):
        legacy = out.pop("state")
        out["status"] = "retired" if legacy in {"merged", "closed"} else legacy
    status = out.get("status")
    if not isinstance(status, str) or not status:
        return None
    if status == "retired":
        out.pop("body_snapshot", None)
    if status == "probe":
        return {
            "status": "probe",
            "first_seen_at": out.get("first_seen_at"),
            "updated_at": out.get("updated_at"),
        }
    return {k: v for k, v in out.items() if v is not None and not (k == "attempt" and v == 0)}


def load_watermarks_with_deltas(disk):
    raw_wm = disk.get("watermarks.json")
    base = parse_json_value(raw_wm, dict)
    if base is None:
        return None
    merged = {}
    for key, rec in base.items():
        norm = normalize_record(rec)
        if norm is None:
            return None
        merged[key] = norm
    raw_delta = disk.get("watermarks.delta.jsonl", "")
    if raw_delta is None:
        raw_delta = ""
    if not isinstance(raw_delta, str):
        return None
    for line in raw_delta.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        entry = parse_json_value(stripped, dict)
        if entry is None or not isinstance(entry.get("key"), str) or "record" not in entry:
            return None
        key = entry["key"]
        rec = entry["record"]
        if rec is None:
            merged.pop(key, None)
        else:
            norm = normalize_record(rec)
            if norm is None:
                return None
            merged[key] = norm
    return merged


def dump_compact_watermarks(watermarks):
    lines = ["{"]
    items = list(watermarks.items())
    for idx, (key, rec) in enumerate(items):
        norm = normalize_record(rec)
        if norm is None:
            raise ValueError(f"invalid watermark record for {key}")
        comma = "," if idx + 1 < len(items) else ""
        key_json = json.dumps(key, ensure_ascii=False)
        rec_json = json.dumps(norm, ensure_ascii=False, separators=(",", ":"))
        lines.append(f"  {key_json}: {rec_json}{comma}")
    lines.append("}\n")
    return "\n".join(lines)


def append_watermark_deltas(disk, updates):
    next_disk = dict(disk)
    existing = next_disk.get("watermarks.delta.jsonl", "")
    appended = "".join(
        json.dumps({"key": key, "record": rec}, ensure_ascii=False, separators=(",", ":")) + "\n"
        for key, rec in updates
    )
    next_disk["watermarks.delta.jsonl"] = existing + appended
    return next_disk


def compact_watermarks(
    disk,
    *,
    now_iso,
    active_window_days,
    scan_complete,
    live_open_keys,
    staged_keys=(),
    pending_signal_keys=(),
):
    merged = load_watermarks_with_deltas(disk)
    if merged is None:
        return "blocked (state-error)", dict(disk)
    now_dt = parse_iso_utc(now_iso)
    if now_dt is None:
        return "blocked (state-error)", dict(disk)
    window_days = 7 if active_window_days == "all" else int(active_window_days)
    cutoff = now_dt - timedelta(days=window_days)
    protected_keys = set(live_open_keys) | set(staged_keys) | set(pending_signal_keys)
    prunable = set(POLICY["prunable_absent_statuses"])

    kept = {}
    for key, rec in merged.items():
        status = rec["status"]
        if not scan_complete or key in protected_keys or status not in prunable:
            kept[key] = rec
            continue
        if status == "probe" and rec.get("attempt", 0) == 0 and not rec.get("worker_id") and not rec.get("receipt_id"):
            continue
        if status == "done" and key.startswith("issue:"):
            # Preserve open/unconfirmed Issue body_snapshot evidence unless explicitly retired.
            kept[key] = rec
            continue
        raw_ts_fields = [rec[field] for field in ("updated_at", "last_checked_at") if field in rec and rec[field] is not None]
        parsed_ts = [parse_iso_utc(val) for val in raw_ts_fields]
        if parsed_ts and all(dt is not None for dt in parsed_ts) and max(parsed_ts) < cutoff:
            continue
        kept[key] = rec

    next_disk = dict(disk)
    # Step A + B: write and verify watermarks.json before truncating delta log.
    next_disk["watermarks.json"] = dump_compact_watermarks(kept)
    if parse_json_value(next_disk["watermarks.json"], dict) is None:
        return "blocked (state-error)", dict(disk)
    next_disk["watermarks.delta.jsonl"] = ""
    return "ok", next_disk


class ReviewLoopReplay(unittest.TestCase):
    def test_five_ready_siblings_and_one_expired_worker(self):
        actions = [worker(event, 31) for event in ["ready"] * 5 + ["active"]]
        self.assertEqual(actions, ["stage"] * 5 + ["retry"])
        self.assertEqual(worker("active", 29), "keep")
        self.assertEqual(worker("unknown", 29), "keep")
        self.assertEqual(worker("unknown", 30), "retry")
        self.assertEqual(worker("ready", 42, current=False), "ignore")

    def test_failure_isolation_and_retry_budget(self):
        self.assertEqual([worker(e, 1) for e in ("blocked", "error", "stale", "skipped")],
                         ["block", "retry", "probe", "probe"])
        self.assertEqual(POLICY["retry_minutes"], [15, 30, 60])
        self.assertEqual(slots(1, 6), 3)
        self.assertEqual(slots(6, 0), 0)
        self.assertEqual(slots(0, 10), 0)

    def test_old_backlog_drains_under_continuous_arrivals(self):
        backlog = [(0, i) for i in range(16)]
        for tick in range(1, 17):
            arrivals = [(tick, i) for i in range(6)]
            picked = select(arrivals + backlog, slots(0, 0))
            self.assertEqual(len(set(picked)), 6)
            self.assertIn((0, tick - 1), picked)
            backlog = [job for job in arrivals + backlog if job not in picked]
        self.assertFalse(any(age == 0 for age, key in backlog))

    def test_oldest_probe_and_last_free_seat(self):
        cold = (0, 42)
        hot = [(1, i) for i in range(20)]
        # Two detail reads per target, plus one call for the next partial page.
        count, remainder = divmod(POLICY["probe_calls"], 2)
        self.assertEqual((count, remainder), (7, 1))
        self.assertIn(cold, select(hot + [cold], count))
        self.assertEqual(select(hot + [cold], slots(5, 0)), [cold])
        self.assertEqual(select(hot + [cold], 0), [])

    def test_legacy_short_header_needs_native_sha(self):
        def accepts(*evidence):
            return any(set(row).issubset(evidence) for row in RECEIPT_PROOFS)

        self.assertFalse(accepts())
        self.assertFalse(accepts("legacy_header", "matching_prefix"))
        self.assertFalse(accepts("legacy_header", "native_commit_id"))
        self.assertFalse(accepts("native_commit_id"))
        self.assertTrue(accepts("legacy_header", "matching_prefix", "native_commit_id"))
        self.assertTrue(accepts("canonical_stamp"))
        self.assertTrue(accepts("canonical_provenance"))

    def test_push_after_publication_even_at_same_timestamp(self):
        reviewed = {"sha": "a" * 40, "updated_at": 123}
        live = {"sha": "b" * 40, "updated_at": 123}
        self.assertEqual(decide(DELIVERY, "validated"), "publish")
        change = "version_changed" if reviewed["sha"] != live["sha"] else "same_version"
        self.assertEqual(decide(COMPLETION, change), "probe")
        self.assertEqual(decide(COMPLETION, "read_failed", "same_version"), "reconcile")
        self.assertEqual(decide(COMPLETION), "reconcile")

    def test_crash_after_submit_replays_receipt_without_reposting(self):
        actions = [
            decide(DELIVERY, "validated"),
            decide(DELIVERY, "uncertain_write", "validated"),
            decide(DELIVERY, "receipt_found", "uncertain_write", "validated"),
            decide(COMPLETION, "same_version"),
        ]
        self.assertEqual(actions, ["publish", "hold", "record", "done"])
        self.assertEqual(decide(DELIVERY, "receipt_found", "version_changed"), "record")
        self.assertEqual(decide(COMPLETION, "version_changed"), "probe")

    def test_stale_issue_or_pr_and_permission_loss(self):
        for condition, expected in [
            ("version_changed", "probe"), ("ineligible", "retire"), ("permission_missing", "block")
        ]:
            with self.subTest(condition=condition):
                self.assertEqual(decide(DELIVERY, condition, "validated"), expected)
        self.assertEqual(decide(DELIVERY), "block")

    def test_malformed_delivery_transitions_to_retry_not_block(self):
        self.assertEqual(decide(DELIVERY, "malformed"), "retry")
        self.assertEqual(decide(DELIVERY, "malformed", "validated"), "retry")
        self.assertEqual(decide(DELIVERY, "permission_missing", "malformed"), "block")
        self.assertEqual(decide(DELIVERY, "receipt_found", "malformed"), "record")
        self.assertEqual(decide(DELIVERY, "version_changed", "malformed"), "probe")

    def test_mode_b_and_mode_c_contract_is_consistent_across_interrogate_worker_and_publish(self):
        interrogate_text = (REFERENCES / "workflows/interrogate.md").read_text(encoding="utf-8")
        worker_text = (REFERENCES / "review-loop/worker.md").read_text(encoding="utf-8")
        publish_text = (REFERENCES / "review-loop/publish.md").read_text(encoding="utf-8")
        review_loop_text = (REFERENCES / "playbooks/review-loop.md").read_text(encoding="utf-8")

        shared_mode_b_c_tokens = (
            "Review: approved",
            "## 方向评估",
            "## Direction Assessment",
            "## 其他意见",
            "<!-- gemini-app-pr-review: repo=<owner>/<repo> pr=<number> head_sha=<40-char-head-sha> -->",
            "Triage: valid-ready | needs-decision | needs-info | already-resolved | duplicate | not-planned",
            "## 仓库现状核验",
            "## 合理性评估",
            "## 验收与改动边界",
            "## 待决选项",
            "## 需补充信息",
            "## 关联实现与单据",
            "decorative emojis",
        )
        for doc_name, text in (
            ("interrogate.md", interrogate_text),
            ("worker.md", worker_text),
            ("publish.md", publish_text),
        ):
            for token in shared_mode_b_c_tokens:
                with self.subTest(doc=doc_name, token=token):
                    self.assertIn(token, text)

        watermark_keys = (
            "repo",
            "issue",
            "verdict",
            "round",
            "last_comment_id",
            "body_anchor",
            "issue_updated_at",
            "baseline_sha",
        )
        for key in watermark_keys:
            self.assertIn(f"{key}=", interrogate_text)
            self.assertIn(f"{key}=", worker_text)
            self.assertIn(f"`{key}`", publish_text)

        for mapping in (
            "`valid-ready` -> `## 验收与改动边界`",
            "`needs-decision` -> `## 待决选项`",
            "`needs-info` -> `## 需补充信息`",
            "## 关联实现与单据",
        ):
            self.assertIn(mapping, worker_text)
            self.assertIn(mapping, publish_text)
        for terminal_verdict in ("`already-resolved`", "`duplicate`", "`not-planned`"):
            self.assertIn(terminal_verdict, worker_text)
            self.assertIn(terminal_verdict, publish_text)

        for snippet in (
            'skills=["user:pstack"]',
            "Review: approved | changes-requested | needs-decision",
            "Reviewer: Gemini App (<exact-exposed-model-or-Gemini>) @ <8-char-head-sha>",
            "> Reviewed via **Gemini App** · Model: **<same-model>** · Commit: `<40-char-head-sha>`",
            "Type: bug | feature | refactor | docs | question · Reviewer: Gemini App (<exact-exposed-model-or-Gemini>) @ <8-char-default-branch-sha>",
            "> Reviewed via **Gemini App** · Model: **<same-model>** · Baseline: `<40-char-default-branch-sha>` · Round: `<N>`",
        ):
            self.assertIn(snippet, worker_text)

        self.assertIn("Format gate in `references/review-loop/publish.md`", review_loop_text)
        self.assertIn("even on unmounted turns", review_loop_text)
        self.assertIn("## Format gate before staging or publishing", publish_text)
        self.assertIn("Never publish a non-compliant body", publish_text)

    def test_review_loop_json_schema_migration_and_task_md_unhydration_resilience(self):
        setup_tables = tables("review-loop/setup.md")
        self.assertEqual(len(setup_tables), 1)
        control_template = setup_tables[0]
        self.assertEqual(control_template["schema_version"], 2)
        self.assertEqual(set(control_template), {"schema_version", "config", "runtime", "schedule_gates"})

        cadence_gates = POLICY["cadence_gates"]
        self.assertEqual(cadence_gates, {"15m": 4, "30m": 2})

        def parse_legacy_task_md(raw_board):
            if not isinstance(raw_board, str) or not raw_board.strip():
                return None
            sections = {}
            current = None
            for line in raw_board.splitlines():
                stripped = line.strip()
                if stripped.startswith("## "):
                    current = stripped
                    sections[current] = []
                elif current is not None and stripped:
                    sections[current].append(stripped)
            required = ("## Configuration", "## Runtime Lease & Watermarks", "## Session Cleanup Gates")
            if any(not sections.get(sec) for sec in required):
                return None

            kv = {}
            for sec in ("## Configuration", "## Runtime Lease & Watermarks"):
                for line in sections[sec]:
                    m = re.match(r"^-\s+([A-Za-z0-9_]+):\s+`([^`]*)`", line)
                    if m:
                        kv[m.group(1)] = m.group(2)
            cadence = kv.get("clock_cadence", "15m")
            expected_count = cadence_gates.get(cadence)
            boot_at = kv.get("loop_boot_at", "")
            if expected_count is None or parse_iso_utc(boot_at) is None:
                return None

            gates = []
            slots_for_cadence = (
                ["0 * * * *", "15 * * * *", "30 * * * *", "45 * * * *"]
                if cadence == "15m"
                else ["0 * * * *", "30 * * * *"]
            )
            for idx, line in enumerate(sections["## Session Cleanup Gates"]):
                m = re.match(r"^-\s+\[([ xX])\]\s+Perpetual patrol clock `([^`]+)`", line)
                if not m or "<exact-title-" in m.group(2):
                    return None
                gates.append(
                    {
                        "slot": slots_for_cadence[idx] if idx < len(slots_for_cadence) else "",
                        "title": m.group(2),
                        "retired": m.group(1).lower() == "x",
                    }
                )
            titles = [g["title"] for g in gates]
            if len(gates) != expected_count or len(set(titles)) != len(titles):
                return None

            state = json.loads(json.dumps(control_template))
            state["config"]["github_login"] = kv.get("github_login", "")
            state["config"]["clock_cadence"] = cadence
            state["runtime"]["paused"] = kv.get("paused") == "true"
            state["runtime"]["loop_boot_at"] = boot_at
            last_done = kv.get("last_completed_at")
            state["runtime"]["last_completed_at"] = None if last_done in (None, "none", "") else last_done
            state["schedule_gates"] = gates
            return state

        def verify_readback(disk, *, allow_placeholders, expected_live_titles=None):
            if not isinstance(disk, dict):
                return "blocked (state-error)"
            state = parse_json_value(disk.get("review-loop.json"), dict)
            if state is None or state.get("schema_version") != 2:
                return "blocked (state-error)"
            cfg = state.get("config")
            rt = state.get("runtime")
            gates = state.get("schedule_gates")
            if not isinstance(cfg, dict) or not cfg or not isinstance(rt, dict) or not rt:
                return "blocked (state-error)"
            if not isinstance(gates, list) or not gates:
                return "blocked (state-error)"
            cadence = cfg.get("clock_cadence")
            expected_count = cadence_gates.get(cadence)
            if expected_count is None or len(gates) != expected_count:
                return "blocked (state-error)"
            if parse_iso_utc(rt.get("loop_boot_at")) is None or not isinstance(rt.get("paused"), bool):
                return "blocked (state-error)"

            titles = []
            for gate in gates:
                if (
                    not isinstance(gate, dict)
                    or not isinstance(gate.get("title"), str)
                    or not gate["title"].strip()
                    or not isinstance(gate.get("slot"), str)
                    or not gate["slot"].strip()
                    or not isinstance(gate.get("retired"), bool)
                ):
                    return "blocked (state-error)"
                titles.append(gate["title"])

            if not allow_placeholders:
                if any("<exact-title-" in t for t in titles):
                    return "blocked (state-error)"
                if len(set(titles)) != len(titles):
                    return "blocked (state-error)"
                if expected_live_titles is not None:
                    if len(expected_live_titles) != len(set(expected_live_titles)):
                        return "blocked (state-error)"
                    if titles != list(expected_live_titles):
                        return "blocked (state-error)"

            if load_watermarks_with_deltas(disk) is None:
                return "blocked (state-error)"
            if parse_json_value(disk.get("pending-publish.json"), list) is None:
                return "blocked (state-error)"
            return "ready"

        def setup_control(disk, *, now_iso, cadence, schedule_titles):
            next_disk = dict(disk)
            written = []
            raw_wm = disk.get("watermarks.json")
            raw_pkts = disk.get("pending-publish.json")

            if raw_wm is None and "watermarks.delta.jsonl" not in disk:
                watermarks = {}
            else:
                watermarks = load_watermarks_with_deltas(
                    {
                        "watermarks.json": "{}" if raw_wm is None else raw_wm,
                        "watermarks.delta.jsonl": disk.get("watermarks.delta.jsonl", ""),
                    }
                )
            packets = [] if raw_pkts is None else parse_json_value(raw_pkts, list)
            if watermarks is None or packets is None:
                return "blocked (state-error)", next_disk, written

            existing_state = None
            if "review-loop.json" in disk:
                existing_state = parse_json_value(disk.get("review-loop.json"), dict)
            elif "task.md" in disk:
                existing_state = parse_legacy_task_md(disk.get("task.md"))

            boot_at = None
            if existing_state and isinstance(existing_state.get("runtime"), dict):
                cand_boot = existing_state["runtime"].get("loop_boot_at")
                if parse_iso_utc(cand_boot) is not None:
                    boot_at = cand_boot
            if boot_at is None:
                seen_candidates = []
                for rec in watermarks.values():
                    if not isinstance(rec, dict) or "first_seen_at" not in rec or rec["first_seen_at"] is None:
                        continue
                    dt = parse_iso_utc(rec["first_seen_at"])
                    if dt is None:
                        return "blocked (state-error)", next_disk, written
                    seen_candidates.append((dt, rec["first_seen_at"]))
                boot_at = min(seen_candidates, key=lambda pair: pair[0])[1] if seen_candidates else now_iso

            slots_for_cadence = (
                ["0 * * * *", "15 * * * *", "30 * * * *", "45 * * * *"]
                if cadence == "15m"
                else ["0 * * * *", "30 * * * *"]
            )
            state = json.loads(json.dumps(control_template))
            state["config"]["github_login"] = "sample-user"
            state["config"]["clock_cadence"] = cadence
            state["runtime"]["loop_boot_at"] = boot_at
            state["runtime"]["last_completed_at"] = None
            state["schedule_gates"] = [
                {
                    "slot": slots_for_cadence[idx] if idx < len(slots_for_cadence) else "0 * * * *",
                    "title": title,
                    "retired": False,
                }
                for idx, title in enumerate(schedule_titles)
            ]

            next_disk["review-loop.json"] = json.dumps(state, indent=2) + "\n"
            written.append("review-loop.json")
            if raw_wm is None:
                next_disk["watermarks.json"] = "{}\n"
                written.append("watermarks.json")
            if raw_pkts is None:
                next_disk["pending-publish.json"] = "[]\n"
                written.append("pending-publish.json")
            return "ok", next_disk, written

        def step1_preflight(disk, *, read_only=False):
            next_disk = dict(disk)
            written = []
            if "review-loop.json" not in next_disk:
                migrated = parse_legacy_task_md(next_disk.get("task.md"))
                if migrated is None:
                    return "blocked (state-error)", next_disk, written
                if not read_only:
                    next_disk["review-loop.json"] = json.dumps(migrated, indent=2) + "\n"
                    written.append("review-loop.json")
                    return verify_readback(next_disk, allow_placeholders=False), next_disk, written
                temp = dict(next_disk)
                temp["review-loop.json"] = json.dumps(migrated, indent=2) + "\n"
                return verify_readback(temp, allow_placeholders=False), next_disk, written
            return verify_readback(next_disk, allow_placeholders=False), next_disk, written

        # 1. Pre-Step-3 placeholders pass pre-schedule check, fail post-schedule / Step-1 strict check.
        status, pre_disk, pre_written = setup_control(
            {},
            now_iso="2026-12-25T00:00:00Z",
            cadence="30m",
            schedule_titles=["<exact-title-1>", "<exact-title-2>"],
        )
        self.assertEqual(status, "ok")
        self.assertEqual(pre_written, ["review-loop.json", "watermarks.json", "pending-publish.json"])
        self.assertEqual(verify_readback(pre_disk, allow_placeholders=True), "ready")
        self.assertEqual(verify_readback(pre_disk, allow_placeholders=False), "blocked (state-error)")

        # 2. Live distinct titles pass without rewriting existing ledgers; missing task.md NEVER breaks Step 1!
        two_titles = ["Patrol clock one", "Patrol clock two"]
        status, live_disk, live_written = setup_control(
            pre_disk,
            now_iso="2026-12-25T00:05:00Z",
            cadence="30m",
            schedule_titles=two_titles,
        )
        self.assertEqual(status, "ok")
        self.assertEqual(live_written, ["review-loop.json"])
        self.assertNotIn("task.md", live_disk)
        self.assertEqual(
            verify_readback(live_disk, allow_placeholders=False, expected_live_titles=two_titles),
            "ready",
        )
        step1_status, _, _ = step1_preflight(live_disk)
        self.assertEqual(step1_status, "ready")

        # Even if a virtual task.md existed and then vanished after context compaction, Step 1 stays ready.
        with_virtual_task = dict(live_disk, **{"task.md": "# transient virtual planner task\n"})
        with_virtual_task.pop("task.md")
        self.assertEqual(step1_preflight(with_virtual_task)[0], "ready")

        # 3. Duplicate schedule titles and wrong gate count for cadence fail closed.
        _, dup_disk, _ = setup_control(
            live_disk,
            now_iso="2026-12-25T00:06:00Z",
            cadence="30m",
            schedule_titles=["Patrol clock one", "Patrol clock one"],
        )
        self.assertEqual(
            verify_readback(
                dup_disk,
                allow_placeholders=False,
                expected_live_titles=["Patrol clock one", "Patrol clock one"],
            ),
            "blocked (state-error)",
        )
        _, wrong_count_disk, _ = setup_control(
            live_disk,
            now_iso="2026-12-25T00:06:00Z",
            cadence="15m",
            schedule_titles=two_titles,
        )
        self.assertEqual(verify_readback(wrong_count_disk, allow_placeholders=False), "blocked (state-error)")

        # 4. Direct verify_readback corruption checks on review-loop.json, watermarks.json, delta log, and packets.
        for corrupt_key, corrupt_val in (
            ("review-loop.json", "{corrupt"),
            ("watermarks.json", "{corrupt"),
            ("watermarks.json", "[]"),
            ("watermarks.delta.jsonl", '{"key":"pr:sample/alpha#1","record":"not-a-dict"}\n'),
            ("pending-publish.json", "{}"),
        ):
            corrupted = dict(live_disk)
            corrupted[corrupt_key] = corrupt_val
            with self.subTest(corrupt_key=corrupt_key, corrupt_val=corrupt_val):
                self.assertEqual(
                    verify_readback(corrupted, allow_placeholders=False),
                    "blocked (state-error)",
                )

        # 5. Legacy task.md migrates once when review-loop.json is absent; read-only status does not mutate disk;
        #    corrupted review-loop.json NEVER silently falls back to a stale task.md on disk!
        legacy_board = (
            "# Unified Review Loop Board\n\n"
            "## Configuration\n"
            "- github_login: `sample-user`\n"
            "- clock_cadence: `30m`\n\n"
            "## Runtime Lease & Watermarks\n"
            "- schema_version: `2`\n"
            "- paused: `false`\n"
            "- loop_boot_at: `2026-12-24T09:40:02Z`\n"
            "- last_completed_at: `2026-12-24T19:22:30Z`\n\n"
            "## Session Cleanup Gates\n"
            "- [ ] Perpetual patrol clock `Patrol clock one`\n"
            "- [ ] Perpetual patrol clock `Patrol clock two`\n"
        )
        legacy_only_disk = {
            "task.md": legacy_board,
            "watermarks.json": live_disk["watermarks.json"],
            "pending-publish.json": live_disk["pending-publish.json"],
        }
        ro_status, ro_disk, ro_written = step1_preflight(legacy_only_disk, read_only=True)
        self.assertEqual(ro_status, "ready")
        self.assertEqual(ro_written, [])
        self.assertNotIn("review-loop.json", ro_disk)

        mig_status, mig_disk, mig_written = step1_preflight(legacy_only_disk, read_only=False)
        self.assertEqual(mig_status, "ready")
        self.assertEqual(mig_written, ["review-loop.json"])
        self.assertEqual(
            json.loads(mig_disk["review-loop.json"])["runtime"]["loop_boot_at"],
            "2026-12-24T09:40:02Z",
        )

        corrupt_with_stale_task = dict(mig_disk)
        corrupt_with_stale_task["review-loop.json"] = "{truncated"
        self.assertEqual(step1_preflight(corrupt_with_stale_task)[0], "blocked (state-error)")
        # Interactive setup/config CAN rebuild a malformed review-loop.json without touching valid ledgers!
        rebuilt_status, rebuilt_disk, rebuilt_written = setup_control(
            corrupt_with_stale_task,
            now_iso="2026-12-25T01:00:00Z",
            cadence="30m",
            schedule_titles=two_titles,
        )
        self.assertEqual((rebuilt_status, rebuilt_written), ("ok", ["review-loop.json"]))
        self.assertEqual(step1_preflight(rebuilt_disk)[0], "ready")

        # 6. Missing control recovery uses timezone-aware earliest first_seen_at (NEVER pre-boot updated_at),
        #    preserving live_rank = 1 newest-first ordering for pre-boot backlog items!
        raw_backlog_wm = json.dumps(
            {
                "pr:sample/alpha#1": {
                    "status": "pending",
                    "first_seen_at": "2026-12-24T18:01:00+08:00",  # 10:01:00Z (earliest first_seen_at!)
                    "updated_at": "2026-12-20T09:00:00Z",  # pre-boot activity
                },
                "pr:sample/alpha#2": {
                    "status": "pending",
                    "first_seen_at": "2026-12-24T10:03:00Z",  # 10:03:00Z
                    "updated_at": "2026-12-20T12:00:00Z",  # pre-boot activity (newer than #1)
                },
            },
            indent=2,
        )
        rec_status, recovered_disk, rec_written = setup_control(
            {"watermarks.json": raw_backlog_wm, "pending-publish.json": "[]"},
            now_iso="2026-12-25T00:00:00Z",
            cadence="30m",
            schedule_titles=two_titles,
        )
        self.assertEqual(rec_status, "ok")
        self.assertEqual(rec_written, ["review-loop.json"])
        self.assertEqual(recovered_disk["watermarks.json"], raw_backlog_wm)
        recovered_boot = parse_iso_utc(
            json.loads(recovered_disk["review-loop.json"])["runtime"]["loop_boot_at"]
        )
        self.assertEqual(recovered_boot, datetime(2026, 12, 24, 10, 1, 0, tzinfo=timezone.utc))
        # Both backlog items keep updated_at < recovered_boot (live_rank = 1 -> newest updated_at #2 before #1).
        wm_parsed = json.loads(raw_backlog_wm)
        ranked = sorted(
            wm_parsed.items(),
            key=lambda kv: (
                0 if parse_iso_utc(kv[1]["updated_at"]) >= recovered_boot else 1,
                -parse_iso_utc(kv[1]["updated_at"]).timestamp(),
            ),
        )
        self.assertEqual([k for k, _ in ranked], ["pr:sample/alpha#2", "pr:sample/alpha#1"])

        # Bad non-string first_seen_at or malformed existing ledger fails closed with zero writes.
        bad_ts_wm = json.dumps({"pr:sample/alpha#9": {"status": "probe", "first_seen_at": 1700000000}})
        bt_status, _, bt_written = setup_control(
            {"watermarks.json": bad_ts_wm, "pending-publish.json": "[]"},
            now_iso="2026-12-25T00:00:00Z",
            cadence="30m",
            schedule_titles=two_titles,
        )
        self.assertEqual((bt_status, bt_written), ("blocked (state-error)", []))

        mal_status, mal_disk, mal_written = setup_control(
            {"watermarks.json": "{bad", "pending-publish.json": "[]"},
            now_iso="2026-12-25T00:00:00Z",
            cadence="30m",
            schedule_titles=two_titles,
        )
        self.assertEqual((mal_status, mal_written, mal_disk["watermarks.json"]), ("blocked (state-error)", [], "{bad"))

    def test_watermark_delta_replay_idempotence_and_complete_scan_compaction(self):
        base_wm = {
            "pr:sample/alpha#1": {
                "status": "probe",
                "first_seen_at": "2026-12-20T00:00:00Z",
                "updated_at": "2026-12-20T00:00:00Z",
            },
            "pr:sample/alpha#2": {
                "status": "probe",
                "first_seen_at": "2026-12-24T00:00:00Z",
                "updated_at": "2026-12-24T00:00:00Z",
            },
            "pr:sample/alpha#3": {
                "status": "done",
                "first_seen_at": "2026-12-10T00:00:00Z",
                "updated_at": "2026-12-10T00:00:00Z",
                "last_checked_at": "2026-12-10T01:00:00Z",
                "version": "a" * 40,
                "receipt_id": "pullrequestreview-1",
            },
            "pr:sample/alpha#4": {
                "status": "running",
                "first_seen_at": "2026-12-10T00:00:00Z",
                "updated_at": "2026-12-10T00:00:00Z",
                "version": "b" * 40,
                "attempt": 1,
                "worker_id": "worker-4",
            },
            "issue:sample/alpha#5": {
                "status": "done",
                "first_seen_at": "2026-12-10T00:00:00Z",
                "updated_at": "2026-12-10T00:00:00Z",
                "last_checked_at": "2026-12-10T01:00:00Z",
                "version": "round=1",
                "receipt_id": "issuecomment-5",
                "body_snapshot": "Open issue full snapshot must survive",
                "body_anchor": "Open..survive",
            },
        }
        disk = {"watermarks.json": dump_compact_watermarks(base_wm), "watermarks.delta.jsonl": ""}
        base_snapshot_before_delta = disk["watermarks.json"]

        # Append delta updates without rewriting watermarks.json.
        disk = append_watermark_deltas(
            disk,
            [
                (
                    "issue:sample/alpha#6",
                    {
                        "status": "retired",
                        "first_seen_at": "2026-12-10T00:00:00Z",
                        "updated_at": "2026-12-10T00:00:00Z",
                        "body_snapshot": "Closed issue huge essay should be stripped on retire",
                    },
                ),
                (
                    "pr:sample/alpha#2",
                    {
                        "status": "done",
                        "first_seen_at": "2026-12-24T00:00:00Z",
                        "updated_at": "2026-12-24T01:00:00Z",
                        "last_checked_at": "2026-12-24T01:00:00Z",
                        "version": "c" * 40,
                        "receipt_id": "pullrequestreview-2",
                    },
                ),
            ],
        )
        self.assertEqual(disk["watermarks.json"], base_snapshot_before_delta)
        replayed = load_watermarks_with_deltas(disk)
        self.assertEqual(replayed["pr:sample/alpha#2"]["status"], "done")
        self.assertNotIn("body_snapshot", replayed["issue:sample/alpha#6"])

        # Crash-consistency: replaying the same delta log onto an already-folded watermarks.json is idempotent.
        untruncated_fold = {
            "watermarks.json": dump_compact_watermarks(replayed),
            "watermarks.delta.jsonl": disk["watermarks.delta.jsonl"],
        }
        self.assertEqual(load_watermarks_with_deltas(untruncated_fold), replayed)

        # Incomplete scan NEVER prunes absent probe or aged-out entries.
        inc_status, inc_disk = compact_watermarks(
            disk,
            now_iso="2026-12-25T00:00:00Z",
            active_window_days=7,
            scan_complete=False,
            live_open_keys={"pr:sample/alpha#2"},
        )
        self.assertEqual(inc_status, "ok")
        self.assertEqual(set(load_watermarks_with_deltas(inc_disk)), set(replayed))

        # Complete scan prunes vanished probe (#1), aged-out closed PR done (#3), and aged-out retired Issue (#6),
        # while keeping live open (#2), active running worker (#4), and unretired Issue done body_snapshot (#5).
        comp_status, comp_disk = compact_watermarks(
            disk,
            now_iso="2026-12-25T00:00:00Z",
            active_window_days=7,
            scan_complete=True,
            live_open_keys={"pr:sample/alpha#2"},
        )
        self.assertEqual(comp_status, "ok")
        self.assertEqual(comp_disk["watermarks.delta.jsonl"], "")
        comp_wm = load_watermarks_with_deltas(comp_disk)
        self.assertEqual(
            set(comp_wm),
            {"pr:sample/alpha#2", "pr:sample/alpha#4", "issue:sample/alpha#5"},
        )
        self.assertEqual(
            comp_wm["issue:sample/alpha#5"]["body_snapshot"],
            "Open issue full snapshot must survive",
        )
        # Compact serialization uses at most 1 line per record plus outer braces.
        self.assertEqual(comp_disk["watermarks.json"].count("\n"), len(comp_wm) + 2)

    def test_board_durability_and_missing_state_fail_closed_contract(self):
        setup_text = (REFERENCES / "review-loop/setup.md").read_text(encoding="utf-8")
        review_loop_text = (REFERENCES / "playbooks/review-loop.md").read_text(encoding="utf-8")
        pickup_text = (REFERENCES / "playbooks/session-pickup.md").read_text(encoding="utf-8")

        for token in (
            "/working_dir/<conversation_id>/artifacts/planner/",
            "review-loop.json",
            "watermarks.json",
            "watermarks.delta.jsonl",
            "pending-publish.json",
            "schedule_gates",
            "view_file",
            "write_to_file(Overwrite=true)",
            "schedules:list",
            "include_all=true",
            "loop_boot_at",
            "first_seen_at",
            "blocked (state-error)",
            "<exact-title-",
            "Connected Folder",
        ):
            self.assertIn(token, setup_text, token)

        for token in (
            "/working_dir/<conversation_id>/artifacts/planner/<file>",
            "review-loop.json",
            "watermarks.json",
            "watermarks.delta.jsonl",
            "pending-publish.json",
            "Append=true",
            "schedule_gates",
            "view_file",
            "write_to_file(Overwrite=true)",
            "blocked (state-error)",
            "pstack review-loop config",
            "<exact-title-",
        ):
            self.assertIn(token, review_loop_text, token)

        self.assertIn("artifacts/planner/review-loop.json", pickup_text)
        self.assertIn("pstack review-loop config", pickup_text)


if __name__ == "__main__":
    unittest.main()
