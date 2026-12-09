#!/usr/bin/env python3
"""Resume the unchanged V2 engine on exactly the still-required585 remainder.

Run only after the operator observed session49719 terminate with code130
following the explicitly requested interrupt. Record that literal observed
code and its tool chunk; no process outcome is inferred by this script.
Every existing attempt and receipt is left in place. The reviewed runner
uses fresh immutable invocation/check names and can recover a closed producer.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
B=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
O=B/'four18_v2_run001';N=B/'four18_engine_v2_run001'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'sha256':sha(p),'bytes':Path(p).stat().st_size}
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with p.open('x') as f:f.write(json.dumps(x,indent=2)+'\n')
def utc():return datetime.now(timezone.utc).isoformat()
p=argparse.ArgumentParser();p.add_argument('--finalizer',type=Path,required=True)
p.add_argument('--observed-session',type=int,required=True)
p.add_argument('--observed-exit',type=int,required=True)
p.add_argument('--review',type=Path,required=True)
a=p.parse_args();assert a.observed_session==49719 and a.observed_exit==130
runner=R/'code/run_four18_v2_bisets.py'
assert a.finalizer.resolve()==(R/'converse/scope18/check_four18_tree_binary_join.py').resolve()
assert sha(a.finalizer)=='a509d8da516d3254f9e50b42c2fa72b6a00da2e78e98c60510428ddae40a8685'
assert sha(runner)=='2fad75c518aa632af0634205ce4daea2aed7d650e4cf07920a52343385cf3834'
assert sha(N/'run_manifest.json')=='91f976ee5d446bdffa7d00b4fdaad8b16cdb701b1a9880d1ea0f238487934c69'
review=read(a.review);assert review['status'].startswith('PASS')
assert review['source']['sha256']==sha(Path(__file__))
scope_path=R/'acyclic/outputs/four18_tree_binary_supplement.json'
scope=read(scope_path)
assert scope['status']=='EXACT_TREE_BINARY_AND_PENDANT_CIRCLE_SUPPLEMENT_PENDING_FULL_INDEPENDENT_REVIEW'
for k in ['source','original_ledger','previous_scope','previous_ledger','proof','new_ledger']:
 d=scope[k];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']
for d in scope['dependencies']:
 assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']
root_path=R/'outputs/four18_tree_binary_root_review.json';root=read(root_path)
assert root['status']=='PASS_ROOT_FULL_TREE_BINARY_AND_CIRCLE_PROOFS_ALL5136_TESTS_EXACT585_REMAINDER'
assert root['supplement']['sha256']==sha(scope_path)
peer_path=R/'converse/scope18/four18_tree_binary_scope_independent.json'
assert sha(peer_path)=='94451044ee2e8e777246f1d3c1681b8a35905dd20707d77ff2177bf96cd00f56'
peer=read(peer_path)
assert peer['status']=='PASS_INDEPENDENT_ALL5136_TREE_BINARY_CIRCLE_TESTS_57_WITNESSES_EXACT585_REMAINDER'
assert peer['supplement']['sha256']==sha(scope_path)
assert (peer['finite_profiles'],peer['old_selected'],peer['v2_selected'])==(585,306,279)
for field in ['source','proof','supplement','producer_source','previous_scope','original_ledger','previous_ledger','new_ledger','prior_independent_scope']:
 d=peer[field];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']
for d in peer['dependencies']:
 assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']
assert (root['old_selected'],root['v2_selected'],root['finite_profiles'])==(306,279,585)
required=set(scope['remaining_original_indices']);assert len(required)==585
stop_path=R/'acyclic/outputs/four18_before_tree_binary_intentionally_stopped.json'
schedule_path=N/'tree_binary_selected_schedule.json'
assert not stop_path.exists() and not schedule_path.exists()
command=['python3',str(a.finalizer.resolve()),'--bindings-only']
z=subprocess.run(command,text=True,capture_output=True)
assert z.returncode==0,(z.returncode,z.stderr)
binding_result=json.loads(z.stdout)
assert binding_result.get('finite_profiles',binding_result.get('required_profiles'))==585
closed=[];oldclosed=[]
for base,target in [(O,oldclosed),(N,closed)]:
 for path in sorted(base.glob('profile_*.complete.json')):
  d=read(path)
  assert d['status']=='CHECKED_COMPLETE' and d['checker']['status']=='PASS'
  assert d['checker']['unexcluded_records']==d['generator']['surviving']==0
  assert d['manifest_sha256']==sha(base/'run_manifest.json')
  target.append({'index':d['index'],'receipt':info(path)})
oldindices={x['index'] for x in oldclosed};newindices={x['index'] for x in closed}
assert len(oldindices)==len(oldclosed)==1255 and len(newindices)==len(closed)
assert len(required&oldindices)==306 and len(required-oldindices)==279
rows=[list(map(int,line.split())) for line in Path(scope['original_ledger']['path']).read_text().splitlines()]
selected=sorted(required-oldindices-newindices,key=lambda i:(max(rows[i][::5]),i))
assert len(selected)==len(set(selected))
attempt_files=[]
for directory in sorted((N/'attempts').glob('profile_*_attempt_*')):
 index=int(directory.name.split('_')[1])
 if index not in newindices:
  attempt_files.extend(info(path) for path in sorted(directory.rglob('*')) if path.is_file())
stop={'status':'INTENTIONALLY_STOPPED_REDUNDANT_V2_SCHEDULE_AFTER_TREE_BINARY_PROOFS',
 'utc':utc(),'observed_session':a.observed_session,'observed_exit_code':a.observed_exit,'observed_tool_chunk':'e70308',
 'manifest':info(N/'run_manifest.json'),'original807_schedule':info(N/'selected_schedule.json'),'prior1235_schedule':info(N/'singleton_extreme_selected_schedule.json'),
 'prior906_schedule':info(N/'conical_block_selected_schedule.json'),'prior906_stop':info(R/'acyclic/outputs/four18_before_conical_block_intentionally_stopped.json'),
 'closed_receipts':closed,'closed_profile_count':len(closed),
 'all_unclosed_attempt_files_preserved':attempt_files,
 'scope':'Actual process interruption, not whole-run completion. Every original807 schedule byte, closed receipt, closed producer and incomplete attempt is retained unchanged.'}
write(stop_path,stop)
run=['python3',str(runner),'--workers','2','--indices',','.join(map(str,selected))]
schedule={'status':'EXACT_REMAINING585_GATE_FILTERED_V2_SCHEDULE','utc':utc(),
 'source':info(Path(__file__)),'source_review':info(a.review),
 'scope':info(scope_path),'root_scope_review':info(root_path),'independent_scope_review':info(peer_path),'stop':info(stop_path),
 'finalizer':info(a.finalizer),'finalizer_binding_command':command,
 'observed_finalizer_exit':z.returncode,'finalizer_binding_result':binding_result,
 'runner':info(runner),'manifest':info(N/'run_manifest.json'),
 'all_required_profiles':585,'required_original_profiles':306,'required_V2_profiles':279,
 'already_closed_required_V2_profiles':len(required&newindices-oldindices),
 'selected_profiles':len(selected),'indices':selected,'command':run,
 'scope_note':'The identical reviewed runner and manifest are reused with a smaller explicit invocation. No engine or per-profile finite checker changes. All older attempts are immutable.'}
write(schedule_path,schedule)
print(json.dumps({'status':schedule['status'],'selected_profiles':len(selected)}),flush=True)
if selected:
 result=subprocess.run(run)
 write(N/'tree_binary_selected_schedule_exit.json',{'observed_exit_code':result.returncode,'utc':utc(),'schedule':info(schedule_path)})
 raise SystemExit(result.returncode)
write(N/'tree_binary_selected_schedule_exit.json',{'observed_exit_code':0,'utc':utc(),'schedule':info(schedule_path),'note':'No unclosed required profiles remain; final full join is still required.'})
