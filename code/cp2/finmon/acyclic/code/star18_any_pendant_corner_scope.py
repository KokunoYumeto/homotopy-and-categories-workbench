#!/usr/bin/env python3
"""Separate arbitrary-pendant-corner proof partition on the reviewed42 star rows."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic';HERE=ROOT/'converse/scope18'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
previous_path=HERE/'star18_coned_three_supplement.json'
audit_path=OWN/'outputs/star18_coned_three_independent_audit.json'
previous=json.loads(previous_path.read_text());audit=json.loads(audit_path.read_text())
assert previous['status']=='PASS_EXACT_TWO_STAR18_UNIVERSAL_CONED_THREE_WITNESSES'
assert audit['status']=='PASS_INDEPENDENT_ALL44_CONED_THREE_WITNESSES_AND_EXACT42_REMAINDER'
assert audit['supplement']['sha256']==sha(previous_path)
ledger=HERE/'star18_residual_profiles_v2.tsv'
assert sha(ledger)==previous['original_ledger']['sha256']==audit['original_ledger']['sha256']
rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()]
indices=previous['remaining_original_indices'];assert indices==audit['remaining_original_indices']and len(indices)==len(set(indices))==42
proved=[];remaining=[];checks=[]
for index in indices:
 h=rows[index];assert len(h)==9 and sum(h)==18 and all(h[i]==0 for i in [3,5,6,7])
 witnesses=[]
 for leaf in (1,2):
  valid=h[4*leaf]>1 and h[leaf]==1
  checks.append({'original_index':index,'pendant_leaf':leaf,'predicate':valid})
  if valid:
   smaller=h.copy();smaller[4*leaf]=1
   assert sum(smaller)==18-(h[4*leaf]-1)<=17
   witnesses.append({'theorem':'CP2:A-singleton-pendant-any-corner','pendant':leaf,'neighbor':0,
    'direction':'sink','corner_order':h[4*leaf],'smaller_hom_matrix':smaller,
    'arrows_removed':h[4*leaf]-1,'smaller_arrows':sum(smaller)})
 if witnesses:proved.append({'original_index':index,'profile':[h[0],h[4],h[8],h[1],h[2]],'hom_matrix':h,'witnesses':witnesses})
 else:remaining.append(index)
assert [row['original_index']for row in proved]==[51]
assert len(proved[0]['witnesses'])==2 and len(remaining)==41
new_ledger=OWN/'outputs/star18_residual_profiles_any_pendant.tsv'
with new_ledger.open('xb')as f:f.write(''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining).encode())
result={'status':'PASS_EXACT_STAR18_ARBITRARY_PENDANT_ONE_ROW_PARTITION','utc':datetime.now(timezone.utc).isoformat(),
 'source':bind(Path(__file__)),'original_ledger':bind(ledger),'previous_supplement':bind(previous_path),
 'previous_independent_audit':bind(audit_path),'proof':bind(OWN/'notes/singleton_pendant_any_corner.tex'),
 'retract_recognition_proof':bind(ROOT/'sections/singleton_pendant_retracts.tex'),
 'global17_proof':bind(ROOT/'sections/global_seventeen.tex'),
 'canonical_profiles':1204,'previous_proved_profiles':1162,'new_proved_profiles':1,'proved_profiles':1163,
 'residual_profiles':41,'checked_leaf_predicates':checks,'proved_rows':proved,'remaining_original_indices':remaining,
 'new_ledger':bind(new_ledger),'scope':'Separate theorem arithmetic supplement only; all predecessor42 files remain untouched and every retained41 finite profile still needs complete independent verification.'}
out=OWN/'outputs/star18_any_pendant_corner_scope.json'
with out.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'new_indices':[51],'remaining':41,'receipt_sha256':sha(out),'ledger_sha256':sha(new_ledger)}))
