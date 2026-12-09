#!/usr/bin/env python3
"""Preserve the two-budget snapshot and add exactly the eleven-three-five row."""
from pathlib import Path
from datetime import datetime,timezone
import collections,copy,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
CERT=ROOT/'monoid/certificates'
WORK=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
previous=CERT/'two_object19_2_complete_snapshot.json'
assert ref(previous)['sha256']=='63afa039fdc9849ae8945fdaf65f0d77ee79ea21890f9c9264ca73f824f62247'
old=json.loads(previous.read_text());assert old['complete_budget_count']==2 and old['pending_profile_count']==30
initial_path=CERT/'two_object19_initial_inventory.json'
assert ref(initial_path)==old['initial_inventory']
initial=json.loads(initial_path.read_text());assert initial['pending_profile_count']==32
for r in old['complete_receipts']+old['closure_proofs']:
 assert ref(Path(r['path']))==r
whole=WORK/'remaining_faithful_hull_square11/remaining_hulls_complete_mixed_field_join.json'
assert ref(whole)['sha256']=='a5d74fd6634d4c719d6bfbfb4ede85f0e75408c40b417c392d704f4e0f47ee57'
join=json.loads(whole.read_text());assert join['status']=='PASS_WHOLE_NINETEEN_ELEVEN_THREE_FIVE'
assert join['profile']==[11,3,5] and join['observed_zero_stage_exits']==36
assert join['totals']['F2zero']==21065 and join['totals']['Qzero']==76
assert join['higher_homology_adapter_executed'] is False
logical=CERT/'eleven_three_five_complete.json';assert not logical.exists() and not logical.is_symlink();logical.symlink_to(whole)
proof=ROOT/'monoid/sections_oriented19_eleven_three_five.tex'
assert ref(proof)['sha256']=='7b37844019caad7af46b3af9dd621139f7fd691e02cddccdd27d456826a9b1c7'
new=copy.deepcopy(old);changed=[]
for i,row in enumerate(new['profiles']):
 if row['profile']==[11,3,5]:
  assert row['status']=='PENDING_ORIENTED_COLLAGE' and row['finite_completion_receipt'] is None
  row['status']='PROVED_COMPLETE_SOURCE_AND_FINITE_JOIN'
  row['proof']='CP2:A-oriented-nineteen-eleven-three-five'
  row['finite_completion_receipt']=ref(logical);changed.append(i)
assert changed==[65]
assert [i for i,(a,b) in enumerate(zip(old['profiles'],new['profiles'])) if a!=b]==[65]
new['utc']=datetime.now(timezone.utc).isoformat();new['program']=ref(Path(__file__))
new['previous_snapshot']=ref(previous);new['complete_budget_count']=3;new['pending_profile_count']=29
new['complete_profiles']=old['complete_profiles']+[[11,3,5]]
new['pending_profiles']=[p for p in old['pending_profiles'] if p!=[11,3,5]]
assert len(new['pending_profiles'])==29
initial_pending={tuple(p) for p in initial['pending_profiles']}
assert set(map(tuple,new['complete_profiles']))|set(map(tuple,new['pending_profiles']))==initial_pending
assert not set(map(tuple,new['complete_profiles']))&set(map(tuple,new['pending_profiles']))
new['status_counts']=dict(collections.Counter(r['status'] for r in new['profiles']))
new['complete_receipts']=old['complete_receipts']+[ref(logical)]
new['changed_previous_row_indices']=changed;new['closure_proofs']=old['closure_proofs']+[ref(proof)]
new['new_complete_join']=ref(whole)
new['scope']='Exactly three of the32 initial nineteen-arrow two-object budgets close. The other29 remain pending. The global proved lower bound remains19; this is not a global nineteen-arrow exclusion.'
outdir=WORK/'budget_snapshots';outdir.mkdir(exist_ok=True)
physical=outdir/'two_object19_3_complete_snapshot.json';assert not physical.exists()
physical.write_text(json.dumps(new,indent=2)+'\n')
snapshot=CERT/'two_object19_3_complete_snapshot.json';assert not snapshot.exists() and not snapshot.is_symlink();snapshot.symlink_to(physical)
assert ref(previous)['sha256']=='63afa039fdc9849ae8945fdaf65f0d77ee79ea21890f9c9264ca73f824f62247'
assert ref(initial_path)==old['initial_inventory']
receipt={'status':'PASS_EXACT_SINGLE_ROW_TWO_TO_THREE_NINETEEN_SNAPSHOT_JOIN',
 'utc':new['utc'],'program':ref(Path(__file__)),'initial_inventory':ref(initial_path),
 'previous_snapshot':ref(previous),'new_snapshot':ref(snapshot),'new_whole_budget':ref(logical),
 'new_proof':ref(proof),'changed_row_indices':[65],'unchanged_rows':90,
 'initial_residual_count':32,'complete_profiles':new['complete_profiles'],'pending_profiles':new['pending_profiles'],
 'scope':'Both historical snapshots and the original91-row inventory remain byte-identical. No other budget changes status.'}
scope=outdir/'eleven_three_five_snapshot_join.json';assert not scope.exists();scope.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(ref(snapshot)));print(json.dumps(ref(scope)));print(json.dumps({'complete':3,'pending':29,'changed':[65]}),flush=True)
