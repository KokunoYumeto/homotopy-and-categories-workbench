#!/usr/bin/env python3
"""No-import exact module/pair replay for the three ordinary order-13 proofs."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product, permutations
from datetime import datetime, timezone
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
W = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
B = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/ordinary13_five_algebra')
OUT = W / 'thirteen_ordinary_proofs_independent_review_001.json'
bindings = {}
counts = dict(associativity=0, left_module_products=0, right_module_products=0,
              projective_differential_equivariance=0, exact_right_resolutions=0,
              direct_tensor_quotient_comparisons=0)


def ref(p):
    p = Path(p)
    b = p.read_bytes()
    result = dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
    bindings[str(p)] = result
    return result


def check(d):
    assert ref(d['path']) == d


def walk(d):
    if isinstance(d, dict):
        if {'path', 'bytes', 'sha256'} <= d.keys():
            check({k: d[k] for k in ('path', 'bytes', 'sha256')})
        for v in d.values():
            walk(v)
    elif isinstance(d, list):
        for v in d:
            walk(v)


def zeros(r, c):
    return [[0 for _ in range(c)] for _ in range(r)]


def rref(rows, width):
    a = [[F(x) for x in row] for row in rows]
    pivots = []
    for c in range(width):
        hit = next((i for i in range(len(pivots), len(a)) if a[i][c]), None)
        if hit is None:
            continue
        k = len(pivots)
        a[k], a[hit] = a[hit], a[k]
        scale = a[k][c]
        a[k] = [x / scale for x in a[k]]
        for i in range(len(a)):
            if i != k and a[i][c]:
                scale = a[i][c]
                a[i] = [x - scale * y for x, y in zip(a[i], a[k])]
        pivots.append(c)
    return a[:len(pivots)], pivots


def rank(a, width=None):
    return len(rref(a, len(a[0]) if a else (width or 0))[1])


def mul(a, b, columns=None):
    width = len(b[0]) if b else (columns or 0)
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(width)] for i in range(len(a))]


def columns(a, width):
    return [[a[i][j] for i in range(len(a))] for j in range(width)]


def kernel(equations, dimension):
    rows, pivots = rref(equations, dimension)
    free = [j for j in range(dimension) if j not in pivots]
    result = []
    for f in free:
        v = [F(0)] * dimension
        v[f] = 1
        for row, p in zip(rows, pivots):
            v[p] = -row[f]
        result.append(v)
    return result


def weights(dimensions, total):
    if not dimensions:
        if total == 0:
            yield []
        return
    for n in range(total // dimensions[0] + 1):
        for tail in weights(dimensions[1:], total - n * dimensions[0]):
            yield [n] + tail


def block_actions(modules, multiplicities):
    result = []
    dimension = sum(len(m[0]) * n for m, n in zip(modules, multiplicities))
    for actor in range(5):
        a = zeros(dimension, dimension)
        start = 0
        for module, n in zip(modules, multiplicities):
            for _ in range(n):
                d = len(module[actor])
                for i in range(d):
                    for j in range(d):
                        a[start + i][start + j] = module[actor][i][j]
                start += d
        result.append(a)
    return result


def tensor_relations(right, left):
    w, v = len(right[0]), len(left[0])
    equations = []
    for a, i, j in product(range(5), range(w), range(v)):
        row = [F(0)] * (w * v)
        for k in range(w):
            row[k * v + j] += right[a][k][i]
        for k in range(v):
            row[i * v + k] -= left[a][k][j]
        equations.append(row)
    return equations


def rebuild(kind):
    if kind == 'line':
        names = ['e1', 'e2', 'e3', 'a', 'b']
        ends = [(0, 0), (1, 1), (2, 2), (0, 1), (1, 2)]
        identities = [0, 1, 2]
        extra = {}
        left_spec = [('S1', [0], False), ('S2', [1], False), ('S3', [2], False),
                     ('Ae2', [1, 3], True), ('Ae3', [2, 4], True)]
        resolutions = [('T1', 1, [0, 1, 2], [3, 4]), ('T2', 1, [1, 2], [4]),
                       ('T3', 1, [2], []), ('e1A', 2, [0], []), ('e2A', 2, [1], [])]
    else:
        names = ['e1', 'e2', 'a', 'b', 'c']
        ends = [(0, 0), (1, 1), (0, 1), (1, 0), (0, 0)]
        identities = [0, 1]
        extra = {(2, 3): 4}
        left_spec = [('S1', [0], False), ('S2', [1], False), ('L', [0, 3], True),
                     ('Ae1', [0, 3, 4], True), ('Ae2', [1, 2], True)]
        resolutions = [('T1', 1, [0, 1], [2]), ('T2', 1, [1, 0, 1], [3, 2]),
                       ('R', 2, [0, 0, 1], [4, 2]), ('e1A', 3, [0], []), ('e2A', 2, [1], [])]
    table = zeros(5, 5)
    for x, y in product(range(5), repeat=2):
        table[x][y] = (y if x in identities and ends[y][0] == x else
                       x if y in identities and ends[x][1] == y else extra.get((x, y), -1))
    def product_index(x, y):
        return -1 if x < 0 or y < 0 else table[x][y]
    for a, b, c in product(range(5), repeat=3):
        assert product_index(table[a][b], c) == product_index(a, table[b][c])
        counts['associativity'] += 1
    left = []
    for name, basis, regular in left_spec:
        actions = []
        d = len(basis)
        for a in range(5):
            m = zeros(d, d)
            for j, b in enumerate(basis):
                image = table[a][b]
                if regular and image in basis:
                    m[basis.index(image)][j] = 1
                elif not regular and a == basis[0]:
                    m[j][j] = 1
            actions.append(m)
        for a, b in product(range(5), repeat=2):
            assert mul(actions[a], actions[b]) == (zeros(d, d) if table[a][b] < 0 else actions[table[a][b]])
            counts['left_module_products'] += 1
        left.append(actions)
    right = []
    tor = []
    for name, d, vertices, maps in resolutions:
        bases = [[a for a in range(5) if table[e][a] == a] for e in vertices]
        actions = []
        for basis in bases:
            acts = []
            for a in range(5):
                m = zeros(len(basis), len(basis))
                for j, b in enumerate(basis):
                    target = table[b][a]
                    if target >= 0:
                        assert target in basis
                        m[basis.index(target)][j] = 1
                acts.append(m)
            actions.append(acts)
        differentials = []
        for degree, a in enumerate(maps, 1):
            m = zeros(len(bases[degree - 1]), len(bases[degree]))
            for j, b in enumerate(bases[degree]):
                target = table[a][b]
                if target >= 0:
                    assert target in bases[degree - 1]
                    m[bases[degree - 1].index(target)][j] = 1
            for actor in range(5):
                assert mul(actions[degree - 1][actor], m) == mul(m, actions[degree][actor])
                counts['projective_differential_equivariance'] += 1
            differentials.append(m)
        for i in range(1, len(differentials)):
            assert mul(differentials[i - 1], differentials[i]) == zeros(len(bases[i - 1]), len(bases[i + 1]))
        ranks = [rank(m) for m in differentials] + [0]
        assert len(bases[0]) - ranks[0] == d
        for i in range(1, len(bases)):
            assert ranks[i - 1] + ranks[i] == len(bases[i])
        counts['exact_right_resolutions'] += 1
        image = columns(differentials[0], len(bases[1])) if differentials else []
        reduced, pivots = rref(image, len(bases[0]))
        free = [i for i in range(len(bases[0])) if i not in pivots]
        assert len(free) == d
        def quotient(v):
            v = list(map(F, v))
            for r, p in zip(reduced, pivots):
                scalar = v[p]
                v = [x - scalar * y for x, y in zip(v, r)]
            return [v[i] for i in free]
        quotient_actions = []
        for actor in range(5):
            cols = [quotient([actions[0][actor][i][j] for i in range(len(bases[0]))]) for j in free]
            quotient_actions.append([[cols[j][i] for j in range(d)] for i in range(d)])
        for a, b in product(range(5), repeat=2):
            assert mul(quotient_actions[b], quotient_actions[a]) == (zeros(d, d) if table[a][b] < 0 else quotient_actions[table[a][b]])
            counts['right_module_products'] += 1
        right.append(quotient_actions)
        tor_row = []
        for l in left:
            spaces = [[i for i in range(len(l[0])) if l[e][i][i]] for e in vertices]
            matrices = [[[l[a][i][j] for j in spaces[k]] for i in spaces[k - 1]]
                        for k, a in enumerate(maps, 1)]
            for i in range(1, len(matrices)):
                assert mul(matrices[i - 1], matrices[i], len(spaces[i + 1])) == zeros(len(spaces[i - 1]), len(spaces[i + 1]))
            rr = [rank(m, len(spaces[k + 1])) for k, m in enumerate(matrices)]
            rr = [0] + rr + [0]
            h = [len(space) - rr[k] - rr[k + 1] for k, space in enumerate(spaces)]
            h = (h + [0, 0, 0])[:3]
            equations = tensor_relations(quotient_actions, l)
            assert d * len(l[0]) - rank(equations, d * len(l[0])) == h[0]
            counts['direct_tensor_quotient_comparisons'] += 1
            tor_row.append(h)
        tor.append(tor_row)
    return dict(basis=names, table=table, left_indecomposables=[x[0] for x in left_spec],
                right_indecomposables=[x[0] for x in resolutions],
                right_projective_resolutions=json.loads(json.dumps(resolutions)), Tor_table=tor), left, right


assert not OUT.exists()
proofs = [R / 'monoid/sections_thirteen_five_state_reductions.tex',
          R / 'monoid/sections_thirteen_five_state_complete.tex',
          R / 'monoid/sections_thirteen_three_state_rational.tex']
expected = ['7b332ef32f408a807ffd4c61ae5cbb1e223d896b2c6839ba4a2a647757866a10',
            '5a0637db3176a98c1c41617c9e09d2818e32ac36db90211e624805c597c402f4',
            'f9ed12cb4b41ee1ce92a950adb82414d881b4ad5b0f0c46c5956518017a2683f']
proof_refs = [ref(p) for p in proofs]
assert [p['sha256'] for p in proof_refs] == expected
dependencies = [R / 'monoid/sections_algebra.tex', R / 'sections/three_state_reductions.tex',
                R / 'sections/three_by_four_rank_two.tex', R / 'converse/scope18/twelve_five_state.tex',
                R / 'converse/scope18/affine_act_gates.tex', R / 'monoid/sections_bounded_twelve_acts.tex',
                W / 'three_row_seven_outside_independent_review_001.json',
                W / 'bounded_twelve_acts_independent_review_001.json']
dependency_refs = [ref(p) for p in dependencies]
algebras = {kind: rebuild(kind) for kind in ('line', 'nakayama')}
pair_checks = []
for right_dimension, word, expected_counts in [(4, 'four', [480, 144]), (2, 'two', [128, 45])]:
    receipt_path = B / f'three_{word}_pairs_verified.json'
    receipt = json.loads(receipt_path.read_text())
    walk(receipt)
    derivation = json.loads(Path(receipt['derivation']['path']).read_text())
    walk(derivation)
    source = Path(derivation['parent']['path']).read_text()
    for rule in derivation['rules']:
        assert source.count(rule['old']) == 1
        source = source.replace(rule['old'], rule['new'], 1)
    assert source.encode() == Path(derivation['successor']['path']).read_bytes()
    prior = json.loads((R / 'monoid/certificates/five_dimensional_pairs.json').read_text())
    actual = json.loads(Path(receipt['result']['path']).read_text())
    for k, kind in enumerate(('line', 'nakayama')):
        rebuilt, left, right = algebras[kind]
        for key, value in rebuilt.items():
            assert actual[kind][key] == prior[kind][key] == value, (kind, key)
        ld, rd = [len(a[0]) for a in left], [len(a[0]) for a in right]
        tested = 0
        near, targets = [], []
        for v in weights(ld, 3):
            for w in weights(rd, right_dimension):
                tested += 1
                h = [sum(w[i] * v[j] * rebuilt['Tor_table'][i][j][q]
                         for i, j in product(range(5), repeat=2)) for q in range(3)]
                row = dict(V=v, W=w, Tor0_1_2=h)
                if h[1:] == [0, 1]:
                    near.append(row)
                if h == [1, 0, 1]:
                    targets.append(row)
        assert tested == expected_counts[k] == actual[kind]['dimension_pairs_tested']
        assert near == actual[kind]['Tor1_zero_Tor2_one_pairs']
        assert targets == actual[kind]['CP2_additive_pairs']
        assert len(targets) == (0 if right_dimension == 4 else 1)
        detail = dict(algebra=kind, dimensions=[3, right_dimension], tested=tested,
                      tor_table=rebuilt['Tor_table'], target_pairs=targets, near_pairs=near)
        if targets:
            v, w = targets[0]['V'], targets[0]['W']
            left_sum, right_sum = block_actions(left, v), block_actions(right, w)
            forms = kernel(tensor_relations(right_sum, left_sum), 3 * right_dimension)
            assert len(forms) == 1
            form_rank = rank([forms[0][i * 3:(i + 1) * 3] for i in range(right_dimension)])
            detail['balanced_form_rank'] = form_rank
            if kind == 'line':
                assert form_rank == 1
            else:
                hom_dimensions = []
                for simple in [0, 1]:
                    equations = []
                    for a, j in product(range(5), range(3)):
                        equations.append([left_sum[a][i][j] - int(a == simple and i == j) for i in range(3)])
                    hom_dimensions.append(len(kernel(equations, 3)))
                assert hom_dimensions == [0, 2]
                detail['Hom_to_simple_dimensions'] = hom_dimensions
        pair_checks.append(detail)

shape_path = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/ordinary13_forced_hulls/three_column_five_state_controls.json')
shape = json.loads(shape_path.read_text())
walk(shape)
parts = sorted({tuple(sorted((tuple(i for i in range(3) if f[i] == 0), tuple(i for i in range(3) if f[i] == 1))))
                for f in product(range(2), repeat=3) if len(set(f)) == 2})
assert [list(map(list, p)) for p in parts] == shape['partitions']
for row in shape['ordered_partition_checks']:
    p, q = row['first'], row['second']
    edges = [[next(i for i in range(2) if j in p[i]), 2 + next(i for i in range(2) if j in q[i])] for j in range(3)]
    seen = {0}
    while True:
        enlarged = seen | {b for a, b in edges if a in seen} | {a for a, b in edges if b in seen}
        if enlarged == seen:
            break
        seen = enlarged
    assert edges == row['edges'] and (len(seen) == 4) == row['connected'] == (p != q)
assert [[r, c, 13 - r * c] for r in range(3, 13) for c in range(2, 13) if r * c < 13] == shape['source_band_shapes']
assert [[r, c, g, 13 - r * c * g] for r in range(3, 13) for c in range(2, 13) for g in range(2, 13) if r * c * g < 13] == shape['nontrivial_group_shapes']
fiber_checks = 0
for n in range(3, 6):
    for m in range(3, n + 1):
        for sizes0 in product(range(1, n + 1), repeat=m):
            if sum(sizes0) != n:
                continue
            assert 1 in sizes0
            fiber_checks += 1
            for involution in permutations(range(m)):
                if any(involution[involution[i]] != i for i in range(m)):
                    continue
                pairs = [(i, involution[i]) for i in range(m) if i < involution[i]]
                if len(pairs) < 2 or sum(involution[i] == i for i in range(m)) > 1:
                    continue
                assert any(sizes0[i] == sizes0[j] == 1 for i, j in pairs)
                fiber_checks += 1
record = dict(status='PASS_FULL_THIRTEEN_ORDINARY_SHAPE_ACTUAL_AND_RATIONAL_PROOFS',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              proofs=proof_refs, full_mathematical_reads=True, dependencies=dependency_refs,
              independent_literal_counts=counts, pair_checks=pair_checks,
              shape_controls=ref(shape_path), three_column_partition_pairs=9,
              affine_fiber_combinatorial_checks=fiber_checks,
              fresh_bindings=list(bindings.values()),
              findings=[
                  'Core orbits are individually invariant. The differing three-column partitions connect all four core states, giving a fixed point after the actual H2-surjective quotient. Equal partitions give the actual row-preserving column quotient; the target obstruction is unconditional.',
                  'The complete order13 shape list and nontrivial-group alternative are exact. The source3x2/q7 theorem is separately independently checked. No boundedness is transferred through its faithful image.',
                  'All ten displayed right-projective resolutions are checked for actual exactness and equivariance. Fifty Tor0 entries also agree with independently formed literal tensor-quotient relations; complete624 and173 module-pair censuses match.',
                  'The local and nonlocal five-dimensional algebra cases follow the fully reread classification and minimal-resolution dependencies. The(3,4) pair target is empty; the(3,2) line pair has rank-one form and the Nakayama pair has Hom-to-simple dimensions0,2.',
                  'The full-column integral kernel gives the claimed exact H2 sequence and all higher isomorphisms for the actual map. The compressed target has trivial universal group. Hurewicz representatives of the free complement and integral Whitehead give the wedge, so the later finite-CW rank-two theorem is applied with its full hypotheses.',
                  'Two independent old-column covectors give an affine-spanning finite set of at most five values. Positive actors translate trivially and negative actors share a center. A singleton fiber or a pair of opposite singleton fibers gives the required common affine origin.',
                  'The order-two opposite idempotent case uses actual corner reduction. Nontrivial C2 actions have at most three orbits and only the proved rational three-state obstruction is used. A trivial C2 action gives an actual retract, whose integral summands, primitive square and fundamental group justify actual projective-plane recognition.'
              ],
              scope='Full proof and small literal module/partition verification only. This receipt makes no original order13 monoid census claim and does not modify any budget snapshot or live engine.')
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT),
                      pair_counts=[x['tested'] for x in pair_checks], counts=counts)))
