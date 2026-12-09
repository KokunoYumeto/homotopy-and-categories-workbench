#!/usr/bin/env python3
"""Independent closed whole-budget, orbit-weight, and immutable-snapshot join."""
from pathlib import Path
from collections import Counter,defaultdict
import copy,datetime,gzip,hashlib,json,subprocess,time
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OUT=BASE/'ten_three_six_peer_002'
SEEN={}
def path(p):
 p=Path(p)
 return p if p.is_absolute()else(ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
def sha(p):
 h=hashlib.sha256()
 with path(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def ref(p):
 p=path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def bind(r):
 p=path(r['path']);key=(str(p),r['sha256'],r.get('bytes'))
 if key not in SEEN:
  assert sha(p)==r['sha256'],p
  assert 'bytes'not in r or p.stat().st_size==r['bytes'],p
  SEEN[key]=True
 return p
def tree(x):
 if isinstance(x,dict):
  if 'path'in x and 'sha256'in x:bind(x)
  for v in x.values():tree(v)
 elif isinstance(x,list):
  for v in x:tree(v)
def read(p):return json.loads(path(p).read_text())
def save(p,x):
 assert not p.exists(),p;p.write_text(json.dumps(x,indent=2)+'\n')
def rows(p,header):
 with gzip.open(p,'rt')as f:
  assert next(f)==header+'\n'
  for line in f:
   assert line.endswith('\n');yield line[:-1].split('\t')
def run(command,label):
 so=OUT/(label+'.stdout');se=OUT/(label+'.stderr');start=time.monotonic()
 with so.open('xb')as f,se.open('xb')as g:r=subprocess.run(command,stdout=f,stderr=g)
 x={'command':command,'returncode':r.returncode,'seconds':time.monotonic()-start,'stdout':ref(so),'stderr':ref(se)}
 xp=OUT/(label+'.execution.json');save(xp,x);assert r.returncode==0
 return ref(xp),read(so)

def main():
 OUT.mkdir(exist_ok=False)
 wp=ROOT/'monoid/certificates/ten_three_six_complete.json';w=read(wp);tree(w)
 assert sha(wp)=='b78b6e620b902226d264d01aca14745c3b4b055e1c583dc1f21cbd561042c0e4'
 assert w['status']=='PASS_COMPLETE_NINETEEN_TEN_THREE_SIX_SOURCE_AND_FINITE_JOIN'and w['profile']==[10,3,6]
 assert (w['positive_source_classes'],w['band_source_classes'],w['nontrivial_minimal_group_source_classes'],w['finite_source_classes'])==(157145,157131,14,55)
 assert w['remaining_source_indices']==[]
 p=read(bind(w['projection']));tree(p);old=read(bind(w['old_complete_proof_partition']));tree(old)
 expected=dict(old['full_source_partition_counts']);assert expected.pop('finite_projected_scope')==44
 assert expected.pop('two_row_one_extra_at_most_five_states')==11;expected['finite_projected_fifty_five_sources']=55
 assert expected==w['source_class_partition']==p['source_class_partition']and sum(expected.values())==157131
 assert p['finite_original_source_indices']==sorted(old['finite_original_source_indices']+old['new_gate_source_indices']['two_row_one_extra_at_most_five_states'])
 assert p['reopened_old_state_limited_indices']==w['reopened_state_limited_source_indices']and len(w['reopened_state_limited_source_indices'])==11
 own=BASE/'outputs/m10_r3_nineteen_independent_review.json';o=read(own);tree(o);assert o['status'].startswith('PASS')
 assert p['program']['sha256']in json.dumps(o)or w['projection']['sha256']in json.dumps(o)
 full=bind(p['full_source_catalog']).read_text().splitlines();small=bind(p['source_projection']).read_text().splitlines();assert len(full)==157131 and len(small)==55
 shapes=Counter();band_ids={}
 inp=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
 for i,(line,original)in enumerate(zip(small,p['finite_original_source_indices'])):
  z=line.split('\t');assert int(z[0])==i and z[1:]==full[original].split('\t')[1:]
  m,r,c=map(int,z[1:4]);assert m==10;shapes[r,c]+=1
  band_ids[i]={int(z.split()[0])for z in (inp/f'band_r{r}_c{c}_s6.tsv').read_text().splitlines()}
 assert shapes==Counter({(3,2):44,(2,4):11})
 assert bind(p['zero_proof_flags']).read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(55))
 group=read(bind(w['nontrivial_group_all_state_comparison']));tree(group)
 peer=read(bind(w['nontrivial_group_independent_review']));tree(peer)
 assert group['status']=='PASS_ALL_FOURTEEN_ORDER10_AVERAGED_MINIMAL_GROUP_COMPARISONS'and group['group_source_classes']==len(group['source_rows'])==14
 assert w['nontrivial_group_all_state_comparison']['sha256']in json.dumps(peer)and peer['status'].startswith('PASS')
 catalog=read(bind(w['complete_source_catalog']));tree(catalog)
 assert (catalog['ordinary_positive_classes'],catalog['band_classes'],catalog['nontrivial_minimal_group_classes'])==(157145,157131,14)
 required=[]
 for index,line in enumerate(bind(w['complete_target_catalog']).read_text().splitlines()[1:]):
  word=list(map(int,line.split('\t')[0]));T=[word[3*i:3*i+3]for i in range(3)]
  ideals=[{T[T[a][x]][b]for a in range(3)for b in range(3)}for x in range(3)];K=min(ideals,key=len)
  es=[e for e in K if T[e][e]==e];assert es
  e=es[0];right={T[e][a]for a in range(3)};local={T[T[e][a]][e]for a in range(3)}
  if right!=local:
   assert K=={1,2}and all(T[a][b]==b for a in K for b in K);required.append({'target_index':index,'table':T})
 assert index+1==7 and required==[w['required_R3_target']]
 f=read(bind(w['finite_scope']));tree(f);assert f['status']=='PASS_M10_R3_FIFTY_FIVE_S6_FINITE_SCOPE'and f['profile']==[10,3,6]
 assert f['projection']==w['projection']and f['producer']==w['producer']and f['old44_exact_control']is None
 a=f['producer'];sc=f['independent_checks']['scope'];li=f['independent_checks']['literal'];join=f['independent_checks']['stream_join']
 assert a['status']=='COMPLETE'and sc['status']==li['status']==join['status']=='PASS'
 for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts','square_zero','positive_H3','analytic_scope_gates']:assert a[k]==sc[k]
 assert a['retained']==li['records']==join['retained_literal_categories_matched']==40900
 assert (a['right_action_state_orbits'],a['left_action_scopes'],a['biset_state_orbits'])==(107834,87630,479263)
 reasons={-1:316785,0:2934,1:118644,2:40892,3:8};assert sum(reasons.values())==a['biset_state_orbits']
 assert a['unexcluded']==li['unexcluded_records']==sc['analytically_omitted_left_records']==sc['analytically_omitted_left_scopes']==sc['omitted_reported_raw_weights']==0
 assert not sc['analytically_omitted_reasons']
 stem=Path(f['executions']['producer']['command'][-2])
 def suffix(s):return Path(str(stem)+s)
 for stage,x in f['executions'].items():
  assert x['observed_exit_code']==0 and read(suffix('.'+stage+'.exit.json'))==x
  if stage!='stream_join':assert read(x['stdout']['path'])==(a if stage=='producer'else sc if stage=='scope'else li)
 right={};by_band=defaultdict(Counter)
 for z in rows(suffix('.right_actions.tsv.gz'),'right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate'):
  rid,sid,bid=int(z[0]),int(z[1]),int(z[2]);ba,ra,weight=map(int,z[4:7]);gate=z[7];assert rid==len(right)and bid in band_ids[sid]and ra>0 and ba==ra*weight
  right[rid]=(sid,bid,ra,gate);by_band[sid,bid].update(orbits=1,raw=weight)
 assert len(right)==a['right_action_state_orbits']
 by_left=defaultdict(Counter);got=Counter();last=-1
 for z in rows(suffix('.left_actions.tsv.gz'),'right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code'):
  rid,tid=int(z[0]),int(z[1]);stab=int(z[3]);reason=int(z[4]);assert last<=rid<len(right)and reason in reasons;last=rid
  assert tid==required[0]['target_index']and stab>0 and right[rid][2]%stab==0
  by_left[rid,tid].update(orbits=1,raw=right[rid][2]//stab);got[reason]+=1
 assert dict(got)==reasons
 visited=set();rt=Counter()
 for z in rows(suffix('.right_scopes.tsv.gz'),'source_index\tband_index\tactive_targets\traw_right_actions\tright_orbits\tweight_sum\tDFS_nodes'):
  sid,bid,targets,raw,orbits,weight,nodes=map(int,z);assert (sid,bid)not in visited and targets==1 and raw==weight
  assert by_band[sid,bid]==Counter(orbits=orbits,raw=raw);visited.add((sid,bid));rt.update(raw=raw,orbits=orbits,nodes=nodes)
 assert visited=={(i,b)for i,ids in band_ids.items()for b in ids}and len(visited)==6974
 assert (rt['raw'],rt['orbits'],rt['nodes'])==(a['raw_right_actions_over_band_forms'],a['right_action_state_orbits'],a['right_DFS_nodes'])
 lt=Counter();left_keys=[]
 for z in rows(suffix('.left_scopes.tsv.gz'),'right_index\ttarget_index\tendomorphisms\traw_left_actions\tstate_orbits\tweight_sum\tretained\tsquare_zero\tpositive_H3\tunexcluded\tDFS_nodes\tproper_retracts'):
  rid,tid,ends,raw,orbits,weight,retained,square,h3,bad,nodes,retracts=map(int,z);assert bad==0 and raw==weight and retained==square+h3
  assert by_left[rid,tid]==Counter(orbits=orbits,raw=raw);left_keys.append((rid,tid));lt.update(raw=raw,orbits=orbits,retained=retained,square=square,h3=h3,nodes=nodes,retracts=retracts)
 assert left_keys==sorted(set(left_keys))and len(left_keys)==87630
 for x,y in [('raw','raw_left_actions'),('orbits','biset_state_orbits'),('retained','retained'),('square','square_zero'),('h3','positive_H3'),('nodes','left_DFS_nodes'),('retracts','proper_biset_retracts')]:assert lt[x]==a[y]
 ex,literal=run(f['executions']['literal']['command'],'literal');assert literal==li
 command=list(f['executions']['stream_join']['command']);assert command[-2]=='--out';command[-1]=str(OUT/'stream_join_verified.json')
 jex,_=run(command,'stream_join');fresh=read(command[-1])
 assert {k:v for k,v in fresh.items()if k!='seconds'}=={k:v for k,v in join.items()if k!='seconds'}
 sp=ROOT/'monoid/certificates/two_object19_2_complete_snapshot.json';snapshot=read(sp);tree(snapshot)
 prior=read(bind(snapshot['previous_snapshot']));tree(prior);initial=read(bind(snapshot['initial_inventory']));tree(initial)
 assert snapshot['status']=='PASS_EXACT_PARTIAL_NINETEEN_BUDGET_JOIN'and snapshot['complete_budget_count']==2 and snapshot['pending_profile_count']==30
 assert prior['complete_budget_count']==1 and prior['pending_profile_count']==31 and initial['pending_profile_count']==32
 expected_rows=copy.deepcopy(prior['profiles']);changes=[]
 for i,r in enumerate(expected_rows):
  if r['profile']==[10,3,6]:r.update(status='PROVED_COMPLETE_SOURCE_AND_FINITE_JOIN',proof='CP2:A-oriented-nineteen-ten-three-six',finite_completion_receipt=ref(wp));changes.append(i)
 assert changes==snapshot['changed_previous_row_indices']==[57]and expected_rows==snapshot['profiles']
 assert {tuple(r['profile'])for r in snapshot['profiles']}=={(m,n,19-m-n)for m in range(5,18)for n in range(1,19-m)}
 assert len(snapshot['profiles'])==91 and snapshot['pending_profiles']==[p for p in prior['pending_profiles']if p!=[10,3,6]]
 assert snapshot['complete_profiles']==[[9,3,7],[10,3,6]]and snapshot['complete_receipts']==prior['complete_receipts']+[ref(wp)]
 assert snapshot['status_counts']==dict(Counter(r['status']for r in expected_rows))and snapshot['unrestricted_proved_lower_bound']==19
 proof=ROOT/'monoid/sections_oriented19_ten_three_six.tex';scopeproof=ROOT/'monoid/sections_nineteen_ten_three_six_source_scope_v2.tex'
 assert sha(proof)=='b8791c72630a0f875026a6a4ebc95e7b7d02cad0a70bfa0b84e1f1b756ebc474'
 result={'status':'PASS_INDEPENDENT_COMPLETE_TEN_THREE_SIX_BUDGET_AND_EXACT_SECOND_NINETEEN_SNAPSHOT','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'whole_budget':ref(wp),'finite_scope':w['finite_scope'],'prior_engine_control_review':ref(own),'group_independent_review':w['nontrivial_group_independent_review'],'source_scope_proof':ref(scopeproof),'closure_proof':ref(proof),'snapshot':ref(sp),'source_partition':expected,'reopened_sources':w['reopened_state_limited_source_indices'],'source_shapes':{'3x2':44,'2x4':11},'positive_source_classes':157145,'target_classes':7,'right_scopes':6974,'right_orbits':len(right),'left_scopes':len(left_keys),'left_orbits':sum(got.values()),'reasons':dict(got),'raw_right_weight_sum':rt['raw'],'raw_left_weight_sum':lt['raw'],'fresh_literal_execution':ex,'fresh_literal_result':literal,'fresh_action_table_join_execution':jex,'fresh_action_table_join':ref(OUT/'stream_join_verified.json'),'bindings_rehashed':len(SEEN),'snapshot_changes':changes,'complete_budgets':2,'remaining_budgets':30,'source_and_proof_review':'Full whole-budget assembler, exact snapshot finalizer, source-scope_v2 and closure theorem read. All seven target corners are independently reconstructed. Every source partition link retains44 original finite rows plus11 state-limited rows and the all-state14 group comparison. All535 original whole-join file bindings are rehashed, then all right/left stream orbit weights and scope sums are rebuilt. The existing894-second independent scope execution is bound with actual exit0 and reviewed source; it is not rerun. Fresh literal and action-to-table checks both execute successfully.','scope':'Only the complete jointly oriented(10,3,6) budget and the exact1-to2 closed-budget snapshot update. Thirty initial two-object19 budgets remain pending; no global19 exclusion is claimed.'}
 out=BASE/'outputs/ten_three_six_complete_independent_review.json';save(out,result);q=ROOT/'acyclic/outputs'/out.name;assert not q.exists();q.symlink_to(out)
 q=ROOT/'acyclic/code'/Path(__file__).name
 if not q.exists():q.symlink_to(Path(__file__))
 print(json.dumps({'status':result['status'],'receipt':ref(out),'literal_records':literal['records'],'bindings':len(SEEN)}),flush=True)
if __name__=='__main__':main()
