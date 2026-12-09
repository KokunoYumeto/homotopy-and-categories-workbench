#!/usr/bin/env python3
"""Close a fresh jointly oriented band-source piece using checked combined cuts.

No earlier partial attempt is a premise. Nontrivial minimal-group pieces are
reported separately and must be joined before claiming the whole budget.
"""
from pathlib import Path
import argparse,collections,datetime,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
BASE=RUNS/'refined_small_corners'
INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
parser=argparse.ArgumentParser()
for name in ['m','n','s']:parser.add_argument(name,type=int)
parser.add_argument('--review',type=Path,action='append',required=True)
parser.add_argument('--tag',default='refined_proofs')
args=parser.parse_args();M,N,S=args.m,args.n,args.s;profile=[M,N,S]
assert profile in [[8,3,7],[9,3,6],[10,3,5]]
assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
stem=BASE/f'm{M}_n{N}_s{S}_{args.tag}'
assert not any(BASE.glob(stem.name+'.*')),'Preserve every earlier attempt; use a fresh tag.'
def path(suffix):return Path(str(stem)+suffix)
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
def resolve(value):
 p=Path(value)
 return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
verified={}
def verify(value):
 if isinstance(value,dict):
  if 'path' in value and 'sha256' in value:
   p=resolve(value['path'])
   if str(p) not in verified:verified[str(p)]=info(p)
   assert verified[str(p)]['sha256']==value['sha256'],str(p)
   if 'bytes' in value:assert verified[str(p)]['bytes']==value['bytes'],str(p)
  for v in value.values():verify(v)
 elif isinstance(value,list):
  for v in value:verify(v)
def observe(command,label):
 out,err=path('.'+label+'.stdout'),path('.'+label+'.stderr')
 assert not out.exists() and not err.exists();start=time.monotonic()
 with out.open('w') as f,err.open('w') as g:
  proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   time.sleep(.2)
 result={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
  'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
  'stdout':info(out),'stderr':info(err)}
 path('.'+label+'.exit.json').write_text(json.dumps(result,indent=2)+'\n');assert code==0,result
 print(json.dumps({'profile':profile,'stage':label,'observed_exit_code':code,'seconds':result['wall_seconds']}),flush=True)
 return out,result

graph_path=RUNS/'graph_source_r3/inputs_and_engine_derivations.json';graph=read(graph_path);verify(graph)
assert graph['status']=='PASS_EXACT_GRAPH_SOURCE_FLAGS_AND_FIVE_EDIT_R3_ENGINE_DERIVATIONS'
grow=next(x for x in graph['orders'] if x['order']==M)
source=Path(grow['source']['path'])
flag_manifest_path=BASE/'proof_flags_verified.json';flag_manifest=read(flag_manifest_path);verify(flag_manifest)
assert flag_manifest['status']=='PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS'
flag_order=next(x for x in flag_manifest['orders'] if x['order']==M)
assert flag_order['source']==grow['source']
flags=Path(flag_order['proof_flags']['path'])
target=ROOT/f'outputs/monoid_census/monoids_{N}_ordinary.tsv'
inventory_path=INPUTS/'oriented18_cost_inventory.json';inventory=read(inventory_path)
budget=next(x for x in inventory['profiles'] if x['profile']==profile)
assert budget['engine']=='oriented_band_S_at_most8'
assert budget['source_catalog']['sha256']==info(source)['sha256']
assert budget['band_sources']==grow['source_rows']
assert budget['required_opposite_monoids']==(1 if N==3 else 6)
binding_path=RUNS/'input_build_bindings_verified.json';binding=read(binding_path);verify(binding)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
for p in [source,target,inventory_path,INPUTS/'normal_forms_complete_manifest.json']:
 assert str(p) in verified and verified[str(p)]==info(p),str(p)
for family in budget['band_families']:verify(family['normal_form_input'])

deriv_path=BASE/'engine_derivations.json';deriv=read(deriv_path);verify(deriv)
assert deriv['status']=='PASS_EXACT_FIVE_PLUS_FIVE_REFINED_SMALL_CORNER_ENGINE_DERIVATIONS'
for item in deriv['source_derivations']:
 text=Path(item['parent']['path']).read_text()
 for change in item['replacements']:
  assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
 assert text.encode()==Path(item['new_source']['path']).read_bytes()
