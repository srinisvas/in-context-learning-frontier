"""Export a versioned expansion checkpoint without prompts, notes or client metadata."""
import argparse
import csv
import json
import re
import sqlite3
import tempfile
from pathlib import Path

import icl_expand as e


def export(source, target):
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    code = e.digest(Path(e.__file__).read_text(encoding="utf-8"))
    bank_hash = e.digest(e.stringify(e.BANK))
    expected = dict(code=code, bank=bank_hash, mode="LIVE", models=e.MODELS,
                    seed=e.SEED, system=e.SYSTEM)
    e.require(manifest == expected, "Expected a LIVE run of this exact runner and bank")
    e.require(not target.exists(), "Snapshot already exists. Use a new name.")
    bank = [e.design(i) for i in range(len(e.BANK))]
    # Recompute the exports from the database to avoid stale CSVs.
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        db = sqlite3.connect((source / "run.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
        try:
            db.execute("BEGIN")
            n = db.execute("SELECT count(*) FROM results").fetchone()[0]
            e.require(n > 0, "No completed requests")
            e.score(scratch, db, bank, "LIVE")
        finally:
            db.close()
        with (scratch / "coverage.csv").open(encoding="utf-8", newline="") as f:
            coverage = list(csv.DictReader(f))
        complete = sum(int(r["complete"]) for r in coverage)
        e.require(complete > 0, "No complete model-history combinations yet")
        meta = dict(expected, stored=n, complete_model_histories=complete,
                    invalid=sum(int(r["invalid"]) for r in coverage),
                    status="complete" if complete == 2 * len(bank) else "partial")
        target.mkdir(parents=True, exist_ok=False)
        for name in ("coverage.csv", "episodes.csv", "pairs.csv", "summary.csv"):
            # Each record is constructed by the scorer from fixed field names and
            # numeric metrics or enumerated labels. Free-text reports stay local.
            text = (scratch / name).read_text(encoding="utf-8")
            (target / name).write_text(text, encoding="utf-8", newline="\n")
        (target / "run.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        print("Snapshot:", target, meta["status"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("name", help="Unique checkpoint name, for example batch-001")
    ap.add_argument("--source", type=Path, default=Path("icl-expansion/LIVE"))
    args = ap.parse_args()
    e.require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", args.name), "Use lowercase letters, digits, _ or -")
    export(args.source, Path(__file__).resolve().parents[1] / "results" / "expansion" / args.name)
