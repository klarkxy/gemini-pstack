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


if __name__ == "__main__":
    unittest.main()
