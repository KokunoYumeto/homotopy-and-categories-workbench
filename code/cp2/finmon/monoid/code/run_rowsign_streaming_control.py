#!/usr/bin/env python3
"""Observe a full closed-scope regression of the streaming row-sign refinement."""
from pathlib import Path
import collections,datetime,gzip,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=RUNS/'permutation_row_gate';OUT.mkdir(parents=True,exist_ok=True)
stem=OUT/'control_m6_n7_s5';assert not Path(str(stem)+'.prelaunch.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
def observe(cmd,name):
 stdout=Path(str(stem)+'.'+name+'.stdout');stderr=Path(str(stem)+'.'+name+'.stderr')
 assert not stdout.exists() and not stderr.exists()
 start=time.monotonic();rss_samples=[]
 with stdout.open('w') as a,stderr.open('w') as b:
  proc=subprocess.Popen(cmd,cwd=ROOT,stdout=a,stderr=b)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:
    code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   try:
    fields={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in Path(f'/proc/{proc.pid}/status').read_text().splitlines() if ':' in line}
    rss=int(fields.get('VmRSS','0 kB').split()[0]);hwm=int(fields.get('VmHWM','0 kB').split()[0])
    if not rss_samples or max(rss,hwm)>rss_samples[-1]['peak_kib']:
     rss_samples.append({'seconds':time.monotonic()-start,'peak_kib':max(rss,hwm)})
   except (FileNotFoundError,ProcessLookupError):pass
   time.sleep(.2)
 result={'command':cmd,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
  'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
  'observed_RSS_high_water_samples':rss_samples,'stdout':info(stdout),'stderr':info(stderr)}
 Path(str(stem)+'.'+name+'.exit.json').write_text(json.dumps(result,indent=2)+'\n')
 assert code==0,result
 return stdout,result
oldpath=RUNS/'m6_n7_s5_band.complete_verified.json';old=read(oldpath)
assert old['status']=='PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE' and old['profile']==[6,7,5]
for x in old['frozen_inputs_and_sources']+old['files']:
 assert sha(Path(x['path']))==x['sha256'],x['path']
derivpath=OUT/'streaming_scope_derivation.json';deriv=read(derivpath)
for key in ['old_source','new_source','proof']:
 x=deriv[key];assert sha(Path(x['path']))==x['sha256']
source=Path(deriv['new_source']['path']);proof=Path(deriv['proof']['path'])
qualpath=OUT/'source_witnesses_verified.json';qual=read(qualpath)
assert qual['status']=='PASS_LITERAL_SOURCE_QUALIFICATION_ONLY_NO_BISET_SCOPE_CLOSURE'
qrow=next(x for x in qual['source_orders'] if x['order']==6)
assert qrow['eligible_source_indices']==[2,3,4]
for key in ['source','witness_stream']:
 x=qrow[key];assert sha(Path(x['path']))==x['sha256']
binary=OUT/'streaming_scope_control_binary';second=OUT/'streaming_scope_rebuild_binary'
builds=[]
for index,path in enumerate([binary,second]):
 assert not path.exists()
 _,receipt=observe(['g++','-O3','-std=c++17',str(source),'-lz','-o',str(path)],'build'+str(index+1))
 builds.append({'execution':receipt,'binary':info(path),'source':info(source)})
assert sha(binary)==sha(second)
deps=[info(p) for p in [oldpath,derivpath,source,proof,qualpath,Path(qrow['source']['path']),Path(qrow['witness_stream']['path']),binary]]
pre={'status':'PASS_CLOSED_CONTROL_INPUT_BINDINGS_AND_OBSERVED_BYTE_IDENTICAL_BUILDS','dependencies':deps,'builds':builds,'program':info(Path(__file__))}
Path(str(stem)+'.prelaunch.json').write_text(json.dumps(pre,indent=2)+'\n')
command=[str(binary)]+old['commands']['scope'][1:]
output,execution=observe(command,'scope');new=read(output)
assert new['status']=='PASS' and new['profile']==[6,7,5]
a=old['producer'];b=old['independent_checks']['scope']
assert new['row_sign_projective_source_indices']==[2,3,4]
for k in ['raw_right_actions_over_band_forms','right_action_state_orbits']:
 assert new[k]==a[k]==b[k],k
assert new['left_action_scopes']+new['analytically_omitted_left_scopes']==a['left_action_scopes']
assert new['biset_state_orbits']+new['analytically_omitted_left_records']==a['biset_state_orbits']==new['full_left_stream_records']
assert new['raw_left_actions']+new['omitted_reported_raw_weights']==a['raw_left_actions']
reason_keys={-1:'proper_biset_retracts',0:'wrong_H1',1:'wrong_H2',2:'square_zero',3:'positive_H3'}
for reason,key in reason_keys.items():
 assert new[key]+new['analytically_omitted_reasons'].get(str(reason),0)==a[key],key
oldgates={k:v for k,v in new['analytic_scope_gates'].items() if not k.startswith('row_independent_projective_source_')}
assert oldgates==a['analytic_scope_gates']==b['analytic_scope_gates']

# A separate one-pass literal partition of the original entire action stream.
# No C++ predicate, producer import, or old partial scope output is used.
source_tables={}
with Path(qrow['source']['path']).open() as f:
 for line in f:
  z=line.rstrip('\n').split('\t');source_tables[int(z[0])]=(list(map(int,z[4])),list(map(int,z[5])))
eligible=set()
with gzip.open(qrow['witness_stream']['path'],'rt') as f:
 for line in f:
  w=json.loads(line);sid=w['source_index'];T,K=source_tables[sid];mul=lambda x,y:T[6*x+y]
  outside=w['outside'];chi=dict(zip(outside,w['row_character']));v=w['signed_idempotent_numerator'];den=w['denominator']
  assert len(v)==6 and den>0 and set(outside)==set(range(6))-set(K)
  for t in outside:
   row=[K.index(mul(t,K[2*i]))//2 for i in range(2)]
   assert row in [[0,1],[1,0]] and chi[t]==(1 if row==[0,1] else -1)
   for i in range(2):
    for j in range(2):assert mul(t,K[2*i+j])==K[2*row[i]+j]
   actual=[0]*6
   for u in outside:actual[mul(t,u)]+=v[u]
   assert actual==[chi[t]*x for x in v]
  assert sum(v[t]*chi[t] for t in outside)==den
  square=[0]*6
  for t in outside:
   for u in outside:square[mul(t,u)]+=v[t]*v[u]
  assert square==[den*x for x in v]
  eligible.add(sid)
assert eligible=={2,3,4}
prefix=RUNS/'m6_n7_s5_band';rights={};omitted_rights=[]
with gzip.open(str(prefix)+'.right_actions.tsv.gz','rt') as f:
 assert f.readline().startswith('right_index\t')
 for line in f:
  z=line.rstrip('\n').split('\t');rid,sid,band=map(int,z[:3]);maps=list(map(int,z[3].split(',')));K=source_tables[sid][1]
  omit=sid in eligible and z[7]=='enumerate' and maps[K[0]]==maps[K[2]] and maps[K[1]]==maps[K[3]]
  rights[rid]={'omit':omit,'aut':int(z[5]),'source':sid,'band':band}
  if omit:omitted_rights.append(rid)
assert len(rights)==a['right_action_state_orbits']
counters={False:collections.Counter(),True:collections.Counter()};digests={False:hashlib.sha256(),True:hashlib.sha256()}
with gzip.open(str(prefix)+'.left_actions.tsv.gz','rb') as f:
 assert f.readline().startswith(b'right_index\t')
 for line in f:
  z=line.decode().rstrip('\n').split('\t');r=rights[int(z[0])];omit=r['omit'];c=counters[omit]
  c['records']+=1;c['reason_'+z[4]]+=1;stab=int(z[3]);assert stab>0 and r['aut']%stab==0
  c['reported_raw_weight']+=r['aut']//stab;digests[omit].update(line)
assert counters[False]['records']==new['biset_state_orbits']
assert counters[True]['records']==new['analytically_omitted_left_records']
assert counters[False]['reported_raw_weight']==new['raw_left_actions']
assert counters[True]['reported_raw_weight']==new['omitted_reported_raw_weights']
for reason,key in reason_keys.items():
 assert counters[False]['reason_'+str(reason)]==new[key]
 assert counters[True]['reason_'+str(reason)]==new['analytically_omitted_reasons'].get(str(reason),0)
assert len(omitted_rights)==new['analytic_scope_gates']['row_independent_projective_source_right_orbits']
assert len(omitted_rights)*a['nonprojective_targets_including_P5']==new['analytically_omitted_left_scopes']
for x in deps:assert sha(Path(x['path']))==x['sha256'],x['path']
result={'status':'PASS_FULL_STREAMING_ROW_SIGN_CONTROL_AND_SEPARATE_ANALYTIC_PARTITION',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[6,7,5],
 'old_complete_receipt':info(oldpath),'new_scope_output':info(output),'execution':execution,
 'prelaunch':info(Path(str(stem)+'.prelaunch.json')),'derivation':info(derivpath),'proof':info(proof),
 'source_qualification':info(qualpath),'program':info(Path(__file__)),
 'finite_counts':dict(counters[False]),'analytically_omitted_counts':dict(counters[True]),
 'finite_ordered_stream_sha256':digests[False].hexdigest(),'omitted_ordered_stream_sha256':digests[True].hexdigest(),
 'omitted_right_indices':omitted_rights,'independently_checked_source_witnesses':sorted(eligible),
 'full_old_counts':a,'new_scope_counts':new,
 'scope_note':'The original full6/7/5 profile was already complete. This is a full controlled regression of the new checker, including every old record and independent filtered counts. It does not by itself close any new profile.'}
Path(str(stem)+'.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'finite':result['finite_counts'],'omitted':result['analytically_omitted_counts'],'max_rss_kib':execution['max_rss_kib_wait4']}),flush=True)
