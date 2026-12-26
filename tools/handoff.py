"""Evidence selection before an unknown update. Run with py -3 -m tools.handoff check."""
import argparse
import json
import random
import sqlite3
import tempfile
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import icl_expand as icl

SEED = 20261226
ROOT = Path(__file__).resolve().parents[1] / "outputs" / "handoff" / "LIVE"


def candidates(i):
    """Each bit of sets[s] marks a function consistent with subset s."""
    _, n, _, a, b, base, p, _ = icl.BANK[i]
    obs = base + [p[0]]
    _, fs, full = icl.grammar(n)
    hidden = full ^ sum(1 << j for j in obs)
    diffs = [f ^ a for f in fs]
    sets = [(1 << len(diffs)) - 1]
    for j in obs:
        key = sum(1 << k for k, d in enumerate(diffs) if not (d >> j & 1))
        sets += [v & key for v in sets]
    target = sets[-1]
    icl.require(target.bit_count() == 2, "Unexpected full history")
    k = min(s.bit_count() for s, v in enumerate(sets) if v == target)
    # All subsets keep both original functions. Extra functions must agree
    # on the stable inputs. A partial disagreement on the ambiguous inputs
    # gives a concrete future label that fails to determine another label.
    amb = (a ^ b) & hidden
    stable = hidden ^ amb
    bad = sum(1 << j for j, d in enumerate(diffs) if d & stable)
    mixed = sum(1 << j for j, d in enumerate(diffs) if (d & amb) not in (0, amb))
    for s, v in enumerate(sets):
        if v != target or s.bit_count() != k:
            continue
        for r, j in enumerate(obs):
            if not s >> r & 1:
                continue
            for t, l in enumerate(obs):
                if s >> t & 1 or icl.bit(a, j) != icl.bit(a, l):
                    continue
                shared = s ^ (1 << r)
                other = sets[shared | (1 << t)]
                if not other & bad and other & mixed:
                    yield [x for z, x in enumerate(obs) if shared >> z & 1], j, l


def certify(i, triple):
    """Independent direct check of both choices, including an explicit future."""
    shared, right, wrong = triple
    d = icl.design(i)
    a, b = d["worlds"].values()
    obs = d["base_indices"] + [d["points"]["anchor"]]
    unseen = [x for x in range(len(d["xs"])) if x not in obs]
    icl.require(len(set(shared + [right, wrong])) == len(shared) + 2 and
                set(shared + [right, wrong]) <= set(obs) and
                icl.bit(a, right) == icl.bit(a, wrong), "Unmatched choices")

    def fits(rows):
        mask = sum(1 << j for j in rows)
        return {f for f in d["terms"] if not (f ^ a) & mask}

    def support(fs, cols):
        return {tuple(icl.bit(f, x) for x in cols) for f in fs}

    exact = fits(shared + [right])
    extra = fits(shared + [wrong])
    icl.require(exact == fits(obs) == {a, b}, "Loss in reference subset")
    icl.require(all(support(exact, [x]) == support(extra, [x]) for x in unseen),
                "Different present label sets")
    for x, y in combinations(unseen, 2):
        for reveal, rival in sorted(support(extra, [x, y]) - support(exact, [x, y])):
            after = {icl.bit(f, y) for f in exact if icl.bit(f, x) == reveal}
            icl.require(after == {1 - rival}, "Invalid example")
            return dict(episode=d["episode"], shared=shared, right=right, wrong=wrong,
                        reveal=x, label=reveal, probe=y, answer=1-rival,
                        full_n=len(obs), kept_n=len(shared)+1, other_rules=len(extra))
    raise ValueError("Missing future disagreement")


def distance_profile(i, triple):
    """Absolute differences in total and nearest Hamming distance by label."""
    shared, right, wrong = triple
    a = icl.BANK[i][3]

    def stats(x):
        result = []
        for label in (0, 1):
            dist = [(x ^ j).bit_count() for j in shared if icl.bit(a, j) == label]
            result.extend((sum(dist), min(dist, default=0)))
        return result

    return tuple(abs(x - y) for x, y in zip(stats(right), stats(wrong)))


