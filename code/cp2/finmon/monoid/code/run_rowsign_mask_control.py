#!/usr/bin/env python3
"""Compare the exact-mask checker with every count of a closed full control."""
from pathlib import Path
import hashlib,json,os,subprocess,time,datetime
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/permutation_row_gate')
stem=OUT/'mask_control_m6_n7_s5';assert not Path(str(stem)+'.prelaunch.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);assert sha(p)==x['sha256'],str(p)
   if 'bytes' in x:assert p.stat().st_size==x['bytes'],str(p)
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
def observe(cmd,name):
 stdout=Path(str(stem)+'.'+name+'.stdout');stderr=Path(str(stem)+'.'+name+'.stderr')
 assert not stdout.exists() and not stderr.exists();start=time.monotonic()
 with stdout.open('w') as out,stderr.open('w') as err:
  proc=subprocess.Popen(cmd,cwd=ROOT,stdout=out,stderr=err)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   time.sleep(.2)
 result={'command':cmd,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
  'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
  'stdout':info(stdout),'stderr':info(stderr)}
 Path(str(stem)+'.'+name+'.exit.json').write_text(json.dumps(result,indent=2)+'\n');assert code==0,result
 return stdout,result
oldpath=OUT/'control_m6_n7_s5.complete_verified.json';old=read(oldpath)
assert old['status']=='PASS_FULL_STREAMING_ROW_SIGN_CONTROL_AND_SEPARATE_ANALYTIC_PARTITION';verify(old)
derivpath=OUT/'mask_scope_derivation.json';deriv=read(derivpath);verify(deriv)
assert len(deriv['replacements'])==3
source=Path(deriv['new_source']['path']);oldscope=read(Path(old['new_scope_output']['path']))
oldpre=read(Path(old['prelaunch']['path']));verify(oldpre)
assert deriv['old_source']['sha256']==oldpre['builds'][0]['source']['sha256']
builds=[]
for name in ['binary','independent_rebuild']:
 binary=OUT/('mask_scope_'+name);assert not binary.exists()
 _,execution=observe(['g++','-O3','-std=c++17',str(source),'-lz','-o',str(binary)],'build_'+name)
 builds.append({'source':info(source),'binary':info(binary),'execution':execution})
assert builds[0]['binary']['sha256']==builds[1]['binary']['sha256']
deps=[info(p) for p in [oldpath,Path(old['new_scope_output']['path']),derivpath,source,Path(__file__)]]
pre={'status':'PASS_EXACT_MASK_CONTROL_PRELAUNCH','dependencies':deps,'builds':builds}
Path(str(stem)+'.prelaunch.json').write_text(json.dumps(pre,indent=2)+'\n')
command=[builds[0]['binary']['path']]+old['execution']['command'][1:]
stdout,execution=observe(command,'scope');newscope=read(stdout)
left={k:v for k,v in oldscope.items() if k!='seconds'};right={k:v for k,v in newscope.items() if k!='seconds'}
assert left==right,{k:(left.get(k),right.get(k)) for k in set(left)|set(right) if left.get(k)!=right.get(k)}
for x in deps:assert sha(Path(x['path']))==x['sha256'],x['path']
receipt={'status':'PASS_ALL_COUNTS_AND_DFS_NODES_EXACT_MASK_CONTROL',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[6,7,5],
 'old_complete_control':info(oldpath),'old_scope_output':old['new_scope_output'],
 'new_scope_output':info(stdout),'new_scope_counts':newscope,
 'execution':execution,'prelaunch':info(Path(str(stem)+'.prelaunch.json')),
 'derivation':info(derivpath),'program':info(Path(__file__)),
 'scope_note':'Every old numeric count, source/gate index, analytic partition, full-stream count and independent DFS-node count agrees exactly. Only run time and executable identity differ; no search scope changes.'}
Path(str(stem)+'.complete_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'seconds':execution['wall_seconds'],'cpu_seconds':execution['user_cpu_seconds'],'max_rss_kib':execution['max_rss_kib_wait4']}),flush=True)
