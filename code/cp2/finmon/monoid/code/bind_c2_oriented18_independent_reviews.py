#!/usr/bin/env python3
"""Bind the finished C2 source join to the separate referee's literal audit."""
from pathlib import Path
import hashlib,json,datetime
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
checked={}
def rehash(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);actual=checked.setdefault(str(p),info(p))
   assert actual['sha256']==x['sha256'],str(p)
   if 'bytes' in x:assert actual['bytes']==x['bytes'],str(p)
  for v in x.values():rehash(v)
 elif isinstance(x,list):
  for v in x:rehash(v)
ownpath=OUT/'complete_scope_join_verified.json';own=read(ownpath)
refpath=ROOT/'converse/scope18/c2_complete_set_independent.json';ref=read(refpath)
reviewpath=ROOT/'converse/scope18/c2_oriented18_source_review.json';review=read(reviewpath)
assert own['status']=='PASS_COMPLETE_REQUIRED_C2_SOURCE18_SCOPE_AND_INPUT_JOIN'
assert ref['status']=='PASS_INDEPENDENT_ALL34_C2_SOURCE_PIECE_INPUT_EXIT_STREAM_JOIN'
assert review['status']=='PASS_FULL_C2_SOURCE_INPUT_ENGINE_RUNNER_AND_COMPLETE_PIECE_REVIEW'
for x in (own,ref,review):rehash(x)
left={x['path']:x['sha256'] for x in own['piece_receipts']}
right={x['receipt']['path']:x['receipt']['sha256'] for x in ref['independent_piece_join']}
assert left==right and len(left)==34
assert own['completed_source_pieces']==ref['required_eighteen_pieces']==34
for k in ['raw_actions','state_orbits','square_zero','positive_H3']:
 assert own['totals'][k]==ref[k],k
assert own['totals']['retained']==ref['literal_records']==8086
assert ref['unexcluded']==0 and ref['separate_seventeen_controls']==4
assert ref['distinct_current_file_bindings']==898
result={'status':'PASS_C2_SOURCE18_COMPLETE_JOIN_AND_INDEPENDENT_REFEREE_BINDINGS',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'own_complete_scope':info(ownpath),'independent_complete_scope':info(refpath),
 'full_source_review':info(reviewpath),'program':info(Path(__file__)),
 'rehash_bindings':len(checked),'matched_required_pieces':34,
 'totals':own['totals'],
 'scope':'Only the nontrivial-minimal-group source pieces of five jointly oriented eighteen-arrow budgets. Band-source portions remain separate.'}
(OUT/'complete_scope_independent_review_bindings.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'matched_required_pieces':34,'rehash_bindings':len(checked)}))
