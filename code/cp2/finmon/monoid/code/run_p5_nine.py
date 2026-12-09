#!/usr/bin/env python3
"""Prelaunch-bound separate nine-state P5 scope with independent closure checks."""
from pathlib import Path
import concurrent.futures,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
stem=OUT/'p5_n4_s9';path=lambda s:Path(str(stem)+s)
assert not any(OUT.glob(stem.name+'.*')),'Preserve previous outputs.'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
controlpath=OUT/'p5_nine_engine_control_verified.json';control=read(controlpath)
assert control['status']=='PASS_COMPLETE_P5_NINE_ENGINE_EIGHT_STATE_CONTROL_AND_BUILDS'
derivpath=OUT/'p5_nine_engine_inputs_derivation.json';assert sha(derivpath)==control['source_and_input_derivation']['sha256']
deriv=read(derivpath)
for d in deriv['source_derivations']:
 assert sha(Path(d['new_path']))==d['new_sha256']
for d in deriv['proofs']:assert sha(Path(d['path']))==d['sha256']
family=next(x for x in deriv['inputs'] if x['states']==9)
right=Path(family['input']);assert sha(right)==family['input_sha256']
base=Path(family['source_band_input']);assert sha(base)==family['source_band_sha256']
nfpath=base.parent/'normal_forms_complete_manifest.json';nf=read(nfpath)
z=next(x for x in nf['families'] if (x['rows'],x['columns'],x['states'])==(2,2,9))
assert z['tsv_sha256']==sha(base) and z['normal_forms']==62
assert right.read_text()==''.join(' '.join(line.split()[3:])+'\n' for line in base.read_text().splitlines())
target=ROOT/'outputs/monoid_census/monoids_4_ordinary.tsv'
assert sha(target)==control['independent_exact_link']['inputs']['target_catalog']['sha256']
bindings=[]
for build in control['builds']:
 assert build['observed_exit_code']==0
 for key in ['source_before','live_binary']:
  d=build[key];assert sha(Path(d['path']))==d['sha256'];bindings.append(d)
for key in ['cup_header','literal_checker','literal_checker_binary','stream_linker']:
 d=control[key];assert sha(Path(d['path']))==d['sha256'];bindings.append(d)
bindings += [info(p) for p in [controlpath,derivpath,right,base,nfpath,target,Path(__file__)]]
path('.prelaunch_verified.json').write_text(json.dumps({'status':'PASS_S9_CONTROL_INPUT_AND_BUILD_BINDINGS_BEFORE_LAUNCH',
 'profile':[5,4,9],'required_finite_right_forms':54,'required_target_monoids':6,'bindings':bindings},indent=2)+'\n')
commands={'producer':['/tmp/p5_nine_bisets','9','4',str(right),str(target),str(stem)],
 'scope':['/tmp/p5_nine_scope_check','9','4',str(right),str(target),str(path('.actions.tsv.gz'))],
 'literal':['/tmp/check_literal_bisets18_wide',str(path('.certificates.tsv.gz'))],
 'stream_join':['python',str(ROOT/'monoid/code/join_biset_streams18.py'),'--m','5','--n','4','--s','9',
 '--p5-band-input',str(right),'--target-catalog',str(target),'--left-actions',str(path('.actions.tsv.gz')),
 '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))]}
def execute(cmd,out,err):
 assert not out.exists();started=time.monotonic()
 with out.open('w') as f,err.open('w') as g:z=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=g)
 Path(str(out)+'.exit.json').write_text(json.dumps({'command':cmd,'observed_exit_code':z.returncode,'seconds':time.monotonic()-started},indent=2)+'\n')
 assert z.returncode==0,(cmd,z.returncode)
 return read(out)
start=time.monotonic();prod=execute(commands['producer'],path('.producer.json'),path('.producer.stderr'))
assert prod['status']=='COMPLETE'
print(json.dumps({'stage':'producer_complete','result':prod}),flush=True)
if prod['unexcluded']:
 path('.potential_status.json').write_text(json.dumps({'status':'POTENTIAL_REQUIRES_INDEPENDENT_CHECK','producer':prod},indent=2)+'\n')
 raise SystemExit('Potential eighteen-arrow witness: inspect exact tables.')
def check(name):
 out=path('.'+name+'_verified.json') if name!='stream_join' else path('.stream_join.stdout.json')
 d=execute(commands[name],out,path('.'+name+'.stderr'))
 if name=='stream_join':d=read(path('.stream_join_verified.json'))
 assert d['status']=='PASS';return name,d
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:checks=dict(pool.map(check,['scope','literal','stream_join']))
scope,lit,link=(checks[k] for k in ['scope','literal','stream_join'])
for k in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:assert prod[k]==scope[k],k
assert scope['enumerated_scopes']==54*6
assert prod['retained']==lit['records']==link['retained_literal_categories_matched']
assert prod['state_orbits']==link['action_orbits_read']
assert prod['square_zero']==scope['retained_zero_square']==lit['square_zero']
assert prod['positive_H3']==scope['retained_positive_H3']==lit['positive_H3']
assert lit['unexcluded_records']==0
for d in bindings:assert sha(Path(d['path']))==d['sha256'],d['path']
result={'status':'PASS_COMPLETE_JOINTLY_ORIENTED_P5_NINE_STATE_PROFILE','profile':[5,4,9],
 'producer':prod,'independent_checks':checks,'commands':commands,'bindings':bindings,
 'files':[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],
 'seconds':time.monotonic()-start,'scope_note':'Separate complete nine-state piece in the joint22-profile orientation. No isolated unrestricted profile exclusion is inferred before the full joint join.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'seconds':result['seconds']}),flush=True)
