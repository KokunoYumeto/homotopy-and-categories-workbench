#!/usr/bin/env python3
"""Bind the size-independent portion of the accepted149-hull proof for251.

The old lattice/projective/cup computations are rebound, not rerun. Exact
partitioning and current literal certificate hashes are independently checked.
The mathematical findings record a complete reread of the cited proofs.
"""
import hashlib
import json
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
C = ROOT/'monoid/certificates'
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/profile251_nerve_001')


def ref(p):
    p = Path(p).absolute()
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def rank(matrix):
    a = [[Fraction(v) for v in row] for row in matrix]
    r = 0
    for j in range(len(a[0])):
        k = next((k for k in range(r, len(a)) if a[k][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        pivot = a[r][j]
        a[r] = [v/pivot for v in a[r]]
        for k in range(len(a)):
            if k != r and a[k][j]:
                q = a[k][j]
                a[k] = [v-q*w for v, w in zip(a[k], a[r])]
        r += 1
    return r


bindings = [ref(__file__)]
for name in ['monoid/sections_global.tex', 'monoid/sections_lower.tex',
             'converse/scope17/triangle_compression.tex',
             'monoid/notes/source_binding_supplement.md']:
    bindings.append(ref(ROOT/name))

lp = C/'relation_lattice_4x4.json'
lv = json.loads((C/'relation_lattice_4x4_verified.json').read_text())
assert lv['status'] == 'PASS' and lv['certificate_sha256'] == ref(lp)['sha256']
assert lv['every_hull_actor_set_and_spanning_equality_checked']
lattice = json.loads(lp.read_text())
assert lattice['complete'] and len(lattice['orbits']) == 577
bindings.extend([ref(lp), ref(C/'relation_lattice_4x4_verified.json')])
partition = {'rank_one': [], 'duplicate_value': [], 'new_hull': []}
for row in lattice['orbits']:
    if row['H2_rational_rank'] != 1:
        continue
    assert len(row['balanced_forms']) == 1
    v = row['balanced_forms'][0]
    assert len(v) == 9
    M = [[0]*4] + [[0]+v[3*j:3*j+3] for j in range(3)]
    if rank(M) == 1:
        key = 'rank_one'
    elif len({tuple(r) for r in M}) < 4 or len({tuple(M[j][i] for j in range(4)) for i in range(4)}) < 4:
        key = 'duplicate_value'
    else:
        key = 'new_hull'
    partition[key].append(row['orbit'])
assert [len(partition[k]) for k in ['rank_one', 'duplicate_value', 'new_hull']] == [12, 61, 76]

source_bind = json.loads((C/'monoid_source_bindings_verified.json').read_text())
assert source_bind['status'] == 'PASS_ALL_EARLIER_MONOID_SOURCE_BINDINGS'
source_rows = {r['certificate']: r for r in source_bind['certificates']}
support_rows = {r['certificate']: r for r in source_bind['support_table_bindings']}
bindings.extend([ref(C/'monoid_source_bindings_verified.json'),
                 ref(C/'character_subset_source_bindings_verified.json')])
batch = json.loads((C/'projective_prefix_batch_verified.json').read_text())
prefixes = {int(r['file'].split('_')[2].split('.')[0]): r for r in batch if r['file'].startswith('hull_4x4_')}
assert set(prefixes) == set(partition['new_hull'])
bindings.append(ref(C/'projective_prefix_batch_verified.json'))
nonzero_fourth = []
prefix_hashes = []
for i, row in sorted(prefixes.items()):
    p = C/row['file']
    rr = ref(p)
    v = row['verification']
    assert row['status'] == v['status'] == 'PASS' and row['exit_code'] == 0
    assert rr['sha256'] == v['certificate_sha256'] == source_rows[p.name]['certificate_sha256']
    assert source_rows[p.name]['prior_literal_projective_check_joined']
    assert v['all_images_saturated']
    assert v['finite_resolution'] or v['exact_through_degree'] >= 4
    b = v['rational_betti']
    if len(b) > 4 and b[4]:
        nonzero_fourth.append(i)
    elif len(b) <= 4:
        assert v['finite_resolution']
    prefix_hashes.append(rr)
assert nonzero_fourth == [216, 217, 221, 223, 359, 448, 454, 455, 495, 499]

cup_records = []
for i in [223, 359, 448, 454, 455, 495, 499]:
    p = C/f'hull_4x4_{i}_cup.json.gz'
    vp = C/f'hull_4x4_{i}_cup_verified.json'
    v = json.loads(vp.read_text())
    rr = ref(p)
    assert v['status'] == 'PASS' and v['all_images_saturated']
    assert rr['sha256'] == v['certificate_sha256'] == source_rows[p.name]['certificate_sha256']
    assert v['cup_contents']['2'] == 1 and v['cup_contents']['4'] == (0 if i == 223 else 2)
    assert v['integral_homology']['2'] == {'rank': 1, 'torsion': []}
    cup_records.append(dict(orbit=i, certificate=rr, checked=ref(vp), content=v['cup_contents']['4']))

for i, count in [(216, 9), (217, 47), (221, 19)]:
    p = C/f'bounded4_{i}_input.json'
    vp = C/f'bounded4_{i}_input_verified.json'
    v = json.loads(vp.read_text())
    rr = ref(p)
    assert v['status'] == 'PASS' and rr['sha256'] == v['sha256'] == support_rows[p.name]['certificate_sha256']
    assert v['forbidden_actors'] == count and v['all_actors_tested'] == 65536
    bindings.extend([rr, ref(vp)])

out = dict(
    status='PASS_PROFILE251_REUSE_OF_SIZE_INDEPENDENT_149_HULL_PARTITION',
    utc=datetime.now(timezone.utc).isoformat(),
    reviewer='GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit',
    proof_scope='Complete hostile reread of the actual triangle compression, both augmentation shifts, rank-one primitive, action hull/repeated-value argument, local-character and integral-content arguments, and complete four-by-four theorem. The old finite projective computations are reused through their checked literal hashes, not claimed as fresh reruns.',
    findings=[
        'The actual singleton-long triangle compression gives BP with P=M8 disjoint union16-band, hence exactly24 elements and the original CP2 finite-CW/integral hypotheses.',
        'A:four-by-four-through23 explicitly bounds the action-image order, not only the source order. A CP2 P24 therefore has24-element image and its surjective actor homomorphism is bijective.',
        'Consequently the eight outside actors form a unital closed submonoid disjoint from the sixteen constant band actors. Their multiplication cannot land in the band because the original M8 was a submonoid and the quotient is injective.',
        'The twelve rank-one square gates have no size or finite-CW assumption. The sixty-one duplicate-value gates reduce only to at most3x4 or its opposite, not to a3x5 size-limited case.',
        'For duplicate values the actual augmentation quotient is integral-surjective and the rational nonzero class remains one-dimensional. Local characters are tested by eventual-group preimages in the original finite-CW P24, with no finite-CW inference for the target.',
        'For each even-content target, the surjection Z=H2(P24;Z) onto its H2=Z pulls a primitive integral two-class back primitively. Every image four-cycle has even square evaluation, contradicting the CP2 unit square. This argument imposes no source-size bound.',
        'All66 verified rational-H4zero hulls and orbit223 zero-square likewise impose no source-size bound. Thus only216/217/221 remain before the old theorem introduces its at-most-six-additional-actor enumeration.',
        'The forbidden9/47/19 local characters remain forbidden for P24 by the same original-source line-bundle nilpotence argument. The new exact-eight closed-complement census and its symmetry coverage require their separate independent scope receipt.'
    ],
    partition=partition, rational_fourth_nonzero=nonzero_fourth,
    remaining_hulls=[216, 217, 221], inputs=bindings,
    prefix_literal_bindings=prefix_hashes, ambient_cup_bindings=cup_records,
    actual_category_homology=ref(OUT/'results/verified.json'),
    observations=dict(actual_nerve_session=26793, observed_exit_code=0, completion_chunk='740e18',
                      actual_categories=11, full_H4_F2_zero=11, CP2_32_positive_control_H4_F2=1))
p = OUT/'prior_gates_review_v2.json'
with p.open('x') as f:
    json.dump(out, f, sort_keys=True, separators=(',', ':')); f.write('\n')
print(json.dumps(ref(p)))
