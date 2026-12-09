#!/usr/bin/env python3
"""Join the proper51 and actual50 branches; do not close other band shapes."""
from pathlib import Path
from datetime import datetime,timezone
import collections,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
PEER=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
verified={}
def ref(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p;h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);p=p if p.is_absolute() else ROOT/p;k=str(p)
   if k not in verified:verified[k]=ref(p)
   assert verified[k]['sha256']==x['sha256'],k
   if 'bytes' in x:assert verified[k]['bytes']==x['bytes'],k
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
def load(p,sha):
 r=ref(p);assert r['sha256']==sha,(p,r);d=json.loads(Path(r['path']).read_text());verify(d);return r,d

inputs_ref,inputs=load(BASE/'inputs_verified.json','83f413b06f9d09ba0e0bba3c18bd1307675839a373c62519f35f7e35aec0bdfa')
split_ref,split=load(BASE/'split_branches/split_and_derivations_verified.json','29249db26bf780696e8ae03553e1b7153c3f156f1f16077cf00aedc2ef530bff')
proper_ref,proper=load(BASE/'split_branches/proper51_complete_mixed_field_join.json','933878b3ec612144ab4397258d50032d0824b3e97c403c71e3ec729785c46398')
actual_ref,actual=load(BASE/'split_branches/actual_unpruned_reviewed_frontier1/complete_verified.json','6b75383a576be64ea3f77adda8ca8564383d7d72c82342d5b90bd2a150ed7bdc')
adapter_ref,adapter=load(PEER/'hull_h3_adapter/actual_S5_001/complete_verified.json','e6e8a3bed9d3d48e2b0b23ea8ca4dceecb62a63e4f5ae54411db6aaf380f7c04')

families=inputs['source_families'];assert [(f['order'],f['source_classes']) for f in families]==[(7,1),(8,5),(9,16),(10,29),(11,50)]
indices=[]
for family in families:
 lines=Path(family['sources']['path']).read_bytes().splitlines(keepends=True)
 assert len(lines)==family['source_classes']==len(family['local_to_hull'])
 for i,(line,item) in enumerate(zip(lines,family['local_to_hull'])):
  assert item['local_index']==i and hashlib.sha256(line).hexdigest()==item['line_sha256']
  z=line.decode().rstrip('\n').split('\t');assert list(map(int,z[:4]))==[i,family['order'],3,2]
  indices.append(item['hull_index'])
assert indices==list(range(101))
assert split['proper_image']['source_classes']==51 and split['equal_order']['source_classes']==50
assert split['proper_image']['source_families']==families[:4]
assert proper['status']=='PASS_COMPLETE51_PROPER_ACTOR_IMAGES_FOR_ORIGINAL_ELEVEN_THREE_FIVE'
assert proper['totals']=={'retained':17365,'literal_F2_square_zero':17159,'unconditional_Q_projective_row':206}
assert [p['profile'] for p in proper['profiles']]==[[m,3,s] for m in range(7,11) for s in range(2,6)]

assert actual['status']=='COMPLETE_EQUAL_ORDER_ELEVEN_UNPRUNED_S5_SQUARE_SCOPE' and len(actual['pieces'])==1
piece=actual['pieces'][0];assert piece['profile']==[11,3,5] and piece['source_family']==families[-1]
assert all(piece['executions'][k]['observed_exit_code']==0 for k in ('producer','scope','literal','link'))
p=piece['producer'];s=piece['scope'];lit=piece['literal'];link=piece['stream_join']
assert p['analytic_scope_gates']==s['analytic_scope_gates']=={}
for k in ('right_action_state_orbits','biset_state_orbits','square_zero','unexcluded','proper_biset_retracts','positive_H3','wrong_H1','wrong_H2'):
 assert p[k]==s[k],k
assert (p['right_action_state_orbits'],p['biset_state_orbits'],p['retained'],p['square_zero'],p['unexcluded'])==(33070,84032,25730,25255,475)
assert p['proper_biset_retracts']==p['positive_H3']==0
assert lit['status']==link['status']=='PASS' and lit['records']==link['retained_literal_categories_matched']==25730
assert lit['square_zero']==25255 and lit['unexcluded_records']==475