build_path=BASE/'builds_verified.json';build=read(build_path);verify(build)
assert build['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_COMBINED_ENGINE_BUILDS'
assert len(build['builds'])==4 and all(b['execution']['observed_exit_code']==0 for b in build['builds'])
for i in [0,2]:assert build['builds'][i]['binary']['sha256']==build['builds'][i+1]['binary']['sha256']
producer=Path(build['builds'][0]['binary']['path']);scope_binary=Path(build['builds'][2]['binary']['path'])
control_paths=[BASE/f'control_m{m}_n{n}_s{s}.complete_verified.json' for m,n,s in [[7,3,7],[9,4,4]]]
for expected,p in zip([[7,3,7],[9,4,4]],control_paths):
 control=read(p);verify(control)
 assert control['status']=='PASS_REFINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS' and control['profile']==expected
 assert all(e['observed_exit_code']==0 for e in control['executions'].values())
 assert control['executions']['producer']['command'][0]==str(producer)
 assert control['executions']['scope']['command'][0]==str(scope_binary)
 assert control['producer']['unexcluded']==0
 pre=read(Path(control['prelaunch']['path']));verify(pre)
 assert pre['status']=='PASS_REFINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS'
 assert control['program']['sha256']==info(ROOT/'monoid/code/control_refined_small_corners.py')['sha256']

extreme_path=ROOT/'acyclic/outputs/extreme_idempotent_sources5_to10_scope.json'
pair_path=ROOT/'acyclic/outputs/idempotent_pair_sources5_to10_v2_scope.json'
extreme,pairs=read(extreme_path),read(pair_path);verify(extreme);verify(pairs)
erow=next(x for x in extreme['orders'] if x['order']==M);prow=next(x for x in pairs['orders'] if x['order']==M)
assert erow['source']==prow['source']==grow['source']
assert erow['graph_flags']['sha256']==prow['graph_flags']['sha256']==grow['flags']['sha256']
all_ids=set(range(grow['source_rows']));graph_ids=set();stable_ids=set();family_ids=set()
with flags.open() as f:
 assert next(f)=='source_index\tproof_mask\n'
 for i,line in enumerate(f):
  sid,value=map(int,line.split());assert sid==i and 0<=value<8
  if value&1 and (N==3 or S<=4):graph_ids.add(sid)
  if value&2 and (N==3 or S<=4):stable_ids.add(sid)
  if value&4 and N==3:family_ids.add(sid)
 assert i+1==grow['source_rows']
extreme_ids=set(erow['source_reducible_indices'])-graph_ids
pair_ids=set(prow['pair_reducible_indices'])-graph_ids-extreme_ids
retained=all_ids-graph_ids-extreme_ids-pair_ids
assert sorted(retained)==prow['r3_remaining_indices']
assert stable_ids<=retained;retained-=stable_ids
assert family_ids<=retained;retained-=family_ids
assert sorted(retained)==flag_order['remaining_indices_before_other_theorems']
pure_two_column_ids=set()
for line in source.read_text().splitlines():
 z=line.split('\t');sid,m,r,c=map(int,z[:4]);assert m==M
 if sid in retained and N==3 and c==2 and M==r*c+1:pure_two_column_ids.add(sid)
retained-=pure_two_column_ids
assert len(retained)=={8:69,9:1503,10:29975}[M]
assert graph_ids|extreme_ids|pair_ids|stable_ids|family_ids|pure_two_column_ids|retained==all_ids
partition={'all':len(all_ids),'graph_whole_source':len(graph_ids),'semicentral_after_graph':len(extreme_ids),
 'integral_pair_after_previous':len(pair_ids),'stable_syzygy_after_previous':len(stable_ids),
 'triangular_family_after_previous':len(family_ids),'pure_two_column_band_after_previous':len(pure_two_column_ids),
 'finite_source_classes':len(retained),'retained_source_indices':sorted(retained)}
expected_gates={'projective_or_local_graph_whole_source_classes':len(graph_ids),
 'semicentral_retract_whole_source_classes':len(extreme_ids),
 'integral_idempotent_pair_whole_source_classes':len(pair_ids),
 'stable_syzygy_graph_whole_source_classes':len(stable_ids),
 'triangular_family_graph_whole_source_classes':len(family_ids),
 'two_column_pure_band_graph_whole_source_classes':len(pure_two_column_ids)}

# Numerical controls do not replace a full source/proof review. Require both.
fixed_reviews=[ROOT/'outputs/combined_engine_sources_root_review.json',
 ROOT/'outputs/extreme_idempotent_sources_root_review.json',ROOT/'outputs/idempotent_pair_sources_root_review.json',
 ROOT/'outputs/integral_idempotent_reductions_root_review.json',ROOT/'outputs/nilpotent_four_small_states_root_review.json',
 ROOT/'outputs/post16_proofs_root_review.json',ROOT/'converse/scope18/idempotent_pair_sources_independent_audit.json',
 ROOT/'acyclic/outputs/combined_small_corner_sources_independent_review.json',
 ROOT/'outputs/stable_syzygy_sources_root_review.json',ROOT/'outputs/seven_triangular_family_root_review.json',
 ROOT/'outputs/post17_source_joins_root_review.json',ROOT/'outputs/seven_all_states_root_review.json',
 ROOT/'outputs/refined_engine_sources_root_review.json',ROOT/'acyclic/outputs/refined_small_corner_sources_independent_review.json',
 ROOT/'converse/scope18/refined_wrappers_hostile_review.json',ROOT/'converse/scope18/refined_control_data_independent_audit.json']
reviewed={}
def collect(value):
 if isinstance(value,dict):
  if 'path' in value and 'sha256' in value:reviewed[str(resolve(value['path']))]=value['sha256']
  for v in value.values():collect(v)
 elif isinstance(value,list):
  for v in value:collect(v)
for p in fixed_reviews+args.review:
 review=read(p);assert str(review['status']).startswith('PASS');verify(review);collect(review)
for ref in [build['builds'][0]['source'],build['builds'][2]['source'],info(ROOT/'monoid/code/control_refined_small_corners.py'),info(Path(__file__)),info(extreme_path),info(pair_path),info(flag_manifest_path)]:
 assert reviewed.get(ref['path'])==ref['sha256'],('full source/scope review binding missing',ref['path'])

literal=Path('/tmp/check_literal_bisets18_wide');linker=ROOT/'monoid/code/join_biset18_streaming.py'
for p in [literal,linker]:assert str(p) in verified and verified[str(p)]==info(p)
dependencies=[info(p) for p in [graph_path,flag_manifest_path,inventory_path,binding_path,deriv_path,build_path,extreme_path,pair_path,Path(__file__)]+control_paths+fixed_reviews+args.review]
pre={'status':'PASS_REVIEWED_CONTROLLED_COMBINED_SMALL_CORNER_PROFILE_PRELAUNCH','profile':profile,
 'source_class_partition':partition,'budget':budget,'controlled_producer':info(producer),'controlled_scope':info(scope_binary),
 'dependencies':dependencies,'verified_bindings':list(verified.values()),
 'scope_note':'The full positive band-source catalog is partitioned by the proved graph, actual semicentral, integral-pair, stable-syzygy, triangular-family and pure-two-column-band reductions. Every surviving source/target/action remains in the independently controlled numerical scope. Nontrivial minimal-group sources are separate.'}
path('.prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')
common=[str(M),str(N),str(S),str(source),str(INPUTS),str(target),str(stem),str(flags)]
executions={}
out,executions['producer']=observe([str(producer)]+common,'producer');prod=read(out)
assert prod['status']=='COMPLETE' and prod['profile']==profile and prod['unexcluded']==0
assert prod['source_monoids']==grow['source_rows']
assert prod['all_target_monoids']==(7 if N==3 else 35)
assert prod['nonprojective_targets_including_P5']==(1 if N==3 else 6)
for gate,count in expected_gates.items():assert prod['analytic_scope_gates'].get(gate,0)==count,(gate,count)
out,executions['scope']=observe([str(scope_binary)]+common,'scope');scope=read(out)
assert scope['status']=='PASS'
assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==scope['omitted_reported_raw_weights']==0
assert scope['analytically_omitted_reasons']=={}
for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions',
 'biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts','square_zero','positive_H3','analytic_scope_gates']:
 assert prod[key]==scope[key],key
