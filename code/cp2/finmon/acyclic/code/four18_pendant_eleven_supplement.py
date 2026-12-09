#!/usr/bin/env python3
"""Separate cardinality supplement following the frozen710-profile gate."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'acyclic/outputs'


def rec(path):
    data = path.read_bytes()
    return {'path':str(path),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}


previous_path = OUT/'four18_singleton_deletion_block_supplement.json'
assert rec(previous_path)['sha256'] == 'fc1d2c760681f17e05428c140d14440e1815991e194eb4202d1c3aac8f8ad8e4'
previous = json.loads(previous_path.read_text())
required = previous['remaining_original_indices']
assert len(required) == len(set(required)) == 710
ledger = Path(previous['original_ledger']['path'])
assert rec(ledger) == previous['original_ledger']
rows = [list(map(int,line.split())) for line in ledger.read_text().splitlines()]
prior_ledger = Path(previous['new_ledger']['path'])
assert rec(prior_ledger) == previous['new_ledger']
assert prior_ledger.read_text() == ''.join(' '.join(map(str,rows[i]))+'\n' for i in required)
tests = []
proved = []
remaining = []
names = ['singleton_long_small_corners','small_middle_semisimple_ends',
         'semisimple_first_pair_six','semisimple_last_pair_six',
         'initial_projective_singleton_eleven','final_projective_singleton_eleven',
         'source_small_binary','sink_small_binary']
for index in required:
    h = rows[index]
    assert len(h) == 16 and sum(h) == 18
    assert all(h[4*j+i] == 0 for i in range(4) for j in range(i+1,4))
    witnesses = []
    for p in range(4):
        neighbors = [q for q in range(4) if q != p and (h[4*p+q] or h[4*q+p])]
        pendant = len(neighbors) == 1
        q = neighbors[0] if pendant else None
        E = [j for j in range(4) if j != p]
        a,b,c = E
        A,B,C = (h[5*j] for j in E)
        x,y,z = h[4*a+b],h[4*b+c],h[4*a+c]
        full_triangle = x > 0 and y > 0 and z > 0
        gates = [z == 1 and max(A,B,C) <= 4,
                 A <= 2 and C <= 2 and B <= 4,
                 A <= 2 and B <= 2 and C <= 6,
                 B <= 2 and C <= 2 and A <= 6,
                 A <= 2 and x == 1 and C <= 11,
                 C <= 2 and y == 1 and A <= 11,
                 A <= 4 and x <= 2 and z <= 2,
                 C <= 4 and y <= 2 and z <= 2]
        attachment = pendant and h[5*q] <= 2
        corner = h[5*p] <= 11
        passed = pendant and attachment and corner and full_triangle and any(gates)
        tests.append({'original_index':index,'pendant_object':p,'strict_neighbors':neighbors,
                      'unique_neighbor':q,'pendant':pendant,'pendant_corner':h[5*p],
                      'attachment_corner':h[5*q] if pendant else None,
                      'small_attachment':attachment,'bounded_pendant_corner':corner,
                      'retained_objects':E,'triangle_profile':[A,B,C,x,y,z],
                      'full_triangle':full_triangle,'triangle_gates':dict(zip(names,gates)),
                      'predicate':passed})
        if passed:
            witnesses.append({'theorem':'CP2:A-pendant-eleven-permitted-triangle',
                              'pendant_object':p,'neighbor':q,'pendant_corner':h[5*p],
                              'attachment_corner':h[5*q],
                              'pendant_direction':'source' if h[4*p+q] else 'sink',
                              'stalk_size':h[4*p+q]+h[4*q+p],
                              'retained_objects':E,'triangle_profile':[A,B,C,x,y,z],
                              'permitted_triangle_gates':[name for name,gate in zip(names,gates) if gate]})
    if witnesses:
        proved.append({'original_index':index,'hom_matrix':h,'witnesses':witnesses})
    else:
        remaining.append(index)
assert len(tests) == 2840
assert len(proved) == 68 and len(remaining) == 642
new_ledger = OUT/'four18_residual_profiles_pendant_eleven.tsv'
with new_ledger.open('x') as stream:
    stream.write(''.join(' '.join(map(str,rows[i]))+'\n' for i in remaining))
work = Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
old_indices = {int(p.name.split('_')[1].split('.')[0]) for p in (work/'four18_v2_run001').glob('profile_*.complete.json')}
missing = [i for i in remaining if not any((work/d/f'profile_{i:04d}.complete.json').exists()
           for d in ['four18_v2_run001','four18_engine_v2_run001'])]
result = {
    'status':'EXACT_PENDANT_ELEVEN_SUPPLEMENT_PENDING_FULL_INDEPENDENT_REVIEW',
    'utc':datetime.now(timezone.utc).isoformat(),
    'source':rec(Path(__file__).resolve()),
    'proof':rec(ROOT/'acyclic/notes/pendant_eleven_permitted_triangle.tex'),
    'dependencies':[rec(ROOT/p) for p in ['converse/scope18/four_object_gluing_gates.tex',
                                         'converse/scope18/affine_act_gates.tex',
                                         'converse/high_objects/local_lemmas.tex']],
    'previous_scope':rec(previous_path),'original_ledger':rec(ledger),
    'previous_ledger':rec(prior_ledger),'new_ledger':rec(new_ledger),
    'canonical_profiles':61420,'previous_proved_profiles':60710,'previous_finite_profiles':710,
    'new_proved_profiles':68,'proved_profiles':60778,'finite_profiles':642,
    'tested_pendant_objects':2840,'proved_rows':proved,'remaining_original_indices':remaining,
    'checked_predicates':tests,'old_selected':len(set(remaining)&old_indices),
    'v2_selected':len(set(remaining)-old_indices),'currently_missing_snapshot':missing,
    'scope':'Exact cardinality predicates and complement only. Previous710 ledger, finalizer and all live schedules remain untouched; no unfinished finite receipt is adopted.'
}
target = OUT/'four18_pendant_eleven_supplement.json'
with target.open('x') as stream:
    stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':rec(target),'proof':result['proof'],'new_ledger':result['new_ledger'],
                  'new_proved':68,'remaining':642,'old_selected':result['old_selected'],
                  'v2_selected':result['v2_selected'],'missing':missing}))
