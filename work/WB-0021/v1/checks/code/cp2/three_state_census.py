#!/usr/bin/env python3
"""Exhaustive, reproducible census of commuting transformation images on 3 states.

The first enumerator repeatedly adjoins a map and closes under products.
The second enumerator branches on included/excluded maps and propagates
closure and its contrapositives. They share only the literal composition
table, which is itself checked by evaluating functions.
This is a census of action IMAGES, not of the original corner monoids.
"""
from pathlib import Path
from itertools import product
import hashlib
import json

maps = [tuple((n // 3 ** i) % 3 for i in range(3)) for n in range(27)]
index = {f: i for i, f in enumerate(maps)}
unit = index[(0, 1, 2)]
table = [[index[tuple(f[g[x]] for x in range(3))] for g in maps] for f in maps]
ALL = (1 << 27) - 1


def members(mask):
    return [i for i in range(27) if mask >> i & 1]


def closure(mask, x):
    known = set(members(mask))
    pending = [x]
    while pending:
        a = pending.pop()
        if a in known:
            continue
        old = list(known)
        known.add(a)
        pending.append(table[a][a])
        for b in old:
            pending.extend((table[a][b], table[b][a]))
    return sum(1 << a for a in known)


start = 1 << unit
seen, queue = {start}, [start]
for mask in queue:
    for x in range(27):
        if mask >> x & 1:
            continue
        nxt = closure(mask, x)
        if nxt not in seen:
            seen.add(nxt)
            queue.append(nxt)
monoids = sorted(seen)
assert len(monoids) == 699

# A separate complete included/excluded search. Propagation never guesses:
# a,b in => ab in; a in and ab out => b out; b in and ab out => a out.
horn_nodes = 0
horn_answers = []


def horn(inc, exc):
    global horn_nodes
    horn_nodes += 1
    while True:
        old = inc, exc
        if inc & exc:
            return
        for a, b in product(range(27), repeat=2):
            aa, bb, cc = 1 << a, 1 << b, 1 << table[a][b]
            if inc & aa and inc & bb:
                inc |= cc
            if exc & cc:
                if inc & aa:
                    exc |= bb
                if inc & bb:
                    exc |= aa
        if (inc, exc) == old:
            break
    if inc & exc:
        return
    undecided = ALL & ~(inc | exc)
    if not undecided:
        horn_answers.append(inc)
        return
    bit = undecided & -undecided
    horn(inc | bit, exc)
    horn(inc, exc | bit)


horn(start, 0)
assert sorted(horn_answers) == monoids
assert len(set(horn_answers)) == len(horn_answers)
commuters = [sum(1 << j for j in range(27) if table[i][j] == table[j][i]) for i in range(27)]
permutations = sum(1 << i for i, f in enumerate(maps) if len(set(f)) == 3)
proper_idempotents = [i for i, f in enumerate(maps) if table[i][i] == i and len(set(f)) < 3]
residuals = set()
for omitted in range(3):
    core = [i for i in range(3) if i != omitted]
    t = start
    c = start
    for a in core:
        t |= 1 << index[tuple(a if x == omitted else x for x in range(3))]
        c |= 1 << index[(a, a, a)]
    residuals.update(((t, c), (c, t)))
rows = []
counts = [0] * 5
for p in monoids:
    cm = ALL
    for a in members(p):
        cm &= commuters[a]
    for q in monoids:
        if q & ~cm:
            continue
        union = members(p | q)
        fixed = [x for x in range(3) if all(maps[a][x] == x for a in union)]
        idems = [a for a in proper_idempotents if all(table[a][b] == table[b][a] for b in union)]
        if fixed:
            kind, witness = 0, fixed[0]
        elif not (p | q) & ~permutations:
            kind, witness = 1, None
        elif p == start or q == start:
            kind, witness = 2, "left" if p == start else "right"
        elif idems:
            kind, witness = 3, idems[0]
        else:
            assert (p, q) in residuals
            kind, witness = 4, None
        counts[kind] += 1
        rows.append([p, q, kind, witness])
assert counts == [595, 5, 1158, 90, 6]
assert {(p, q) for p, q, k, _ in rows if k == 4} == residuals
certificate = dict(format="three-state-images-1", maps=maps, multiplication=table,
                   unit=unit, monoids=monoids, commuting_pairs=rows,
                   first_applicable_alternative_counts=counts,
                   independent_horn_nodes=horn_nodes,
                   alternatives=["common fixed state", "both permutation images", "one trivial image",
                                 "proper commuting idempotent", "two-core residual pair"],
                   scope="Transformation images on exactly three labelled states. No replacement of a corner monoid by its image; no category exclusion follows without a separate theorem.")
out = Path(__file__).resolve().parents[2] / "certificates" / "cp2"
out.mkdir(exist_ok=True, parents=True)
data = json.dumps(certificate, indent=2) + "\n"
(out / "three_state_images.json").write_text(data)
print(json.dumps(dict(monoids=len(monoids), commuting_pairs=len(rows), counts=counts,
                      horn_nodes=horn_nodes, sha256=hashlib.sha256(data.encode()).hexdigest()), indent=2))
