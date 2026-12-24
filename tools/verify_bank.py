"""Reconstruct the frozen expansion bank using the original V2 generator."""
import functools
import random
from itertools import permutations

import icl_expand as expansion
import icl_pilot_v2 as v2


@functools.cache
def column_maps(n):
    return [[sum(((i >> k) & 1) << j for j, k in enumerate(p)) for i in range(2**n)]
            for p in permutations(range(n))]


def signature(d, rows):
    anchor = d["points"]["anchor"]
    u = d["worlds"]["U"]
    centered = [(k ^ anchor, v2.bit(u, k)) for k in rows]
    normalized = min(tuple(sorted(p[i] * 2 + b for i, b in centered))
                     for p in column_maps(d["n"]))
    return d["n"], normalized, v2.bit(u, anchor)


def candidates(d, rng):
    u, v = d["worlds"].values()
    points = d["points"]
    base = d["base_indices"]
    for q in base:
        if v2.bit(u, q) == v2.bit(u, points["stable"]):
            continue
        rows = [x for x in base if x != q]
        if len(set(v2.bit(u, x) for x in rows)) != 2:
            continue
        mask = sum(1 << x for x in rows) | (1 << points["anchor"])

        def count(selected):
            return sum(((h ^ u) & selected) == 0 for h in d["terms"])

        if count(mask) != 2:
            continue
        extras = rows.copy()
        rng.shuffle(extras)
        budget = rng.randint(0, 4) if d["n"] == 5 else 0
        for x in extras:
            if not budget:
                break
            if sum(v2.bit(u, y) == v2.bit(u, x) for y in rows) <= 2:
                continue
            if count(mask ^ (1 << x)) == 2:
                rows.remove(x)
                mask ^= 1 << x
                budget -= 1
        held = [points[k] for k in expansion.POINTS[:-1]] + [q]
        yield rows, held


def regenerate():
    v2.SEED = 2026122304
    v2.grammar = functools.cache(v2.grammar)
    buckets = [[] for _ in range(4)]
    seen = set()
    for i in range(1000):
        bucket = buckets[i % 4]
        if len(bucket) >= (56 if i % 2 else 8):
            continue
        d = v2.build_design(i)
        for rows, held in candidates(d, random.Random(2026122800 + i)):
            key = signature(d, rows)
            if key in seen:
                continue
            seen.add(key)
            names = "".join(f[-1] for f in d["features"])
            bucket.append((i, d["n"], names, *d["worlds"].values(), rows, held))
            break
        if len(seen) == 128:
            break
    v2.require(len(seen) == 128, "Incomplete bank")
    rng = random.Random(2026122310)
    for bucket in buckets:
        rng.shuffle(bucket)
    result = []
    for j in range(8):
        batch = []
        for g, bucket in enumerate(buckets):
            for k in range(7 if g % 2 else 1):
                batch.append((*bucket.pop(), ("q1", "q2")[(k + j + g // 2) % 2]))
        rng.shuffle(batch)
        result.extend(batch)
    return result, seen


if __name__ == "__main__":
    pilot = [v2.build_design(i) for i in range(4)]
    keys = {signature(d, d["base_indices"]) for d in pilot}
    bank, seen = regenerate()
    v2.require(bank == expansion.BANK, "Frozen bank differs from reconstruction")
    v2.require(keys.isdisjoint(seen), "Training history shared with V2")
    print("Regenerated all 128 histories. No equivalent V2 pilot histories.")