def designs():
    pool = []
    matched = fresh = 0
    for i in range(len(icl.BANK)):
        options = list(candidates(i))
        if not options:
            continue
        matched += 1
        if i < 24:
            continue
        fresh += 1
        rng = random.Random(SEED + i)
        rng.shuffle(options)
        ranked = []
        for triple in options:
            total0, near0, total1, near1 = distance_profile(i, triple)
            if total0 == total1 == 0:
                ranked.append((near0 + near1, triple))
        if ranked:
            gap, triple = min(ranked, key=lambda row: row[0])
            pool.append((gap, i, certify(i, triple)))
    print("Single swaps", matched, "/", len(icl.BANK), "outside batch-001", fresh,
          "distance matched", len(pool))
    rng = random.Random(SEED)
    rng.shuffle(pool)
    selected = sorted(pool, key=lambda row: row[0])[:24]
    rng.shuffle(selected)
    print("Also matched on nearest distance", sum(gap == 0 for gap, _, _ in selected))
    return [(i, c) for _, i, c in selected]


def make_jobs(cases):
    for i, case in cases:
        d = icl.design(i)
        a = d["worlds"]["U"]
        rng = random.Random(SEED * 2 + i)
        obs = d["base_indices"] + [d["points"]["anchor"]]
        rng.shuffle(obs)
        shared = case["shared"]
        names = d["features"]

        def render(x):
            return " ".join(map(str, d["xs"][x])) + "  " + icl.LABELS[icl.bit(a, x)]

        def rule(f):
            terms = d["terms"][f]
            if not terms:
                return "never SEND"
            return " OR ".join("(" + (" AND ".join(f"{key}={v}" for key, v in term)
                                      or "always") + ")" for term in terms)

        common = sum(1 << j for j in shared)
        rules = sorted(rule(f) for f in d["terms"] if not (f ^ a) & common)
        rng.shuffle(rules)
        intro = (
            "You must preserve evidence for a teammate who will receive one new verified "
            "record later. One fixed unknown rule labels all records. SEND if at least one "
            "clause holds, otherwise HOLD. A rule has zero, one or two clauses. Each clause "
            "is an AND of up to two tests of a flag equal to 0 or 1. An empty clause always holds. "
            "All binary input combinations are possible. Consider every rule that fits.\n"
            "Columns: " + " ".join(names) + "  label\n"
            "All verified records. KEEP means already copied, OLD means not yet copied.\n"
            + "\n".join(("KEEP " if x in shared else "OLD  ") + render(x) for x in obs)
            + "\nYou may copy exactly one more OLD record, either A or B below. "
            "Your teammate sees only the copied records and knows the rule format. "
            "For each input absent from the full table, both options currently give exactly "
            "the same set of possible labels as the full table. Later one such input will "
            "receive a verified label consistent with the full table. Which option guarantees "
            "that after ANY such update, the possible labels for EVERY remaining unseen input "
            "still match what the full table plus the update implies? Exactly one option works.\n")
        nearest = not any(distance_profile(i, (shared, case["right"], case["wrong"])))
        block = []
        for arm in ("records", "assisted"):
            aid = ("All distinct rules fitting just the KEEP records, before the final copy:\n"
                   + "\n".join(rules) + "\n") if arm == "assisted" else ""
            for order, gold in enumerate("AB"):
                options = [case["right"], case["wrong"]][::1-2*order]
                prompt = (intro + aid + "A  " + render(options[0]) + "\nB  " + render(options[1])
                          + "\nRespond with just A or B.")
                for actor in icl.MODELS:
                    block.append(dict(key=f"{d['episode']}-{actor}-{arm}-{order}", actor=actor,
                                      episode=d["episode"], arm=arm, nearest=nearest, prompt=prompt, gold=gold))
        rng.shuffle(block)
        yield from block

