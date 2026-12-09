#!/usr/bin/env python3
"""Independent 92-subset/full-band-map reconstruction and four row resolutions."""
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/ordinary13_forced_hulls')
OUT = WORK / 'three_row_seven_outside_independent_review_001.json'
PROOF = ROOT / 'monoid/sections_three_row_seven_outside_acts.tex'


def ref(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def rank(columns):
    if not columns:
        return 0
    a = [list(map(F, row)) for row in zip(*columns)]
    row = 0
    for col in range(len(a[0])):
        pivot = next((i for i in range(row, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        scalar = a[row][col]
        a[row] = [x / scalar for x in a[row]]
        for i in range(len(a)):
            if i != row and a[i][col]:
                scalar = a[i][col]
                a[i] = [x - scalar * y for x, y in zip(a[i], a[row])]
        row += 1
        if row == len(a):
            break
    return row


assert not OUT.exists()
assert ref(PROOF)['sha256'] == '675a4d5233ddd4e7e4266c614421dcd9383519f22169aa6bb8f9be26d4aef94f'
old_path = BASE / 'forced_three_row_hulls13_verified.json'
old = json.loads(old_path.read_text())
assert ref(old_path)['sha256'] == '91bc5f68dbc61aff5077ca7fbfd20d8f6b0cdda10045679d2f6f5a685ff1915f'
for item in [old['program'], old['scout'], old['proof']]:
    assert ref(Path(item['path'])) == item
scout = json.loads(Path(old['scout']['path']).read_text())

# Work with the two transformations of all six literal band elements.
# The left regular transformation composes forwards; the right one reverses.
band_states = list(product(range(3), range(2)))
state_index = {v: i for i, v in enumerate(band_states)}
actors = []
for row_map in product(range(3), repeat=3):
    for col_map in product(range(2), repeat=2):
        slope = col_map[1] - col_map[0]
        base_value = int(row_map[0] == 2)
        if all(int(row_map[i] == 2) - base_value == slope * int(i == 2) for i in range(3)):
            left = tuple(state_index[row_map[i], j] for i, j in band_states)
            right = tuple(state_index[i, col_map[j]] for i, j in band_states)
            actors.append(((row_map, col_map), (left, right)))
assert len(actors) == 24
index = {a: i for i, (a, _) in enumerate(actors)}
pair_index = {maps: i for i, (_, maps) in enumerate(actors)}
mult = []
for _, (left_a, right_a) in actors:
    row = []
    for _, (left_b, right_b) in actors:
        value = (tuple(left_a[left_b[t]] for t in range(6)),
                 tuple(right_b[right_a[t]] for t in range(6)))
        row.append(pair_index[value])
    mult.append(row)
unit = ((0, 1, 2), (0, 1))
p0, p1 = ((0, 0, 2), (0, 1)), ((1, 1, 2), (0, 1))
r0, r1 = ((2, 2, 0), (1, 0)), ((2, 2, 1), (1, 0))
band = {((i, i, i), (j, j)) for i, j in band_states}
forced = {index[a] for a in band | {unit, p0, p1, r0, r1}}
extra = sorted(set(range(24)) - forced)
assert len(forced) == 11 and len(extra) == 13
closed = set()
tested = 0
for size in range(3):
    for addition in combinations(extra, size):
        tested += 1
        subset = forced | set(addition)
        if all(mult[a][b] in subset for a in subset for b in subset):
            closed.add(frozenset(subset))
assert tested == 92 and len(closed) == 4
declared_sets = {frozenset(index[(tuple(a['row']), tuple(a['column']))] for a in rec['actors']) for rec in scout['records']}
assert declared_sets == closed

equations = 0
associativity = 0
results = []


def equal(a, b):
    global equations
    assert len(a) == len(b)
    for x, y in zip(a, b):
        assert x == y
        equations += 1


for rec in scout['records']:
    labels = [(tuple(a['row']), tuple(a['column'])) for a in rec['actors']]
    loc = {a: i for i, a in enumerate(labels)}
    global_labels = [index[a] for a in labels]
    global_to_local = {a: i for i, a in enumerate(global_labels)}
    table = [[global_to_local[mult[a][b]] for b in global_labels] for a in global_labels]
    assert table == rec['table']
    n = len(table)
    for a, b, c in product(range(n), repeat=3):
        assert table[table[a][b]][c] == table[a][table[b][c]]
        associativity += 1
    k = {loc[a] for a in band}
    assert sorted(k) == rec['minimal_band']
    outside = [i for i in range(n) if i not in k]
    assert outside == rec['outside']
    q = len(outside)
    op = {a: i for i, a in enumerate(outside)}
    basis = [[F(int(i == j)) for i in range(q)] for j in range(q)]

    def vector(a):
        return basis[op[loc[a]]]

    def sub(a, b):
        return [x - y for x, y in zip(a, b)]

    def half(a):
        return [x / 2 for x in a]

    def multiply(a, b):
        result = [F(0)] * q
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                target = table[outside[i]][outside[j]]
                if target in op:
                    result[op[target]] += x * y
        return result

    row_matrices = []
    for actor in outside:
        row_images = []
        for i in range(3):
            image = table[actor][loc[((i, i, i), (0, 0))]]
            assert image in k
            row_images.append(labels[image][0][0])
        row_matrices.append([[int(row_images[j + 1] == i + 1) - int(row_images[0] == i + 1)
                              for j in range(2)] for i in range(2)])
    assert row_matrices == rec['row_action_matrices']
    regular = [[[multiply(basis[a], basis[j])[i] for j in range(q)] for i in range(q)] for a in range(q)]
    assert regular == rec['contracted_left_regular_matrices']

    def act(a, v):
        return [sum(a[t] * row_matrices[t][i][j] * v[j] for t in range(q) for j in range(2)) for i in range(2)]

    e0, e1 = half(sub(vector(p0), vector(r0))), half(sub(vector(p1), vector(r1)))
    f = sub(vector(unit), vector(p0))
    equal(multiply(e0, e0), e0)
    equal(multiply(f, f), f)
    ideal_basis = [e0, e1]
    if n == 13:
        x = next(a for a in labels if a[0] == (0, 0, 1))
        y = next(a for a in labels if a[0] == (1, 1, 0))
        z = half(sub(vector(x), vector(y)))
        ideal_basis.append(z)
    full_ideal = [multiply(a, e0) for a in basis]
    assert rank(ideal_basis) == rank(full_ideal) == rank(ideal_basis + full_ideal) == len(ideal_basis)
    images = [act(a, [0, 1]) for a in ideal_basis]
    equal(images[0], [0, 1])
    equal(images[1], [-1, 1])
    assert rank(images) == 2
    for a in basis:
        for b in ideal_basis:
            equal(act(multiply(a, b), [0, 1]), act(a, act(b, [0, 1])))
    peer = next(p for p in old['presentations'] if p['hull_index'] == rec['index'])
    assert [[str(x) for x in v] for v in ideal_basis] == peer['Ae_basis']
    if n == 13:
        equal(images[2], [1, 0])
        kernel = sub(sub(e0, e1), z)
        assert rank([kernel]) == 1
        equal(act(kernel, [0, 1]), [0, 0])
        assert rank([multiply(a, f) for a in basis]) == 1
        for i, a in enumerate(basis):
            scalar = int(outside[i] == loc[unit])
            equal(multiply(a, f), [scalar * v for v in f])
            equal(multiply(a, kernel), [scalar * v for v in kernel])
        assert [str(x) for x in f] == peer['projective_kernel_idempotent']
        assert [str(x) for x in kernel] == peer['embedded_kernel_vector']
    assert peer['projective_dimension_bound'] == (1 if n == 13 else 0)
    results.append(dict(index=rec['index'], order=n, table=table, row_matrices=row_matrices,
                        full_ideal_dimension=len(ideal_basis), row_image_rank=2,
                        kernel_dimension=int(n == 13), projective_dimension_bound=int(n == 13)))
assert associativity == 7453
record = dict(status='PASS_FULL_THREE_ROW_SEVEN_OUTSIDE_PROOF_AND_FOUR_LITERAL_HULLS',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)), proof=ref(PROOF),
              prior_literal=ref(old_path), scout=old['scout'], prior_checker=old['program'],
              dependencies=[ref(ROOT / p) for p in ['converse/scope18/affine_act_gates.tex',
                  'monoid/sections_band_quotient_integral_low_degree.tex', 'sections/three_state_reductions.tex']],
              full_mathematical_read=True, tested_actor_subsets=tested, full_labelled_hulls=len(results),
              fresh_associativity_equations=associativity, fresh_coefficient_equations=equations,
              literal_hulls=results,
              findings=[
                  'A nonzero balanced row covector has either three distinct affine values or a two-level pattern. Distinct values have a common affine origin; in the two-level case a nonzero product forces both negative-slope actors and their two squares.',
                  'The four forced actors, six band actors and identity are distinct. A faithful image of order at most thirteen can add at most two of the remaining thirteen balanced actors. The complete 92-subset enumeration uses the full left/right actions on the six band elements, with the correct opposite composition on the right.',
                  'The exact four labelled targets have orders 11,12,13,13. Every table, band row action and contracted left regular matrix was independently reconstructed from those full band maps.',
                  'In the first two targets the full left ideal Ae0 is two-dimensional and its map on v is an equivariant isomorphism onto the entire row augmentation module.',
                  'In each thirteen-element target the full ideal Ae0 has three-dimensional basis e0,e1,z. The onto map on v has precisely the nonzero one-dimensional kernel e0-e1-z. The ideal Af is one-dimensional, and the displayed basis map is equivariant on every outside basis actor. Both ideals are projective because their generators are idempotent.',
                  'The faithful image map is actual, surjective and bijective on the minimal band. The actual induced state set and accepted integral low-degree theorem give an H2 isomorphism for the ordinary act cones.',
                  'The target pd-at-most-one row theorem is an unconditional ordinary-act product obstruction. No higher-homology boundedness, original CP2 type, absent projective section, or two-object pd-one shortcut is used.'
              ],
              scope='Full general theorem and exact four-target literal scope only. No original order-thirteen monoid catalog, nineteen-arrow budget snapshot, or unfinished numerical family is declared complete.')
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), subsets=tested,
                      tables=len(results), associativity=associativity, coefficient_equations=equations)))
