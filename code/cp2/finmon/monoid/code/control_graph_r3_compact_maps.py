#!/usr/bin/env python3
"""Require exact scope/count/DFS equality for the compact state-map checker."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/graph_source_r3')
OUT=BASE/'compact_maps'
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
checked={}
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);actual=checked.setdefault(str(p),info(p));assert actual['sha256']==x['sha256']
   if 'bytes' in x:assert actual['bytes']==x['bytes']
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
def observe(command,label):
 out,err=OUT/(label+'.stdout'),OUT/(label+'.stderr');assert not out.exists() and not err.exists()
 started=time.monotonic()
 with out.open('w') as f,err.open('w') as g:
  p=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
  while True:
   done,status,usage=os.wait4(p.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);p.returncode=code;break
   time.sleep(.15)
 record={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-started,
  'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
  'stdout':info(out),'stderr':info(err)}
 (OUT/(label+'.exit.json')).write_text(json.dumps(record,indent=2)+'\n');assert code==0,record
 return out,record
oldpath=BASE/'control_m7_n3_s7.complete_verified.json';old=read(oldpath);verify(old)
assert old['status']=='PASS_COMPLETE_R3_GRAPH_SOURCE_CONTROL_AND_EXACT_OLD_SUBSEQUENCES'
derivpath=OUT/'derivation.json';deriv=read(derivpath);verify(deriv)
assert len(deriv['replacements'])==2
text=Path(deriv['parent']['path']).read_text()
for change in deriv['replacements']:
 assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
source=Path(deriv['new_source']['path']);assert text.encode()==source.read_bytes()
builds=[]
for label in ['binary','independent_rebuild']:
 binary=OUT/('compact_scope_'+label);assert not binary.exists()
 _,execution=observe(['g++','-O2','-std=c++17',str(source),'-lz','-o',str(binary)],'build_'+label)
 builds.append({'source':info(source),'binary':info(binary),'execution':execution})
assert builds[0]['binary']['sha256']==builds[1]['binary']['sha256']
command=[builds[0]['binary']['path']]+old['executions']['scope']['command'][1:]
out,execution=observe(command,'scope');counts=read(out)
assert {k:v for k,v in counts.items() if k!='seconds'}=={k:v for k,v in old['independent_checks']['scope'].items() if k!='seconds'}
assert Path(execution['stderr']['path']).read_bytes()==Path(old['executions']['scope']['stderr']['path']).read_bytes()
result={'status':'PASS_COMPACT_R3_MAPS_ALL_COUNTS_AND_DFS_EXACT','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'old_control':info(oldpath),'derivation':info(derivpath),'builds':builds,'execution':execution,
 'new_scope_counts':counts,'old_peak_rss_kib':old['executions']['scope']['max_rss_kib_wait4'],
 'all_old_source_stderr_bytes_identical':True,'program':info(Path(__file__))}
(OUT/'control.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'seconds':execution['wall_seconds'],'new_peak_rss_kib':execution['max_rss_kib_wait4'],'old_peak_rss_kib':result['old_peak_rss_kib']}),flush=True)
