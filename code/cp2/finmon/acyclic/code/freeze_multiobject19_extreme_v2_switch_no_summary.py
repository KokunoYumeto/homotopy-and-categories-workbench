#!/usr/bin/env python3
"""After an observed V1 tool exit, freeze closed profiles while holding its run lock.

This program does not send a signal, run a search, remove a file, or mutate a
V1 receipt. The root must review this program before the actual stop. All
unclosed attempts are preserved and explicitly excluded from adopted results.
"""
from pathlib import Path
import argparse,datetime,fcntl,gzip,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OLD=BASE/'scope19/engine_v1/objects4_production_001'
NEW=BASE/'scope19/engine_v2/objects4_production_001'
OUT=BASE/'scope19/engine_v2/switch_002'
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return {'path':str(p),'sha256':h.hexdigest(),'bytes':p.stat().st_size}
SEEN={}
def verify(x):
 p=Path(x['path']);assert p.is_absolute();key=str(p)
 if key not in SEEN:SEEN[key]=ref(p)
 assert SEEN[key]['sha256']==x['sha256']and('bytes'not in x or SEEN[key]['bytes']==x['bytes']);return p
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
def footer(p):
 line=Path(p).read_text().splitlines()[-1];assert line.startswith('COMPLETE_PROFILE_RANGE ')
 ans={}
 for f in line.split()[1:]:
  k,v=f.split('=');assert k not in ans and v.isdecimal();ans[k]=int(v)
 return ans
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--observation',type=Path,required=True);ap.add_argument('--review',type=Path,required=True);a=ap.parse_args()
 review=read(a.review);assert a.review.is_relative_to(ROOT/'outputs')and review['status'].startswith('PASS')and review['switch_source']==ref(Path(__file__))
 assert review['runner_source']==ref(BASE/'code/run_multiobject19_extreme_v2.py')
 obs=read(a.observation);assert obs['status']=='OBSERVED_FOUR19_V1_TOOL_EXIT_WITHOUT_HANDLER_SUMMARY'and obs['session_id']==67398 and obs['requested_signal']==2 and obs['exit_code']==130 and obs['tool_chunk']=='5e4c65'
 assert obs['runner_source']==ref(BASE/'code/run_multiobject19_bisets.py')
 assert not OUT.exists();OUT.mkdir(parents=True)
 oldmp=OLD/'run_manifest.json';newmp=NEW/'run_manifest.json';old=read(oldmp);new=read(newmp)
 assert ref(oldmp)['sha256']=='c8d4c88f639dd2ba65b852665b934661115b89d8687c1091b6185b0b02228421'
 assert ref(newmp)['sha256']=='2fd35f5471df95d274e98a7451c4424c5854c6e263f1df20405424bc350abe67'
 assert old['status']=='FROZEN_MULTI19_ACYCLIC_RUN_SCOPE'and new['status']=='FROZEN_MULTI19_EXTREME_V2_ACYCLIC_RUN_SCOPE'
 assert (old['arrows'],old['objects'],old['profiles'])==(19,4,3672)==(new['arrows'],new['objects'],new['profiles'])
 assert old['bindings']['ledger']==new['bindings']['ledger']and old['bindings']['full_scope_audit']==new['bindings']['full_scope_audit']
 rows=[list(map(int,line.split()))for line in verify(old['bindings']['ledger']).read_text().splitlines()];assert len(rows)==len({tuple(x)for x in rows})==3672
 assert not list(NEW.glob('profile_*.complete.json'))and not list(NEW.glob('invocation_*.json'))
 lock=(OLD/'active.lock').open('a');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert not list(OLD.glob('summary_*.json'))
 invocations=list(OLD.glob('invocation_*.json'));assert len(invocations)==1;invocation=read(invocations[0])
 assert invocation['status']=='STARTED'and invocation['manifest']==ref(oldmp)and len(invocation['indices'])==3672 and set(invocation['indices'])==set(range(3672))
 completed=[];records=0;bound=[]
 for p in sorted(OLD.glob('profile_*.complete.json')):
  x=read(p);i=x['index'];assert p.name==f'profile_{i:04d}.complete.json'and 0<=i<3672
  assert x['status']=='CHECKED_COMPLETE'and x['manifest']==ref(oldmp)and x['manifest_sha256']==ref(oldmp)['sha256']and x['profile']==rows[i]
  marker=read(verify(x['producer_marker']));assert marker['status']=='PRODUCER_CLOSED_EXIT_ZERO'and marker['index']==i and marker['profile']==rows[i]and marker['manifest_sha256']==ref(oldmp)['sha256']
  pe=read(verify(marker['exit']));assert pe['returncode']==0 and pe['stream_error']is None
  g=footer(verify(marker['stderr']));assert g==marker['generator']==x['generator']and(g['first'],g['last'],g['source_profiles'],g['arrows'],g['objects'],g['distributions'],g['proved_corner_choices'],g['surviving'])==(i,i+1,3672,19,4,1,0,0)
  assert x['certificate']==marker['certificate'];cert=verify(x['certificate']);h=hashlib.sha256();size=count=0;reasons={2:0,3:0,4:0}
  with gzip.open(cert,'rb')as stream:
   head=stream.readline();assert head==HEADER;h.update(head);size+=len(head)
   for line in stream:
    assert line.endswith(b'\n');z=line[:-1].split(b'\t');assert len(z)==6 and len(z[0])==len(z[1])==19 and len(z[2])==361
    profile=[0]*16
    for u,v in zip(z[0],z[1]):
     u-=48;v-=48;assert 0<=u<4 and 0<=v<4;profile[4*u+v]+=1
    assert profile==rows[i];code=int(z[3]);assert code in reasons;reasons[code]+=1;h.update(line);size+=len(line);count+=1
  info={'uncompressed_sha256':h.hexdigest(),'uncompressed_bytes':size,'records':count,'reason_counts':{str(k):v for k,v in reasons.items()}}
  assert info==marker['stream_info']==x['stream_info']and count==g['hom_orbit_candidates_written']and reasons[2]==g['square_zero']and reasons[3]==g['third_positive']and reasons[4]==0
  ce=read(verify(x['checker_exit']));assert ce['returncode']==0 and ce['input']==x['certificate']and ce['checker_binary']==old['bindings']['checker_binary']
  checked=read(verify(x['checker_stdout']));verify(x['checker_stderr']);assert checked==x['checker']and checked['status']=='PASS'and checked['records']==count and checked['unexcluded_records']==0
  assert checked['square_zero']==reasons[2]and checked['positive_H3']==reasons[3]
  completed.append(i);records+=count;bound.append({'index':i,'receipt':ref(p),'certificate':x['certificate'],'records':count,'uncompressed_sha256':h.hexdigest()})
 assert len(set(completed))==len(completed) and records>=0
 remaining=sorted(set(range(3672))-set(completed),key=lambda i:(max(rows[i][::5]),max(rows[i]),i))
 assert not(set(remaining)&set(completed))and set(remaining)|set(completed)==set(invocation['indices'])and len(completed)+len(remaining)==3672
 inventory=[ref(p)for p in sorted(OLD.rglob('*'))if p.is_file()]
 ip=OUT/'preserved_v1_file_inventory.json';write(ip,{'status':'ALL_V1_BYTES_PRESERVED_AFTER_OBSERVED_STOP','files':inventory,'total_bytes':sum(x['bytes']for x in inventory)})
 attempts=[]
 for p in sorted((OLD/'attempts').glob('profile_*_attempt_*')):
  i=int(p.name.split('_')[1])
  if i not in set(completed):attempts.append({'index':i,'path':str(p),'producer_closed':(p/'producer_complete.json').exists(),'adopted':False})
 result={'status':'PASS_EXACT_FOUR19_V1_CLOSED_PLUS_V2_REMAINDER_NO_SUMMARY_SWITCH','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'root_review':ref(a.review),'observed_stop':ref(a.observation),'old_manifest':ref(oldmp),'new_manifest':ref(newmp),'old_summary_absent':True,'old_run_lock_held_through_join':True,'old_invocation':ref(invocations[0]),'ledger':old['bindings']['ledger'],'scope_audit':old['bindings']['full_scope_audit'],'total_profiles':3672,'old_complete_count':len(completed),'old_complete_indices':completed,'old_complete_receipts':bound,'old_literal_records':records,'remaining_count':len(remaining),'selected_indices':remaining,'preserved_inventory':ref(ip),'unadopted_attempts':attempts,'scope':'Actual tool exit130 and an exclusively held old-run lock replace the unavailable handler summary. Exact disjoint partition only. All old closed profiles retain their original source/checker provenance; every other index must acquire a new independently checked V2 receipt. No old partial or producer-only attempt is an exclusion.'}
 p=OUT/'selected_schedule.json';write(p,result);logical=ROOT/'acyclic/outputs/four19_v2_selected_schedule.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'old_complete':len(completed),'remaining':len(remaining),'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
