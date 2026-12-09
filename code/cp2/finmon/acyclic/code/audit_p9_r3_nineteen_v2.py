#!/usr/bin/env python3
"""Independent normal-form reconstruction and fresh closed P9/R3 checks."""
from pathlib import Path
from itertools import product,permutations,combinations_with_replacement
import datetime,gzip,hashlib,json,subprocess,time
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');PEER=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3');BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews');OUT=BASE/'outputs/p9_r3_nineteen_replay_002'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def resolve(s):
 p=Path(s)
 if p.is_absolute():return p
 return ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p
def verify_tree(x,seen=None):
 if seen is None:seen={}
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:
   p=resolve(x['path']);key=str(p)
   if key not in seen:seen[key]=ref(p)
   assert seen[key]['sha256']==x['sha256']and('bytes'not in x or seen[key]['bytes']==x['bytes'])
  for v in x.values():verify_tree(v,seen)
 elif isinstance(x,list):
  for v in x:verify_tree(v,seen)
 return seen

def observe(command,label):
 a=OUT/(label+'.stdout');b=OUT/(label+'.stderr');start=time.monotonic()
 with a.open('xb')as f,b.open('xb')as g:rc=subprocess.run(command,stdout=f,stderr=g).returncode
 r={'command':command,'returncode':rc,'stdout':ref(a),'stderr':ref(b),'seconds':time.monotonic()-start};(OUT/(label+'.exit.json')).write_text(json.dumps(r,indent=2)+'\n');assert rc==0,r
 return json.loads(a.read_text()),r

def normalized(values):
 d={};return tuple(d.setdefault(v,len(d))for v in values)
def canonical(types,tails):
 h=len(types);allowed=[p for p in permutations(range(h))if all(types[i]==types[p[i]]for i in range(h))]
 return tuple(types),min(tuple(sorted((p[a],p[b])for a,b in tails))for p in allowed)
def key_of(maps,S):
 core=set(y for f in maps for y in f);blocks={frozenset(maps[j][x]for j in range(4))for x in core};assert sum(map(len,blocks))==len(core)
 data=[]
 for block in blocks:
  x=min(block);v=tuple(maps[j][x]for j in range(4));assert set(v)==set(block)
  assert all(tuple(maps[j][y]for j in range(4))==v for y in block)
  data.append((normalized(v),tuple(sorted(block))))
 data.sort();types=[a for a,b in data];where={x:i for i,(_,b)in enumerate(data)for x in b}
 tails=[(where[maps[0][x]],where[maps[4][x]])for x in range(S)if x not in core]
 return canonical(types,tails),len(core)
