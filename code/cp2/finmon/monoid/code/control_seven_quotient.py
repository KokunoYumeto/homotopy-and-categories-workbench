#!/usr/bin/env python3
"""Close one exact old-stream control for the combined small-corner engines.

Controls: (7,3,7), (6,4,7), (9,4,4). The middle control first independently
closes a fresh original-engine baseline, since its historical17 predecessor
predates the full proper-retraction gate. All surviving action/certificate
bytes are then matched exactly; orbit weights rebuild every left scope.
"""
from pathlib import Path
import argparse,collections,datetime,gzip,hashlib,itertools,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=BASE/'combined_seven_quotient'
INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
parser=argparse.ArgumentParser();parser.add_argument('m',type=int);parser.add_argument('n',type=int);parser.add_argument('s',type=int)
args=parser.parse_args();M,N,S=args.m,args.n,args.s;profile=[M,N,S]
assert profile==[7,3,7]
stem=OUT/f'control_m{M}_n{N}_s{S}'
assert not any(OUT.glob(stem.name+'.*')),'Never overwrite an earlier attempt.'
def path(suffix):return Path(str(stem)+suffix)
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
verified={}
def resolve(value):
 p=Path(value)
 return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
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
   time.sleep(.15)
 rec={'command':command,'observed_exit_code':code,'seconds':time.monotonic()-start,
  'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
  'stdout':info(out),'stderr':info(err)}
 path('.'+label+'.exit.json').write_text(json.dumps(rec,indent=2)+'\n');assert code==0,rec
 print(json.dumps({'profile':profile,'stage':label,'observed_exit_code':code,'seconds':rec['seconds']}),flush=True)
 return out,rec
