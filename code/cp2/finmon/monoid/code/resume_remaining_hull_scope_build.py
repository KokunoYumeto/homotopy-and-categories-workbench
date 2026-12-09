#!/usr/bin/env python3
"""Sequential double builds for the guard-only successors; preserve failures."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,resource,subprocess,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hull_square11')
OLD=BASE.parent/'faithful_hull_square11'
ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True);args=ap.parse_args()
assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
BUILD=BASE/('builds_'+args.tag);BUILD.mkdir(exist_ok=False);(BUILD/'tmp').mkdir()
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
deriv=json.loads((BASE/'engine_derivations.json').read_text())
assert deriv['status']=='PASS_EXACT_TWO_EDITS_PER_ENGINE_SCOPE_AND_METADATA_ONLY'
for d in deriv['derivatives']:
 assert ref(d['parent']['path'])==d['parent'] and ref(d['successor']['path'])==d['successor']
 s=Path(d['parent']['path']).read_text()
 for a,b in d['exact_replacements']:assert s.count(a)==1;s=s.replace(a,b)
 assert s==Path(d['successor']['path']).read_text()
for k in ('input_manifest','unchanged_header','unchanged_literal_checker','unchanged_linker'):assert ref(deriv[k]['path'])==deriv[k]
old=json.loads((OLD/'builds_verified.json').read_text());assert old['status']=='PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS'
literal=old['binaries']['check_literal_hull_squares.cpp'];assert len(literal)==2 and literal[0]['sha256']==literal[1]['sha256']
for b in literal:
 assert ref(b['path'])==b
 stage=next(x for x in old['builds'] if x.get('binary')==b)
 assert stage['exit_code']==0 and ref(stage['source']['path'])==stage['source']==deriv['unchanged_literal_checker']
env=dict(os.environ);env['TMPDIR']=str(BUILD/'tmp');stages=[];binaries={}
prior_pair=[]
for repeat in (1,2):
 observed=BASE/'builds_first'/('remaining_hull_square_bisets_'+str(repeat)+'.observed.json')
 row=json.loads(observed.read_text());assert row['exit_code']==0
 for key in ('source','stdout','stderr','binary'):assert ref(row[key]['path'])==row[key]
 assert row['source']==ref(CODE/'remaining_hull_square_bisets.cpp')
 assert row['command'][-2:]==['-o',row['binary']['path']]
 stages.append(row);prior_pair.append(row['binary'])
assert prior_pair[0]['sha256']==prior_pair[1]['sha256']
binaries['remaining_hull_square_bisets.cpp']=prior_pair
failure=json.loads((BASE/'builds_first/remaining_hull_square_scope_check_1.observed.json').read_text())
assert failure['exit_code']==1
for key in ('source','stdout','stderr'):assert ref(failure[key]['path'])==failure[key]
assert failure['source']==ref(CODE/'remaining_hull_square_scope_check.cpp')

for name in ['remaining_hull_square_scope_check.cpp']:
 pair=[]
 for repeat in (1,2):
  output=BUILD/(Path(name).stem+'_'+str(repeat));stdout=BUILD/(output.name+'.stdout');stderr=BUILD/(output.name+'.stderr')
  command=['g++','-std=c++17','-O1','--param','ggc-min-expand=5','--param','ggc-min-heapsize=4096',str(CODE/name),'-lz','-o',str(output)]
  before=time.monotonic()
  with stdout.open('wb') as f,stderr.open('wb') as g:proc=subprocess.run(command,stdout=f,stderr=g,env=env)
  row={'command':command,'exit_code':proc.returncode,'seconds':time.monotonic()-before,'source':ref(CODE/name),'stdout':ref(stdout),'stderr':ref(stderr)}
  if output.exists():row['binary']=ref(output)
  (BUILD/(output.name+'.observed.json')).write_text(json.dumps(row,indent=2)+'\n');stages.append(row)
  print(json.dumps({'source':name,'repeat':repeat,'exit_code':proc.returncode,'seconds':row['seconds']}),flush=True)
  assert proc.returncode==0,row;pair.append(ref(output))
 assert pair[0]['sha256']==pair[1]['sha256'];binaries[name]=pair
capacities=[]
for m in range(7,12):
 for s in range(2,6):
  a,b=m-1,2;pairs=a*a+b*b+s*(a+b);triples=a**3+b**3+s*(a*a+a*b+b*b)
  assert m+3+s<=19 and pairs<=256 and triples<=2048
  capacities.append({'profile':[m,3,s],'normalized_pairs':pairs,'normalized_triples':triples})
result={'status':'PASS_REPRODUCIBLE_REMAINING_HULL_GUARD_BUILDS','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'derivations':ref(BASE/'engine_derivations.json'),'inputs':ref(BASE/'inputs_verified.json'),
 'header':deriv['unchanged_header'],'linker':deriv['unchanged_linker'],'builds':stages,'binaries':binaries,
 'unchanged_literal_build_receipt':ref(OLD/'builds_verified.json'),'unchanged_literal_binaries':literal,
 'unchanged_literal_source':deriv['unchanged_literal_checker'],'capacities':capacities,
 'scope':'Reproducible builds only; full legacy controls and all new finite production remain separate.'}
p=BASE/('builds_'+args.tag+'_verified.json');assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
