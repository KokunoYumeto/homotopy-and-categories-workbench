#!/usr/bin/env python3
"""Exact profile-only supplement: small extreme corner opposite a cone.

No source, producer, scope or finalizer module is imported. All object pairs
are tested on every current1235 matrix; all witnesses and complement bytes
are retained. Existing profile ledgers and computation outputs are untouched.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'acyclic/outputs'
def rec(path):
    b=path.read_bytes()
    return dict(path=str(path),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))
oldpath=OUT/'four18_singleton_extreme_independent_audit.json'
assert rec(oldpath)['sha256']=='d4d49c3007e4dce7a889cd6aa3a0a217fff1a5307f3673ed0310f2e1da91bd03'
old=json.loads(oldpath.read_text())
assert old['status']=='PASS_INDEPENDENT_ALL1426_SINGLETON_EXTREME_PREDICATES_AND_EXACT1235_REMAINDER'
ledger=Path(old['original_ledger']['path'])
assert rec(ledger)==old['original_ledger']
rows=[list(map(int,line.split())) for line in ledger.read_text().splitlines()]
required=old['remaining_original_indices']
assert len(required)==len(set(required))==1235
prior=Path(old['new_ledger']['path'])
assert rec(prior)==old['new_ledger']
assert prior.read_text()==''.join(' '.join(map(str,rows[i]))+'\n' for i in required)

proved=[];remaining=[];tests=[]
for i in required:
    h=rows[i]
    assert len(h)==16 and sum(h)==18 and all(h[5*j]>=1 for j in range(4))
    witnesses=[]
    for p in range(4):
        other=[j for j in range(4) if j!=p]
        source=all(h[4*j+p]==0 for j in other)
        sink=all(h[4*p+j]==0 for j in other)
        small=h[5*p]<=4
        for q in other:
            row=[h[4*q+j] for j in other]
            col=[h[4*j+q] for j in other]
            initial=all(x==1 for x in row)
            terminal=all(x==1 for x in col)
            tests.append(dict(original_index=i,extreme_object=p,apex=q,
                              corner_order=h[5*p],source=source,sink=sink,
                              small_corner=small,deletion_objects=other,
                              apex_row=row,apex_column=col,
                              initial=initial,terminal=terminal,
                              predicate=small and (source or sink) and (initial or terminal)))
            if not small or not(source or sink):continue
            for direction,extreme in [('source',source),('sink',sink)]:
                if not extreme:continue
                for apex_kind,conical in [('initial',initial),('terminal',terminal)]:
                    if conical:
                        witnesses.append(dict(theorem='CP2:A-conical-block-cut',
                           extreme_object=p,extreme_direction=direction,corner_order=h[5*p],
                           deletion_objects=other,deletion_apex=q,apex_kind=apex_kind,
                           deletion_matrix=[h[4*a+b] for a in other for b in other],
                           required_unique_homsets=[[q,j] if apex_kind=='initial' else [j,q] for j in other]))
    if witnesses:proved.append(dict(original_index=i,hom_matrix=h,witnesses=witnesses))
    else:remaining.append(i)
assert len(tests)==1235*12
assert len(proved)+len(remaining)==1235
assert {x['original_index'] for x in proved}.isdisjoint(remaining)
assert {x['original_index'] for x in proved}|set(remaining)==set(required)
newledger=OUT/'four18_residual_profiles_conical_block.tsv'
with newledger.open('x')as stream:
    stream.write(''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining))
work=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
old_selected={int(p.name.split('_')[1].split('.')[0]) for p in (work/'four18_v2_run001').glob('profile_*.complete.json')}
assert len(set(required)&old_selected)==643
missing=[i for i in remaining if not any((work/d/f'profile_{i:04d}.complete.json').exists() for d in ['four18_v2_run001','four18_engine_v2_run001'])]
result=dict(status='PASS_EXACT_CONICAL_BLOCK_PROFILE_SUPPLEMENT_PENDING_INDEPENDENT_REVIEW',
    utc=datetime.now(timezone.utc).isoformat(),source=rec(Path(__file__).resolve()),
    proof=rec(ROOT/'acyclic/notes/conical_block_cut.tex'),
    two_block_and_small_corner_dependency=rec(ROOT/'sections/base_reductions.tex'),
    previous_scope=rec(oldpath),original_ledger=rec(ledger),previous_ledger=rec(prior),
    new_ledger=rec(newledger),canonical_profiles=61420,
    previous_proved_profiles=60185,previous_finite_profiles=1235,
    new_proved_profiles=len(proved),proved_profiles=60185+len(proved),
    finite_profiles=len(remaining),tested_object_pairs=len(tests),
    proved_rows=proved,remaining_original_indices=remaining,checked_predicates=tests,
    old_selected=len(set(remaining)&old_selected),v2_selected=len(set(remaining)-old_selected),
    currently_missing_snapshot=missing,
    scope='Every category on a selected profile has an actual one-way support cut with a small rationally acyclic one-object block and a contractible full deletion block. Only a new theorem supplement is produced; no existing finite output or live invocation is changed. Numerical completeness is not asserted.')
out=OUT/'four18_conical_block_supplement.json'
with out.open('x')as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','new_proved_profiles','proved_profiles','finite_profiles','tested_object_pairs','old_selected','v2_selected','currently_missing_snapshot']}))
print(json.dumps({'receipt':rec(out),'ledger':rec(newledger),'proof':result['proof']}))
