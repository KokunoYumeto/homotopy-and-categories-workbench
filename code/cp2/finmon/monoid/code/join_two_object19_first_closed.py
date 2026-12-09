#!/usr/bin/env python3
"""Immutable first19-budget update: exactly9/3/7 closes;31 remain pending."""
from pathlib import Path
from collections import Counter
import copy,datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
initial_path=ROOT/'monoid/certificates/two_object19_initial_inventory.json'
initial_ref=info(initial_path);initial=json.loads(initial_path.read_text())
assert initial['status']=='PASS_EXACT_NINETEEN_CARDINALITY_INVENTORY_ONLY'
assert initial['pending_profile_count']==32 and len(initial['profiles'])==91
whole_path=ROOT/'monoid/certificates/nine_three_seven_complete.json';whole=json.loads(whole_path.read_text())
assert whole['status']=='PASS_COMPLETE_NINETEEN_NINE_THREE_SEVEN_SOURCE_AND_FINITE_JOIN'
assert whole['profile']==[9,3,7]and whole['total_positive_source_classes']==8046
rows=copy.deepcopy(initial['profiles']);changed=[]
for i,row in enumerate(rows):
    if row['profile']==[9,3,7]:
        assert row['profile']in initial['pending_profiles']
        row.update(status='PROVED_COMPLETE_SOURCE_AND_FINITE_JOIN',
                   proof='CP2:A-oriented-nineteen-nine-three-seven',
                   finite_completion_receipt=info(whole_path))
        changed.append(i)
assert len(changed)==1
for i,row in enumerate(rows):
    if i not in changed:assert row==initial['profiles'][i]
pending=[p for p in initial['pending_profiles']if p!=[9,3,7]]
assert len(pending)==31 and info(initial_path)==initial_ref
result={'status':'PASS_EXACT_PARTIAL_NINETEEN_BUDGET_JOIN','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'program':info(Path(__file__)),'initial_inventory':initial_ref,'initial_residual_budget_count':32,
    'complete_budget_count':1,'pending_profile_count':31,'complete_profiles':[[9,3,7]],
    'pending_profiles':pending,'profiles':rows,'status_counts':dict(Counter(x['status']for x in rows)),
    'complete_receipts':[info(whole_path)],'changed_original_row_indices':changed,
    'closure_proof':info(ROOT/'monoid/sections_oriented19_nine_three_seven.tex'),
    'unrestricted_proved_lower_bound':19,
    'scope':'Exactly one of the32 initial nineteen-arrow two-object budgets closes. The other31 and the separate object-count decisions remain pending. This is not a global19-arrow exclusion.'}
out=BASE/'two_object19_1_complete_snapshot.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
logical=ROOT/'monoid/certificates/two_object19_1_complete_snapshot.json';assert not logical.exists();logical.symlink_to(out)
print(json.dumps({'receipt':info(out),'complete':1,'pending':31}),flush=True)
