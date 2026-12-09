#!/usr/bin/env python3
"""Bind both completed v1 profiles to upstream inputs and root-observed builds."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
def read(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
bindingpath=OUT/'input_build_bindings_verified.json';binding=read(bindingpath)
rootpath=ROOT/'outputs/oriented18_root_reproducible_builds.json';root=read(rootpath)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
assert root['status']=='PASS_ROOT_THREE_FRESH_BUILDS_WITH_OBSERVED_ZERO_EXITS'
assert root['bound_input_build_audit']['sha256']==sha(bindingpath)
bound={x['path']:x['sha256'] for x in binding['inputs']+binding['engine_source_bindings']+binding['build_dependencies']}
for k in ['input_inventory','normal_forms_manifest','completed_engine_control']:
 x=binding[k];bound[x['path']]=x['sha256']
for b in root['builds']:
 assert b['observed_exit_code']==0
 for k in ['source_before','independent_binary','live_binary']:
  d=b[k];assert sha(Path(d['path']))==d['sha256'];bound[d['path']]=d['sha256']
 assert b['independent_binary']['sha256']==b['live_binary']['sha256']
assert sha(Path(root['header']['path']))==root['header']['sha256']
profiles=[]
for m,n,s in [(5,7,6),(6,7,5)]:
 p=OUT/f'm{m}_n{n}_s{s}_band.complete_verified.json';d=read(p)
 assert d['status']=='PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE'
 assert d['profile']==[m,n,s] and d['separate_C2_source_classes_still_required_for_profile']==0
 checked=[]
 for x in d['frozen_inputs_and_sources']:
  q=Path(x['path']);assert sha(q)==x['sha256'],q
  if q.name!='run_oriented18_profile.py':assert bound[str(q)]==x['sha256'],q
  checked.append(x)
 for x in d['files']:assert sha(Path(x['path']))==x['sha256'],x['path']
 prod=d['producer'];scope=d['independent_checks']['scope'];literal=d['independent_checks']['literal'];link=d['independent_checks']['stream_join']
 assert prod['unexcluded']==literal['unexcluded_records']==0
 for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
  'raw_left_actions','biset_state_orbits','square_zero','positive_H3','proper_biset_retracts',
  'wrong_H1','wrong_H2','analytic_scope_gates']:assert prod[k]==scope[k],k
 assert prod['retained']==literal['records']==link['retained_literal_categories_matched']
 assert prod['biset_state_orbits']==link['action_orbits_read']
 assert prod['right_action_state_orbits']==link['right_action_orbits_read']
 for x in link['inputs'].values():assert sha(Path(x['path']))==x['sha256'],x['path']
 profiles.append({'profile':[m,n,s],'closed_receipt':info(p),'checked_bindings':checked,
  'literal_orbits':prod['biset_state_orbits'],'retained':prod['retained'],
  'square_zero':prod['square_zero'],'positive_H3':prod['positive_H3']})
result={'status':'PASS_TWO_COMPLETED_V1_PROFILE_UPSTREAM_AND_ROOT_BUILD_BINDINGS',
 'profiles':profiles,'upstream_input_and_build_binding':info(bindingpath),
 'root_observed_build_receipt':info(rootpath),'program':info(Path(__file__)),
 'scope_note':'This is an immutable postlaunch identity audit for the two jobs started before the v2 prelaunch gate. Both are complete jointly oriented pieces; neither is asserted to be an isolated unrestricted ordered-profile exclusion.'}
(OUT/'first_two_v1_runs_binding_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profiles':[x['profile'] for x in profiles]}))
