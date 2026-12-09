#!/usr/bin/env python3
"""Sequential observed, reproducible builds; no finite production is launched."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
CODE=ROOT/'monoid/code'
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
BUILD=OUT/'builds';BUILD.mkdir(exist_ok=False)
(BUILD/'tmp').mkdir()
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
deriv=json.loads((OUT/'engine_derivations.json').read_text())
assert deriv['status']=='EXACT_SQUARE_ONLY_ENGINE_DERIVATIONS_CONTROLS_PENDING'
for item in deriv['derivations']:
 for key in ('parent','child'):
  assert ref(item[key]['path'])==item[key]
inputs=json.loads((OUT/'inputs_verified.json').read_text())
assert inputs['status']=='PASS_LITERAL101_HULL_AND_COMPLETE_TWO_THROUGH_FIVE_STATE_INPUTS'
env=dict(os.environ);env['TMPDIR']=str(BUILD/'tmp')
sources=['faithful_hull_square_bisets.cpp','faithful_hull_square_scope_check.cpp','check_literal_hull_squares.cpp','replay_hull_square_controls.cpp']
commands=[];binaries={}
for name in sources:
 pair=[]
 for repeat in (1,2):
  output=BUILD/(Path(name).stem+'_'+str(repeat))
  command=['g++','-std=c++17','-O1','--param','ggc-min-expand=5','--param','ggc-min-heapsize=4096',str(CODE/name),'-lz','-o',str(output)]
  log=BUILD/(output.name+'.build')
  start=time.monotonic()
  with log.with_suffix('.stdout').open('wb') as out,log.with_suffix('.stderr').open('wb') as err:
   result=subprocess.run(command,stdout=out,stderr=err,env=env)
  observed={'command':command,'exit_code':result.returncode,'seconds':time.monotonic()-start,
   'source':ref(CODE/name),'stdout':ref(log.with_suffix('.stdout')),'stderr':ref(log.with_suffix('.stderr'))}
  if output.exists():observed['binary']=ref(output)
  (BUILD/(output.name+'.observed.json')).write_text(json.dumps(observed,indent=2)+'\n')
  commands.append(observed)
  print(json.dumps({'source':name,'repeat':repeat,'exit_code':result.returncode,'seconds':observed['seconds']}),flush=True)
  assert result.returncode==0,observed
  pair.append(ref(output))
 assert pair[0]['sha256']==pair[1]['sha256'],(name,pair)
 binaries[name]=pair
result={'status':'PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'derivations':ref(OUT/'engine_derivations.json'),'inputs':ref(OUT/'inputs_verified.json'),
 'header':ref(CODE/'cup19_hull_square_producer.hpp'),'linker':ref(CODE/'join_hull_square_streaming.py'),
 'builds':commands,'binaries':binaries,'scope':'Builds only; executable controls and finite production are separate.'}
(OUT/'builds_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(ref(OUT/'builds_verified.json')),flush=True)
