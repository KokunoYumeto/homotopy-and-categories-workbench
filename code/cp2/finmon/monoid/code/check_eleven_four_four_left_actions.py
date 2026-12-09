#!/usr/bin/env python3
"""Exhaust every labelled left action in the six order-four cases, S<=4."""
from pathlib import Path
from datetime import datetime, timezone
from itertools import combinations, product
from fractions import Fraction
from collections import Counter
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/eleven_four_four')


def ref(p):
    p = Path(p)
    raw = p.read_bytes()
    return dict(path=str(p), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def comp(f, g):
    return tuple(f[x] for x in g)


def rank(rows):
    if not rows:
        return 0
    a = [[Fraction(x) for x in row] for row in rows]
    r = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(r, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        v = a[r][j]
        a[r] = [x/v for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][j]:
                c = a[i][j]
                a[i] = [x-c*y for x, y in zip(a[i], a[r])]
        r += 1
        if r == len(a):
            break
    return r


def table(name):
    t = [[(j if i == 0 else i) for j in range(4)] for i in range(4)]
    if name == 'R4':
        for i in range(1, 4):
            for j in range(1, 4):
                t[i][j] = j
        return t
    tau = {'id_unit': (0, 1), 'id_idempotent': (0, 1),
           'swap_unit': (1, 0), 'constant_idempotent': (0, 0),
           'nilpotent': (0, 0)}[name]
    for i in (1, 2):
        for j in (1, 2):
            t[i][j] = j
        t[3][i] = i
        t[i][3] = 1 + tau[i-1]
    t[3][3] = 0 if name in ('id_unit', 'swap_unit') else (1 if name == 'nilpotent' else 3)
    return t


def retractions(states, core):
    other = [i for i in states if i not in core]
    for targets in product(core, repeat=len(other)):
        f = list(states)
        for i, y in zip(other, targets):
            f[i] = y
        yield tuple(f)


def verify_cut(f, maps, states):
    assert comp(f, f) == f and f != states
    assert all(comp(f, a) == comp(a, f) for a in maps)


def verify_corner(q, t, maps):
    assert q[0] == 0 and len(set(q)) < 4
    assert all(q[q[i]] == q[i] and maps[q[i]] == maps[i] for i in range(4))
    assert all(q[t[i][j]] == t[q[i]][q[j]] for i, j in product(range(4), repeat=2))


def tree_data(name, maps, core, states):
    p0, p1, a = maps[1:]
    outside = set(states) - set(core)
    if name in ('id_unit', 'swap_unit'):
        orbits = sorted({tuple(sorted({i, a[i]})) for i in outside})
        if name == 'swap_unit':
            orbits = [o for o in orbits if len(o) == 2]
        mids = [o[0] for o in orbits]
    elif name == 'constant_idempotent':
        mids = sorted(set(states) - set(a))
    else:
        raise AssertionError(name)
    vertices = [('u', i) for i in core] + [('m', i) for i in mids]
    edges = [(('m', i), ('u', p[i])) for i in mids for p in (p0, p1)]
    parent = {v: v for v in vertices}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for x, y in edges:
        x, y = root(x), root(y)
        assert x != y
        parent[x] = y
    assert len({root(v) for v in vertices}) == 1
    assert len(edges) + 1 == len(vertices)
    assert len(core) == 2 and len(mids) == 1 and p0[mids[0]] != p1[mids[0]]
    return dict(vertices=len(vertices), edges=len(edges), components=1)


def classify(name, t, maps, core, states, all_maps):
    if len(core) == 1:
        return dict(case='joint_core_point')
    if len(core) == len(states):
        assert all(f == states for f in maps)
        return dict(case='trivial_left_action')
    if name == 'R4':
        reps = {}
        for n in (1, 2, 3):
            reps.setdefault(maps[n], n)
        if len(reps) <= 2:
            q = (0,) + tuple(reps[maps[n]] for n in (1, 2, 3))
            verify_corner(q, t, maps)
            return dict(case='compatible_corner_retract', witness=list(q))
        if len(core) == 3:
            w, = set(states) - set(core)
            values = [maps[n][w] for n in range(4)]
            assert sorted(values) == list(states)
            return dict(case='regular_left_act', regular_generator=w)
        assert len(core) == 2 and len(states) == 4
        centralizer = [f for f in all_maps if all(comp(f, a) == comp(a, f) for a in maps)]
        wanted = [states] + [(i,) * len(states) for i in core]
        assert set(centralizer) == set(wanted)
        return dict(case='exact_two_constant_centralizer', centralizer=[list(f) for f in centralizer])
    p0, p1, a = maps[1:]
    if name == 'nilpotent':
        other = [i for i in states if i not in core]
        h = [[int(a[j] == i) for j in other] for i in other]
        d = [[int(p1[j] == i) - int(p0[j] == i) for j in other] for i in core[1:]]
        dim = len(other)
        assert dim <= 2
        assert all(sum(h[i][k]*h[k][j] for k in range(dim)) == 0 for i in range(dim) for j in range(dim))
        assert all(sum(row[k]*h[k][j] for k in range(dim)) == 0 for row in d for j in range(dim))
        rh, rd = rank(h), rank(d)
        if rh == 0:
            return dict(case='nilpotent_zero_H', D_dimension=dim)
        assert rh == 1 and dim == 2 and len(core) == 2
        if rd:
            assert rd == 1
            return dict(case='nilpotent_acyclic_quotient', H_rank=rh, d1_rank=rd)
        assert p0 == p1
        verify_cut(p0, maps, states)
        return dict(case='nilpotent_core_retract', witness=list(p0), H_rank=rh, d1_rank=rd)
    if p0 == p1:
        verify_cut(p0, maps, states)
        return dict(case='common_band_retract', witness=list(p0))
    if name == 'id_idempotent':
        if a != states:
            verify_cut(a, maps, states)
            return dict(case='central_idempotent_retract', witness=list(a))
        q = (0, 1, 2, 0)
        verify_corner(q, t, maps)
        return dict(case='compatible_corner_retract', witness=list(q))
    if name == 'id_unit' and a == states:
        q = (0, 1, 2, 0)
        verify_corner(q, t, maps)
        return dict(case='compatible_corner_retract', witness=list(q))
    if name == 'constant_idempotent' and a == p0:
        q = (0, 1, 2, 1)
        verify_corner(q, t, maps)
        return dict(case='compatible_corner_retract', witness=list(q))
    return dict(case='connected_tree', graph=tree_data(name, maps, core, states))


def main():
    names = ('R4', 'id_unit', 'id_idempotent', 'swap_unit', 'constant_idempotent', 'nilpotent')
    proof = ROOT / 'monoid/sections_eleven_four_four.tex'
    records, rows = [], []
    equations = 0
    for name in names:
        t = table(name)
        for i, j, k in product(range(4), repeat=3):
            assert t[t[i][j]][k] == t[i][t[j][k]]
        for size in range(1, 5):
            states = tuple(range(size))
            all_maps = list(product(states, repeat=size))
            count, cases = 0, Counter()
            for core_size in range(1, size+1):
                for core in combinations(states, core_size):
                    rets = list(retractions(states, core))
                    for ps in product(rets, repeat=3 if name == 'R4' else 2):
                        extras = ((),) if name == 'R4' else ((a,) for a in all_maps)
                        for extra in extras:
                            maps = (states,) + ps + extra
                            assert len(maps) == 4
                            if not all(comp(maps[i], maps[j]) == maps[t[i][j]] for i, j in product(range(4), repeat=2)):
                                continue
                            # Count and check every literal state equation, including identities.
                            for i, j, s in product(range(4), range(4), states):
                                assert maps[i][maps[j][s]] == maps[t[i][j]][s]
                                equations += 1
                            answer = classify(name, t, maps, core, states, all_maps)
                            count += 1
                            cases[answer['case']] += 1
                            records.append(dict(type=name, states=size, core=list(core),
                                                maps=[list(m) for m in maps], **answer))
            rows.append(dict(type=name, states=size, actions=count, cases=dict(cases)))
    # No action can be repeated because its common image determines its unique core.
    keys = [(r['type'], r['states'], tuple(tuple(m) for m in r['maps'])) for r in records]
    assert len(keys) == len(set(keys))
    OUT.mkdir(parents=True, exist_ok=True)
    data_path = OUT / 'left_actions_complete.json'
    receipt_path = OUT / 'left_actions_verified.json'
    assert not data_path.exists() and not receipt_path.exists()
    payload = dict(status='PASS_ALL_SIX_SMALL_CORNER_LEFT_ACTION_CASES',
                   program=ref(__file__), proof=ref(proof),
                   tables={name: table(name) for name in names}, rows=rows, actions=records)
    data_path.write_text(json.dumps(payload, indent=2) + '\n')
    receipt = dict(status='PASS_COMPLETE_LITERAL_LEFT_ACTION_CASE_SPLIT_THROUGH_FOUR_STATES',
                   utc=datetime.now(timezone.utc).isoformat(), program=ref(__file__), proof=ref(proof),
                   literal_actions=ref(data_path), table_associativity_equations=6*4**3,
                   action_equations=equations, total_labelled_actions=len(records), rows=rows,
                   scope='All labelled actions of the six displayed nonprojective four-element corners on1..4 states, with complete case alternatives and literal witness equations. No source-monoid enumeration or additional finite-profile closure is inferred.')
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(ref(receipt_path)))
    print(json.dumps(dict(total=len(records), equations=equations, rows=rows)))


if __name__ == '__main__':
    main()
