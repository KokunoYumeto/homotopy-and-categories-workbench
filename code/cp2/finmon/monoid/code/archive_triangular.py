#!/usr/bin/env python3
"""Require all independent receipts, then archive exact new triangular streams.
Large finalized bytes remain under /tmp behind unchanged deliverable paths;
root's packaging follows these symlinks. No checkpoint ZIP is modified.
"""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent
INPUT=Path('/tmp/FINMON_CP2_triangular_inputs');RUNS=Path('/tmp/FINMON_CP2_triangular_runs')
DESTI=ROOT/'certificates/triangular_inputs';DESTR=ROOT/'certificates/triangular_runs'
DESTI.mkdir(exist_ok=True);DESTR.mkdir(exist_ok=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def preserve(p,q):
 before=digest(p);q.parent.mkdir(parents=True,exist_ok=True)
 if q.exists() or q.is_symlink():
  assert digest(q)==before,(p,q,'existing different bytes')
 elif p.stat().st_size>100000:q.symlink_to(p.resolve())
 else:shutil.copyfile(p,q)
 assert digest(q)==before
 return {'file':str(q.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':before,'is_same_path_symlink':q.is_symlink()}
input_receipt=json.loads((INPUT/'input_manifest.json').read_text());assert input_receipt['status']=='PASS_COMPLETE_NORMAL_FORMS_AND_SOURCE_COORDINATES'
input_files=[preserve(p,DESTI/p.name) for p in sorted(INPUT.iterdir()) if p.is_file()]
profiles=[(8,4,4),(7,5,4),(6,6,4),(8,3,5),(7,4,5),(6,5,5),(7,3,6),(6,4,6)]
records=[];files=[];aggregate={}
for m,n,s in profiles:
 stem=f'm{m}_n{n}_s{s}'
 run=json.loads((RUNS/(stem+'.out')).read_text());scope=json.loads((RUNS/(stem+'.scope_verified.json')).read_text());literal=json.loads((RUNS/(stem+'.literal_verified.json')).read_text());join=json.loads((RUNS/(stem+'.stream_join_verified.json')).read_text())
 assert run['status']=='COMPLETE' and scope['status']==literal['status']==join['status']=='PASS'
 assert run['unexcluded']==literal['unexcluded_records']==0
 for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:assert run[k]==scope[k],(stem,k)
 assert run['retained']==literal['records']==join['retained_literal_categories_matched']
 assert run['biset_state_orbits']==join['action_orbits_read']
 assert run['square_zero']==literal['square_zero'] and run['positive_H3']==literal['positive_H3']
 for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','retained','square_zero','positive_H3','wrong_H1','wrong_H2']:aggregate[k]=aggregate.get(k,0)+run[k]
 for k in ['associativity_equations','cocycle_equations','primitive_equations']:aggregate[k]=aggregate.get(k,0)+literal[k]
 records.append({'profile':[m,n,s],'producer':run,'independent_scope':scope,'independent_literal':literal,'independent_stream_join':join})
 for p in sorted(RUNS.glob(stem+'.*')):files.append(preserve(p,DESTR/p.name))
# Explicit incomplete diagnostic; no completed receipt or prefix is asserted.
interrupted=[]
for p in sorted(RUNS.glob('m6_n3_s7.*')):interrupted.append(preserve(p,DESTR/'incomplete_m6_n3_s7'/p.name))
stop={'status':'INCOMPLETE_NOT_USED','profile':[6,3,7],'reason':'Producer stopped at its explicit E<=6000 centralizer memory guard; gzip outputs may lack complete footers. No prefix is used.','complete_replacement':'CP2:A-baseline-right-zero-three-six in converse/scope17/graph_localization.tex','files':interrupted}
(DESTR/'incomplete_m6_n3_s7/status.json').write_text(json.dumps(stop,indent=2)+'\n')
external={}
for n in [3,4,5,6]:
 p=BASE/f'outputs/monoid_census/monoids_{n}_ordinary.tsv';external[f'ordinary_target_{n}']={'path':str(p.relative_to(BASE)),'sha256':digest(p)}
for label,path in [('literal_checker','code/check_p5_bisets_all_sizes.cpp'),('cup_producer','code/linear17_cup_producer.hpp'),('positive_source_census','outputs/positive_corners/complete.json'),('positive_source_census_check','outputs/positive_corners/independent_check.json')]:
 p=BASE/path;external[label]={'path':path,'sha256':digest(p)}
manifest={'status':'COMPLETE_EIGHT_FINITE_PROFILES_WITH_INDEPENDENT_SCOPE_LITERAL_AND_LINKAGE_CHECKS','aggregate':aggregate,'profiles':records,'inputs':input_files,'outputs':files,'external_dependencies':external,'runtime_path_map':{str(INPUT):str(DESTI.relative_to(BASE)),str(RUNS):str(DESTR.relative_to(BASE))},'source_codes':{p.name:digest(p) for p in [ROOT/'code/triangular_band_inputs.py',ROOT/'code/triangular_bisets.cpp',ROOT/'code/triangular_scope_check.cpp',ROOT/'code/join_biset_streams.py']},'ninth_profile':'Analytically covered by CP2:A-baseline-right-zero-three-six; no incomplete computation is a premise.'}
(DESTR/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'status':manifest['status'],'aggregate':aggregate,'completed_bytes':sum(x['bytes'] for x in files)+sum(x['bytes'] for x in input_files),'incomplete_bytes':sum(x['bytes'] for x in interrupted)},indent=2))
