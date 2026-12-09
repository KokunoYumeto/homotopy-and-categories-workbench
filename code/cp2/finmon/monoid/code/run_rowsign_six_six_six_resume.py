#!/usr/bin/env python3
"""Finish only the failed6/6/6 scope using the controlled low-memory refinement.

All old outputs, including the failed scope, remain unchanged. This binds the
full successful producer/literal/link stages and separately accounts for the
new theorem-omitted subset of their entire closed action stream.
"""
from pathlib import Path
import collections,datetime,gzip,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
GATE=RUNS/'permutation_row_gate';prefix=RUNS/'m6_n6_s6_band'
stem=Path(str(prefix)+'.rowsign');assert not Path(str(stem)+'.prelaunch.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
def old(s):return Path(str(prefix)+s)
def verify_refs(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);assert sha(p)==x['sha256'],str(p)
   if 'bytes' in x:assert p.stat().st_size==x['bytes'],str(p)
  for v in x.values():verify_refs(v)
 elif isinstance(x,list):
  for v in x:verify_refs(v)
controlpath=GATE/'control_m6_n7_s5.complete_verified.json';control=read(controlpath)
assert control['status']=='PASS_FULL_STREAMING_ROW_SIGN_CONTROL_AND_SEPARATE_ANALYTIC_PARTITION';verify_refs(control)
controlpre=read(Path(control['prelaunch']['path']));verify_refs(controlpre)
binary=Path(controlpre['builds'][0]['binary']['path'])
assert controlpre['builds'][0]['binary']['sha256']==controlpre['builds'][1]['binary']['sha256']
assert all(b['execution']['observed_exit_code']==0 for b in controlpre['builds'])
pre=read(old('.prelaunch_verified.json'));assert pre['status']=='PASS_EXACT_VERIFIED_INPUTS_AND_BUILDS_BEFORE_LAUNCH';verify_refs(pre)
prod=read(old('.producer.json'));literal=read(old('.literal_verified.json'));link=read(old('.stream_join_verified.json'))
assert prod['status']=='COMPLETE' and prod['profile']==[6,6,6]
assert literal['status']==link['status']=='PASS' and prod['unexcluded']==literal['unexcluded_records']==0
assert prod['retained']==literal['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==link['action_orbits_read'];verify_refs(link)
for suff in ['.producer.json.exit.json','.literal_verified.json.exit.json','.stream_join.stdout.json.exit.json']:
 assert read(old(suff))['observed_exit_code']==0
failed=read(old('.scope_verified.json.exit.json'));assert failed['observed_exit_code']==-9
assert read(old('.scope_interruption_observed.json'))['status']=='INCOMPLETE_SCOPE_PROCESS_KILLED_NO_PROFILE_EXCLUSION'
command=[str(binary)]+failed['command'][1:]
assert command[1:4]==['6','6','6']
reviewpath=ROOT/'converse/scope18/row_sign_streaming_source_review.json';review=read(reviewpath)
assert str(review['status']).startswith('PASS');verify_refs(review)
qualpath=GATE/'source_witnesses_verified.json';qual=read(qualpath)
qrow=next(x for x in qual['source_orders'] if x['order']==6)
assert qrow['eligible_source_indices']==[2,3,4]
verify_refs(qrow)
frozen=[info(p) for p in sorted(RUNS.glob(prefix.name+'.*')) if p.is_file()]
dependencies=[info(p) for p in [controlpath,Path(control['prelaunch']['path']),reviewpath,qualpath,binary,Path(__file__)]]
preout={'status':'PASS_ROWSIGN_RESUME_PRELAUNCH_WITH_CLOSED_OLD_STAGES',
 'profile':[6,6,6],'command':command,'old_scope_observed_exit':-9,
 'frozen_original_files':frozen,'dependencies':dependencies,
 'scope_note':'The failed original scope is recorded but not used as a premise. Producer, full literal and exact link stages are closed and independently bound.'}
Path(str(stem)+'.prelaunch.json').write_text(json.dumps(preout,indent=2)+'\n')
stdout=Path(str(stem)+'.scope.stdout');stderr=Path(str(stem)+'.scope.stderr');start=time.monotonic();samples=[]
with stdout.open('w') as out,stderr.open('w') as err:
 proc=subprocess.Popen(command,cwd=ROOT,stdout=out,stderr=err)
 while True:
  done,status,usage=os.wait4(proc.pid,os.WNOHANG)
  if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
  try:
   fields={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in Path(f'/proc/{proc.pid}/status').read_text().splitlines() if ':' in line}
   high=max(int(fields.get('VmRSS','0 kB').split()[0]),int(fields.get('VmHWM','0 kB').split()[0]))
   if not samples or high>samples[-1]['peak_kib']:samples.append({'seconds':time.monotonic()-start,'peak_kib':high})
  except (FileNotFoundError,ProcessLookupError):pass
  time.sleep(.2)
execution={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
 'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
 'observed_RSS_high_water_samples':samples,'stdout':info(stdout),'stderr':info(stderr)}
Path(str(stem)+'.scope.exit.json').write_text(json.dumps(execution,indent=2)+'\n');assert code==0,execution
scope=read(stdout);assert scope['status']=='PASS' and scope['profile']==[6,6,6]
assert scope['row_sign_projective_source_indices']==[2,3,4]
for k in ['raw_right_actions_over_band_forms','right_action_state_orbits']:assert scope[k]==prod[k],k
assert scope['left_action_scopes']+scope['analytically_omitted_left_scopes']==prod['left_action_scopes']
assert scope['biset_state_orbits']+scope['analytically_omitted_left_records']==prod['biset_state_orbits']==scope['full_left_stream_records']
assert scope['raw_left_actions']+scope['omitted_reported_raw_weights']==prod['raw_left_actions']
reason_keys={-1:'proper_biset_retracts',0:'wrong_H1',1:'wrong_H2',2:'square_zero',3:'positive_H3'}
for reason,key in reason_keys.items():assert scope[key]+scope['analytically_omitted_reasons'].get(str(reason),0)==prod[key],key
oldgates={k:v for k,v in scope['analytic_scope_gates'].items() if not k.startswith('row_independent_projective_source_')}
assert oldgates==prod['analytic_scope_gates']
source_tables={}
with Path(qrow['source']['path']).open() as f:
 for line in f:
  z=line.rstrip('\n').split('\t');source_tables[int(z[0])]=(list(map(int,z[4])),list(map(int,z[5])))
eligible=set()
with gzip.open(qrow['witness_stream']['path'],'rt') as f:
 for line in f:
  w=json.loads(line);sid=w['source_index'];T,K=source_tables[sid];mul=lambda a,b:T[6*a+b]
  O=w['outside'];chi=dict(zip(O,w['row_character']));v=w['signed_idempotent_numerator'];den=w['denominator']
  assert len(v)==6 and den>0 and set(O)==set(range(6))-set(K)
  for a in O:
   rows=[K.index(mul(a,K[2*i]))//2 for i in range(2)]
   assert rows in [[0,1],[1,0]] and chi[a]==(1 if rows==[0,1] else -1)
   for i in range(2):
    for j in range(2):assert mul(a,K[2*i+j])==K[2*rows[i]+j]
   value=[0]*6
   for b in O:value[mul(a,b)]+=v[b]
   assert value==[chi[a]*x for x in v]
  assert sum(v[a]*chi[a] for a in O)==den
  square=[0]*6
  for a in O:
   for b in O:square[mul(a,b)]+=v[a]*v[b]
  assert square==[den*x for x in v];eligible.add(sid)
assert eligible=={2,3,4}
rights={};omitted=[]
with gzip.open(old('.right_actions.tsv.gz'),'rt') as f:
 assert f.readline().startswith('right_index\t')
 for line in f:
  z=line.rstrip('\n').split('\t');rid,sid,band=map(int,z[:3]);maps=list(map(int,z[3].split(',')));K=source_tables[sid][1]
  omit=sid in eligible and z[7]=='enumerate' and maps[K[0]]==maps[K[2]] and maps[K[1]]==maps[K[3]]
  rights[rid]={'omit':omit,'aut':int(z[5])}
  if omit:omitted.append(rid)
assert len(rights)==prod['right_action_state_orbits']
counts={False:collections.Counter(),True:collections.Counter()};digests={False:hashlib.sha256(),True:hashlib.sha256()}
with gzip.open(old('.left_actions.tsv.gz'),'rb') as f:
 assert f.readline().startswith(b'right_index\t')
 for line in f:
  z=line.decode().rstrip('\n').split('\t');r=rights[int(z[0])];omit=r['omit'];c=counts[omit];stab=int(z[3])
  assert stab>0 and r['aut']%stab==0
  c['records']+=1;c['reason_'+z[4]]+=1;c['reported_raw_weight']+=r['aut']//stab;digests[omit].update(line)
assert counts[False]['records']==scope['biset_state_orbits'] and counts[True]['records']==scope['analytically_omitted_left_records']
assert counts[False]['reported_raw_weight']==scope['raw_left_actions'] and counts[True]['reported_raw_weight']==scope['omitted_reported_raw_weights']
for reason,key in reason_keys.items():
 assert counts[False]['reason_'+str(reason)]==scope[key]
 assert counts[True]['reason_'+str(reason)]==scope['analytically_omitted_reasons'].get(str(reason),0)
assert len(omitted)*prod['nonprojective_targets_including_P5']==scope['analytically_omitted_left_scopes']
for x in frozen+dependencies:assert sha(Path(x['path']))==x['sha256'],x['path']
result={'status':'PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_PROVED_ROW_SIGN_SUBSET',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[6,6,6],
 'producer':prod,'independent_checks':{'scope':scope,'literal':literal,'stream_join':link},
 'finite_left_partition':dict(counts[False]),'proved_omitted_left_partition':dict(counts[True]),
 'finite_ordered_stream_sha256':digests[False].hexdigest(),'omitted_ordered_stream_sha256':digests[True].hexdigest(),
 'omitted_right_indices':omitted,'checked_source_witnesses':sorted(eligible),
 'control':info(controlpath),'source_review':info(reviewpath),'prelaunch':info(Path(str(stem)+'.prelaunch.json')),
 'scope_execution':execution,'program':info(Path(__file__)),
 'frozen_original_files':frozen,'dependencies':dependencies,
 'separate_C2_source_classes_still_required_for_profile':0,
 'scope_note':'Complete jointly oriented6/6/6 budget. The original failed scope remains unused. Finite census and theorem-omitted records are separate; full literal and exact-link checks cover every retained original table.'}
Path(str(prefix)+'.rowsign_complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'finite':result['finite_left_partition'],'omitted':result['proved_omitted_left_partition'],'max_rss_kib':execution['max_rss_kib_wait4']}),flush=True)
