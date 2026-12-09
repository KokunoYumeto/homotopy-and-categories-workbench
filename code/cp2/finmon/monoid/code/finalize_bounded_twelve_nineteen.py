#!/usr/bin/env python3
"""Freeze the exact two-row 3/32 -> 5/32 analytic budget update."""
from pathlib import Path
from datetime import datetime, timezone
import collections, copy, hashlib, json

ROOT=Path(__file__).resolve().parents[2]
CERT=ROOT/'monoid/certificates'
WORK=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT=WORK/'budget_snapshots'
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
previous=CERT/'two_object19_3_complete_snapshot.json'
assert ref(previous)['sha256']=='8e20197539a7c4b5975f40aa836077421076adcb0c99b920cdbbc6386cd6a756'
old=json.loads(previous.read_text())
assert old['complete_budget_count']==3 and old['pending_profile_count']==29 and len(old['profiles'])==91
initial=CERT/'two_object19_initial_inventory.json'
assert ref(initial)==old['initial_inventory']
start=json.loads(initial.read_text());assert start['pending_profile_count']==32
for r in old['complete_receipts']+old['closure_proofs']:assert ref(Path(r['path']))==r
root_review=ROOT/'outputs/bounded_twelve_acts_root_review.json'
assert ref(root_review)['sha256']=='01851a2bebe74b24ac95d18c818bedd7a4785ecbb5a58ab30290b0a7cf8fd6a0'
review=json.loads(root_review.read_text())
assert review['status']=='PASS_ROOT_FULL_BOUNDED_TWELVE_ACTS_PROOF'
assert review['full_mathematical_read'] is True
proof=ROOT/'monoid/sections_bounded_twelve_acts.tex'
assert ref(proof)==review['proof']
assert ref(proof)['sha256']=='a7273796c7f41cb4a52febf7d903889d6a3c42fa8a90fa569e6fa9557c973672'
for r in review['peers']:assert ref(Path(r['path']))==r
budgets=[[12,1,6],[12,2,5]]
assert review['new_excluded_budgets']==budgets
now=datetime.now(timezone.utc).isoformat()
analytic={'status':'PASS_TWO_COMPLETE_NINETEEN_BUDGETS_BY_BOUNDED_TWELVE_ACTS',
 'utc':now,'program':ref(Path(__file__)),'profiles':budgets,
 'proof':ref(proof),'root_review':ref(root_review),'peer_reviews':review['peers'],
 'proof_label':'CP2:A-nineteen-twelve-small-opposite',
 'comparison':'Actual exact opposite-corner orbit quotient, rational ring and boundedness equivalence; both order-two monoid algebras are semisimple.',
 'scope':'Whole stated budgets. This is an analytic proof join, not a new finite action enumeration.'}
analytic_path=OUT/'bounded_twelve_two_budgets_complete.json'
assert not analytic_path.exists()
analytic_path.write_text(json.dumps(analytic,indent=2)+'\n')
new=copy.deepcopy(old);changed=[]
for i,row in enumerate(new['profiles']):
 if row['profile'] in budgets:
  assert row['status']=='PENDING_SMALL_CORNER_ACTUAL_OR_RATIONAL'
  assert row['proof'] is None and row['finite_completion_receipt'] is None
  row['status']='PROVED_COMPLETE_ANALYTIC_BUDGET'
  row['proof']='CP2:A-nineteen-twelve-small-opposite'
  row['analytic_completion_receipt']=ref(analytic_path)
  changed.append(i)
assert changed==[70,71]
assert [i for i,(a,b) in enumerate(zip(old['profiles'],new['profiles'])) if a!=b]==changed
new['utc']=now;new['program']=ref(Path(__file__));new['previous_snapshot']=ref(previous)
new['complete_budget_count']=5;new['pending_profile_count']=27
new['complete_profiles']=old['complete_profiles']+budgets
new['pending_profiles']=[p for p in old['pending_profiles'] if p not in budgets]
assert len(new['pending_profiles'])==27
all_initial=set(map(tuple,start['pending_profiles']))
complete=set(map(tuple,new['complete_profiles']));pending=set(map(tuple,new['pending_profiles']))
assert len(complete)==5 and complete|pending==all_initial and not complete&pending
new['status_counts']=dict(collections.Counter(r['status'] for r in new['profiles']))
new['complete_receipts']=old['complete_receipts']+[ref(analytic_path)]
new['closure_proofs']=old['closure_proofs']+[ref(proof)]
new['changed_previous_row_indices']=changed;new['new_complete_join']=ref(analytic_path)
new['scope']='Exactly five of the32 initial nineteen-arrow two-object budgets are proved complete;27 remain pending. The new two-budget receipt is analytic and shared by rows70/71. Every historical snapshot and all other89 rows remain unchanged. The unrestricted proved lower bound remains19.'
physical=OUT/'two_object19_5_complete_snapshot.json'
logical=CERT/'two_object19_5_complete_snapshot.json'
assert not physical.exists() and not logical.exists() and not logical.is_symlink()
physical.write_text(json.dumps(new,indent=2)+'\n');logical.symlink_to(physical)
assert ref(previous)['sha256']=='8e20197539a7c4b5975f40aa836077421076adcb0c99b920cdbbc6386cd6a756'
assert ref(initial)==old['initial_inventory']
join={'status':'PASS_EXACT_TWO_ROW_THREE_TO_FIVE_NINETEEN_SNAPSHOT_JOIN',
 'utc':now,'program':ref(Path(__file__)),'initial_inventory':ref(initial),
 'previous_snapshot':ref(previous),'new_snapshot':ref(logical),
 'new_analytic_budget_join':ref(analytic_path),'new_proof':ref(proof),
 'root_review':ref(root_review),'peer_reviews':review['peers'],
 'changed_row_indices':changed,'unchanged_rows':89,'initial_residual_count':32,
 'complete_profiles':new['complete_profiles'],'pending_profiles':new['pending_profiles'],
 'scope':'No finite stream is inferred or newly completed; the two new rows are discharged by the adopted bounded-twelve theorem.'}
join_path=OUT/'bounded_twelve_snapshot_join.json';assert not join_path.exists()
join_path.write_text(json.dumps(join,indent=2)+'\n')
for p in (analytic_path,logical,join_path):print(json.dumps(ref(p)))
print(json.dumps({'complete':5,'pending':27,'changed_rows':changed}))
