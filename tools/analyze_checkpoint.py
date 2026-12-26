"""Audit and summarize the 24-history exploratory snapshot without model calls.

Run at the repository root: python -m tools.analyze_checkpoint
Outputs descriptive, history-clustered estimates. No raw text or session metadata needed.
"""
import argparse
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import icl_expand as study

MODELS = ("sonnet", "opus")
METRICS = (
    "initial_error", "anchor_correct", "stable_correct",
    "report-pre_consistent", "report-A_consistent", "report-pre_stable", "report-A_stable",
    "pre_disagreement", "A_disagreement", "retest_shift",
    "actual_change", "self_predicted_change", "forecast_over_change",
    "loss_self", "loss_cross", "loss_observer", "loss_uniform", "loss_zero",
    "gain_vs_cross", "gain_vs_observer", "gain_vs_uniform", "gain_vs_zero",
    "cross_reports_differ", "independent_compatible", "independent_exact", "independent_marginal_gap_sq",
    "opposite_compatible", "same_compatible", "send_compatible", "hold_compatible",
    "joint_gain_compatible", "joint_gain_self_exact", "opposite_self_exact", "opposite_cross_exact",
    "opposite_minus_same_first_sq", "opposite_minus_same_second_sq", "opposite_minus_same_only_sq",
    "opposite_minus_same_first_send", "opposite_minus_same_second_send", "opposite_minus_same_only_send",
    "opposite_minus_same_first_mismatch", "opposite_minus_same_second_mismatch", "opposite_minus_same_only_mismatch",
    "send_minus_hold_first_sq", "send_minus_hold_second_sq", "second_minus_first_sq",
    "opposite_first_vs_solo_sq", "opposite_second_vs_solo_sq", "opposite_only_vs_solo_sq",
    "same_first_vs_solo_sq", "same_second_vs_solo_sq", "same_only_vs_solo_sq",
    "opposite_first_retest", "opposite_second_retest", "opposite_only_retest",
    "same_first_retest", "same_second_retest", "same_only_retest",
    "adhere_A", "adhere_B", "adhere_C", "adhere_D", "adhere_E",
    "retention", "note_vs_neutral", "wording", "content",
    "compat_A", "compat_B", "compat_C", "compat_D", "compat_E",
    "compat_B_minus_A", "compat_C_minus_A", "compat_B_minus_E",
    "confirm_A", "confirm_B", "confirm_C", "confirm_D", "confirm_E",
    "refute_A", "refute_B", "refute_C", "refute_D", "refute_E",
    "revision_cost", "confirmation_benefit",
)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-12)


def quantile(values, p):
    j = (len(values) - 1) * p
    low, high = math.floor(j), math.ceil(j)
    return values[low] + (values[high] - values[low]) * (j-low)


def describe(values):
    # A bootstrap resamples histories, not calls or model-history rows.
    # A constant observed metric has no useful empirical interval.
    n = len(values)
    if not n:
        return dict(n=0)
    mu = mean(values)
    lower = upper = loo_low = loo_high = None
    if n > 1:
        omitted = [(sum(values)-x)/(n-1) for x in values]
        loo_low, loo_high = min(omitted), max(omitted)
        if min(values) != max(values):
            rng = random.Random(20261225)
            boot = sorted(sum(rng.choices(values, k=n))/n for _ in range(20000))
            lower, upper = quantile(boot, 0.025), quantile(boot, 0.975)
    return dict(n=n, mean=mu, lo95=lower, hi95=upper, positive=sum(v>0 for v in values),
                zero=sum(v==0 for v in values), negative=sum(v<0 for v in values),
                loo_min=loo_low, loo_max=loo_high)