assert adapter['status']=='PASS_EXACT_H3_SUBSET_AND_LITERAL_RECORD_PARTITION'
assert adapter['closed_receipt']==actual_ref and adapter['profile']==[11,3,5]
assert adapter['counts']=={'square_zero_original':25255,'selected_original':475,'unexcluded_original':0}
assert adapter['remaining_unexcluded_records']==0 and adapter['original_retained_records']==25730
assert adapter['independent_H3_execution']['observed_exit_code']==0
h3=adapter['independent_H3_result'];assert h3['status']=='PASS' and h3['records']==h3['positive_H3']==475 and h3['unexcluded_records']==0

# Reconstruct the exact original-to-substream partition independently of the
# adapter's status field.  Only the reason column may change in selected_H3.
original=Path(link['inputs']['certificates']['path'])
streams={k:gzip.open(v['path'],'rt',newline='') for k,v in adapter['streams'].items()}
with gzip.open(original,'rt',newline='') as original_file,gzip.open(adapter['partition_ledger']['path'],'rt') as ledger:
 header=next(original_file);names=header.rstrip('\n').split('\t');reason_index=names.index('reason')
 for f in streams.values():assert next(f)==header
 counts=collections.Counter();digest=hashlib.sha256();digest.update(header.encode())
 for i,line in enumerate(original_file):
  digest.update(line.encode());row=line.rstrip('\n').split('\t');entry=json.loads(next(ledger))
  assert entry['record_index']==i and entry['physical_line']==i+2
  assert entry['original_line_sha256']==hashlib.sha256(line.encode()).hexdigest()
  reason=int(row[reason_index]);assert entry['original_reason']==reason
  if reason==2:
   assert entry['classification']=='square_zero_original' and next(streams['square_zero_original'])==line
   counts['square_zero']+=1
  else:
   assert reason==4 and entry['classification']=='selected_original' and next(streams['selected_original'])==line
   changed=row[:];changed[reason_index]='3';assert next(streams['selected_H3'])=='\t'.join(changed)+'\n'
   counts['positive_H3']+=1
 assert next(ledger,None) is None and all(next(f,None) is None for f in streams.values())
 assert counts=={'square_zero':25255,'positive_H3':475}
 assert digest.hexdigest()==adapter['original_uncompressed_sha256']
for f in streams.values():f.close()

review_specs=[
 ('outputs/three_by_two_hulls11_root_review.json','5d676be14ef56fea417628714e868ff46c6eb11dd07237f0ff6a541ba10b4f72'),
 ('outputs/eleven_proper_complete_root_review.json','696c94223c06c167ff3306af721ba0b29867285f14cd158e11362e78943b2b43'),
 ('outputs/eleven_actual_unpruned_runner_root_review.json','d97395ffc4d6470189cc649095c8c6cdeff7d3ad2184b69e0e92b7bb43628b14'),
 ('outputs/faithful_h3_adapter_root_review.json','9bb330fd7af1c34e62561a956d5ec491b651d02662e7175ca65ec4d00517ad92'),
 (PEER/'proper51_mixed_field_independent_001.json','bb5021477d3fa7fd6e019bb61b3187362efcff51c780aa3a62dd73053d6093ff')]
reviews=[]
for path,sha in review_specs:
 r=ref(path);assert r['sha256']==sha;reviews.append(r)
proofs=[ref(ROOT/'monoid'/f) for f in ('sections_eleven_faithful_image_split.tex','sections_eleven_proper_images_complete.tex','sections_band_quotient_integral_low_degree.tex','sections_faithful_hull_fixed_states.tex','sections_eleven_three_by_two_complete.tex')]
result={'status':'PASS_COMPLETE_MINIMAL_THREE_BY_TWO_FAMILY_IN_ELEVEN_THREE_FIVE',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),'inputs':inputs_ref,'split':split_ref,
 'proper_image_complete':proper_ref,'equal_order_complete_scope':actual_ref,'equal_order_H3_partition':adapter_ref,
 'proofs':proofs,'completed_reviews':reviews,'verified_files':list(verified.values()),
 'faithful_source_counts':{'proper':51,'equal_order':50,'total':101},
 'proper_counts':proper['totals'],'equal_order_counts':dict(counts),
 'scope':'Only the minimal3x2-band source family of original(11,3,5) is excluded. Proper images use all states1..5 and no target H3/boundedness/retract gate; equal-order50 images are actual five-state isomorphisms and permit independently checked positive H3. Other minimal-ideal shapes and the whole budget remain separate.'}
out=BASE/'split_branches/eleven_three_by_two_complete.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)),flush=True)