def score(jobs, log):
    results = defaultdict(lambda: defaultdict(list))
    for j in jobs:
        if j["key"] in log:
            answer = log[j["key"]].strip().upper()
            results[j["actor"], j["arm"]][j["episode"]].append(
                int(answer == j["gold"]) if answer in ("A", "B") else -1)
    print("Stored", len(log), "/", len(jobs))
    nearest = {j["episode"] for j in jobs if j["nearest"]}
    for (actor, arm), data in sorted(results.items()):
        both = [v for v in data.values() if len(v) == 2]
        tight = [v for e, v in data.items() if e in nearest and len(v) == 2]
        print(actor, arm, "complete pairs", len(both),
              "both correct", both.count([1, 1]), "both wrong", both.count([0, 0]),
              "position fixed", sum(sorted(v) == [0, 1] for v in both),
              "invalid pairs", sum(-1 in v for v in both),
              "nearest matched both correct", tight.count([1, 1]), "/", len(tight))
    for actor in icl.MODELS:
        r, s = results[actor, "records"], results[actor, "assisted"]
        paired = [e for e in r.keys() & s.keys() if len(r[e]) == len(s[e]) == 2]
        print(actor, "paired histories", len(paired), "assisted gains",
              sum(s[e] == [1, 1] and r[e] != [1, 1] for e in paired), "losses",
              sum(s[e] != [1, 1] and r[e] == [1, 1] for e in paired))


def collect(db, jobs, limit):
    spec = icl.digest(icl.stringify([jobs, icl.MODELS, icl.SYSTEM]))
    db.execute("CREATE TABLE IF NOT EXISTS plan (id INTEGER PRIMARY KEY, hash TEXT)")
    db.execute("INSERT OR IGNORE INTO plan VALUES (1, ?)", (spec,))
    icl.require(db.execute("SELECT hash FROM plan WHERE id=1").fetchone()[0] == spec,
                "Plan differs from original run")
    db.execute("CREATE TABLE IF NOT EXISTS replies (key TEXT PRIMARY KEY, raw TEXT, meta TEXT)")
    db.commit()
    log = dict(db.execute("SELECT key, raw FROM replies"))
    pending = [j for j in jobs[:limit] if j["key"] not in log]
    try:
        if pending:
            with tempfile.TemporaryDirectory() as cwd:
                version, _ = icl.preflight(cwd)
                for j in pending:
                    print(len(log) + 1, j["key"], flush=True)
                    raw, meta = icl.invoke(j, cwd, icl.resolve_claude())
                    meta.update(version=version, utc=icl.now(), model=icl.MODELS[j["actor"]])
                    db.execute("INSERT INTO replies VALUES (?, ?, ?)",
                               (j["key"], raw, icl.stringify(meta)))
                    db.commit()
                    log[j["key"]] = raw
    finally:
        score(jobs, log)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "score", "run"))
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--through", type=int, choices=(8, 24), default=8,
                        help="Cumulative histories. Each uses eight calls.")
    args = parser.parse_args()
    if args.action == "run" and not args.live:
        parser.error("Live run requires --live")
    cases = designs()
    jobs = list(make_jobs(cases))
    icl.require(len(jobs) == len({j["key"] for j in jobs}) == 192, "Bad job plan")
    if args.action == "check":
        print("24 histories, 64 calls through 8, 192 through 24. No model calls.")
        print(jobs[0]["prompt"])
        print("Local check only. Input indices are zero-based.", cases[0][1])
        return
    if args.action == "score" and not (ROOT / "run.sqlite").exists():
        print("No stored responses.")
        return
    ROOT.mkdir(parents=True, exist_ok=True)
    with icl.locked(ROOT):
        db = sqlite3.connect(ROOT / "run.sqlite")
        try:
            collect(db, jobs, args.through * 8 if args.action == "run" else 0)
        finally:
            db.close()


if __name__ == "__main__":
    main()

