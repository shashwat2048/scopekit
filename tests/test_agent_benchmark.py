"""Offline regression checks for the Orderdesk analysis. No client sessions."""
import json
import unittest

from benchmarks.agent_ab import finalize


class AgentBenchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = finalize.RESULTS / "attempts.jsonl"
        cls.attempts = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        cls.rows = finalize.validate(cls.attempts)

    def test_frozen_counts_and_tables(self):
        self.assertEqual((len(self.attempts), len(self.rows)), (308, 278))
        self.assertEqual(sum(r["passed"] for r in self.rows), 270)
        self.assertEqual({r["rid"] for r in self.rows if r["source"] == "manual"}, set(finalize.MISSED))
        for row in self.attempts:
            self.assertFalse(set(row) & {"answer", "started", "changed", "kit_files"})
        self.assertEqual(finalize.render(self.attempts), (finalize.RESULTS / "measurements.md").read_text(encoding="utf-8"))

    def test_wrong_or_incomplete_grades(self):
        review = next(r for r in self.rows if r["task"] == "review")
        self.assertFalse(finalize.grade(dict(review, tree_unchanged=False))[0])
        for changes in ({"R1": False}, {"R2": False}):
            self.assertFalse(finalize.grade(dict(review, checks=review["checks"] | changes))[0])
        bad = dict(review, checks=review["checks"] | {"R2": "false"})
        with self.assertRaises(ValueError):
            finalize.grade(bad)
        edit = next(r for r in self.rows if r["task"] == "webhook")
        self.assertTrue(edit["passed"])
        self.assertLess(edit["score"], 1)
        with self.assertRaises(ValueError):
            finalize.grade(dict(edit, checks={"test_core_single_delivery": True}))
        with self.assertRaises(ValueError):
            finalize.validate([dict(review, source=None)])

    def test_match_repetitions_before_comparing(self):
        pairs = finalize.pairs(self.rows, "haiku", "kit")
        self.assertEqual(len(pairs), 19)
        for a, b in pairs:
            self.assertEqual((a["task"], a["rep"]), (b["task"], b["rep"]))
        first = self.rows[0]
        with self.assertRaises(ValueError):
            finalize.validate([first, dict(first, rid="another")])
        sample = [({"task": "a", "time": 1}, {"time": 2})] * 3 + [({"task": "b", "time": 4}, {"time": 2})]
        self.assertAlmostEqual(finalize.ratio(sample, "time"), 1)

    def test_usage_limit_after_partial_work(self):
        row = dict(rid="limit", model="opus", arm="stock", task="typo", rep=0, tool_calls=4,
                   cost_usd=0.15, is_error=True, timed_out=False, infra_error=False,
                   answer="You've hit your 5-hour limit")
        exported = finalize.export(row)
        self.assertFalse(exported["flagged"])
        self.assertEqual(finalize.validate([exported]), [])
        for change in ({"timed_out": True}, {"answer": "The tests failed"}):
            with self.assertRaises(ValueError):
                finalize.export(row | change)
        with self.assertRaises(ValueError):
            finalize.validate([dict(exported, checks={})])

    def test_report_uses_matching_slots_only(self):
        base = dict(model="opus", task="typo", rep=1, cost_usd=1)
        rows = [dict(base, arm="kit"), dict(base, arm="stock"),
                dict(base, arm="kit", rep=0, cost_usd=50)]
        matched = finalize.pairs(rows, "opus", "kit")
        self.assertEqual(len(matched), 1)
        self.assertEqual(finalize.ratio(matched, "cost_usd"), 1)

    def test_private_data_and_grade_drift_are_rejected(self):
        manual = next(r for r in self.rows if r["source"] == "manual")
        changed = dict(manual["checks"])
        key = next(iter(changed))
        changed[key] = not changed[key]
        for change in ({"answer": "private"}, {"checks": changed}, {"cost_usd": float("nan")}):
            with self.assertRaises(ValueError):
                finalize.validate([manual | change])
