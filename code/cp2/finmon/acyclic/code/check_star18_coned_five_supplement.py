#!/usr/bin/env python3
"""No-import reconstruction of both leaf orders on every reviewed46 row."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'converse/scope18'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
original=HERE/'star18_residual_profiles_v2.tsv';old_path=HERE/'star18_small_leaf_supplement.json'
audit_path=ROOT/'outputs/star18_leaf15_root_independent.json';new_path=HERE/'star18_coned_five_supplement.json'
ledger=HERE/'star18_residual_profiles_coned_five.tsv';proof=HERE/'coned_p5_five_states.tex'
old=json.loads(old_path.read_text());audit=json.loads(audit_path.read_text());new=json.loads(new_path.read_text())
assert sha(original)=='a1a79ce5e51548ce80d18d5f70bf4f38a7a55c54f800c5f5afde5cbd4497c19f'
assert audit['status']=='PASS_ROOT_EVERY_STAR18_SMALL_LEAF_WITNESS_AND_RESIDUAL_BYTE'
assert audit['supplement']['sha256']==sha(old_path)
indices=audit['remaining_original_indices'];assert indices==old['remaining_original_indices']and len(indices)==len(set(indices))==46
rows=[list(map(int,line.split()))for line in original.read_text().splitlines()];assert len(rows)==61
proved=[];remaining=[];checks=[]
for i in indices:
 h=rows[i];assert len(h)==9 and sum(h)==18 and all(h[j]==0 for j in [3,5,6,7])
 center=h[0];witnesses=[]
 for leaf,other in [(1,2),(2,1)]:
  corner=h[4*leaf];stalk=h[leaf];other_corner=h[4*other];other_stalk=h[other]
  valid=(center<=8 and corner==1 and stalk==1 and other_corner<=5 and other_stalk<=5)
  checks.append({'original_index':i,'leaf_order':[leaf,other],'predicate':valid})
  if valid:witnesses.append({'lemma':'CP2:A-star-coned-five-leaf','trivial_leaf':leaf,'center':center,'trivial_stalk':stalk,'other_corner':other_corner,'other_stalk':other_stalk})
 if witnesses:proved.append({'original_index':i,'profile':[h[0],h[4],h[8],h[1],h[2]],'hom_matrix':h,'witnesses':witnesses})
 else:remaining.append(i)
assert [x['original_index']for x in proved]==[31,54]
assert proved==new['proved_rows']and remaining==new['remaining_original_indices']and len(remaining)==44
expected=''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining).encode();assert ledger.read_bytes()==expected
assert new['status']=='PASS_EXACT_TWO_STAR18_CONED_FIVE_PROOF_WITNESSES'
assert new['source_sha256']==sha(HERE/'star18_coned_five_supplement.py')
assert new['original_ledger_sha256']==sha(original)and new['previous_supplement_sha256']==sha(old_path)
assert new['previous_root_audit_sha256']==sha(audit_path)and new['new_ledger_sha256']==sha(ledger)
assert new['proof_sha256']==sha(proof)=='ea45756560b49b08e53b641346b356743734ecadfdd3a7bc70c3b8bb46e3ecfb'
assert (new['canonical_profiles'],new['previous_proved_profiles'],new['new_proved_profiles'],new['proved_profiles'],new['residual_profiles'])==(1204,1158,2,1160,44)
result={'status':'PASS_INDEPENDENT_EVERY_STAR18_CONED_FIVE_WITNESS_AND_RESIDUAL_BYTE',
 'utc':datetime.now(timezone.utc).isoformat(),'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
 'source':bind(Path(__file__)),'supplement':bind(new_path),'original_ledger':bind(original),'previous_supplement':bind(old_path),
 'previous_root_audit':bind(audit_path),'proof':bind(proof),'new_ledger':bind(ledger),'checked_leaf_orders':checks,
 'proved_rows':proved,'remaining_original_indices':remaining,'canonical_profiles':1204,'proved_profiles':1160,'residual_profiles':44,
 'scope':'All46 predecessor rows checked in both leaf orders, exact two witnesses and remaining44 ledger bytes independently reconstructed. This is an arithmetic/proof partition audit, not a finite composition exclusion.'}
p=ROOT/'acyclic/outputs/star18_coned_five_independent_audit.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'proved_indices':[31,54],'remaining':44,'sha256':sha(p)}))