build_path=OUT/'builds_verified.json';build=read(build_path);verify(build)
assert build['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_COMBINED_ENGINE_BUILDS'
assert all(b['execution']['observed_exit_code']==0 for b in build['builds'])
assert build['builds'][0]['binary']['sha256']==build['builds'][1]['binary']['sha256']
assert build['builds'][2]['binary']['sha256']==build['builds'][3]['binary']['sha256']
producer=Path(build['builds'][0]['binary']['path']);scope_binary=Path(build['builds'][2]['binary']['path'])
deriv_path=OUT/'engine_derivations.json';deriv=read(deriv_path);verify(deriv)
for item in deriv['source_derivations']:
 text=Path(item['parent']['path']).read_text()
 for change in item['replacements']:
  assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
 assert text.encode()==Path(item['new_source']['path']).read_bytes()
graph_path=BASE/'graph_source_r3/inputs_and_engine_derivations.json';graph=read(graph_path);verify(graph)
grow=next(x for x in graph['orders'] if x['order']==M)
source=Path(grow['source']['path']);flags=Path(grow['flags']['path'])
target=ROOT/f'outputs/monoid_census/monoids_{N}_ordinary.tsv'
binding_path=BASE/'input_build_bindings_verified.json';binding=read(binding_path);verify(binding)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
assert str(source) in verified and str(target) in verified
review_paths=[ROOT/'outputs/integral_idempotent_reductions_root_review.json',
 ROOT/'outputs/extreme_idempotent_sources_root_review.json',
 ROOT/'outputs/nilpotent_four_small_states_root_review.json',
 ROOT/'converse/scope18/idempotent_pair_sources_independent_audit.json',
 ROOT/'converse/scope18/nilpotent_four_idempotent_action_v2_hostile_review.json',
 ROOT/'monoid/certificates/seven_source_three_graph_proof_hostile_review.json',
 ROOT/'acyclic/outputs/seven_source_three_reduction_independent_review.json']
for p in review_paths:
 d=read(p);assert str(d['status']).startswith('PASS');verify(d)
literal=Path('/tmp/check_literal_bisets18_wide');linker=ROOT/'monoid/code/join_biset18_streaming.py'
for p in [literal,linker]:assert str(p) in verified and verified[str(p)]==info(p)

tables={};bands={};graph_flags={}
with flags.open() as f:
 assert next(f)=='source_index\tomit\n'
 for line in f:
  i,v=map(int,line.split());assert i==len(graph_flags) and v in [0,1];graph_flags[i]=v
with source.open() as f:
 for line in f:
  z=line.rstrip('\n').split('\t');sid=int(z[0]);assert sid==len(tables)
  word=list(map(int,z[4]));T=[word[j*M:(j+1)*M] for j in range(M)]
  tables[sid]={'table':T,'K':list(map(int,z[5])),'shape':tuple(map(int,z[2:4]))}
assert len(tables)==grow['source_rows']==len(graph_flags)
for row in tables.values():
 shape=row['shape']
 if shape in bands:continue
 p=INPUTS/f'band_r{shape[0]}_c{shape[1]}_s{S}.tsv'
 assert str(p) in verified and verified[str(p)]==info(p)
 byid={}
 for line in p.read_text().splitlines():
  z=list(map(int,line.split()));bid=z[0];maps=[z[3+i*S:3+(i+1)*S] for i in range(shape[0]*shape[1])]
  assert bid not in byid;byid[bid]=maps
 bands[shape]=byid
def extreme(T):
 for e in range(1,M):
  if T[e][e]==e and {T[x][e] for x in range(M)}=={T[T[e][x]][e] for x in range(M)}:return e
 return None
def pair_witness(T):
 for a in range(M):
  if T[a][a]!=a:continue
  for e in range(M):
   if a==e or T[e][e]!=e or T[a][e]!=e or T[e][a]!=e:continue
   block={a,e};ok=True
   for x in range(M):
    for u,v in [(T[a][x],T[e][x]),(T[x][a],T[x][e])]:
     if u!=v and not {u,v}<=block:ok=False
    coeff=collections.Counter([T[a][x],T[x][e]])
    coeff.subtract([T[e][x],T[x][a]])
    if any(coeff.values()):ok=False
   if ok:return [a,e]
 return None
source_gate={};source_witnesses={};unit_sources=set()
for sid,row in tables.items():
 T=row['table']
 if graph_flags[sid] and (N==3 or S<=4):gate='projective_or_local_graph_whole_source_classes';witness=None
 else:
  witness=extreme(T)
  if witness is not None:gate='semicentral_retract_whole_source_classes'
  else:
   witness=pair_witness(T)
   gate='integral_idempotent_pair_whole_source_classes' if witness is not None else ''
 if sid==3:
  assert T==[[0, 1, 2, 3, 4, 5, 6], [1, 1, 2, 1, 2, 1, 1], [2, 1, 2, 1, 2, 1, 1], [3, 3, 4, 3, 4, 3, 3], [4, 3, 4, 3, 4, 3, 3], [5, 1, 2, 1, 2, 1, 1], [6, 1, 2, 1, 2, 5, 6]]
  assert not gate
  gate='triangular_seven_graph_quotient_source_classes';witness={'a':5,'b':6,'e':1}
 source_gate[sid]=gate;source_witnesses[sid]=witness
 if M==6 and any(a not in row['K'] and T[a][a]==0 for a in range(1,M)):unit_sources.add(sid)
targets=[];nil_target=None;nil_element=None
with target.open() as f:
 next(f)
 for line in f:
  word=list(map(int,line.split('\t')[0]));T=[word[j*N:(j+1)*N] for j in range(N)];targets.append(T)
if N==4:
 canonical=[[0,1,2,3],[1,1,2,1],[2,1,2,1],[3,1,2,1]]
 for tid,T in enumerate(targets):
  if any(all(T[p[i]][p[j]]==p[canonical[i][j]] for i in range(4) for j in range(4)) for tail in itertools.permutations([1,2,3]) for p in [(0,)+tail]):
   assert nil_target is None;nil_target=tid;nil_element=next(a for a in range(1,4) if T[a][a]!=a)
 assert nil_target==29
required=[]
for tid,T in enumerate(targets):
 ideal=set.intersection(*[{T[T[a][x]][b] for a in range(N) for b in range(N)} for x in range(N)])
 columns={frozenset(T[a][x] for a in range(N)) for x in ideal}
 if len(columns)>1:required.append(tid)
assert len(required)==(1 if N==3 else 6)
def todo(sid,bid,tid):
 row=tables[sid];maps=bands[row['shape']][bid]
 if sid in unit_sources and maps[0]==maps[2] and maps[1]==maps[3]:return False
 if N==4 and tid==nil_target and S<=4:return False
 if N==4 and graph_flags[sid] and tid!=nil_target:return False
 return True
def idempotent_code(code):
 f=[]
 for _ in range(S):f.append(code%S);code//=S
 assert code==0
 return all(f[f[x]]==f[x] for x in range(S))

baseline_exec={};baseline_receipt=None
if profile==[7,3,7]:
 baseline_path=BASE/'combined_small_corners/control_m7_n3_s7.complete_verified.json';baseline=read(baseline_path);verify(baseline)
 assert baseline['status']=='PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'
 old=BASE/'combined_small_corners/control_m7_n3_s7';oldprod=baseline['producer'];baseline_receipt=info(baseline_path)
elif profile==[9,4,4]:
 manifest_path=ROOT/'monoid/certificates/two_object17_manifest.json';manifest=read(manifest_path)
 item=next(x for x in manifest['complete_pieces'] if x['profile']==profile);verify(item)
 old=Path(item['runtime_prefix']);oldprod=read(Path(str(old)+'.out'));assert oldprod==item['producer']
 baseline_receipt=info(manifest_path)
else:
 old=OUT/'fresh_original_m6_n4_s7';assert not any(OUT.glob(old.name+'.*'))
 common=[str(M),str(N),str(S),str(source),str(INPUTS),str(target),str(old)]
 path('.baseline_prelaunch.json').write_text(json.dumps({'status':'PASS_FRESH_ORIGINAL_BASELINE_PRELAUNCH_BINDINGS','profile':profile,'program':info(Path(__file__)),'verified_bindings':list(verified.values()),'commands':[[str(binary)]+common for binary in [Path('/tmp/triangular18_oriented_bisets'),Path('/tmp/triangular18_oriented_scope_check')]],'build_bindings':info(binding_path)},indent=2)+'\n')
 for name,binary in [('producer',Path('/tmp/triangular18_oriented_bisets')),('scope',Path('/tmp/triangular18_oriented_scope_check'))]:
  assert str(binary) in verified and verified[str(binary)]==info(binary)
  out,execution=observe([str(binary)]+common,'baseline_'+name);baseline_exec[name]=execution
  data=read(out)
  if name=='producer':oldprod=data;assert oldprod['status']=='COMPLETE' and oldprod['unexcluded']==0
  else:
   assert data['status']=='PASS'
   for key in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','proper_biset_retracts','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:assert data[key]==oldprod[key],key
 out,execution=observe([str(literal),str(old)+'.certificates.tsv.gz'],'baseline_literal');baseline_exec['literal']=execution
 oldliteral=read(out);assert oldliteral['status']=='PASS' and oldliteral['records']==oldprod['retained']
 _,execution=observe(['python',str(linker),'--m',str(M),'--n',str(N),'--s',str(S),'--sources',str(source),
  '--right-actions',str(old)+'.right_actions.tsv.gz','--target-catalog',str(target),
  '--left-actions',str(old)+'.left_actions.tsv.gz','--certificates',str(old)+'.certificates.tsv.gz','--out',str(old)+'.stream_join_verified.json'],'baseline_link')
 baseline_exec['stream_join']=execution;oldlink=read(Path(str(old)+'.stream_join_verified.json'))
 assert oldlink['status']=='PASS' and oldlink['action_orbits_read']==oldprod['biset_state_orbits'] and oldlink['retained_literal_categories_matched']==oldprod['retained']
 baseline_path=Path(str(old)+'.complete_verified.json')
 baseline_path.write_text(json.dumps({'status':'PASS_FRESH_ORIGINAL_SIX_FOUR_SEVEN_CONTROL_BASELINE','profile':profile,'producer':oldprod,
  'executions':baseline_exec,'files':[info(p) for p in sorted(OUT.glob(old.name+'.*')) if p.is_file()]},indent=2)+'\n');baseline_receipt=info(baseline_path)
def oldpath(suffix):return Path(str(old)+suffix)
old_files=[info(oldpath(s)) for s in ['.right_actions.tsv.gz','.left_actions.tsv.gz','.right_scopes.tsv.gz','.left_scopes.tsv.gz','.certificates.tsv.gz']]
dependencies=[info(p) for p in [build_path,deriv_path,graph_path,binding_path,Path(__file__)]+review_paths]
pre={'status':'PASS_COMBINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS','profile':profile,'dependencies':dependencies,
 'baseline_receipt':baseline_receipt,'baseline_files':old_files,'verified_bindings':list(verified.values()),
 'source_gate_counts':dict(collections.Counter(g for g in source_gate.values() if g)),
 'source_gate_witnesses':[{'source_index':i,'gate':source_gate[i],'witness':source_witnesses[i]} for i in tables if source_gate[i]]}
path('.prelaunch.json').write_text(json.dumps(pre,indent=2)+'\n')
common=[str(M),str(N),str(S),str(source),str(INPUTS),str(target),str(stem),str(flags)]
executions={}
out,executions['producer']=observe([str(producer)]+common,'producer');prod=read(out)
assert prod['status']=='COMPLETE' and prod['unexcluded']==0
out,executions['scope']=observe([str(scope_binary)]+common,'scope');scope=read(out);assert scope['status']=='PASS'
assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==0
for key in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','proper_biset_retracts','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:assert prod[key]==scope[key],key
for gate,count in pre['source_gate_counts'].items():assert prod['analytic_scope_gates'][gate]==count
out,executions['literal']=observe([str(literal),str(path('.certificates.tsv.gz'))],'literal');lit=read(out)
_,executions['stream_join']=observe(['python',str(linker),'--m',str(M),'--n',str(N),'--s',str(S),'--sources',str(source),
 '--right-actions',str(path('.right_actions.tsv.gz')),'--target-catalog',str(target),
 '--left-actions',str(path('.left_actions.tsv.gz')),'--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))],'link')
link=read(path('.stream_join_verified.json'))
assert lit['status']==link['status']=='PASS' and lit['unexcluded_records']==0
assert prod['retained']==prod['square_zero']+prod['positive_H3']==lit['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==link['action_orbits_read'] and prod['right_action_state_orbits']==link['right_action_orbits_read']

right_ids={};right_data={};old_right=kept_right=0
with gzip.open(oldpath('.right_actions.tsv.gz'),'rt') as older,gzip.open(path('.right_actions.tsv.gz'),'rt') as newer:
 assert next(older)==next(newer)
 for line in older:
  z=line.rstrip('\n').split('\t');rid,sid,bid=map(int,z[:3]);assert rid==old_right;old_right+=1
  right_data[rid]=(sid,bid,int(z[5]),z[7])
  if source_gate[sid] or not any(todo(sid,bid,tid) for tid in required):continue
  right_ids[rid]=kept_right;z[0]=str(kept_right);assert next(newer)=='\t'.join(z)+'\n',('right',rid)
  kept_right+=1
 assert next(newer,None) is None
assert old_right==oldprod['right_action_state_orbits'] and kept_right==prod['right_action_state_orbits']
groups=collections.defaultdict(lambda:collections.Counter())
old_left=old_cert=kept_left=kept_cert=0
with gzip.open(oldpath('.left_actions.tsv.gz'),'rt') as older,gzip.open(path('.left_actions.tsv.gz'),'rt') as newer, \
 gzip.open(oldpath('.certificates.tsv.gz'),'rt') as oldc,gzip.open(path('.certificates.tsv.gz'),'rt') as newc:
 assert next(older)==next(newer) and next(oldc)==next(newc)
 for line in older:
  z=line.rstrip('\n').split('\t');rid,tid,reason=int(z[0]),int(z[1]),int(z[4]);old_left+=1
  certificate=next(oldc) if reason>=2 else None
  if certificate is not None:old_cert+=1
  sid,bid,aut,gate=right_data[rid]
  keep=rid in right_ids and todo(sid,bid,tid)
  if keep and N==4 and tid==nil_target:
   maps=list(map(int,z[2].split(',')));keep=not idempotent_code(maps[nil_element-1])
  if not keep:continue
  z[0]=str(right_ids[rid]);assert next(newer)=='\t'.join(z)+'\n',('left',old_left)
  kept_left+=1;group=groups[rid,tid];group['orbits']+=1;stab=int(z[3]);assert aut%stab==0;group['raw']+=aut//stab;group[str(reason)]+=1
  if certificate is not None:assert next(newc)==certificate;kept_cert+=1
 assert next(newer,None) is None and next(oldc,None) is None and next(newc,None) is None
assert old_left==oldprod['biset_state_orbits'] and old_cert==oldprod['retained']
assert kept_left==prod['biset_state_orbits'] and kept_cert==prod['retained']
right_scope_rows=left_scope_rows=0;changed_nil_dfs_rows=0
with gzip.open(oldpath('.right_scopes.tsv.gz'),'rt') as older,gzip.open(path('.right_scopes.tsv.gz'),'rt') as newer:
 assert next(older)==next(newer)
 for line in older:
  z=line.rstrip('\n').split('\t');sid,bid=int(z[0]),int(z[1])
  if source_gate[sid] or bid not in bands[tables[sid]['shape']]:continue
  active=sum(todo(sid,bid,tid) for tid in required)
  z[2]=str(active)
  if active==0:z[3:]=['0']*4
  assert next(newer)=='\t'.join(z)+'\n',('right scope',sid,bid);right_scope_rows+=1
 assert next(newer,None) is None
with gzip.open(oldpath('.left_scopes.tsv.gz'),'rt') as older,gzip.open(path('.left_scopes.tsv.gz'),'rt') as newer:
 assert next(older)==next(newer)
 for line in older:
  z=line.rstrip('\n').split('\t');rid,tid=int(z[0]),int(z[1]);sid,bid,aut,gate=right_data[rid]
  if rid not in right_ids or not todo(sid,bid,tid):continue
  expected=groups[rid,tid];z[0]=str(right_ids[rid]);oldnodes=int(z[10]);z[3]=z[5]=str(expected['raw']);z[4]=str(expected['orbits'])
  z[6]=str(sum(expected[str(i)] for i in [2,3,4]));z[7]=str(expected['2']);z[8]=str(expected['3']);z[9]=str(expected['4']);z[11]=str(expected['-1'])
  actual=next(newer).rstrip('\n').split('\t')
  if N==4 and tid==nil_target:
   assert 0<=int(actual[10])<=oldnodes
   changed_nil_dfs_rows+=int(actual[10]!=z[10]);z[10]=actual[10]
  assert actual==z,('left scope',rid,tid);left_scope_rows+=1
 assert next(newer,None) is None
assert left_scope_rows==prod['left_action_scopes']
for ref in dependencies+old_files:assert info(Path(ref['path']))==ref
result={'status':'PASS_SEVEN_QUOTIENT_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'profile':profile,'prelaunch':info(path('.prelaunch.json')),'producer':prod,'independent_checks':{'scope':scope,'literal':lit,'stream_join':link},
 'executions':executions,'baseline_receipt':baseline_receipt,
 'exact_old_stream_filter':{'old_right':old_right,'kept_right':kept_right,'old_left':old_left,'kept_left':kept_left,'old_certificates':old_cert,'kept_certificates':kept_cert,
  'matched_right_scope_rows':right_scope_rows,'matched_left_scope_rows':left_scope_rows,'nil_actor_pruned_DFS_rows':changed_nil_dfs_rows,
  'scope_note':'All surviving action and certificate bytes are identical after right-ID renumbering. Every left raw count is independently rebuilt from orbit weights. DFS nodes agree except in the expressly restricted nonidempotent nil-actor scopes, where the new tree is no larger.'},
 'files':[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],'program':info(Path(__file__))}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profile':profile,'producer':prod,'filter':result['exact_old_stream_filter']}),flush=True)
