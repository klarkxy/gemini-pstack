"""Replay the delivery decisions packaged in the Gemini skill."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1] / "skills/pstack/references/playbooks"
QUEUE = (ROOT / "autonomous-run.md").read_text(encoding="utf-8")
RULES = json.loads(re.search(r"```json\n(.*?)\n```", QUEUE, re.S).group(1))
GREEN = {"current_head", "verified", "ci_passed", "review_passed", "clean", "merge_authorized"}


def action(facts):
    return next(name for required, name in RULES["actions"] if set(required) <= facts)


class DeliveryTests(unittest.TestCase):
    def test_ready_before_review_without_merge_permission(self):
        facts = {"draft", "ready_authorized", "pre_ready_passed"}
        self.assertEqual(action(facts), "mark_ready")
        self.assertEqual(action(facts - {"ready_authorized"} | GREEN), "hold_draft")
        self.assertEqual(action(facts - {"pre_ready_passed"}), "hold_draft")
        self.assertEqual(action({"current_head", "review_due"}), "request_review")

    def test_merge_requires_every_gate(self):
        self.assertEqual(action(GREEN), "merge")
        self.assertEqual(action(GREEN - {"merge_authorized"}), "await_owner")
        for gate in GREEN:
            with self.subTest(missing=gate):
                self.assertNotEqual(action(GREEN - {gate}), "merge")
        self.assertEqual(action(GREEN | {"terminal"}), "reconcile")
        self.assertEqual(action(GREEN | {"blocked"}), "isolate")

    def test_fix_invalidates_old_checks_and_approval(self):
        failure = {"verified_failure", "fix_authorized", "budget_left"}
        self.assertEqual(action(failure | GREEN), "fix")
        for gate in ("budget_left", "fix_authorized"):
            self.assertEqual(action(failure - {gate}), "isolate")
        new_head = GREEN - {"review_passed", "ci_passed"}
        self.assertEqual(action(new_head | {"review_due"}), "request_review")
        self.assertEqual(action(new_head), "wait")
        self.assertEqual(action(new_head | {"ci_passed"}), "wait")

    def test_waits_do_not_prevent_an_independent_merge(self):
        items = [{"current_head"}, {"blocked"}, GREEN]
        self.assertEqual(RULES["max_in_flight"], 3)
        self.assertEqual([action(item) for item in items], ["wait", "isolate", "merge"])

    def test_queue_owns_retirement_and_signal_recovery(self):
        self.assertIn("return to its delivery pass", (ROOT / "babysit.md").read_text(encoding="utf-8"))
        self.assertIn("retry a skipped busy-peer knock", (ROOT / "opening-a-pr.md").read_text(encoding="utf-8"))
        self.assertIn("even without new publications", (ROOT.parent / "gemini-tools.md").read_text(encoding="utf-8"))
        self.assertNotIn("open the single next", QUEUE)
        self.assertIn("Unknown overlap is a dependency", QUEUE)
