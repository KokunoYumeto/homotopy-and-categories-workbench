#!/usr/bin/env python3
"""Independently bind the stopped original linear18 work to its exact complement."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'converse/scope18'
WORK=Path('/workspace/library-files/FINMON_CP2_work/linear18')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def check(x):assert sha(Path(x['path']))==x['sha256']
stop_path=HERE/'linear18_original_intentionally_stopped.json';stop=json.loads(stop_path.read_text())
sched_path=WORK/'v2/production_001/selected_schedule.json';sched=json.loads(sched_path.read_text())
assert stop['status']=='INTENTIONALLY_STOPPED_OBSERVED_EXIT_130'
assert stop['observed_tool_session']==19643 and stop['observed_exit_code']==130
assert sched['status']=='FROZEN_EXACT_UNFINISHED_LINEAR18_V2_SCHEDULE'
check(sched['stop_receipt']);assert Path(sched['stop_receipt']['path']).resolve()==stop_path
for key in ['source','manifest','runner','ledger','impact_accounting_only']:check(sched[key])
for item in sched['reviews']:check(item)
for key in ['source','original_manifest','new_manifest','ledger']:check(stop[key])
assert stop['source']==sched['source']
rows=[list(map(int,x.split()))for x in Path(sched['ledger']['path']).read_text().splitlines()]
assert len(rows)==373
old=set();weighted=records=0
for item in stop['closed_profiles']:
 i=item['index'];assert 0<=i<373 and i not in old;old.add(i)
 check(item['receipt']);check(item['certificate'])
 receipt_path=Path(item['receipt']['path']);assert receipt_path.name==f'profile_{i:04d}.complete.json'
 r=json.loads(receipt_path.read_text());assert r['status']=='CHECKED_COMPLETE'and r['index']==i and r['profile_matrix']==rows[i]
 assert r['profile_input_sha256']==sched['ledger']['sha256']
 assert r['frozen_manifest_sha256']==stop['original_manifest']['sha256']
 assert r['checker']['status']=='PASS'and r['checker']['unexcluded_records']==0
 assert r['certificate_gzip_sha256']==item['certificate']['sha256']
 assert item['weighted_tables']==r['generator']['corner_representative_tables']
 assert item['literal_records']==r['checker']['records']
 weighted+=item['weighted_tables'];records+=item['literal_records']
new=sched['selected_indices'];assert len(new)==len(set(new))
assert set(new)==set(range(373))-old
assert sched['selected_count']==len(new)and sched['original_closed_indices']==sorted(old)
assert stop['new_required_indices']==new and stop['closed_profile_count']==len(old)
assert stop['closed_weighted_tables']==weighted and stop['closed_literal_records']==records
for item in stop['preserved_unchecked_closed_streams']+stop['preserved_partial_streams']:check(item)
impact=json.loads(Path(sched['impact_accounting_only']['path']).read_text())
assert impact['status']=='PASS_EXACT_CORNER_CHOICE_IMPACT_ONLY_NO_COMPOSITION_SEARCH'
impact_rows={r['index']:r for r in impact['profiles']}
assert set(impact_rows)==set(range(373))
assert all(impact_rows[i]['profile_matrix']==rows[i]for i in range(373))
assert new==sorted(set(range(373))-old,key=lambda i:(impact_rows[i]['remaining']!=0,max(rows[i][::4]),max(rows[i][1],rows[i][2],rows[i][5]),i))
result={'status':'PASS_INDEPENDENT_LINEAR18_STOP_AND_EXACT_REMAINDER_SCHEDULE',
 'utc':datetime.now(timezone.utc).isoformat(),'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
 'source':bind(HERE/'freeze_linear18_v2_switch.py'),'stop':bind(stop_path),'schedule':bind(sched_path),
 'checker_source':bind(Path(__file__)),'old_closed':len(old),'new_required':len(new),'all_profiles':373,
 'old_weighted_tables':weighted,'old_literal_records':records,
 'findings':['Full source read PASS; only CHECKED_COMPLETE original receipts enter the reuse set. Exact positive index, literal matrix, ledger and manifest bindings hold.',
             'The new schedule is the exact disjoint complement. The impact scout affects sorting only and cannot omit an index. Every original unchecked closed stream and partial stream is separately preserved.',
             'The observed stop exit130 is an explicit recorded tool observation. This audit does not turn any unfinished or unchecked stream into an exclusion; full original/new stream and scope joins remain separate obligations.']}
p=ROOT/'acyclic/outputs/linear18_switch_independent_audit.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'old_closed':len(old),'new_required':len(new),'sha256':sha(p)}))
