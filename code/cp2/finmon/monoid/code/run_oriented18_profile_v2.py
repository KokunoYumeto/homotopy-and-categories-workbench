#!/usr/bin/env python3
"""Run and independently close one explicitly scoped18-arrow band-source piece."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
p=argparse.ArgumentParser();p.add_argument('m',type=int);p.add_argument('n',type=int);p.add_argument('s',type=int);p.add_argument('--tag',default='band')
a=p.parse_args();profile=[a.m,a.n,a.s]
inventory=json.loads((INPUTS/'oriented18_cost_inventory.json').read_text())
row=next(x for x in inventory['profiles'] if x['profile']==profile)
assert row['engine']=='oriented_band_S_at_most8'
control=json.loads((OUT/'engine_control_complete_verified.json').read_text())
assert control['status']=='PASS_COMPLETE_ORIENTED_ENGINE_CONTROL_AND_WIDE_LITERALS'
stem=OUT/f'm{a.m}_n{a.n}_s{a.s}_{a.tag}'
assert not any(OUT.glob(stem.name+'.*')),('preserve existing run; choose a fresh tag',str(stem))
def path(s):return Path(str(stem)+s)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
def execute(cmd,out,err):
 assert not out.exists()
 with out.open('w') as f,err.open('w') as g:
  z=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=g)
 Path(str(out)+'.exit.json').write_text(json.dumps({'command':cmd,'observed_exit_code':z.returncode},indent=2)+'\n')
 assert z.returncode==0,(cmd,z.returncode)
 return read(out)
sources=[ROOT/'monoid/code'/x for x in ['triangular18_oriented_bisets.cpp',
 'triangular18_oriented_scope_check.cpp','check_literal_bisets18_wide.cpp',
 'join_biset18_streaming.py','run_oriented18_profile_v2.py']]
sources += [ROOT/'converse/scope18/cup18_producer.hpp']
proofs=[ROOT/'monoid'/x for x in ['sections_two_object18_orientation.tex',
 'sections_small_source_oriented.tex','sections_p5_row_independent.tex',
 'sections_seventeen_retract.tex']]
bins=[Path('/tmp')/x for x in ['triangular18_oriented_bisets',
 'triangular18_oriented_scope_check','check_literal_bisets18_wide']]
source=Path(row['source_catalog']['path'])
target=ROOT/f'outputs/monoid_census/monoids_{a.n}_ordinary.tsv'
input_paths=[source,target,INPUTS/'normal_forms_complete_manifest.json',
 INPUTS/'oriented18_cost_inventory.json',OUT/'engine_control_complete_verified.json']
input_paths += [Path(x['normal_form_input']['path']) for x in row['band_families']]
binding_path=OUT/'input_build_bindings_verified.json';binding=read(binding_path)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
bound={x['path']:x['sha256'] for x in binding['inputs']}
for key in ['input_inventory','normal_forms_manifest','completed_engine_control']:
 x=binding[key];assert sha(Path(x['path']))==x['sha256'];bound[x['path']]=x['sha256']
for x in binding['engine_source_bindings']+binding['build_dependencies']:
 assert sha(Path(x['path']))==x['sha256'];bound[x['path']]=x['sha256']
for x in binding['builds']:
 for key in ['source','binary']:
  d=x[key];assert sha(Path(d['path']))==d['sha256'];bound[d['path']]=d['sha256']
for p in input_paths+bins+proofs+sources[:-2]+[sources[-1]]:
 assert str(p) in bound and sha(p)==bound[str(p)],('verified upstream or build binding',str(p))
input_paths.append(binding_path)
frozen=[info(p) for p in sources+proofs+bins+input_paths]
path('.prelaunch_verified.json').write_text(json.dumps({'status':'PASS_EXACT_VERIFIED_INPUTS_AND_BUILDS_BEFORE_LAUNCH','profile':profile,'bindings':frozen,'upstream_binding_receipt':info(binding_path)},indent=2)+'\n')
started=time.monotonic()
common=[str(a.m),str(a.n),str(a.s),str(source),str(INPUTS),str(target),str(stem)]
commands={'producer':[str(bins[0])]+common,
 'scope':[str(bins[1])]+common,
 'literal':[str(bins[2]),str(path('.certificates.tsv.gz'))],
 'stream_join':['python',str(ROOT/'monoid/code/join_biset18_streaming.py'),
 '--m',str(a.m),'--n',str(a.n),'--s',str(a.s),'--sources',str(source),
 '--right-actions',str(path('.right_actions.tsv.gz')),'--target-catalog',str(target),
 '--left-actions',str(path('.left_actions.tsv.gz')),'--certificates',str(path('.certificates.tsv.gz')),
 '--out',str(path('.stream_join_verified.json'))]}
prod=execute(commands['producer'],path('.producer.json'),path('.producer.stderr'))
assert prod['status']=='COMPLETE'
print(json.dumps({'profile':profile,'stage':'producer_complete','result':prod}),flush=True)
if prod['unexcluded']:
 path('.potential_status.json').write_text(json.dumps({'status':'POTENTIAL_REQUIRES_INDEPENDENT_CHECK',
 'producer':prod,'frozen_inputs_and_sources':frozen},indent=2)+'\n')
 raise SystemExit('Potential18-arrow witness; inspect full literal tables before proceeding.')
def check(name):
 out=path('.'+name+'_verified.json') if name!='stream_join' else path('.stream_join.stdout.json')
 data=execute(commands[name],out,path('.'+name+'.stderr'))
 if name=='stream_join':data=read(path('.stream_join_verified.json'))
 assert data['status']=='PASS';return name,data
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 checks=dict(pool.map(check,['scope','literal','stream_join']))
scope,literal,link=(checks[x] for x in ['scope','literal','stream_join'])
for k in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits',
 'left_action_scopes','raw_left_actions','biset_state_orbits','square_zero','positive_H3',
 'proper_biset_retracts','wrong_H1','wrong_H2','analytic_scope_gates']:
 assert prod[k]==scope[k],(k,prod[k],scope[k])
assert prod['retained']==prod['square_zero']+prod['positive_H3']
assert prod['biset_state_orbits']==sum(prod[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['retained']==literal['records']==link['retained_literal_categories_matched']
assert prod['right_action_state_orbits']==link['right_action_orbits_read']
assert prod['biset_state_orbits']==link['action_orbits_read']
for k in ['square_zero','positive_H3']:assert prod[k]==literal[k]
assert literal['unexcluded_records']==0
for f in frozen:assert sha(Path(f['path']))==f['sha256'],f['path']
receipt={'status':'PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE',
 'profile':profile,'producer':prod,'independent_checks':checks,
 'frozen_inputs_and_sources':frozen,'commands':commands,
 'files':[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],
 'separate_C2_source_classes_still_required_for_profile':row['separate_C2_sources'],
 'scope_note':'Only the explicitly oriented no-global-fixed-state band-source piece. It enters the joint22-profile theorem; an isolated piece is not an unrestricted exclusion of its ordered profile.',
 'seconds':time.monotonic()-started}
path('.complete_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'profile':profile,'status':receipt['status'],'seconds':receipt['seconds']}),flush=True)