def expected_keys(S,parts):
 result=set()
 for h in range(1,S//2+1):
  for types in combinations_with_replacement(parts,h):
   t=S-sum(len(set(p))for p in types)
   if t<0:continue
   tuples=list(product(range(h),repeat=2))
   for tails in combinations_with_replacement(tuples,t):result.add(canonical(types,tails))
 return result

def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 paths={n:PEER/n for n in ('derivations_and_projection.json','normal_forms_independent_verified.json','builds_verified.json')};objs={n:json.loads(p.read_text())for n,p in paths.items()};seen={}
 for x in objs.values():verify_tree(x,seen)
 d=objs['derivations_and_projection.json'];assert d['status']=='PASS_EXACT_P9_R3_NINETEEN_GUARDS_AND_SOURCE_PROJECTION'
 assert [len(x['replacements'])for x in d['source_derivations']]==[3,1,3,2,1,1]
 for x in d['source_derivations']:
  p=resolve(x['parent']['path']);q=resolve(x['new_source']['path']);s=p.read_text()
  for e in x['replacements']:assert s.count(e['old'])==1;s=s.replace(e['old'],e['new'],1)
  assert s==q.read_text();inverse=s
  for e in reversed(x['replacements']):assert inverse.count(e['new'])==1;inverse=inverse.replace(e['new'],e['old'],1)
  assert inverse==p.read_text()
 full=resolve(d['full_source_catalog']['path']).read_text().splitlines()[8042].split('\t');small=resolve(d['source_projection']['path']).read_text().strip().split('\t');assert small[0]=='0'and small[1:]==full[1:]
 T=d['literal_table'];assert len(T)==9 and all(len(r)==9 for r in T)
 for a,b,c in product(range(9),repeat=3):assert T[T[a][b]][c]==T[a][T[b][c]]
 for i,j,k,l in product(range(2),range(4),range(2),range(4)):assert T[1+4*i+j][1+4*k+l]==1+4*i+l
 assert resolve(d['proof_flags']['path']).read_text()=='source_index\tproof_mask\n0\t0\n'
 for w in d['dimension_controls']:
  S=w['states'];assert w['normalized_pairs']==68+10*S<=256 and w['normalized_triples']==520+84*S<=2048 and w['arrows']==12+S<32
 parts=sorted(set(normalized(x)for x in product(range(4),repeat=4)if len(set(x))>1));assert len(parts)==14
 normal=[]
 for S,count in ((6,546),(7,1737)):
  p=PEER/f'inputs/band_r2_c4_s{S}.tsv';actual=set();equations=0
  for index,line in enumerate(p.read_text().splitlines()):
   z=list(map(int,line.split()));assert z[0]==index and z[2]==0 and len(z)==3+8*S;maps=[z[3+i*S:3+(i+1)*S]for i in range(8)]
   assert all(0<=v<S for f in maps for v in f)
   for i,j,k,l,x in product(range(2),range(4),range(2),range(4),range(S)):
    assert maps[4*k+l][maps[4*i+j][x]]==maps[4*i+l][x];equations+=1
   assert not any(all(f[x]==x for f in maps)for x in range(S))
   key,core=key_of(maps,S);assert core==z[1]and key not in actual;actual.add(key)
  expected=expected_keys(S,parts);assert actual==expected and len(actual)==count
  normal.append({'states':S,'normal_forms':count,'action_equations':equations,'input':ref(p),'method':'Explicit independent multiset-orbit key set; not the input checker Burnside count.'})
 assert sum(x['action_equations']for x in normal)==987840
 build=objs['builds_verified.json'];assert len(build['builds'])==6
 for i,b in enumerate(build['builds']):
  assert b['execution']['observed_exit_code']==0 and json.loads(resolve(b['exit_record']['path']).read_text())==b['execution']
  if i%2:assert b['binary']['sha256']==build['builds'][i-1]['binary']['sha256']
 cases=[]
 for S,tag in ((6,'closed_control'),(7,'nineteen_frontier')):
  p=PEER/f'm9_n3_s{S}_{tag}.complete_verified.json';old=json.loads(p.read_text());verify_tree(old,seen)
  assert old['status']==('PASS_P9_R3_S6_CONTROL'if S==6 else'PASS_P9_R3_S7_FINITE_FAMILY')and old['profile']==[9,3,S]
  assert all(x['observed_exit_code']==0 for x in old['executions'].values())
  assert old['program']==ref(ROOT/'monoid/code/run_p9_r3_nineteen.py')
  for field,name in [('derivations','derivations_and_projection.json'),('builds','builds_verified.json'),('normal_forms','normal_forms_independent_verified.json')]:assert old[field]==ref(paths[name])
  executions={}
  for name in ('scope','literal','stream_join'):
   command=list(old['executions'][name]['command'])
   if name=='stream_join':command[command.index('--out')+1]=str(OUT/f'S{S}_stream_join.json')
   fresh,execution=observe(command,f'S{S}_{name}');executions[name]=execution
   if name=='stream_join':fresh=json.loads((OUT/f'S{S}_stream_join.json').read_text())
   expected=old['independent_checks'][name]
   assert {k:v for k,v in fresh.items()if k!='seconds'}=={k:v for k,v in expected.items()if k!='seconds'},(S,name)
  prod=old['producer'];assert prod['unexcluded']==0 and prod['retained']==prod['square_zero']+prod['positive_H3']
  assert prod['biset_state_orbits']==sum(prod[k]for k in ('proper_biset_retracts','wrong_H1','wrong_H2','retained'))
  cases.append({'states':S,'receipt':ref(p),'fresh_executions':executions,'right_orbits':prod['right_action_state_orbits'],'biset_orbits':prod['biset_state_orbits'],'retained':prod['retained'],'square_zero':prod['square_zero'],'positive_H3':prod['positive_H3']});print(json.dumps({'states':S,'status':'PASS_FRESH_SCOPE_LITERAL_EXACT_JOIN','retained':prod['retained']}),flush=True)
 result={'status':'PASS_FULL_P9_NINETEEN_DERIVATIVES_NORMAL_FORMS_WRAPPER_AND_BOTH_CLOSED_REPLAYS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'fully_read_sources':[ref(ROOT/'monoid/code'/s)for s in ('prepare_p9_r3_nineteen.py','check_p9_r3_nineteen_inputs.py','build_p9_r3_nineteen.py','run_p9_r3_nineteen.py')],'derivations':ref(paths['derivations_and_projection.json']),'normal_forms':ref(paths['normal_forms_independent_verified.json']),'builds':ref(paths['builds_verified.json']),'literal_source_products':81,'source_associativity_equations':729,'band_product_equations':64,'independent_normal_forms':normal,'cases':cases,'bindings_verified':list(seen.values()),'proof_read':ref(ROOT/'converse/scope18/two_row_band_row_independent.tex'),'review_findings':['All six derivatives reconstruct exactly; producer/scope guards select only pureP9 and R3 with S6/S7; no action/canonical/DFS/weight/bar algorithm changed.','The wide pair and triple capacities contain128/138 and1024/1108; fixed arrow labels are below32.','Only row-independent pure-band actions and actual proper cut retracts are omitted on this source. The row-swap theorem has no state bound; the global≤18 exclusion validates strict retracts at19. All whole-source flags are zero.','The runner preserves new prefixes, binds exact inputs and all builds, requires the S6 control plus source-bound root review before S7, records observed exits, and keeps any potential distinct from an exclusion.','Fresh full scope, literal cup and exact table-link checks match both closed receipts in every mathematical field.'],'scope':'Complete only for the pureP9/R3 S6 control and S7 family. This does not by itself exclude the entire9/3/7 source budget.'}
 out=BASE/'outputs/p9_r3_nineteen_independent_review.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');logical=ROOT/'acyclic/outputs'/out.name;assert not logical.exists();logical.symlink_to(out)
 print(json.dumps({'status':result['status'],'receipt':ref(out)}),flush=True)
if __name__=='__main__':main()
