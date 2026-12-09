#!/usr/bin/env python3
"""Separate exact profile supplement after the frozen906 conical-block gate."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
R=Path(__file__).resolve().parents[2];O=R/'acyclic/outputs'
def rec(p):
 b=p.read_bytes();return dict(path=str(p),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))
previous=O/'four18_conical_block_supplement.json'
assert rec(previous)['sha256']=='aaeb659a5d2205cd52652c1635b96531fbf1a6232658a2ece5d271fb11c97e74'
old=json.loads(previous.read_text());required=old['remaining_original_indices'];assert len(required)==len(set(required))==906
L=Path(old['original_ledger']['path']);assert rec(L)==old['original_ledger']
rows=[list(map(int,l.split()))for l in L.read_text().splitlines()]
prior=Path(old['new_ledger']['path']);assert rec(prior)==old['new_ledger']
assert prior.read_text()==''.join(' '.join(map(str,rows[i]))+'\n'for i in required)
proved=[];remaining=[];tests=[]
for i in required:
 h=rows[i];witnesses=[]
 assert len(h)==16 and sum(h)==18
 for p in range(4):
  E=[j for j in range(4)if j!=p]
  source=all(h[4*j+p]==0 for j in E);sink=all(h[4*p+j]==0 for j in E)
  small=h[5*p]<=4
  for v in E:
   F=[j for j in E if j!=v]
   inside=[(j,h[4*j+v])for j in F if h[4*j+v]]
   outside=[(j,h[4*v+j])for j in F if h[4*v+j]]
   inc=next((j for j,n in inside if n==1 and h[5*j]==1),None)if len(inside)==1 else None
   out=next((j for j,n in outside if n==1 and h[5*j]==1),None)if len(outside)==1 else None
   low=all(h[5*j]<=2 for j in F)
   passed=small and(source or sink)and low and(inc is not None or out is not None)
   tests.append(dict(original_index=i,extreme_object=p,deleted_object=v,extreme_corner=h[5*p],source=source,sink=sink,small_corner=small,
      deletion_objects=E,remaining_objects=F,incoming=[list(x)for x in inside],outgoing=[list(x)for x in outside],
      unique_trivial_incoming_source=inc,unique_trivial_outgoing_target=out,remaining_corners=[h[5*j]for j in F],semisimple_pair=low,predicate=passed))
   if not passed:continue
   for direction,extreme in [('source',source),('sink',sink)]:
    if not extreme:continue
    for comma,q in [('incoming',inc),('outgoing',out)]:
     if q is not None:witnesses.append(dict(theorem='CP2:A-singleton-deletion-block-cut',extreme_object=p,extreme_direction=direction,corner_order=h[5*p],
       deletion_objects=E,deleted_object=v,comma_direction=comma,trivial_neighbor=q,
       remaining_objects=F,remaining_matrix=[h[4*a+b]for a in F for b in F]))
 if witnesses:proved.append(dict(original_index=i,hom_matrix=h,witnesses=witnesses))
 else:remaining.append(i)
assert len(tests)==906*12
assert len(proved)+len(remaining)==906
newledger=O/'four18_residual_profiles_singleton_deletion_block.tsv'
with newledger.open('x')as f:f.write(''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining))
W=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
oldindices={int(p.name.split('_')[1].split('.')[0])for p in(W/'four18_v2_run001').glob('profile_*.complete.json')}
missing=[i for i in remaining if not any((W/d/f'profile_{i:04d}.complete.json').exists()for d in ['four18_v2_run001','four18_engine_v2_run001'])]
result=dict(status='EXACT_SINGLETON_DELETION_BLOCK_SUPPLEMENT_PENDING_FULL_INDEPENDENT_REVIEW',utc=datetime.now(timezone.utc).isoformat(),
 source=rec(Path(__file__).resolve()),proof=rec(R/'acyclic/notes/singleton_deletion_block_cut.tex'),
 dependencies=[rec(R/p)for p in ['sections/base_reductions.tex','sections/five18_scope_reductions.tex','converse/high_objects/local_lemmas.tex']],
 previous_scope=rec(previous),original_ledger=rec(L),previous_ledger=rec(prior),new_ledger=rec(newledger),
 canonical_profiles=61420,previous_proved_profiles=60514,previous_finite_profiles=906,new_proved_profiles=len(proved),
 proved_profiles=60514+len(proved),finite_profiles=len(remaining),tested_object_pairs=len(tests),
 proved_rows=proved,remaining_original_indices=remaining,checked_predicates=tests,
 old_selected=len(set(remaining)&oldindices),v2_selected=len(set(remaining)-oldindices),currently_missing_snapshot=missing,
 scope='Independent-of-composition arithmetic supplement only, pending hostile proof/scope review. Existing906ledger,finalizer,liveattempts and sources are untouched. No finite completion is asserted.')
p=O/'four18_singleton_deletion_block_supplement.json'
with p.open('x')as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps({k:result[k]for k in ['status','new_proved_profiles','finite_profiles','old_selected','v2_selected','currently_missing_snapshot']}))
print(json.dumps(dict(receipt=rec(p),proof=result['proof'],ledger=rec(newledger))))
