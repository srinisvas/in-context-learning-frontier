"""Recompute the V2 and joint pilot tables locally without a model or credentials."""
import argparse
import csv
import shutil
import tempfile
from pathlib import Path
from statistics import mean

import icl_joint as joint
import icl_pilot_v2 as v2

ROOT = Path(__file__).resolve().parents[1] / "results"
TABLES = ("v2/episodes.csv", "v2/review.csv", "v2/forecast_loss.csv",
          "joint/comparison.csv", "joint/joint_pairs.csv", "joint/shared_target.csv")


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def reproduce(out):
    for folder in ("v2", "joint"):
        (out / folder).mkdir()
    src = ROOT / "v2/responses.jsonl"
    bank = [v2.build_design(i) for i in range(4)]
    log = joint.load_source(src, bank)
    v2.require(len(log) == len(v2.read_log(src)) == 120, "Unexpected pilot size")
    shutil.copyfile(src, out / "v2/responses.jsonl")
    v2.score(out / "v2", bank)
    baseline = joint.assess(bank, log)
    losses = []
    for run in ("core", "repeat"):
        for method in ("self", "cross", "observer", "uniform", "zero"):
            values = [row[run + "_" + method] for row in baseline]
            losses.append(dict(run=run, forecast=method, mse=round(mean(values), 8),
                               history_model_rows=len(values)))
    v2.write_csv(out / "v2/forecast_loss.csv", losses)

    rows = read(ROOT / "joint/reported_labels.csv")
    observed = {(r["episode"], r["model"]): r for r in rows}
    v2.require(len(rows) == len(observed) == 8, "Wrong joint table size")
    for r in baseline:
        v2.require(r["reported_post"] == observed[r["episode"], r["model"]]["reported_post"],
                   "Pilot report mismatch")
    jobs = joint.design(bank)
    # The console table is canonicalized. Reorder its labels only in memory
    # to feed the original decoder. No raw joint response log is synthesized.
    inputs = {}
    for j in jobs:
        row = observed[j["episode"], j["model"]]
        labels = row[j["kind"] + "_" + j["order"]].split("/")
        shown = labels if j["order"] == "forward" else labels[::-1]
        inputs[j["key"]] = dict(j, canonical=labels, raw="\n".join(shown))
    joint.score(out / "joint", bank, jobs, log, inputs, baseline)
    pairs = read(out / "joint/joint_pairs.csv")
    matched = []
    for (ep, model) in sorted(observed):
        sample = [p for p in pairs if (p["episode"], p["model"]) == (ep, model)]
        target = next(p for p in sample if p["kind"] == "control")["canonical_queries"].split("/")[0]
        for position in (0, 1):
            other = {"episode": ep, "model": model, "target": target, "position": position + 1}
            for kind in ("diagnostic", "control"):
                p, = [p for p in sample if p["kind"] == kind and p["shown"].split("/")[position] == target]
                idx = p["canonical_queries"].split("/").index(target)
                other[kind] = p["canonical_result"].split("/")[idx]
            other["different"] = int(other["diagnostic"] != other["control"])
            matched.append(other)
    v2.write_csv(out / "joint/shared_target.csv", matched)
    for pos in (1, 2):
        vals = [r["different"] for r in matched if r["position"] == pos]
        print("Target position", pos, "mismatches", sum(vals), "/", len(vals))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh derived CSVs in results/")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        reproduce(out)
        for name in TABLES:
            content = (out / name).read_text(encoding="utf-8")
            if args.write:
                (ROOT / name).write_text(content, encoding="utf-8", newline="\n")
            elif (ROOT / name).read_text(encoding="utf-8") != content:
                raise SystemExit("Reproduction mismatch in " + name)
    print("Refreshed" if args.write else "Verified", len(TABLES), "derived tables.")


if __name__ == "__main__":
    main()
