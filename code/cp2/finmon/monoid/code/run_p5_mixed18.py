#!/usr/bin/env python3
"""Complete mixed-five seven-state control and eight-state scope pipeline."""
from pathlib import Path
import concurrent.futures,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_p5')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
def execute(cmd,out,err):
 assert not out.exists(),('preserve earlier output',str(out))
 with out.open('w') as f,err.open('w') as g:
  z=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=g)
 assert z.returncode==0,(cmd,z.returncode)
 return read(out)
sources=[ROOT/'monoid/code'/x for x in ['p5_mixed_eighteen.cpp',
 'p5_mixed_eighteen_check.cpp','check_literal_p5_double18.cpp',
 'join_biset_streams18.py','run_p5_mixed18.py']]
sources+=[ROOT/'converse/scope18/cup18_producer.hpp',
 ROOT/'monoid/sections_p5_mixed_eighteen_scope.tex']
bins=[Path('/tmp')/x for x in ['p5_mixed_eighteen',
 'p5_mixed_eighteen_check','check_literal_p5_double18']]
frozen=[info(p) for p in sources+bins]
target=ROOT/'outputs/monoid_census/monoids_5_ordinary.tsv'
for s in [7,8]:
 start=time.monotonic();stem=OUT/f'p5_mixed_s{s}';path=lambda suffix:Path(str(stem)+suffix)
 normal=ROOT/'outputs/p5_bisets/right_acts_7.tsv' if s==7 else ROOT/'monoid/certificates/p5_small_targets/right_acts_8.tsv'
 inputs=[info(normal),info(target)]
 cmd=[str(bins[0]),str(s),'5',str(normal),str(target),str(stem)]
 prod=execute(cmd,path('.producer.json'),path('.producer.stderr'))
 assert prod['status']=='COMPLETE'
 print(json.dumps({'states':s,'stage':'producer_complete','result':prod}),flush=True)
 if prod['unexcluded']:
  path('.potential_status.json').write_text(json.dumps({'status':'UNEXCLUDED_CANDIDATES_REQUIRE_INDEPENDENT_CHECK','producer':prod,'sources':frozen,'inputs':inputs},indent=2)+'\n')
  raise SystemExit('POTENTIAL CANDIDATE: inspect retained literal tables')
 commands={
 'scope':[str(bins[1]),str(s),'5',str(normal),str(target),str(path('.actions.tsv.gz'))],
 'literal':[str(bins[2]),str(path('.certificates.tsv.gz'))],
 'stream_join':['python',str(ROOT/'monoid/code/join_biset_streams18.py'),
 '--m','5','--n','5','--s',str(s),'--p5-band-input',str(normal),
 '--target-catalog',str(target),'--left-actions',str(path('.actions.tsv.gz')),
 '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))]}
 def check(name):
  out=path('.'+name+'_verified.json') if name!='stream_join' else path('.stream_join.stdout.json')
  data=execute(commands[name],out,path('.'+name+'.stderr'))
  if name=='stream_join':data=read(path('.stream_join_verified.json'))
  assert data['status']=='PASS';return name,data
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:checks=dict(pool.map(check,commands))
 scope,literal,link=(checks[x] for x in ['scope','literal','stream_join'])
 for key in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:
  assert prod[key]==scope[key],(s,key)
 assert prod['retained']==literal['records']==link['retained_literal_categories_matched']
 assert prod['state_orbits']==link['action_orbits_read']
 assert prod['square_zero']==scope['retained_zero_square']==literal['square_zero']
 assert prod['positive_H3']==scope['retained_positive_H3']==literal['positive_H3']
 assert literal['unexcluded_records']==0
 control=None
 if s==7:
  prior=ROOT/'monoid/certificates/mixed5/mixed5.scope.jsonl'
  old={(r['right_index'],r['monoid_index']):r for r in map(json.loads,prior.read_text().splitlines())}
  new=list(map(json.loads,path('.scope.jsonl').read_text().splitlines()))
  assert len(old)==len(new)==504
  for r in new:
   z=old[r['right_index'],r['monoid_index']]
   for key in ['raw_actions','state_orbits','orbit_weight_sum','right_automorphisms',
     'centralizer_size','retained','square_zero','positive_H3','unexcluded']:
    assert r[key]==z[key],(s,r['right_index'],r['monoid_index'],key)
  control={'status':'PASS_EXACT_ALL504_PRIOR_COMPLETE_SCOPES','prior_scope':info(prior)}
 for dep in frozen+inputs:assert sha(Path(dep['path']))==dep['sha256'],dep['path']
 complete={'status':'PASS_COMPLETE_MIXED_FIVE_SCOPE_AT_SPECIFIED_STATES',
  'profile':[5,5,s],'producer':prod,'independent_checks':checks,
  'seven_state_control':control,'sources_and_binaries':frozen,'inputs':inputs,
  'files':[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],
  'commands':{'producer':cmd,**commands},'seconds':time.monotonic()-start,
  'scope_note':'Mixed five-element corners only. P5/P5 is a separate completed piece.'}
 path('.complete_verified.json').write_text(json.dumps(complete,indent=2)+'\n')
 print(json.dumps({'states':s,'status':complete['status'],'seconds':complete['seconds']}),flush=True)