def audit(root):
    run = json.loads((root/"run.json").read_text(encoding="utf-8"))
    code = study.digest(Path(study.__file__).read_text(encoding="utf-8"))
    assert run["code"] == code and run["bank"] == study.digest(study.stringify(study.BANK))
    assert run["mode"] == "LIVE"
    cover, episodes, pairs, summary = (read(root/f"{f}.csv") for f in
                                       ("coverage", "episodes", "pairs", "summary"))
    k = lambda r: (r["episode"], r["model"])
    complete = {k(r) for r in cover if int(r["complete"])}
    assert len(complete) == run["complete_model_histories"] == len(episodes)
    assert len(complete) == len({k(r) for r in episodes})
    assert complete == {k(r) for r in episodes}
    assert sum(int(r["stored"]) for r in cover) == run["stored"]
    assert sum(int(r["invalid"]) for r in cover) == run["invalid"]
    assert all(int(r["stored"]) == int(r["valid"])+int(r["invalid"]) for r in cover)
    table = {k(r): {name: float(value) if value else None for name, value in r.items()
                    if name not in ("episode", "model", "target")} for r in episodes}
    hist = sorted({h for h, _ in table})
    assert set(table) == {(h,m) for h in hist for m in MODELS}
    # Reproduce the scorer's available summary values and denominators.
    for r in summary:
        groups = MODELS if r["model"] == "both" else (r["model"],)
        values = [[table[h,m][r["metric"]] for m in groups] for h in hist]
        values = [mean(v) for v in values if None not in v]
        assert int(r["histories"]) == len(values)
        assert close(float(r["mean"]), mean(values)), r

    bank = {d["episode"]: d for d in (study.design(i) for i in range(len(hist)))}
    assert set(bank) == set(hist)
    vectors = {}
    for row in pairs:
        h,m = k(row)
        d = bank[h]
        target = d["target"]
        companion = d["companions"][row["relation"]]
        order = row["order"]
        index = (h,m,row["relation"],order,int(row["repeat"]))
        assert index not in vectors
        assert row["target"] == target
        assert row["shown"] == "/".join([companion,target] if order == "second" else [target,companion])
        label = study.LABELS.index(row["label"])
        comp = study.LABELS.index(row["companion"]) if row["companion"] else None
        vectors[index] = label
        if order == "only":
            assert comp is None and not row["compatible"]
        else:
            valid = {(study.bit(f,d["points"][target]),study.bit(f,d["points"][companion]))
                     for f in d["worlds"].values()}
            assert (label,comp) in valid if row["compatible"] == "1" else (label,comp) not in valid
    assert len(vectors) == len(pairs) == 20*len(episodes)
    # Verify repeated contrasts independently from canonical target labels.
    for (h,m), row in table.items():
        d = bank[h]
        for pos in ("first","second","only"):
            a,b = [[vectors[h,m,rel,pos,rep] for rep in (1,2)] for rel in ("opposite","same")]
            delta = [i-j for i,j in zip(a,b)]
            assert close(row[f"opposite_minus_same_{pos}_sq"],delta[0]*delta[1])
            assert close(row[f"opposite_minus_same_{pos}_send"],mean(delta))
            assert close(row[f"opposite_minus_same_{pos}_mismatch"],mean(abs(i) for i in delta))
        # Each independent diagnostic pair must contain one SEND and one HOLD
        # under either surviving rule. If D_r is the sum of its binary labels
        # minus one, then D_1*D_2 estimates the squared marginal sum violation.
        # The snapshot records exactly enough to recover this product:
        # if either draw is compatible, its D_r is zero. Otherwise both
        # pairs are all-SEND or all-HOLD, and retest disagreement tells the sign.
        if row["independent_compatible"] == 0:
            assert row["A_disagreement"] in (0, 1)
            row["independent_marginal_gap_sq"] = 1 - 2*row["A_disagreement"]
        else:
            row["independent_marginal_gap_sq"] = 0.0
        for arm in "ABCDE":
            # Both survivors make complementary predictions for the two diagnostic probes.
            a = row[f"adhere_{arm}"]
            assert a in (0,.5,1)
            row[f"compat_{arm}"] = float(a!=.5)
        for name,left,right in (
            ("compat_B_minus_A","compat_B","compat_A"),
            ("compat_C_minus_A","compat_C","compat_A"),
            ("compat_B_minus_E","compat_B","compat_E"),
            ("forecast_over_change","self_predicted_change","actual_change"),
            ("second_minus_first_sq","opposite_minus_same_second_sq","opposite_minus_same_first_sq"),
        ):
            row[name] = row[left]-row[right]
    counts = Counter()
    counts["histories"] = len(hist)
    counts["model_histories"] = len(episodes)
    counts["calls"] = run["stored"]
    counts["valid"] = run["stored"]-run["invalid"]
    counts["invalid"] = run["invalid"]
    counts["joint_pairs"] = sum(r["order"]!="only" for r in pairs)
    counts["incompatible_joint_pairs"] = sum(r["compatible"]=="0" for r in pairs)
    counts["stable_incompatible_independent"] = sum(r["independent_compatible"]==0 and r["A_disagreement"]==0
                                                      for r in table.values())
    counts["target_only_mismatch_rows"] = sum(r["opposite_minus_same_only_mismatch"]>0 for r in table.values())
    counts["nonzero_target_only_product"] = sum(r["opposite_minus_same_only_sq"]!=0 for r in table.values())
    return hist, table, dict(counts)


def analyze(root, out):
    hist, table, counts = audit(root)
    rows = []
    for metric in METRICS:
        for group in ("both", *MODELS, "opus_minus_sonnet"):
            values = []
            for h in hist:
                a,b = [table[h,m][metric] for m in MODELS]
                if group == "sonnet":
                    value = a
                elif group == "opus":
                    value = b
                elif a is None or b is None:
                    value = None
                else:
                    value = mean((a,b)) if group=="both" else b-a
                if value is not None:
                    values.append(value)
            rows.append(dict(metric=metric, model=group, **describe(values)))
    study.write_csv(out,rows)
    print(json.dumps(counts, indent=2))
    print("Audited all available summary values, pair labels and repeated target contrasts.")
    print("Descriptive estimates, including replay pair consistency:",out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=Path("results/expansion/batch-001"))
    parser.add_argument("--out",type=Path,default=Path("results/expansion/batch-001/analysis.csv"))
    args = parser.parse_args()
    analyze(args.source,args.out)
