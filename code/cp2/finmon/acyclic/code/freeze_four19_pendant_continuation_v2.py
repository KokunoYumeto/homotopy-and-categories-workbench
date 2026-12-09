#!/usr/bin/env python3
"""Freeze a proof-reduced continuation after an actually observed V2 exit.

This program sends no signal and starts no child. It preserves every byte,
holds the existing run lock, independently rechecks every newly closed
profile stream, and writes an exact remaining-index schedule. The unchanged
reviewed runner later creates a fresh invocation in the same run directory.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,fcntl,gzip,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
RUN=BASE/'scope19/engine_v2/objects4_production_001'
RUNNER=BASE/'code/run_multiobject19_extreme_v2.py'
PRIOR=ROOT/'acyclic/outputs/four19_v2_selected_schedule.json'
SUPPLEMENT=ROOT/'acyclic/outputs/pendant_arbitrary_stalk_nineteen_scope.json'
PROOF_REVIEW=ROOT/'outputs/pendant_arbitrary_stalk_root_review.json'
PEER=ROOT/'converse/scope19/pendant_arbitrary_stalk_scope_independent_review.json'
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
def ref(p):
 p=Path(p);h=hashlib.sha256();size=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 return {'path':str(p),'bytes':size,'sha256':h.hexdigest()}
def verify(r):
 actual=ref(r['path']);assert actual['sha256']==r['sha256']
 if 'bytes'in r:assert actual['bytes']==r['bytes']
 return Path(r['path'])
def refs(x):
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:yield x
  else:
   for v in x.values():yield from refs(v)
 elif isinstance(x,list):
  for v in x:yield from refs(v)
def read(p):return json.loads(Path(p).read_text())
def write(p,value):
 with p.open('x')as f:json.dump(value,f,indent=2);f.write('\n')
def footer(p):
 line=p.read_text().splitlines()[-1];assert line.startswith('COMPLETE_PROFILE_RANGE ')
 d={}
 for field in line.split()[1:]:
  k,v=field.split('=');assert k not in d and v.isdecimal();d[k]=int(v)
 return d
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--observation',type=Path,required=True);ap.add_argument('--review',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 review=read(a.review);assert a.review.is_relative_to(ROOT/'outputs') and review['status'].startswith('PASS')
 assert review['switch_source']==ref(__file__) and review['runner_source']==ref(RUNNER)
 assert review['proof_review']==ref(PROOF_REVIEW)
 obs=read(a.observation)
 assert obs['status'] in ('OBSERVED_FOUR19_V2_STOPPED_EXIT','OBSERVED_FOUR19_V2_TOOL_EXIT_WITHOUT_HANDLER_SUMMARY')
 assert obs['session_id']==33236 and obs['requested_signal'] in (2,15)
 assert obs['exit_code']==128+obs['requested_signal'] and isinstance(obs['tool_chunk'],str) and obs['tool_chunk']
 assert obs['runner_source']==ref(RUNNER)
 a.out.mkdir(parents=True,exist_ok=False)
 lock=(RUN/'active.lock').open('a');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 prior=read(PRIOR);assert prior['status']=='PASS_EXACT_FOUR19_V1_CLOSED_PLUS_V2_REMAINDER_NO_SUMMARY_SWITCH'
 assert ref(PRIOR)['sha256']=='1a547f7857868a463f77a507197f4dc92491145bf27c2c0708b40816ea89aceb'
 assert len(prior['old_complete_indices'])==prior['old_complete_count']==797
 assert len(prior['selected_indices'])==prior['remaining_count']==2875
 old=set(prior['old_complete_indices']);selected=set(prior['selected_indices'])
 assert not old&selected and old|selected==set(range(3672))
 manifest_path=RUN/'run_manifest.json';manifest_ref=ref(manifest_path);manifest=read(manifest_path)
 assert manifest_ref==prior['new_manifest'] and obs['manifest']==manifest_ref
 assert manifest['status']=='FROZEN_MULTI19_EXTREME_V2_ACYCLIC_RUN_SCOPE'
 assert (manifest['objects'],manifest['arrows'],manifest['profiles'])==(4,19,3672)
 assert manifest['bindings']['runner_source']==ref(RUNNER)
 rows=[list(map(int,l.split()))for l in verify(manifest['bindings']['ledger']).read_text().splitlines()]
 assert len(rows)==len(set(map(tuple,rows)))==3672
 invocations=list(RUN.glob('invocation_*.json'));assert len(invocations)==1
 invocation=read(invocations[0]);assert invocation['status']=='STARTED' and invocation['manifest']==manifest_ref
 assert invocation['indices']==prior['selected_indices'] and obs['invocation']==ref(invocations[0])
 summaries=list(RUN.glob('summary_*.json'))
 if summaries:
  assert len(summaries)==1;summary=read(summaries[0])
  assert summary['status']=='INTENTIONALLY_STOPPED_INCOMPLETE' and summary['manifest']==manifest_ref
  assert invocations[0].stem=='invocation_'+summary['invocation'] and summaries[0].stem=='summary_'+summary['invocation']
  assert summary['requested']==2875 and summary['stop_signal']==obs['requested_signal']
  summary_ref=ref(summaries[0])
 else:
  assert obs['status']=='OBSERVED_FOUR19_V2_TOOL_EXIT_WITHOUT_HANDLER_SUMMARY'
  summary=None;summary_ref=None
 # Visibility is explicitly limited to this process namespace. No claim about
 # invisible host processes is inferred. Any matching visible writer blocks.
 visible=0;unreadable=0;matches=[]
 producer=manifest['bindings']['producer_binary']['path'];checker=manifest['bindings']['checker_binary']['path'];ledger=manifest['bindings']['ledger']['path']
 for p in Path('/proc').iterdir():
  if not p.name.isdecimal():continue
  try:argv=[x.decode()for x in(p/'cmdline').read_bytes().split(b'\0')if x]
  except(OSError,UnicodeDecodeError):unreadable+=1;continue
  visible+=1
  if argv and((argv[0]==producer and ledger in argv)or(argv[0]==checker and any(x.startswith(str(RUN)+'/')for x in argv[1:]))or str(RUNNER)in argv):matches.append({'pid':int(p.name),'argv':argv})
 assert not matches,'visible old writer still present'
 process_observation={'visible_processes':visible,'unreadable_processes':unreadable,'exact_matching_writers':matches,'limitation':'Only this executor process namespace is visible; no host-wide absence is asserted.'}
 proof_review=read(PROOF_REVIEW);assert proof_review['status']=='PASS_ROOT_FULL_PENDANT_PROOF_AND_EXHAUSTIVE_NINETEEN_SUPPLEMENT'
 supplement=read(verify(proof_review['supplement']));assert proof_review['supplement']==ref(SUPPLEMENT)
 peer=read(verify(proof_review['peer_scope']));assert proof_review['peer_scope']==ref(PEER)
 assert peer['status']=='PASS_INDEPENDENT_ARBITRARY_STALK_PENDANT_NINETEEN_SCOPE' and peer['supplement']==ref(SUPPLEMENT)
 for r in refs(proof_review):verify(r)
 four=next(x for x in supplement['supports']if x['support']=='four')
 assert four['original_profiles']==3672 and four['proved_profiles']==744 and four['remaining_profiles']==2928
 assert four['original_ledger']==manifest['bindings']['ledger']
 proved={x['previous_index']for x in four['proved_rows']};assert len(proved)==744
 assert set(four['remaining_previous_indices'])==set(range(3672))-proved
 assert verify(four['new_ledger']).read_bytes()==''.join(' '.join(map(str,rows[i]))+'\n'for i in four['remaining_previous_indices']).encode()
 # Original V1 receipts were already fully joined in PRIOR. Preserve their
 # exact receipt/certificate hashes here; their old proof remains a premise.
 for r in prior['old_complete_receipts']:
  x=read(verify(r['receipt']));assert x['index']==r['index']in old and x['status']=='CHECKED_COMPLETE'
  assert x['profile']==rows[r['index']] and x['certificate']==r['certificate']
  verify(r['certificate']);assert x['checker']['unexcluded_records']==0
 closed=[];records=0
 for p in sorted(RUN.glob('profile_*.complete.json')):
  x=read(p);i=x['index'];assert i in selected and p.name==f'profile_{i:04d}.complete.json'
  assert x['status']=='CHECKED_COMPLETE' and x['profile']==rows[i] and x['manifest']==manifest_ref and x['manifest_sha256']==manifest_ref['sha256']
  marker=read(verify(x['producer_marker']));assert marker['status']=='PRODUCER_CLOSED_EXIT_ZERO' and marker['index']==i and marker['profile']==rows[i] and marker['manifest_sha256']==manifest_ref['sha256']
  pe=read(verify(marker['exit']));assert pe['returncode']==0 and pe['stream_error']is None
  g=footer(verify(marker['stderr']));assert g==x['generator']==marker['generator']
  assert(g['first'],g['last'],g['source_profiles'],g['arrows'],g['objects'],g['distributions'],g['surviving'])==(i,i+1,3672,19,4,1,0)
  assert g['proved_corner_choices']>=0 and x['certificate']==marker['certificate']
  cert=verify(x['certificate']);h=hashlib.sha256();size=count=0;reasons={2:0,3:0,4:0}
  with gzip.open(cert,'rb')as stream:
   head=next(stream);assert head==HEADER;h.update(head);size+=len(head)
   for line in stream:
    assert line.endswith(b'\n');z=line[:-1].split(b'\t');assert len(z)==6 and len(z[0])==len(z[1])==19 and len(z[2])==361
    profile=[0]*16
    for u,v in zip(z[0],z[1]):
     u-=48;v-=48;assert 0<=u<4 and 0<=v<4;profile[4*u+v]+=1
    assert profile==rows[i];reason=int(z[3]);assert reason in reasons
    reasons[reason]+=1;h.update(line);size+=len(line);count+=1
  info={'uncompressed_sha256':h.hexdigest(),'uncompressed_bytes':size,'records':count,'reason_counts':{str(k):v for k,v in reasons.items()}}
  assert info==x['stream_info']==marker['stream_info'] and count==g['hom_orbit_candidates_written']
  assert reasons[2]==g['square_zero'] and reasons[3]==g['third_positive'] and reasons[4]==0
  ce=read(verify(x['checker_exit']));assert ce['returncode']==0 and ce['input']==x['certificate'] and ce['checker_binary']==manifest['bindings']['checker_binary']
  checked=read(verify(x['checker_stdout']));verify(x['checker_stderr'])
  assert checked==x['checker'] and checked['status']=='PASS' and checked['records']==count and checked['unexcluded_records']==0
  assert checked['square_zero']==reasons[2] and checked['positive_H3']==reasons[3]
  closed.append({'index':i,'receipt':ref(p),'certificate':x['certificate'],'records':count,'uncompressed_sha256':h.hexdigest()});records+=count
 new={x['index']for x in closed};assert len(new)==len(closed)
 if summary:
  assert summary['checked']==len(new) and summary['records']==records and summary['unexcluded_records']==0
  assert set(summary['not_completed'])==selected-new
 remaining=sorted(selected-new-proved,key=lambda i:(max(rows[i][::5]),max(rows[i]),i))
 adopted_old=old-proved;adopted_new=new-proved
 assert len(adopted_old)+len(adopted_new)+len(remaining)==2928
 assert adopted_old|adopted_new|set(remaining)|proved==set(range(3672))
 inventory=[ref(p)for p in sorted(RUN.rglob('*'))if p.is_file()]
 inventory_path=a.out/'preserved_v2_file_inventory.json';write(inventory_path,{'status':'PRESERVED_V2_BYTES_AFTER_OBSERVED_STOP','files':inventory,'total_bytes':sum(x['bytes']for x in inventory)})
 attempts=[]
 for p in sorted((RUN/'attempts').glob('profile_*_attempt_*')):
  i=int(p.name.split('_')[1])
  if i not in new:attempts.append({'index':i,'path':str(p),'producer_closed':(p/'producer_complete.json').exists(),'excluded_by_pendant_proof':i in proved,'adopted_as_finite_result':False})
 result={'status':'PASS_EXACT_FOUR19_PENDANT_CONTINUATION_PARTITION','utc':datetime.now(timezone.utc).isoformat(),
  'source':ref(__file__),'root_review':ref(a.review),'observed_stop':ref(a.observation),'runner_source':ref(RUNNER),
  'manifest':manifest_ref,'prior_schedule':ref(PRIOR),'old_invocation':ref(invocations[0]),'handler_summary':summary_ref,
  'run_lock_held_through_freeze':True,'process_observation':process_observation,'proof_review':ref(PROOF_REVIEW),'peer_scope':ref(PEER),'supplement':ref(SUPPLEMENT),
  'ledger':manifest['bindings']['ledger'],'all_profiles':3672,'proved_profiles':744,'finite_profiles':2928,
  'preserved_V1_closed':797,'preserved_V2_closed':len(new),'preserved_V2_records':records,
  'adopted_V1_indices':sorted(adopted_old),'adopted_V2_indices':sorted(adopted_new),
  'redundant_V1_proof_indices':sorted(old&proved),'redundant_V2_proof_indices':sorted(new&proved),
  'closed_V2_receipts':closed,'remaining_count':len(remaining),'selected_indices':remaining,
  'preserved_inventory':ref(inventory_path),'unadopted_attempts':attempts,
  'scope':'Only an exact continuation partition. All744 proof rows remain in the original ledger; the unchanged producer receives selected original indices. Every other missing profile still requires a closed independently checked receipt. No whole nineteen-arrow exclusion.'}
 path=a.out/'selected_schedule.json';write(path,result)
 print(json.dumps({'receipt':ref(path),'V1_adopted':len(adopted_old),'V2_adopted':len(adopted_new),'remaining':len(remaining),'all_proof':744}),flush=True)
if __name__=='__main__':main()
