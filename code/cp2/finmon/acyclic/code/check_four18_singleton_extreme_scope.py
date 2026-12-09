#!/usr/bin/env python3
"""Independent all-source/all-sink singleton-crossing scan on the1426 remainder."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
old_path=ROOT/'outputs/four18_pendant_retract_supplement.json'
old_audit_path=OWN/'outputs/four18_pendant_retract_independent_audit.json'
old=json.loads(old_path.read_text());audit=json.loads(old_audit_path.read_text())
assert old['status']=='PASS_EXACT_122_FOUR18_PENDANT_RETRACTION_WITNESSES'
assert audit['status']=='PASS_INDEPENDENT_ALL1548_PENDANT_PREDICATES_IMAGES_AND_EXACT1426_REMAINDER'
assert audit['supplement']['sha256']==sha(old_path)
ledger=Path(old['original_ledger']['path']);assert sha(ledger)==old['original_ledger']['sha256']==audit['original_ledger']['sha256']
rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()]
indices=old['remaining_original_indices'];assert indices==audit['remaining_original_indices']and len(indices)==len(set(indices))==1426
proof=ROOT/'converse/scope18/trivial_extreme_corner_retract.tex'
assert 'CP2:A-trivial-extreme-corner-retract'in proof.read_text()
proved=[];remaining=[];checks=[];counts=Counter()
for index in indices:
 h=rows[index];assert len(h)==16 and sum(h)==18 and all(h[5*p]>0 for p in range(4))
 witnesses=[]
 for p in range(4):
  incoming=[(q,h[4*q+p])for q in range(4)if q!=p and h[4*q+p]]
  outgoing=[(q,h[4*p+q])for q in range(4)if q!=p and h[4*p+q]]
  source=h[5*p]>1 and not incoming and bool(outgoing)and all(size==1 for _,size in outgoing)
  sink=h[5*p]>1 and not outgoing and bool(incoming)and all(size==1 for _,size in incoming)
  assert not(source and sink)
  checks.append({'original_index':index,'object':p,'incoming':incoming,'outgoing':outgoing,
                 'corner_order':h[5*p],'source_predicate':source,'sink_predicate':sink})
  if not(source or sink):continue
  smaller=h.copy();smaller[5*p]=1;direction='source'if source else'sink'
  assert sum(smaller)==19-h[5*p]<=17
  witnesses.append({'theorem':'CP2:A-trivial-extreme-corner-retract','object':p,'direction':direction,
   'corner_order':h[5*p],'crossing_neighbors':[q for q,_ in outgoing if source]+[q for q,_ in incoming if sink],
   'smaller_hom_matrix':smaller,'arrows_removed':h[5*p]-1,'smaller_arrows':sum(smaller)})
  counts[direction+'_order'+str(h[5*p])]+=1
 if witnesses:proved.append({'original_index':index,'hom_matrix':h,'witnesses':witnesses})
 else:remaining.append(index)
assert len(proved)==191 and len(remaining)==1235
assert {row['original_index']for row in proved}.isdisjoint(remaining)
assert {row['original_index']for row in proved}|set(remaining)==set(indices)
new_ledger=OWN/'outputs/four18_residual_profiles_singleton_extreme.tsv'
with new_ledger.open('xb')as f:f.write(''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining).encode())
result={'status':'PASS_INDEPENDENT_ALL1426_SINGLETON_EXTREME_PREDICATES_AND_EXACT1235_REMAINDER',
 'utc':datetime.now(timezone.utc).isoformat(),'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
 'source':bind(Path(__file__)),'original_ledger':bind(ledger),'previous_supplement':bind(old_path),
 'previous_independent_audit':bind(old_audit_path),'proof':bind(proof),
 'trivial_cut_H2_dependency':bind(ROOT/'converse/scope18/linear18_large_corners.tex'),
 'global17_dependency':bind(ROOT/'sections/global_seventeen.tex'),
 'canonical_profiles':61420,'previous_proved_profiles':59994,'new_proved_profiles':191,
 'proved_profiles':60185,'finite_profiles':1235,'witness_counts':dict(counts),
 'checked_object_predicates':checks,'proved_rows':proved,'remaining_original_indices':remaining,'new_ledger':bind(new_ledger),
 'scope':'Full independent no-import source/sink predicate, smaller-category/count and residual-byte reconstruction. This is a theorem partition, not completion of any finite census.'}
out=OWN/'outputs/four18_singleton_extreme_independent_audit.json'
with out.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'new_proved_profiles':191,'finite_profiles':1235,
 'witness_counts':dict(counts),'receipt_sha256':sha(out),'ledger_sha256':sha(new_ledger)}))
