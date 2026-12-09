#!/usr/bin/env python3
"""Independent small-monoid/actions and comma-factor checks for the full proof read."""
from pathlib import Path
from datetime import datetime, timezone
from itertools import product
from collections import Counter
import hashlib, json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews/linear_three_middle_verified.json')


def ref(p):
    p = Path(p)
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def comp(f, g):
    return tuple(f[i] for i in g)


def monoids(n):
    cells = [(i,j) for i in range(1,n) for j in range(1,n)]
    for values in product(range(n), repeat=len(cells)):
        t = [[j if i == 0 else i for j in range(n)] for i in range(n)]
        for (i,j),v in zip(cells,values):
            t[i][j] = v
        if all(t[t[a][b]][c] == t[a][t[b][c]] for a,b,c in product(range(n), repeat=3)):
            yield t


def actions(t, s, right):
    n = len(t)
    identity = tuple(range(s))
    maps = list(product(range(s), repeat=s))
    for rest in product(maps, repeat=n-1):
        f = (identity,) + rest
        if all(comp(f[b],f[a]) == f[t[a][b]] if right else comp(f[a],f[b]) == f[t[a][b]]
               for a,b in product(range(n), repeat=2)):
            yield f


def main():
    proof = ROOT/'converse/scope19/linear_three_middle_small_initial_stalk.tex'
    assert ref(proof)['sha256'] == '39a2562551ffdfd8766216db2beff8261fee78ecb1a43ef208b639d56c1a3c5a'
    dependencies = [
        ROOT/'sections/cut_retracts.tex',
        ROOT/'converse/scope18/global_eighteen_complete.tex',
        ROOT/'converse/high_objects/local_lemmas.tex',
        ROOT/'converse/scope19/linear_trivial_middle_action.tex',
        ROOT/'converse/scope18/linear18_large_corners.tex',
    ]
    literal = ROOT/'converse/scope19/linear_three_middle_small_initial_literal.json'
    assert ref(literal)['sha256'] == '7c8f5e87220d3cffed23345b44a64f9da8a26b85cf4c05ae7deb8fc26cad62f2'
    counts, classes, r3 = {}, Counter(), Counter()
    left_count = right_count = action_equations = factor_checks = contraction_checks = 0
    tables = []
    for n in (1,2,3):
        ms = list(monoids(n))
        counts[n] = len(ms)
        for t in ms:
            elements = range(n)
            ideals = [{t[t[a][x]][b] for a,b in product(elements, repeat=2)} for x in elements]
            ideal = min(ideals, key=len)
            assert all(ideal <= j for j in ideals)
            ids = [e for e in ideal if all(t[e][i] == t[i][e] == i for i in ideal)]
            if len(ideal) == n:
                case = 'group'
                assert ids == [0]
                assert all(any(t[i][j] == t[j][i] == 0 for j in elements) for i in elements)
            elif ids:
                case = 'proper_group_minimal_ideal'
                assert len(ids) == 1
                e, = ids
                assert e != 0 and t[e][e] == e and all(t[e][b] == t[b][e] for b in elements)
                assert all(any(t[i][j] == t[j][i] == e for j in ideal) for i in ideal)
            else:
                assert n == 3 and len(ideal) == 2 and ideal == {1,2}
                if all(t[i][j] == i for i,j in product(ideal, repeat=2)):
                    case = 'left_zero_two_plus_identity'
                else:
                    assert all(t[i][j] == j for i,j in product(ideal, repeat=2))
                    case = 'right_zero_two_plus_identity'
            classes[case] += 1
            central = [e for e in elements if e != 0 and t[e][e] == e and all(t[e][b] == t[b][e] for b in elements)]
            for e in central:
                eb = {t[e][b] for b in elements}
                be = {t[b][e] for b in elements}
                ebe = {t[t[e][b]][e] for b in elements}
                assert eb == be == ebe and 0 not in ebe
                for g in eb:
                    assert [h for h in ebe if t[h][e] == g] == [g]
                    factor_checks += 1
                for f in be:
                    assert t[f][e] == f
                    for b in elements:
                        assert t[t[b][f]][e] == t[b][f]
                        contraction_checks += 1
            for s in (1,2,3):
                for right in (False,True):
                    for f in actions(t,s,right):
                        if right:
                            right_count += 1
                        else:
                            left_count += 1
                        for a,b,x in product(elements,elements,range(s)):
                            value = f[b][f[a][x]] if right else f[a][f[b][x]]
                            assert value == f[t[a][b]][x]
                            action_equations += 1
                        for e in central:
                            assert all(comp(f[e],f[b]) == comp(f[b],f[e]) for b in elements)
                            if right:
                                for y in range(s):
                                    if f[e][y] == y:
                                        # The natural contraction respects every old-to-last arrow.
                                        for g in {t[b][e] for b in elements}:
                                            assert f[e][f[g][y]] == f[g][y]
                                            contraction_checks += 1
                                if set(f[e]) == set(range(s)):
                                    assert f[e] == tuple(range(s))
                                    for y in range(s):
                                        assert [z for z in range(s) if f[e][z] == y] == [y]
                                        factor_checks += 1
                        if case == 'left_zero_two_plus_identity' and right:
                            assert all(f[b][f[1][y]] == f[1][y] for y in range(s) for b in elements)
                        if case == 'right_zero_two_plus_identity' and not right:
                            p,q = f[1:]
                            assert set(p) == set(q)
                            if p == q:
                                if p == tuple(range(s)):
                                    r3['trivial'] += 1
                                else:
                                    assert comp(p,p) == p and all(comp(p,a) == comp(a,p) for a in f)
                                    r3['proper_cut'] += 1
                            else:
                                assert s == 3 and len(set(p)) == 2
                                w, = set(range(s))-set(p)
                                image = [a[w] for a in f]
                                assert sorted(image) == list(range(s))
                                assert all(f[a][image[b]] == image[t[a][b]] for a,b in product(elements,repeat=2))
                                r3['regular_left_act'] += 1
            tables.append(dict(table=t, classification=case, central_idempotents=central))
    assert counts == {1:1,2:2,3:11}
    assert left_count == right_count == 273 and action_equations == 12792
    assert r3 == {'trivial':3,'proper_cut':11,'regular_left_act':6}
    result = dict(status='PASS_FULL_THREE_MIDDLE_SMALL_INITIAL_STALK_PROOF_AND_INDEPENDENT_CONTROL',
                  utc=datetime.now(timezone.utc).isoformat(), program=ref(__file__), proof=ref(proof),
                  dependencies=[ref(p) for p in dependencies], author_literal=ref(literal),
                  full_mathematical_read=True, monoid_counts=counts, classifications=dict(classes),
                  labelled_left_actions=left_count, labelled_right_actions=right_count,
                  action_equations=action_equations, unique_comma_factor_checks=factor_checks,
                  comma_contraction_checks=contraction_checks, right_zero_cases=dict(r3), tables=tables,
                  findings=[
                      'For a central e and Ye=Y, eB=eBe and e is genuinely initial in the omitted-middle comma; all factors are unique. The old-to-Karoubi inclusion has the stated natural contraction, requiring fe=f but not that its component at (1,e) be the identity.',
                      'The Y-projector is a natural cut endomorphism because centrality gives right-B equivariance and the long set is a singleton. Both strict reductions use the completed global eighteen-arrow bound.',
                      'The last-corner restriction is null by the unique long arrow. In the L3 branch the fixed outgoing y supplies a natural transformation on the first two-object block, so no N-fixedness of y is required.',
                      'The R3 common-projector proper cut, trivial incoming-action H2 quotient, and regular-left-action comma have the correct functor directions. The latter makes the first block contractible. No target boundedness is inferred from an H2 comparison.',
                  ],
                  scope='The entire typed theorem and its invoked dependencies were read. All identity-fixed monoids through3 and left/right actions through3 states are independently rebuilt without author imports. No linear ledger or numerical input is changed.')
    assert not OUT.exists()
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(ref(OUT)))


if __name__ == '__main__':
    main()
