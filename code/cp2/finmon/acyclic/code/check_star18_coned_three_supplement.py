#!/usr/bin/env python3
"""Independently reconstruct all44 two-leaf tests and the exact42-row remainder."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'converse/scope18'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def bind(path):return {'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}
def checked(item):
 path=Path(item['path']);assert sha(path)==item['sha256']and path.stat().st_size==item['bytes'];return path
path=HERE/'star18_coned_three_supplement.json';data=json.loads(path.read_text())
assert data['status']=='PASS_EXACT_TWO_STAR18_UNIVERSAL_CONED_THREE_WITNESSES'
for key in ['source','original_ledger','previous_supplement','previous_independent_audit','proof','proof_independent_review','new_ledger']:checked(data[key])
old=json.loads(Path(data['previous_supplement']['path']).read_text())
audit=json.loads(Path(data['previous_independent_audit']['path']).read_text())
review=json.loads(Path(data['proof_independent_review']['path']).read_text())
assert old['status']=='PASS_EXACT_TWO_STAR18_CONED_FIVE_PROOF_WITNESSES'
assert audit['status']=='PASS_INDEPENDENT_EVERY_STAR18_CONED_FIVE_WITNESS_AND_RESIDUAL_BYTE'
assert review['status']=='PASS_FULL_HOSTILE_READ_CONED_THREE_UNIVERSAL_ALL_FOUR_STATEMENTS'
assert review['proof']['sha256']==data['proof']['sha256']
indices=audit['remaining_original_indices'];assert indices==old['remaining_original_indices']and len(indices)==len(set(indices))==44
ledger=Path(data['original_ledger']['path']);rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()]
assert len(rows)==61 and sha(ledger)=='a1a79ce5e51548ce80d18d5f70bf4f38a7a55c54f800c5f5afde5cbd4497c19f'
proved=[];remaining=[];checks=[]
for index in indices:
 h=rows[index];assert len(h)==9 and sum(h)==18 and all(h[i]==0 for i in [3,5,6,7])
 witnesses=[]
 for trivial,other in [(1,2),(2,1)]:
  predicate=h[4*trivial]==1 and h[trivial]==1 and 1<=h[other]<=3 and 1<=h[4*other]<=17
  checks.append({'original_index':index,'leaf_order':[trivial,other],'predicate':predicate})
  if predicate:
   witnesses.append({'lemma':'CP2:A-coned-three-leaf-bounds','trivial_leaf':trivial,'center':h[0],
    'trivial_stalk':h[trivial],'other_corner':h[4*other],'other_stalk':h[other],
    'conclusion':'actual_projective_plane_exclusion'})
 if witnesses:proved.append({'original_index':index,'profile':[h[0],h[4],h[8],h[1],h[2]],'hom_matrix':h,'witnesses':witnesses})
 else:remaining.append(index)
assert [row['original_index']for row in proved]==[36,56]
assert proved==data['proved_rows']and remaining==data['remaining_original_indices']and len(remaining)==42
assert set(remaining)|{36,56}==set(indices)and set(remaining).isdisjoint({36,56})
new_ledger=Path(data['new_ledger']['path'])
assert new_ledger.read_bytes()==''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining).encode()
assert (data['canonical_profiles'],data['previous_proved_profiles'],data['new_proved_profiles'],data['proved_profiles'],data['residual_profiles'])==(1204,1160,2,1162,42)
result={'status':'PASS_INDEPENDENT_ALL44_CONED_THREE_WITNESSES_AND_EXACT42_REMAINDER',
 'utc':datetime.now(timezone.utc).isoformat(),'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
 'source':bind(Path(__file__)),'supplement':bind(path),'original_ledger':bind(ledger),
 'previous_supplement':data['previous_supplement'],'previous_independent_audit':data['previous_independent_audit'],
 'proof':data['proof'],'full_proof_review':data['proof_independent_review'],'new_ledger':bind(new_ledger),
 'checked_leaf_orders':checks,'proved_rows':proved,'remaining_original_indices':remaining,
 'canonical_profiles':1204,'proved_profiles':1162,'residual_profiles':42,
 'scope':'Every44 predecessor row checked in both leaf orders with no center bound, exactly36/56 witnesses and42 residual bytes rebuilt without project imports. No finite census completion inferred.'}
out=ROOT/'acyclic/outputs/star18_coned_three_independent_audit.json'
with out.open('x')as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'proved_indices':[36,56],'remaining':42,'receipt_sha256':sha(out)}))
