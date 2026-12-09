#!/usr/bin/env python3
"""Separate full tree-binary and pendant-circle arithmetic after642 rows."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'acyclic/outputs'


def rec(path):
    data = path.read_bytes()
    return {'path':str(path),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}


previous_path = OUT/'four18_pendant_eleven_supplement.json'
assert rec(previous_path)['sha256'] == '0d4f0188c56ab1bab7a17828faa74f81cf0cc3e8e86869bae0ea4dfd6428b4e6'
previous = json.loads(previous_path.read_text())
required = previous['remaining_original_indices']
assert len(required) == len(set(required)) == 642
ledger = Path(previous['original_ledger']['path'])
assert rec(ledger) == previous['original_ledger']
rows = [list(map(int,line.split())) for line in ledger.read_text().splitlines()]
prior_ledger = Path(previous['new_ledger']['path'])
assert rec(prior_ledger) == previous['new_ledger']
assert prior_ledger.read_text() == ''.join(' '.join(map(str,rows[i]))+'\n' for i in required)
tests = []
proved = []
remaining = []
tree_rows = []
circle_rows = []
for index in required:
    h = rows[index]
    assert len(h) == 16 and sum(h) == 18
    assert all(h[4*j+i] == 0 for i in range(4) for j in range(i+1,4))
    edges = [[a,b] for a in range(4) for b in range(a+1,4) if h[4*a+b] or h[4*b+a]]
    reached = {0}
    while True:
        new = reached | {b for a,b in edges if a in reached} | {a for a,b in edges if b in reached}
        if new == reached:
            break
        reached = new
    connected = len(reached) == 4
    tree = connected and len(edges) == 3
    witnesses = []
    has_tree = False
    for v in range(4):
        others = [w for w in range(4) if w != v]
        small = all(h[5*w] <= 4 for w in others)
        checked_corners = []
        for w in others:
            incident = [[w,u,h[4*w+u]] for u in range(4) if u != w and h[4*w+u]]
            incident += [[u,w,h[4*u+w]] for u in range(4) if u != w and h[4*u+w]]
            checked_corners.append({'object':w,'corner_order':h[5*w],
                                    'incident_homsets':incident,
                                    'binary_required':h[5*w]>2,
                                    'binary_condition':h[5*w]<=2 or all(x[2]<=2 for x in incident)})
        binary = all(item['binary_condition'] for item in checked_corners)
        passed = tree and h[5*v] <= 11 and small and binary
        tests.append({'kind':'tree','original_index':index,'distinguished_object':v,
                      'distinguished_corner':h[5*v],'edges':edges,'reached':sorted(reached),
                      'connected':connected,'tree':tree,'other_corners_small':small,
                      'small_corner_tests':checked_corners,'all_required_stalks_binary':binary,
                      'predicate':passed})
        if passed:
            has_tree = True
            witnesses.append({'theorem':'CP2:A-tree-small-binary-corners',
                              'distinguished_object':v,'distinguished_corner':h[5*v],
                              'tree_edges':edges,'other_corner_tests':checked_corners,
                              'corners_to_replace':[w for w in others if h[5*w]>2]})
    has_circle = False
    for p in range(4):
        neighbors = [q for q in range(4) if q != p and (h[4*p+q] or h[4*q+p])]
        q = neighbors[0] if len(neighbors) == 1 else None
        stalk = h[4*p+q]+h[4*q+p] if q is not None else None
        passed = q is not None and h[5*p] == h[5*q] == 1 and stalk >= 2
        tests.append({'kind':'pendant_circle','original_index':index,'pendant_object':p,
                      'strict_neighbors':neighbors,'unique_neighbor':q,
                      'pendant_corner':h[5*p],'attachment_corner':h[5*q] if q is not None else None,
                      'stalk_size':stalk,'predicate':passed})
        if passed:
            has_circle = True
            witnesses.append({'theorem':'CP2:A-trivial-pendant-parallel-circle',
                              'pendant_object':p,'neighbor':q,'stalk_size':stalk,
                              'forced_first_betti_summand':stalk-1,
                              'retained_objects':[w for w in range(4) if w != p]})
    if has_tree:
        tree_rows.append(index)
    if has_circle:
        circle_rows.append(index)
    if witnesses:
        proved.append({'original_index':index,'hom_matrix':h,'witnesses':witnesses})
    else:
        remaining.append(index)
assert len(tests) == 5136
assert len(tree_rows) == 25 and len(circle_rows) == 36
assert len(set(tree_rows)&set(circle_rows)) == 4
assert len(proved) == 57 and len(remaining) == 585
new_ledger = OUT/'four18_residual_profiles_tree_binary.tsv'
with new_ledger.open('x') as stream:
    stream.write(''.join(' '.join(map(str,rows[i]))+'\n' for i in remaining))
work = Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
old_indices = {int(p.name.split('_')[1].split('.')[0]) for p in (work/'four18_v2_run001').glob('profile_*.complete.json')}
missing = [i for i in remaining if not any((work/d/f'profile_{i:04d}.complete.json').exists()
           for d in ['four18_v2_run001','four18_engine_v2_run001'])]
result = {
    'status':'EXACT_TREE_BINARY_AND_PENDANT_CIRCLE_SUPPLEMENT_PENDING_FULL_INDEPENDENT_REVIEW',
    'utc':datetime.now(timezone.utc).isoformat(),
    'source':rec(Path(__file__).resolve()),
    'proof':rec(ROOT/'acyclic/notes/tree_binary_small_corners.tex'),
    'dependencies':[rec(ROOT/p) for p in ['sections/cut_retracts.tex',
                                         'sections/tree_single_large_corner.tex',
                                         'converse/high_objects/local_lemmas.tex']],
    'previous_scope':rec(previous_path),'original_ledger':rec(ledger),
    'previous_ledger':rec(prior_ledger),'new_ledger':rec(new_ledger),
    'canonical_profiles':61420,'previous_proved_profiles':60778,'previous_finite_profiles':642,
    'new_proved_profiles':57,'proved_profiles':60835,'finite_profiles':585,
    'tested_predicates':5136,'tree_rows':tree_rows,'circle_rows':circle_rows,
    'overlap_rows':sorted(set(tree_rows)&set(circle_rows)),
    'proved_rows':proved,'remaining_original_indices':remaining,'checked_predicates':tests,
    'old_selected':len(set(remaining)&old_indices),'v2_selected':len(set(remaining)-old_indices),
    'currently_missing_snapshot':missing,
    'scope':'Exact cardinality proof supplement only, pending independent full review. All642 predecessor ledger/receipt gates and every live worker remain unchanged. No finite completion is asserted.'
}
target = OUT/'four18_tree_binary_supplement.json'
with target.open('x') as stream:
    stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':rec(target),'proof':result['proof'],'new_ledger':result['new_ledger'],
                  'new_proved':57,'remaining':585,'old_selected':result['old_selected'],
                  'v2_selected':result['v2_selected'],'missing':missing}))
