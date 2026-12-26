import contextlib
import io
import sqlite3
import unittest
from unittest.mock import patch

from tools import handoff as h


class HandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            cls.cases = h.designs()
        cls.jobs = list(h.make_jobs(cls.cases))

    def test_design_and_orders(self):
        self.assertEqual(len({i for i, _ in self.cases}), 24)
        self.assertEqual(len({j["key"] for j in self.jobs}), 192)
        self.assertEqual(sum(j["nearest"] for j in self.jobs), 15 * 8)
        for i, c in self.cases:
            self.assertGreaterEqual(i, 24)
            triple = c["shared"], c["right"], c["wrong"]
            self.assertEqual(h.distance_profile(i, triple)[::2], (0, 0))
            self.assertEqual(h.certify(i, triple), c)
            for actor in h.icl.MODELS:
                for arm in ("assisted", "records"):
                    pair = [j for j in self.jobs if j["episode"] == c["episode"]
                            and j["actor"] == actor and j["arm"] == arm]
                    self.assertEqual(sorted(j["gold"] for j in pair), ["A", "B"])
                    def correct_row(job):
                        return next(line[3:] for line in job["prompt"].splitlines()
                                    if line.startswith(job["gold"] + "  "))
                    self.assertEqual(correct_row(pair[0]), correct_row(pair[1]))

    def test_resume_and_cumulative_limit(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        def answer(job, cwd, exe):
            return job["gold"], {}
        out = io.StringIO()
        with patch.object(h.icl, "preflight", return_value=("fake", "fake")), \
                patch.object(h.icl, "resolve_claude", return_value="fake"), \
                patch.object(h.icl, "invoke", side_effect=answer) as invoke, \
                contextlib.redirect_stdout(out):
            for limit in (3, 64, 64, 0, 192):
                h.collect(db, self.jobs, limit)
            self.assertEqual(invoke.call_count, 192)
        self.assertIn("complete pairs 24 both correct 24", out.getvalue())
        self.assertIn("nearest matched both correct 15 / 15", out.getvalue())

    def test_invalid_and_fixed(self):
        pair = [j for j in self.jobs if j["episode"] == self.cases[0][1]["episode"]
                and j["actor"] == "opus" and j["arm"] == "records"]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            h.score(pair, {j["key"]: "A" for j in pair})
            h.score(pair, {j["key"]: "unknown" for j in pair})
        self.assertIn("position fixed 1", out.getvalue())
        self.assertIn("invalid pairs 1", out.getvalue())
