#!/usr/bin/env python3
"""Independent orientation, witness, complement and live-ledger join."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
HERE=ROOT/'converse/scope19';OUT=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs/five_middle_scope_independent_review.json')
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def bind(r):assert ref(r['path'])==r
sp=HERE/'linear19_five_middle_supplement.json';s=json.loads(sp.read_text())
assert s['status']=='PASS_EXACT_FIVE_MIDDLE_NINETEEN_SUPPLEMENT'
for k in ('program','proof','literal_data','previous_scope','previous_ledger','capacity_partition','new_ledger','unchanged_numerical_ledger'):bind(s[k])
pr=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs/three_state_five_middle_independent_review.json')
p=json.loads(pr.read_text());assert p['status']=='PASS_FULL_THREE_STATE_FIVE_MIDDLE_PROOF_AND_LITERAL_REVIEW'
assert p['proof']==s['proof'] and p['literal_data']==s['literal_data']
old=json.loads(Path(s['previous_scope']['path']).read_text())
lines=Path(s['previous_ledger']['path']).read_bytes().splitlines(keepends=True)
assert len(lines)==len(old['remaining_original_indices'])==632
tested=[];proved=[];keep=[];indices=[]
for i,(original,line)in enumerate(zip(old['remaining_original_indices'],lines)):
 h=list(map(int,line.split()));assert len(h)==9 and sum(h)==19 and h[3]==h[6]==h[7]==0
 witnesses=[]
 for op,objects in ((False,(0,1,2)),(True,(2,1,0))):
  a,b,c=[h[4*j]for j in objects];x,y=(h[5],h[1])if op else(h[1],h[5]);z=h[2]
  profile=[a,b,c,x,y,z]
  hit=(a==1 and c==1 and 1<=b<=5 and z==1 and 1<=x<=3)
  tested.append({'previous_index':i,'original_index':original,'opposite':op,'profile':profile,'matches':hit})
  if hit:witnesses.append({'opposite':op,'profile':profile,'proof':'CP2:A-five-middle-three-stalk-singleton-long'})
 if witnesses:proved.append({'previous_index':i,'original_index':original,'hom_matrix':h,'witnesses':witnesses})
 else:keep.append(line);indices.append(original)
assert tested==s['tested_orientation_predicates'] and proved==s['proved_rows']
assert [p['original_index']for p in proved]==[137]
assert indices==s['remaining_original_indices'] and len(indices)==631
assert b''.join(keep)==Path(s['new_ledger']['path']).read_bytes()
cap=json.loads(Path(s['capacity_partition']['path']).read_text())
part=next(x for x in cap['parts']if x['support']=='linear')
eng=set(part['engine_original_indices']);large=set(part['large_original_indices'])
assert len(eng)==617 and len(large)==14 and not eng&large and set(indices)==eng|large
assert not s['remaining_small_corner_capacity_original_indices']
assert part['large_original_indices']==s['remaining_large_corner_original_indices']
assert s['canonical_full_linear_profiles']==4368 and s['proved_profiles_total']==4368-631
r={'status':'PASS_EXACT_FIVE_MIDDLE_NINETEEN_SCOPE_INDEPENDENT_REVIEW','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source':ref(Path(__file__)),'supplement':ref(sp),'full_proof_review':ref(pr),
 'proof':s['proof'],'literal_data':s['literal_data'],'previous_scope':s['previous_scope'],'original_ledger':s['previous_ledger'],'new_ledger':s['new_ledger'],
 'capacity_partition':s['capacity_partition'],'unchanged_numerical_ledger':s['unchanged_numerical_ledger'],
 'orientation_predicates':len(tested),'proved_rows':proved,'remaining_original_indices':indices,
 'remaining_profiles':631,'engine_profiles':617,'large_corner_profiles':14,
 'scope':'Only original137 is newly proved. Exact631 complement is the disjoint union of the unchanged617 live-engine profiles and14 large-corner profiles. No finite completion or engine transition is claimed.'}
assert not OUT.exists();OUT.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(ref(OUT)),flush=True)
