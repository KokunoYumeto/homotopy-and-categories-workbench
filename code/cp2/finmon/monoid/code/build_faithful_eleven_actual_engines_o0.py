#!/usr/bin/env python3
"""Fresh repeated builds for the isomorphic, actual-collage branch."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11/split_branches')
OUT=BASE/'builds_o0';OUT.mkdir(exist_ok=False);(OUT/'tmp').mkdir()
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
derivation=json.loads((BASE/'split_and_derivations_verified.json').read_text())
for item in derivation['source_derivations']:
 for key in ('parent','child'):assert ref(item[key]['path'])==item[key]
names=['faithful_eleven_actual_bisets.cpp','faithful_eleven_actual_scope_check.cpp','check_literal_faithful_actual.cpp']
env=dict(os.environ);env['TMPDIR']=str(OUT/'tmp');builds=[];binaries={}
for name in names:
 pair=[]
 for repeat in (1,2):
  output=OUT/(Path(name).stem+'_'+str(repeat));stdout=OUT/(output.name+'.stdout');stderr=OUT/(output.name+'.stderr')
  command=['g++','-std=c++17','-O0','--param','ggc-min-expand=5','--param','ggc-min-heapsize=4096',str(CODE/name),'-lz','-o',str(output)]
  start=time.monotonic()
  with stdout.open('wb') as f,stderr.open('wb') as g:p=subprocess.run(command,stdout=f,stderr=g,env=env)
  observed={'command':command,'exit_code':p.returncode,'seconds':time.monotonic()-start,'source':ref(CODE/name),'stdout':ref(stdout),'stderr':ref(stderr)}
  if output.exists():observed['binary']=ref(output)
  (OUT/(output.name+'.observed.json')).write_text(json.dumps(observed,indent=2)+'\n');builds.append(observed)
  print(json.dumps({'source':name,'repeat':repeat,'exit_code':p.returncode,'seconds':observed['seconds']}),flush=True)
  assert p.returncode==0;pair.append(ref(output))
 assert pair[0]['sha256']==pair[1]['sha256'];binaries[name]=pair
result={'status':'PASS_REPRODUCIBLE_EQUAL_ORDER_ELEVEN_ACTUAL_BUILDS','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'derivations':ref(BASE/'split_and_derivations_verified.json'),
 'header':ref(CODE/'cup19_p9_producer.hpp'),'linker':ref(CODE/'join_faithful_actual_streaming.py'),
 'builds':builds,'binaries':binaries,'scope':'Fresh builds only; S4 control and S5 actual finite branch are separate.'}
p=BASE/'builds_o0_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
