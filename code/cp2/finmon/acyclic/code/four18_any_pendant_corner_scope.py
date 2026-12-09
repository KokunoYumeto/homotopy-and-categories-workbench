#!/usr/bin/env python3
"""Fresh literal pendant-corner partition after the independently checked1426 rows."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def bind(path):return {'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}
def checked(item):
 path=Path(item['path']);assert sha(path)==item['sha256']and path.stat().st_size==item['bytes'];return path
previous_path=ROOT/'outputs/four18_pendant_retract_supplement.json'
audit_path=OWN/'outputs/four18_pendant_retract_independent_audit.json'
previous=json.loads(previous_path.read_text());audit=json.loads(audit_path.read_text())
assert previous['status']=='PASS_EXACT_122_FOUR18_PENDANT_RETRACTION_WITNESSES'
assert audit['status']=='PASS_INDEPENDENT_ALL1548_PENDANT_PREDICATES_IMAGES_AND_EXACT1426_REMAINDER'
assert audit['supplement']['sha256']==sha(previous_path)
ledger=checked(previous['original_ledger']);checked(previous['new_ledger'])
assert audit['original_ledger']['sha256']==sha(ledger)
rows=[tuple(map(int,line.split()))for line in ledger.read_text().splitlines()]
indices=audit['remaining_original_indices'];assert indices==previous['remaining_original_indices']and len(indices)==len(set(indices))==1426
proved=[];remaining=[];counts=Counter();checks=[]
for index in indices:
 h=rows[index];assert len(h)==16 and sum(h)==18
 witnesses=[]
 for p in range(4):
  incident=[(i,j,h[4*i+j])for i in range(4)for j in range(4)if i!=j and p in (i,j)and h[4*i+j]]
  valid=h[5*p]>1 and len(incident)==1 and incident[0][2]==1
  checks.append([index,p,valid])
  if not valid:continue
  a,b,_=incident[0];source=(a==p);neighbor=b if source else a;direction='source'if source else'sink'
  smaller=list(h);smaller[5*p]=1
  assert sum(smaller)==18-(h[5*p]-1)<=17
  assert h[5*p]>=5,'Orders2--4 should already have been removed by the prior supplement'
  witnesses.append({'theorem':'CP2:A-singleton-pendant-any-corner','pendant':p,'neighbor':neighbor,
   'direction':direction,'corner_order':h[5*p],'object_map':[0,1,2,3],
   'smaller_hom_matrix':smaller,'arrows_removed':h[5*p]-1,'smaller_arrows':sum(smaller)})
  counts[direction+'_order'+str(h[5*p])]+=1
 if witnesses:proved.append({'original_index':index,'hom_matrix':list(h),'witnesses':witnesses})
 else:remaining.append(index)
assert set(remaining).isdisjoint(row['original_index']for row in proved)
assert set(remaining)|{row['original_index']for row in proved}==set(indices)
new_ledger=OWN/'outputs/four18_residual_profiles_any_pendant.tsv'
with new_ledger.open('xb')as stream:stream.write(''.join(' '.join(map(str,rows[i]))+'\n'for i in remaining).encode())
proof=OWN/'notes/singleton_pendant_any_corner.tex'
result={'status':'PASS_EXACT_NEW_ARBITRARY_PENDANT_CORNER_WITNESS_PARTITION',
 'utc':datetime.now(timezone.utc).isoformat(),'source':bind(Path(__file__)),'original_ledger':bind(ledger),
 'previous_supplement':bind(previous_path),'previous_independent_audit':bind(audit_path),
 'proof':bind(proof),'retract_recognition_proof':bind(ROOT/'sections/singleton_pendant_retracts.tex'),
 'global17_proof':bind(ROOT/'sections/global_seventeen.tex'),
 'canonical_profiles':61420,'previous_proved_profiles':59994,'new_proved_profiles':len(proved),
 'proved_profiles':59994+len(proved),'finite_profiles':len(remaining),
 'witness_counts':dict(counts),'checked_object_predicates':checks,'proved_rows':proved,
 'remaining_original_indices':remaining,'new_ledger':bind(new_ledger),
 'scope':'Fresh theorem-based arithmetic partition only. All frozen1426 and predecessor data remain unchanged; the remaining finite profiles still need their own complete certificates and independent joins.'}
out=OWN/'outputs/four18_any_pendant_corner_scope.json'
with out.open('x')as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','new_proved_profiles','proved_profiles','finite_profiles','witness_counts']}))
