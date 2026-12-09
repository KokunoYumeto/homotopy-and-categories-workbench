#!/usr/bin/env python3
"""Build each frozen combined engine twice, recording actual child exits."""
from pathlib import Path
import hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners')
def info(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
derivpath=OUT/'engine_derivations.json';deriv=json.loads(derivpath.read_text());builds=[]
for item in deriv['source_derivations']:
 parent=Path(item['parent']['path']);source=Path(item['new_source']['path'])
 assert info(parent)==item['parent'] and info(source)==item['new_source']
 text=parent.read_text()
 for change in item['replacements']:
  assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
 assert text.encode()==source.read_bytes();pair=[]
 for label in ['binary','independent_rebuild']:
  binary=OUT/(source.stem+'_'+label+'_O1_GC');stdout=Path(str(binary)+'.build.stdout');stderr=Path(str(binary)+'.build.stderr')
  assert not binary.exists() and not stdout.exists() and not stderr.exists()
  command=['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096','-std=c++17',str(source),'-lz','-o',str(binary)];start=time.monotonic()
  with stdout.open('w') as f,stderr.open('w') as g:
   proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
   while True:
    done,status,usage=os.wait4(proc.pid,os.WNOHANG)
    if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
    time.sleep(.15)
  execution={'command':command,'observed_exit_code':code,'seconds':time.monotonic()-start,
   'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
   'stdout':info(stdout),'stderr':info(stderr)}
  Path(str(binary)+'.build.exit.json').write_text(json.dumps(execution,indent=2)+'\n');assert code==0,execution
  pair.append({'source':info(source),'binary':info(binary),'execution':execution})
  print(json.dumps({'source':source.name,'build':label,'observed_exit_code':code}),flush=True)
 assert pair[0]['binary']['sha256']==pair[1]['binary']['sha256'];builds+=pair
result={'status':'PASS_FOUR_OBSERVED_REPRODUCIBLE_COMBINED_ENGINE_BUILDS','derivation':info(derivpath),
 'builds':builds,'dependencies':[info(ROOT/'converse/scope18/cup18_producer.hpp')],'program':info(Path(__file__))}
out=OUT/'builds_verified.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(out)}),flush=True)
