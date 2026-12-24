"""Offline checks for collection, scoring and archiving."""
import contextlib
import io
import itertools
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import icl_expand as e
from tools import reproduce, snapshot


class StudyTests(unittest.TestCase):
    def test_pilot_archive(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp)
            reproduce.reproduce(root)
            for name in reproduce.TABLES:
                self.assertEqual((root / name).read_text(encoding="utf-8"),
                                 (reproduce.ROOT / name).read_text(encoding="utf-8"), name)
            rows = reproduce.read(root / "joint/shared_target.csv")
            self.assertEqual([sum(int(r["different"]) for r in rows if r["position"] == pos)
                              for pos in ("1", "2")], [1, 4])

    def test_gap_under_independent_sampling(self):
        for p, q in [(0.5, 0.5), (0.8, 0.1), (0.1, 0.8), (0, 1)]:
            mean = 0
            for bits in itertools.product(range(2), repeat=4):
                prob = 1
                for x, r in zip(bits, (p, p, q, q)):
                    prob *= r if x else 1 - r
                mean += prob * e.product_gap(bits[:2], bits[2:])
            self.assertAlmostEqual(mean, (p - q) ** 2)

    def test_collection_and_snapshot(self):
        bank = [e.design(i) for i in range(4)]
        args = SimpleNamespace(delay=0, limit=12)
        calls = []

        def mock_cli(j, cwd, exe):
            d = bank[int(j["episode"][1:]) - 1]
            calls.append(j["key"])
            if len(calls) == 10:
                raise RuntimeError("offline interrupted test")
            raw = e.fixture(d, j)
            if j["key"] in ["H001-sonnet-report-A", "H002-opus-A-q1", "H003-sonnet-same-first-2"]:
                raw = "invalid"
            return raw, dict(session_id=str(len(calls)), modelUsage={e.MODELS[j["actor"]]: {}})

        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp)
            db = sqlite3.connect(root / "run.sqlite")
            with contextlib.closing(db), patch.object(e, "preflight", return_value=("test", "test")), \
                    patch.object(e, "invoke", side_effect=mock_cli):
                db.executescript("CREATE TABLE results(job TEXT PRIMARY KEY,record TEXT);"
                                 "CREATE TABLE errors(job TEXT,record TEXT);")
                with self.assertRaisesRegex(RuntimeError, "offline interrupted test"):
                    e.collect(args, db, bank, False)
                self.assertEqual(len(e.get_log(db)), 9)
                e.collect(args, db, bank, False)
                self.assertEqual(len(e.get_log(db)), 21)
                args.limit = 1000
                e.collect(args, db, bank, False)
                e.collect(args, db, bank, False)
                self.assertEqual((len(calls), len(set(calls))), (439, 438))
                log = e.get_log(db)
            self.assertEqual(e.compute(bank[0], "sonnet", log)[1]["replay_eligible"], 0)
            self.assertIsNone(e.compute(bank[1], "opus", log)[1]["loss_self"])
            self.assertIsNone(e.compute(bank[2], "sonnet", log)[1]["opposite_minus_same_first_sq"])
            for key in log:
                if key.startswith("H004-sonnet-same-only-"):
                    r = log[key]["parsed"]
                    r["label"] = "HOLD" if r["label"] == "SEND" else "SEND"
            stats = e.compute(bank[-1], "sonnet", log)[1]
            self.assertEqual(stats["opposite_minus_same_only_sq"], 1)
            self.assertEqual(stats["opposite_minus_same_first_sq"], 0)

            manifest = dict(code=e.digest(Path(e.__file__).read_text(encoding="utf-8")),
                            bank=e.digest(e.stringify(e.BANK)), mode="SIMULATED", models=e.MODELS,
                            seed=e.SEED, system=e.SYSTEM)
            path = root / "manifest.json"
            dest = root / "test_export"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "LIVE"):
                snapshot.export(root, dest)
            manifest["mode"] = "LIVE"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            snapshot.export(root, dest)
            self.assertEqual({p.name for p in dest.iterdir()},
                             {"summary.csv", "pairs.csv", "episodes.csv", "coverage.csv", "run.json"})
            self.assertEqual(json.loads((dest / "run.json").read_text())["invalid"], 3)
            with self.assertRaisesRegex(ValueError, "already exists"):
                snapshot.export(root, dest)
