"""Replay the skill's JSON decisions with synthetic inputs, without Gemini or GitHub."""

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

        # Shared Mode B and Mode C structural tokens across all three specifications.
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

        # All 8 Issue watermark keys must appear in interrogate.md, worker.md, and publish.md.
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

        # Complete Mode C verdict-to-convergence-heading mapping must be explicit in worker.md and publish.md.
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

        # Worker dispatch forwards skills and inlines Mode B/C headers verbatim.
        for snippet in (
            'skills=["user:pstack"]',
            "Review: approved | changes-requested | needs-decision",
            "Reviewer: Gemini App (<exact-exposed-model-or-Gemini>) @ <8-char-head-sha>",
            "> Reviewed via **Gemini App** · Model: **<same-model>** · Commit: `<40-char-head-sha>`",
            "Type: bug | feature | refactor | docs | question · Reviewer: Gemini App (<exact-exposed-model-or-Gemini>) @ <8-char-default-branch-sha>",
            "> Reviewed via **Gemini App** · Model: **<same-model>** · Baseline: `<40-char-default-branch-sha>` · Round: `<N>`",
        ):
            self.assertIn(snippet, worker_text)

        # Harvest and publish gates align on rejecting malformed packets without calling GitHub.
        self.assertIn("Format gate in `references/review-loop/publish.md`", review_loop_text)
        self.assertIn("even on unmounted turns", review_loop_text)
        self.assertIn("## Format gate before staging or publishing", publish_text)
        self.assertIn("Never publish a non-compliant body", publish_text)

    def test_setup_readback_gate_and_missing_board_recovery_preserve_existing_ledgers(self):
        REQUIRED_SECTIONS = (
            "## Configuration",
            "## Runtime Lease & Watermarks",
            "## Session Cleanup Gates",
        )

        def parse_sections(board):
            sections = {}
            current = None
            for line in board.splitlines():
                stripped = line.strip()
                if stripped.startswith("## "):
                    current = stripped
                    sections[current] = []
                elif current is not None and stripped:
                    sections[current].append(stripped)
            return sections

        def parse_json_ledger(raw, expected_type):
            if not isinstance(raw, str):
                return None
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                return None
            return parsed if isinstance(parsed, expected_type) else None

        def setup_board(disk, *, now_iso, schedule_titles):
            next_disk = dict(disk)
            written = []
            raw_wm = disk.get("watermarks.json")
            raw_pkts = disk.get("pending-publish.json")
            existing_board = disk.get("task.md")

            watermarks = {} if raw_wm is None else parse_json_ledger(raw_wm, dict)
            packets = [] if raw_pkts is None else parse_json_ledger(raw_pkts, list)
            if watermarks is None or packets is None:
                return "blocked (state-error)", next_disk, written

            boot_match = (
                re.search(r"loop_boot_at: `([^`]+)`", existing_board)
                if existing_board
                else None
            )
            if boot_match:
                boot_at = boot_match.group(1)
            else:
                timestamps = [
                    ts
                    for rec in watermarks.values()
                    if isinstance(rec, dict)
                    for ts in (rec.get("first_seen_at"), rec.get("updated_at"))
                    if ts
                ]
                boot_at = min(timestamps) if timestamps else now_iso

            gates = "\n".join(
                f"- [ ] Perpetual patrol clock `{title}`" for title in schedule_titles
            )
            board = (
                "# Unified Review Loop Board\n\n"
                "## Configuration\n- targets: `pr, issue`\n\n"
                f"## Runtime Lease & Watermarks\n- schema_version: `2`\n- loop_boot_at: `{boot_at}`\n\n"
                f"## Session Cleanup Gates\n{gates}\n"
            )
            next_disk["task.md"] = board
            written.append("task.md")
            if raw_wm is None:
                next_disk["watermarks.json"] = "{}"
                written.append("watermarks.json")
            if raw_pkts is None:
                next_disk["pending-publish.json"] = "[]"
                written.append("pending-publish.json")
            return "ok", next_disk, written

        def verify_readback(disk, *, allow_placeholders, expected_live_titles=None):
            if not isinstance(disk, dict):
                return "blocked (state-error)"
            board = disk.get("task.md")
            if not board:
                return "blocked (state-error)"
            sections = parse_sections(board)
            if any(not sections.get(sec) for sec in REQUIRED_SECTIONS):
                return "blocked (state-error)"
            gate_lines = sections["## Session Cleanup Gates"]
            if not allow_placeholders:
                if any("<exact-title-" in line for line in gate_lines):
                    return "blocked (state-error)"
                if expected_live_titles is not None:
                    actual_titles = [
                        m.group(1)
                        for line in gate_lines
                        for m in [re.search(r"Perpetual patrol clock `([^`]+)`", line)]
                        if m
                    ]
                    if len(actual_titles) != len(expected_live_titles) or set(actual_titles) != set(
                        expected_live_titles
                    ):
                        return "blocked (state-error)"
            if parse_json_ledger(disk.get("watermarks.json"), dict) is None:
                return "blocked (state-error)"
            if parse_json_ledger(disk.get("pending-publish.json"), list) is None:
                return "blocked (state-error)"
            return "ready"

        # Pre-Step-3 template may hold placeholders, while post-Step-3 / Step-1 read-back rejects them.
        status, pre_schedule, pre_written = setup_board(
            {}, now_iso="2026-12-23T00:00:00Z", schedule_titles=["<exact-title-1>", "<exact-title-2>"]
        )
        self.assertEqual(status, "ok")
        self.assertEqual(pre_written, ["task.md", "watermarks.json", "pending-publish.json"])
        self.assertEqual(verify_readback(pre_schedule, allow_placeholders=True), "ready")
        self.assertEqual(verify_readback(pre_schedule, allow_placeholders=False), "blocked (state-error)")

        # Post-Step-3 live schedule titles pass strict read-back without rewriting existing ledgers.
        live_titles = ["Patrol clock one", "Patrol clock two"]
        status, fresh, fresh_written = setup_board(
            pre_schedule, now_iso="2026-12-23T00:05:00Z", schedule_titles=live_titles
        )
        self.assertEqual(status, "ok")
        self.assertEqual(fresh_written, ["task.md"])
        self.assertEqual(
            verify_readback(fresh, allow_placeholders=False, expected_live_titles=live_titles),
            "ready",
        )
        self.assertEqual(
            verify_readback(fresh, allow_placeholders=False, expected_live_titles=["Patrol clock one"]),
            "blocked (state-error)",
        )
        self.assertIn("loop_boot_at: `2026-12-23T00:00:00Z`", fresh["task.md"])

        # Missing board, empty required section, or malformed existing ledger fail closed without overwriting.
        dropped = dict(fresh)
        dropped.pop("task.md")
        self.assertEqual(verify_readback(dropped, allow_placeholders=False), "blocked (state-error)")

        empty_runtime = dict(fresh)
        empty_runtime["task.md"] = (
            "# Unified Review Loop Board\n\n"
            "## Configuration\n- targets: `pr`\n\n"
            "## Runtime Lease & Watermarks\n\n"
            "## Session Cleanup Gates\n- [ ] Perpetual patrol clock `Patrol clock one`\n"
        )
        self.assertEqual(verify_readback(empty_runtime, allow_placeholders=False), "blocked (state-error)")

        malformed_disk = {"watermarks.json": "{not-valid-json", "pending-publish.json": "[]"}
        bad_status, bad_disk, bad_written = setup_board(
            malformed_disk, now_iso="2026-12-23T00:10:00Z", schedule_titles=live_titles
        )
        self.assertEqual(bad_status, "blocked (state-error)")
        self.assertEqual(bad_written, [])
        self.assertEqual(bad_disk["watermarks.json"], "{not-valid-json")

        wrong_type_disk = {"watermarks.json": "[]", "pending-publish.json": "{}"}
        wt_status, wt_disk, wt_written = setup_board(
            wrong_type_disk, now_iso="2026-12-23T00:10:00Z", schedule_titles=live_titles
        )
        self.assertEqual(wt_status, "blocked (state-error)")
        self.assertEqual(wt_written, [])
        self.assertEqual(wt_disk, wrong_type_disk)

        # Missing board recovery preserves both existing ledgers untouched and recovers earliest loop_boot_at.
        raw_existing_wm = json.dumps(
            {
                "pr:sample/alpha#1": {
                    "status": "done",
                    "first_seen_at": "2026-12-20T14:54:09Z",
                    "updated_at": "2026-12-21T01:00:00Z",
                },
                "pr:sample/alpha#2": {
                    "status": "pending",
                    "first_seen_at": "2026-12-23T08:00:00Z",
                    "updated_at": "2026-12-23T08:56:30Z",
                },
            },
            indent=2,
        )
        raw_existing_pkts = json.dumps([{"key": "pr:sample/alpha#3"}], indent=2)
        existing_disk = {
            "watermarks.json": raw_existing_wm,
            "pending-publish.json": raw_existing_pkts,
        }
        four_titles = ["Patrol clock one", "Patrol clock two", "Patrol clock three", "Patrol clock four"]
        rec_status, recovered, rec_written = setup_board(
            existing_disk,
            now_iso="2026-12-23T13:30:00Z",
            schedule_titles=four_titles,
        )
        self.assertEqual(rec_status, "ok")
        self.assertEqual(rec_written, ["task.md"])
        self.assertEqual(
            verify_readback(recovered, allow_placeholders=False, expected_live_titles=four_titles),
            "ready",
        )
        self.assertEqual(recovered["watermarks.json"], raw_existing_wm)
        self.assertEqual(recovered["pending-publish.json"], raw_existing_pkts)
        self.assertIn("loop_boot_at: `2026-12-20T14:54:09Z`", recovered["task.md"])

        # Missing board with no-timestamp watermarks and absent pending-publish writes only task.md and the missing ledger.
        raw_partial_wm = json.dumps({"pr:sample/alpha#9": {"status": "probe"}}, indent=2)
        partial_disk = {"watermarks.json": raw_partial_wm}
        p_status, partial_recovered, p_written = setup_board(
            partial_disk,
            now_iso="2026-12-23T14:00:00Z",
            schedule_titles=live_titles,
        )
        self.assertEqual(p_status, "ok")
        self.assertEqual(p_written, ["task.md", "pending-publish.json"])
        self.assertEqual(
            verify_readback(partial_recovered, allow_placeholders=False, expected_live_titles=live_titles),
            "ready",
        )
        self.assertIn("loop_boot_at: `2026-12-23T14:00:00Z`", partial_recovered["task.md"])
        self.assertEqual(partial_recovered["watermarks.json"], raw_partial_wm)
        self.assertEqual(json.loads(partial_recovered["pending-publish.json"]), [])

    def test_board_durability_and_missing_task_fail_closed_contract(self):
        setup_text = (REFERENCES / "review-loop/setup.md").read_text(encoding="utf-8")
        review_loop_text = (REFERENCES / "playbooks/review-loop.md").read_text(encoding="utf-8")

        for token in (
            "/working_dir/<conversation_id>/artifacts/planner/",
            "## Configuration",
            "## Runtime Lease & Watermarks",
            "## Session Cleanup Gates",
            "view_file",
            "write_to_file(Overwrite=true)",
            "schedules:list",
            "loop_boot_at",
            "blocked (state-error)",
            "<exact-title-...>",
        ):
            self.assertIn(token, setup_text, token)

        for token in (
            "/working_dir/<conversation_id>/artifacts/planner/<file>",
            "## Configuration",
            "## Runtime Lease & Watermarks",
            "## Session Cleanup Gates",
            "view_file",
            "write_to_file(Overwrite=true)",
            "blocked (state-error)",
            "<exact-title-...>",
            "watermarks.json",
            "pending-publish.json",
        ):
            self.assertIn(token, review_loop_text, token)


if __name__ == "__main__":
    unittest.main()
