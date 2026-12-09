#!/usr/bin/env python3
"""No-import reconstruction of all82 literal star10 scope predicates."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'converse/scope18'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def checked(item):
 p=Path(item['path']);assert sha(p)==item['sha256']and p.stat().st_size==item['bytes'];return p
path=HERE/'star18_five_center_four_supplement.json'
assert sha(path)=='eb67468df4a2f15684489149c5b7cc26eb315de05ebbda3675ab246688a06908'
data=json.loads(path.read_text());assert data['status']=='PASS_EXACT_STAR18_FIVE_CENTER_FOUR_STATE_PROFILE'
for name in ['source','original_ledger','previous_supplement','previous_independent_audit','proof','proof_independent_review','global17_dependency','new_ledger']:checked(data[name])
old=json.loads(Path(data['previous_supplement']['path']).read_text());audit=json.loads(Path(data['previous_independent_audit']['path']).read_text())
review=json.loads(Path(data['proof_independent_review']['path']).read_text())
assert old['status']=='PASS_EXACT_STAR18_ARBITRARY_PENDANT_ONE_ROW_PARTITION'
assert audit['status']=='PASS_INDEPENDENT_ARBITRARY_PENDANT_PROOF_AND_BOTH_LITERAL_SCOPES'
assert review['status']=='PASS_FULL_HOSTILE_MATHEMATICAL_REVIEW'and review['source']['sha256']==data['proof']['sha256']
indices=audit['star_remaining_original_indices'];assert indices==old['remaining_original_indices']and len(indices)==len(set(indices))==41
ledger=Path(data['original_ledger']['path']);rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()]
assert len(rows)==61 and sha(ledger)=='a1a79ce5e51548ce80d18d5f70bf4f38a7a55c54f800c5f5afde5cbd4497c19f'
checks=[];proved=[];remaining=[]
for index in indices:
 h=rows[index];matrix=[h[i:i+3]for i in(0,3,6)]
 assert len(h)==9 and sum(h)==18 and all(matrix[i][i]>=1 for i in range(3))
 assert [(i,j)for i in range(3)for j in range(3)if i!=j and matrix[i][j]]==[(0,1),(0,2)]
 witnesses=[]
 for coning,other in [(1,2),(2,1)]:
  predicate=(matrix[0][0]==5 and matrix[coning][coning]==matrix[0][coning]==1
             and 1<=matrix[other][other]<=7 and 1<=matrix[0][other]<=4)
  checks.append({'original_index':index,'leaf_order':[coning,other],'predicate':predicate})
  if predicate:
   witnesses.append({'theorem':'CP2:A-star-five-seven-four','center':matrix[0][0],
     'coning_leaf':coning,'coning_corner':matrix[coning][coning],'coning_stalk':matrix[0][coning],
     'other_corner':matrix[other][other],'other_stalk':matrix[0][other],
     'conclusion':'actual_projective_plane_exclusion'})
 if witnesses:proved.append({'original_index':index,'profile':[h[0],h[4],h[8],h[1],h[2]],'hom_matrix':h,'witnesses':witnesses})
 else:remaining.append(index)
assert len(checks)==82 and checks==data['checked_leaf_orders']
assert proved==data['proved_rows']and [x['original_index']for x in proved]==[10]
assert proved[0]['profile']==[5,1,7,1,4]
assert remaining==data['remaining_original_indices']and len(remaining)==40
assert set(remaining).isdisjoint({10})and set(remaining)|{10}==set(indices)
new_ledger=Path(data['new_ledger']['path'])
assert new_ledger.read_bytes()==''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining).encode()
assert sha(new_ledger)=='ca0843f84048f05be2b29afbe1b3eff4a550b6bcdda50bad8165c2077b444b73'
assert (data['canonical_profiles'],data['previous_proved_profiles'],data['new_proved_profiles'],data['proved_profiles'],data['residual_profiles'])==(1204,1163,1,1164,40)
out={'status':'PASS_INDEPENDENT_ALL41_FIVE_CENTER_FOUR_STATE_WITNESSES_AND_EXACT40_REMAINDER',
 'utc':datetime.now(timezone.utc).isoformat(),'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
 'source':info(Path(__file__)),'supplement':info(path),'original_ledger':info(ledger),
 'previous_supplement':data['previous_supplement'],'previous_independent_audit':data['previous_independent_audit'],
 'proof':data['proof'],'full_proof_review':data['proof_independent_review'],'global17_dependency':data['global17_dependency'],
 'checked_leaf_orders':checks,'proved_rows':proved,'remaining_original_indices':remaining,'new_ledger':info(new_ledger),
 'canonical_profiles':1204,'proved_profiles':1164,'residual_profiles':40,
 'scope':'All41 predecessor matrices checked at both leaves; exactly original10 and every witness field and40 residual byte independently reconstructed without project imports. Mathematical theorem is bound to the separate full hostile review, not claimed re-proved by this arithmetic audit. No finite census completion inferred.'}
dest=ROOT/'acyclic/outputs/star18_five_center_four_independent_audit.json'
with dest.open('x')as f:f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps({'status':out['status'],'receipt':info(dest)}))