out,executions['literal']=observe([str(literal),str(path('.certificates.tsv.gz'))],'literal');lit=read(out)
_,executions['stream_join']=observe(['python',str(linker),'--m',str(M),'--n',str(N),'--s',str(S),'--sources',str(source),
 '--right-actions',str(path('.right_actions.tsv.gz')),'--target-catalog',str(target),'--left-actions',str(path('.left_actions.tsv.gz')),
 '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))],'stream_join')
link=read(path('.stream_join_verified.json'))
assert lit['status']==link['status']=='PASS' and lit['unexcluded_records']==0
assert prod['retained']==prod['square_zero']+prod['positive_H3']==lit['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==sum(prod[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['biset_state_orbits']==link['action_orbits_read']==scope['full_left_stream_records']
assert prod['right_action_state_orbits']==link['right_action_orbits_read']
for key in ['square_zero','positive_H3']:assert prod[key]==lit[key]
for ref in dependencies+pre['verified_bindings']:assert info(Path(ref['path']))==ref
result={'status':'PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_COMBINED_SMALL_CORNER_PARTITION',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':profile,'source_class_partition':partition,
 'producer':prod,'independent_checks':{'scope':scope,'literal':lit,'stream_join':link},'executions':executions,
 'prelaunch':info(path('.prelaunch_verified.json')),'files':[info(p) for p in sorted(BASE.glob(stem.name+'.*')) if p.is_file()],
 'separate_C2_source_classes_still_required_for_profile':budget['separate_C2_sources'],'program':info(Path(__file__)),
 'scope_note':'Complete jointly oriented band-source piece. A whole budget additionally needs the separately listed C2 source pieces. No interrupted or partial predecessor is used.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profile':profile,'partition':{k:v for k,v in partition.items() if k!='retained_source_indices'},'producer':prod}),flush=True)
