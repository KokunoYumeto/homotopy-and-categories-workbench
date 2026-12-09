#!/usr/bin/env python3
"""Fresh seven-state control and eight-state P5/P5 finite scope pipeline."""
from pathlib import Path
import concurrent.futures,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_p5')
OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def load(p):return json.loads(p.read_text())
def run(cmd,stdout,stderr):
 assert not stdout.exists(),('preserve existing output',str(stdout))
 with stdout.open('w') as f,stderr.open('w') as g:
  z=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=g)
 assert z.returncode==0,(cmd,z.returncode)
 return load(stdout)
sources=[ROOT/'monoid/code'/x for x in ['p5_double_eighteen.cpp',
 'p5_double_eighteen_check.cpp','check_literal_p5_double18.cpp',
 'join_biset_streams18.py','run_p5_double18.py']]
sources+=[ROOT/'converse/scope18/cup18_producer.hpp',
 ROOT/'monoid/sections_p5_double_eighteen.tex']
binaries=[Path('/tmp')/x for x in ['p5_double_eighteen',
 'p5_double_eighteen_check','check_literal_p5_double18']]
frozen=[info(p) for p in sources+binaries]
target=ROOT/'outputs/monoid_census/monoids_5_ordinary.tsv'
for s in [7,8]:
 start=time.monotonic();stem=OUT/f'p5_p5_s{s}';path=lambda x:Path(str(stem)+x)
 normal=ROOT/'outputs/p5_bisets/right_acts_7.tsv' if s==7 else ROOT/'monoid/certificates/p5_small_targets/right_acts_8.tsv'
 input_info=[info(normal),info(target)]
 command=[str(binaries[0]),str(s),'5',str(normal),str(target),str(stem)]
 producer=run(command,path('.producer.json'),path('.producer.stderr'))
 assert producer['status']=='COMPLETE'
 print(json.dumps({'states':s,'stage':'producer_complete','result':producer}),flush=True)
 if producer['unexcluded']:
  path('.potential_status.json').write_text(json.dumps({'status':'UNEXCLUDED_CANDIDATES_NEED_INDEPENDENT_CHECK','producer':producer,'sources':frozen,'inputs':input_info},indent=2)+'\n')
  raise SystemExit('POTENTIAL CANDIDATE: inspect retained literal tables')
 stages={
  'scope':[str(binaries[1]),str(s),'5',str(normal),str(target),str(path('.actions.tsv.gz'))],
  'literal':[str(binaries[2]),str(path('.certificates.tsv.gz'))],
  'stream_join':['python',str(ROOT/'monoid/code/join_biset_streams18.py'),
    '--m','5','--n','5','--s',str(s),'--p5-band-input',str(normal),
    '--target-catalog',str(target),'--left-actions',str(path('.actions.tsv.gz')),
    '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))]}
 def check(name):
  out=path('.'+name+'_verified.json') if name!='stream_join' else path('.stream_join.stdout.json')
  data=run(stages[name],out,path('.'+name+'.stderr'))
  if name=='stream_join':data=load(path('.stream_join_verified.json'))
  assert data['status']=='PASS',name
  return name,data
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  receipts=dict(pool.map(check,stages))
 scope,literal,link=(receipts[k] for k in ['scope','literal','stream_join'])
 for key in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:
  assert producer[key]==scope[key],(s,key)
 assert producer['retained']==literal['records']==link['retained_literal_categories_matched']
 assert producer['state_orbits']==link['action_orbits_read']
 assert producer['square_zero']==scope['retained_zero_square']==literal['square_zero']
 assert producer['positive_H3']==scope['retained_positive_H3']==literal['positive_H3']
 assert literal['unexcluded_records']==0
 regression=None
 if s==7:
  old=Path('/tmp/FINMON_CP2_p5_bisets/p5_p5_7.scope.jsonl')
  oldrows={r['right_index']:r for r in map(json.loads,old.read_text().splitlines())}
  newrows=list(map(json.loads,path('.scope.jsonl').read_text().splitlines()))
  for r in newrows:
   z=oldrows[r['right_index']]
   for x,y in [('raw_actions','raw_left_actions'),('state_orbits','left_orbits'),
      ('orbit_weight_sum','orbit_weight_sum'),('right_automorphisms','right_automorphisms'),
      ('retained','retained'),('square_zero','square_zero'),('positive_H3','positive_H3'),('unexcluded','unexcluded')]:
    assert r[x]==z[y],(s,r['right_index'],x,r[x],z[y])
  regression={'status':'PASS_EXACT_ALL_INCLUDED_RIGHT_SCOPES_AGAINST_PREVIOUS_FULL_CENSUS',
              'included_right_scopes':len(newrows),'previous_complete_scope':info(old)}
 for record in frozen+input_info:
  assert sha(Path(record['path']))==record['sha256'],('changed dependency',record['path'])
 files=[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()]
 complete={'status':'PASS_COMPLETE_P5_P5_SCOPE_AT_SPECIFIED_STATES',
    'profile':[5,5,s],'producer':producer,'independent_checks':receipts,
    'seven_state_regression':regression,'sources_and_binaries':frozen,
    'inputs':input_info,'files':files,'commands':{'producer':command,**stages},
    'seconds':time.monotonic()-start,
    'scope_note':'P5/P5 portion only. Other order-five opposite monoids remain separate.'}
 path('.complete_verified.json').write_text(json.dumps(complete,indent=2)+'\n')
 print(json.dumps({'states':s,'status':complete['status'],'seconds':complete['seconds']}),flush=True)
