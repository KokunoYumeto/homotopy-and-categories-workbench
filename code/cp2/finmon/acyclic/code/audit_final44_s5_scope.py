#!/usr/bin/env python3
"""Full wrapper read plus fresh independent checker replay and exact closed joins."""
from pathlib import Path
import datetime,hashlib,json,subprocess,time
B=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');R=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/final_m10_projection')
D=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs/final44_s5_replay');D.mkdir(exist_ok=False)
OUT=B/'acyclic/outputs/final44_s5_scope_independent_review.json';assert not OUT.exists()
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(Path(p).read_text())
seen={}
def refs(z):
 if isinstance(z,dict):
  if {'path','sha256'}<=set(z):
   p=Path(z['path']);p=p if p.is_absolute()else(B.parent/p if p.parts[0]==B.name else B/p)
   if str(p)not in seen:seen[str(p)]=ref(p)
   a=seen[str(p)];assert a['sha256']==z['sha256']and('bytes'not in z or a['bytes']==z['bytes'])
  for v in z.values():refs(v)
 elif isinstance(z,list):
  for v in z:refs(v)
p=R/'m10_n3_s5_final_scope.complete_verified.json';z=read(p)
assert ref(p)['sha256']=='75eeac92d64cb5d1e1b052bac54fd206c2719e016981017041055a5008db0fdd'
assert z['status']=='PASS_FINAL44_S5_FINITE_SCOPE'and z['profile']==[10,3,5]
refs(z);pre=read(z['prelaunch']['path']);refs(pre)
assert z['program']==ref(B/'monoid/code/run_final_m10_projection.py')
assert z['program']['sha256']=='61012ecfefa758cbe681541d9bc263d1818a1791fb7b1bba9be4f1541a49244f'
for stage,e in z['executions'].items():
 assert e['observed_exit_code']==0
 exitpath=R/f'm10_n3_s5_final_scope.{stage}.exit.json';assert read(exitpath)==e
 if stage!='stream_join':
  value=read(e['stdout']['path']);assert value==(z['producer']if stage=='producer'else z['independent_checks'][stage])
prod=z['producer'];scope=z['independent_checks']['scope'];lit=z['independent_checks']['literal'];link=z['independent_checks']['stream_join']
assert prod['source_monoids']==44 and prod['unexcluded']==0 and prod['retained']==3474
assert prod['biset_state_orbits']==32450==19786+9190+3474
for k in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts','square_zero','positive_H3','analytic_scope_gates']:assert prod[k]==scope[k]
assert prod['retained']==lit['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==scope['full_left_stream_records']==link['action_orbits_read']
assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==scope['omitted_reported_raw_weights']==0 and scope['analytically_omitted_reasons']=={}
assert lit['unexcluded_records']==0 and lit['square_zero']==3474 and lit['positive_H3']==0
assert (R/'m10_n3_s5_final_scope.potentials.tsv').stat().st_size==0
replays={}
for stage in ['scope','literal','stream_join']:
 cmd=list(z['executions'][stage]['command'])
 if stage=='stream_join':cmd[-1]=str(D/'stream_join.json')
 t=time.monotonic();run=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=B)
 op=D/(stage+'.stdout');ep=D/(stage+'.stderr');op.write_bytes(run.stdout);ep.write_bytes(run.stderr)
 observed={'command':cmd,'observed_exit_code':run.returncode,'seconds':time.monotonic()-t,'stdout':ref(op),'stderr':ref(ep)}
 (D/(stage+'.exit.json')).write_text(json.dumps(observed,indent=2)+'\n');assert run.returncode==0
 got=read(D/'stream_join.json')if stage=='stream_join'else json.loads(run.stdout)
 old=z['independent_checks'][stage]
 assert {k:v for k,v in got.items()if k!='seconds'}=={k:v for k,v in old.items()if k!='seconds'}
 replays[stage]=observed
prior=B/'acyclic/outputs/final44_engine_guard_build_independent_review.json'
result={'status':'PASS_FULL_FINAL44_RUNNER_AND_CLOSED_S5_SCOPE_LITERAL_STREAM_REPLAY','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source':ref(__file__),'runner':z['program'],'projection':z['projection'],'builds':z['builds'],'control':ref(p),'prior_source_build_review':ref(prior),
 'producer_counts':prod,'fresh_checker_executions':replays,'verified_bindings':list(seen.values()),
 'full_runner_findings':['All source/proof/input/build hashes are checked before any child, with exact44 local/full mapping and zero flags.','S5 requires this exact runner, projection, build and closedS4 receipt to be present in a source-bound root review.','All four child exits are observed and recorded; no failure or unexcluded literal can produce a complete receipt.','Independent scope totals, literal equations, action/certificate joins and zero potentials are required, followed by a final dependency rehash.','Fresh tag prefixes preserve prior attempts and never merge incomplete streams.'],
 'scope':'This independently closed S5 finite scope excludes all44 projected band sources at M10,N3,S5. The remaining proof partition and14 nontrivial-minimal-group pieces are separate whole-budget premises.'}
physical=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs')/OUT.name;assert not physical.exists();physical.write_text(json.dumps(result,indent=2)+'\n');OUT.symlink_to(physical)
print(json.dumps(ref(OUT)))
