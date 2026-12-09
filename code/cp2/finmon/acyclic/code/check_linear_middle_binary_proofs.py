#!/usr/bin/env python3
"""Full source-bound proof review and independent exhaustive binary-action check.

No producer, catalog, or peer checker is imported. All unit-preserving tables of
orders one through four are tested for associativity, and all binary right
actions are then tested directly. This is a proof-scope check, not a finite
nineteen-arrow census.
"""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OUT = WORK / 'linear_middle_binary_proofs_independent_review_001.json'
PROOFS = {
    'linear_trivial_middle_action.tex': '70dfc958ae4bb440935f846fb032d3773d00d0d6ddc65d91c6e535b660d6aba7',
    'linear_small_middle_binary.tex': '0ba8e616491245997fcd3fa923692fd620166ed0031aaae7b6b5ec2ae283728a',
}


def ref(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


assert not OUT.exists(), 'Never replace a frozen review'
proof_refs = []
for name, digest in PROOFS.items():
    item = ref(ROOT / 'converse/scope19' / name)
    assert item['sha256'] == digest
    proof_refs.append(item)

maps = list(product(range(2), repeat=2))
unit_map = (0, 1)
constants = {(0, 0), (1, 1)}
swap = (1, 0)


def right_product(first, second):
    return tuple(second[first[v]] for v in range(2))


images = []
for mask in range(1 << 4):
    image = {maps[i] for i in range(4) if (mask >> i) & 1}
    if unit_map not in image:
        continue
    if any(right_product(a, b) not in image for a in image for b in image):
        continue
    centralizer = [a for a in maps if all(right_product(a, b) == right_product(b, a) for b in image)]
    fixed = [v for v in range(2) if all(a[v] == v for a in image)]
    if image == {unit_map}:
        branch = 'trivial_action_actual_middle_section'
    elif len(image & constants) == 1:
        branch = 'joint_fixed_middle_arrow'
        assert swap not in image and len(fixed) == 1
        assert all(a[fixed[0]] == fixed[0] for a in centralizer)
    elif constants <= image:
        branch = 'both_constants_left_actor_identity'
        assert centralizer == [unit_map]
    else:
        branch = 'permutation_image'
        assert image == {unit_map, swap}
        assert set(centralizer) == image
    images.append(dict(image=[list(a) for a in sorted(image)],
                       centralizer=[list(a) for a in centralizer],
                       fixed_states=fixed, branch=branch))
assert len(images) == 6
image_to_branch = {tuple(tuple(a) for a in row['image']): row['branch'] for row in images}

all_rows = []
totals = []
action_digest = sha256()
for n in range(1, 5):
    cells = [(i, j) for i in range(1, n) for j in range(1, n)]
    count_tables = 0
    action_counts = Counter()
    for values in product(range(n), repeat=len(cells)):
        table = [[0] * n for _ in range(n)]
        for i in range(n):
            table[0][i] = table[i][0] = i
        for (i, j), value in zip(cells, values):
            table[i][j] = value
        if any(table[table[a][b]][c] != table[a][table[b][c]]
               for a in range(n) for b in range(n) for c in range(n)):
            continue
        count_tables += 1
        principal = [{table[table[a][x]][b] for a in range(n) for b in range(n)} for x in range(n)]
        ideal = set.intersection(*principal)
        assert ideal and all(table[a][x] in ideal and table[x][a] in ideal for x in ideal for a in range(n))
        assert all(principal[x] == ideal for x in ideal)
        row_sets = {tuple(sorted({table[x][a] for a in range(n)})) for x in ideal}
        col_sets = {tuple(sorted({table[a][x] for a in range(n)})) for x in ideal}
        r, c = len(row_sets), len(col_sets)
        assert len(ideal) % (r * c) == 0
        g = len(ideal) // (r * c)
        e = min(x for x in ideal if table[x][x] == x)
        group = {table[table[e][a]][e] for a in range(n)}
        assert len(group) == g
        assert all(table[e][a] == a == table[a][e] for a in group)
        assert all(table[a][b] in group for a in group for b in group)
        assert all(any(table[a][b] == e == table[b][a] for b in group) for a in group)
        # Uniform averaging on this literal group is an idempotent in QM.
        # When invariant, its augmentation-one inclusion is a section of Q.
        left_average_invariant = all(Counter(table[a][h] for h in group) == Counter(group) for a in range(n))
        right_average_invariant = all(Counter(table[h][a] for h in group) == Counter(group) for a in range(n))
        assert left_average_invariant == (r == 1)
        assert right_average_invariant == (c == 1)
        counts = Counter()
        for tail in product(maps, repeat=n - 1):
            action = (unit_map,) + tail
            if any(action[table[a][b]] != right_product(action[a], action[b]) for a in range(n) for b in range(n)):
                continue
            key = tuple(sorted(set(action)))
            branch = image_to_branch[key]
            counts[branch] += 1
            action_counts[branch] += 1
            if branch == 'permutation_image':
                assert {action[h] for h in group} == {unit_map, swap}
                assert r == c == 1
                assert left_average_invariant and right_average_invariant
            elif branch == 'both_constants_left_actor_identity':
                assert {action[x] for x in ideal} == constants
                assert c >= 2 and r == g == 1
                assert left_average_invariant
            action_digest.update((json.dumps([n, table, action, branch], separators=(',', ':')) + '\n').encode())
        all_rows.append(dict(order=n, table=table, minimal_ideal=sorted(ideal), rows=r, columns=c,
                             group_order=g, minimal_idempotent=e, group=sorted(group),
                             trivial_left_projective_section=left_average_invariant,
                             trivial_right_projective_section=right_average_invariant,
                             binary_right_action_counts=dict(sorted(counts.items()))))
    totals.append(dict(order=n, unit_fixed_labelled_monoids=count_tables,
                       all_unit_fixed_tables_tested=n ** ((n - 1) ** 2),
                       binary_right_actions=sum(action_counts.values()),
                       branch_counts=dict(sorted(action_counts.items()))))

findings = [
    'The literal middle quotient is balanced: mu(y,bx)=mu(y,x), and the A action descends. The actual product-face map therefore factors through B\\X.',
    'Before the A bar, the kernel of the action-bar-to-orbits map has H0=0. The nonnegative A-bar filtration preserves this fact. This does not rely on H1(U+) vanishing or on an equivariant splitting.',
    'The strict-object-bar kernel has exactly V+, U+[1], (T tensor V+)[1], and (T tensor U+)[2]. Natural Eilenberg-Zilber comparison preserves the faces, including the long-product face which vanishes on U+.',
    'The resulting tensor of the two mapping cones has homology starting in degree three: the first starts in degree two, the second in degree one. The kernel long exact sequence gives the claimed actual H2 isomorphism without boundedness.',
    'For singleton long hom-set, a right-fixed Y state gives both actual natural transformations. Both binary constants instead force trivial N action, so the actual trivial-cut H2 comparison and categorical binary affine-act obstruction apply.',
    'The swap case has a genuine profunctor augmentation section, using the half-sum on Y and the singleton vector on Z. Every X map sends that half-sum to the singleton vector, so the derived section is natural in the whole source block.',
    'The D-prime category in the second proof is the full element subcategory on (1,y) and (0,z). Its nerve fold identifies only initial vertices; every chain contains at most one. All fibers X_z are nonempty, so D-prime is connected and its H2 maps isomorphically to H2(D).',
    'The jointly fixed y makes N fix that full element subcategory pointwise. The actual map BN times BD-prime to the bridge is jointly onto the H2 of both blocks, including the disconnected-fiber case. Mayer-Vietoris and relative suspension then kill products.',
    'Order-at-most-two endpoint orbit replacement is an actual rational equivalence. In the subsequent trivial middle-action case, representatives of B-orbits give a strict section because the first corner is now trivial; the section passes boundedness to the quotient.',
    'For binary permutation image, the minimal group maps onto C2; the order-four bound forces one row and column. Both uniform minimal-group averages give explicit projective trivial-module sections, and exact source-block orbits have zero H2.',
    'For both constants, their image is a right-zero band for the right-acting multiplication convention. The minimal ideal has at least two columns and, under the order-four bound, one row and trivial group. The left projective augmentation section makes the right-act-cone H2 zero.',
    'The old two-small-incoming-eleven, trivial-cut, permutation-fiber, categorical affine, and trivial-middle-singleton-long dependencies were reread in full at the cited statements. Their boundedness and sidedness hypotheses match exactly.',
    'All subsequent transfer statements use actual functors or actual retractions. No quotient is declared to preserve boundedness merely from an H2 comparison.',
]
record = dict(status='PASS_FULL_HOSTILE_TWO_LINEAR_BINARY_PROOFS_AND_SMALL_MONOID_ACTIONS',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              proofs=proof_refs,
              dependencies=[ref(ROOT / 'converse/scope18/linear18_large_corners.tex'),
                            ref(ROOT / 'converse/high_objects/local_lemmas.tex')],
              full_mathematical_read=True, findings=findings,
              binary_image_classes=images, order_totals=totals, literal_monoid_rows=all_rows,
              ordered_binary_action_sha256=action_digest.hexdigest(),
              scope='General proofs and complete small-monoid binary-action check. No 19-arrow residual ledger, production output, or finite exclusion is promoted by this receipt.')
with OUT.open('x') as stream:
    json.dump(record, stream, indent=2)
    stream.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), order_totals=totals)))
