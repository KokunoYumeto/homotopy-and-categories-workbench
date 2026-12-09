#!/usr/bin/env python3
"""Independent55-source projection, band-form sets, and closedS5 replay."""
from pathlib import Path
from itertools import product,permutations,combinations_with_replacement
import datetime,gzip,hashlib,json,subprocess,time
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
PEER=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/m10_r3_v2')
OUT=BASE/'outputs/m10_r3_nineteen_replay_001'
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def resolve(s):
 p=Path(s);return p if p.is_absolute()else ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p
SEEN={}
def walk(x):
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:
   p=resolve(x['path']);key=str(p)
   if key not in SEEN:SEEN[key]=ref(p)
   assert SEEN[key]['sha256']==x['sha256']and('bytes'not in x or SEEN[key]['bytes']==x['bytes'])
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
def read(p):return json.loads(Path(p).read_text())
def normalized(values):
 names={};return tuple(names.setdefault(v,len(names))for v in values)
def canonical(types,tails):
 allowed=[p for p in permutations(range(len(types)))if all(types[i]==types[p[i]]for i in range(len(types)))]
 return tuple(types),min(tuple(sorted(tuple(p[x]for x in row)for row in tails))for p in allowed)
def expected_keys(r,c,s):
 partitions=sorted({normalized(x)for x in product(range(c),repeat=c)if len(set(x))>1});ans=set()
 for h in range(1,s//2+1):
  for types in combinations_with_replacement(partitions,h):
   t=s-sum(len(set(z))for z in types)
   if t<0:continue
   for tails in combinations_with_replacement(list(product(range(h),repeat=r)),t):ans.add(canonical(types,tails))
 return ans
def observed_keys(path,r,c,s):
 actual=set();eq=0
 for index,line in enumerate(path.read_text().splitlines()):
  z=list(map(int,line.split()));assert z[0]==index and z[2]==0 and len(z)==3+r*c*s
  maps=[z[3+j*s:3+(j+1)*s]for j in range(r*c)];assert all(0<=v<s for f in maps for v in f)
  for i,j,k,l,a in product(range(r),range(c),range(r),range(c),range(s)):
   assert maps[k*c+l][maps[i*c+j][a]]==maps[i*c+l][a];eq+=1
  assert not any(all(f[a]==a for f in maps)for a in range(s))
  core={v for f in maps for v in f};blocks={frozenset(maps[j][a]for j in range(c))for a in core}
  assert sum(map(len,blocks))==len(core)==z[1]
  data=[]
  for block in blocks:
   a=min(block);values=tuple(maps[j][a]for j in range(c));assert set(values)==set(block)
   assert all(tuple(maps[j][v]for j in range(c))==values for v in block)
   data.append((normalized(values),tuple(sorted(block))))
  data.sort();types=[a for a,b in data];where={a:i for i,(_,block)in enumerate(data)for a in block}
  tails=[tuple(where[maps[i*c][a]]for i in range(r))for a in range(s)if a not in core]
  key=canonical(types,tails);assert key not in actual;actual.add(key)
 return actual,eq
def observe(cmd,name):
 a=OUT/(name+'.stdout');b=OUT/(name+'.stderr');start=time.monotonic()
 with a.open('xb')as f,b.open('xb')as g:rc=subprocess.run(cmd,stdout=f,stderr=g).returncode
 x={'command':cmd,'returncode':rc,'stdout':ref(a),'stderr':ref(b),'seconds':time.monotonic()-start}
 (OUT/(name+'.exit.json')).write_text(json.dumps(x,indent=2)+'\n');assert rc==0;return read(a),x
def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 dp=PEER/'projection_and_derivations_verified.json';bp=PEER/'builds_verified.json';cp=PEER/'m10_n3_s5_closed_control.complete_verified.json'
 d,b,c=map(read,[dp,bp,cp]);walk(d);walk(b);walk(c)
 assert d['status']=='PASS_EXACT_FIFTY_FIVE_SOURCE_NINETEEN_PROJECTION_AND_GUARD_DERIVATIONS'
 old=read(resolve(d['old_complete_projection']['path']));walk(old)
 assert old['status']=='PASS_EXACT_FORTY_FOUR_SOURCE_PROJECTION_AND_COMPLETE_PROOF_COMPLEMENT'
 first=old['finite_original_source_indices'];extra=old['new_gate_source_indices']['two_row_one_extra_at_most_five_states']
 assert len(first)==44 and len(extra)==11 and not(set(first)&set(extra))
 expected=sorted(first+extra);assert d['finite_original_source_indices']==expected
 partition=dict(old['full_source_partition_counts']);assert partition.pop('finite_projected_scope')==44 and partition.pop('two_row_one_extra_at_most_five_states')==11;partition['finite_projected_fifty_five_sources']=55
 assert partition==d['source_class_partition']and sum(partition.values())==157131
 full=resolve(d['full_source_catalog']['path']).read_text().splitlines();lines=resolve(d['source_projection']['path']).read_text().splitlines();assert len(full)==157131 and len(lines)==55
 products=associativity=0
 for local,original in enumerate(expected):
  z=lines[local].split('\t');f=full[original].split('\t');assert z[0]==str(local)and z[1:]==f[1:]
  r,co=map(int,z[2:4]);assert(r,co)==((3,2)if original in first else(2,4))
  T=[[ord(ch)-48 for ch in z[4][10*i:10*i+10]]for i in range(10)];K=[ord(ch)-48 for ch in z[5]]
  assert all(0<=v<10 for row in T for v in row)and all(T[0][a]==T[a][0]==a for a in range(10))
  for a,bb,cc in product(range(10),repeat=3):assert T[T[a][bb]][cc]==T[a][T[bb][cc]];associativity+=1
  for i,j,k,l in product(range(r),range(co),range(r),range(co)):assert T[K[i*co+j]][K[k*co+l]]==K[i*co+l];products+=1
  witness=d['local_to_full'][local];assert witness['local_index']==local and witness['full_source_index']==original
  assert witness['full_line_sha256']==hashlib.sha256((full[original]+'\n').encode()).hexdigest()and witness['projected_line_sha256']==hashlib.sha256((lines[local]+'\n').encode()).hexdigest()
 assert resolve(d['zero_proof_flags']['path']).read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(55))
 for item in d['source_derivations']:
  s=resolve(item['parent']['path']).read_text();assert len(item['replacements'])==1
  for e in item['replacements']:assert s.count(e['old'])==1;s=s.replace(e['old'],e['new'],1)
  assert s==resolve(item['new_source']['path']).read_text()
 correction=PEER.parent/'m10_r3/preparation_failure_and_v2_derivation.json';fix=read(correction);walk(fix);s=resolve(fix['parent']['path']).read_text()
 for e in fix['replacements']:assert s.count(e['old'])==1;s=s.replace(e['old'],e['new'],1)
 assert s==resolve(fix['new_program']['path']).read_text()and fix['first_observed_exit_code']==1
 normal=[]
 for item in d['normal_form_inputs']:
  r,co,s=item['rows'],item['columns'],item['states'];actual,eq=observed_keys(resolve(item['input']['path']),r,co,s);wanted=expected_keys(r,co,s)
  assert actual==wanted and len(actual)==item['normal_forms'];normal.append({'rows':r,'columns':co,'states':s,'normal_forms':len(actual),'action_equations':eq,'input':item['input'],'method':'Independent explicit core-partition/transient-orbit key set, no imported normal-form generator.'})
 for x in d['dimension_controls']:
  s=x['states'];assert x['arrows']==13+s and x['normalized_pairs']==85+11*s<=256 and x['normalized_triples']==737+103*s<=2048 and 13+s<32
 assert b['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_M10_NINETEEN_BUILDS'and b['derivations']==ref(dp)and len(b['builds'])==4
 for i,x in enumerate(b['builds']):
  assert x['execution']['observed_exit_code']==0 and read(resolve(x['exit_record']['path']))==x['execution']and x['source']==d['source_derivations'][i//2]['new_source']
  if i%2:assert x['binary']['sha256']==b['builds'][i-1]['binary']['sha256']
 assert c['status']=='PASS_M10_R3_FIFTY_FIVE_S5_CONTROL'and c['profile']==[10,3,5]and c['projection']==ref(dp)and c['builds']==ref(bp)
 assert c['program']==ref(ROOT/'monoid/code/run_m10_r3_nineteen.py')and all(x['observed_exit_code']==0 for x in c['executions'].values())
 prefix=c['old44_exact_control'];assert prefix['status']=='PASS_EXACT_OLD44_STREAM_PREFIX'and len(prefix['streams'])==5
 prefix_checks=[]
 for z in prefix['streams']:
  h=hashlib.sha256();n=0
  with gzip.open(resolve(z['old_input']['path']),'rb')as a,gzip.open(resolve(z['new_input']['path']),'rb')as bb:
   for line in a:assert next(bb)==line;h.update(line);n+=1
   suffix=sum(1 for line in bb)
  assert n==z['exact_old_prefix_lines']and h.hexdigest()==z['old_uncompressed_sha256'];prefix_checks.append({'old':z['old_input'],'new':z['new_input'],'exact_prefix_lines':n,'new_suffix_lines':suffix,'uncompressed_prefix_sha256':h.hexdigest()})
 replays=[]
 for name in ['scope','literal','stream_join']:
  cmd=list(c['executions'][name]['command'])
  if name=='stream_join':cmd[cmd.index('--out')+1]=str(OUT/'fresh_stream_join.json')
  actual,e=observe(cmd,name)
  if name=='stream_join':actual=read(OUT/'fresh_stream_join.json')
  expected_check=c['independent_checks'][name]
  assert {k:v for k,v in actual.items()if k!='seconds'}=={k:v for k,v in expected_check.items()if k!='seconds'}
  replays.append({'stage':name,'execution':e,'all_mathematical_fields_equal':True})
 prod=c['producer'];assert prod['source_monoids']==55 and prod['retained']==4022 and prod['unexcluded']==0
 assert prod['retained']==prod['square_zero']+prod['positive_H3']and prod['biset_state_orbits']==sum(prod[k]for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
 assert not any(v for k,v in prod['analytic_scope_gates'].items()if 'whole_source'in k)
 result={'status':'PASS_FULL_FIFTY_FIVE_SOURCE_NINETEEN_PREPARATION_AND_CLOSED_S5_REPLAY','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'projection':ref(dp),'builds':ref(bp),'control':ref(cp),'runner_source':ref(ROOT/'monoid/code/run_m10_r3_nineteen.py'),'fully_read_sources':[ref(ROOT/'monoid/code'/p)for p in ['prepare_m10_r3_nineteen_v2.py','build_m10_r3_nineteen.py','run_m10_r3_nineteen.py']],'preserved_failure_derivation':ref(correction),'source_classes':55,'source_associativity_equations':associativity,'band_product_equations':products,'independent_normal_forms':normal,'old44_prefix_checks':prefix_checks,'fresh_replays':replays,'verified_bindings':list(SEEN.values()),'findings':['Both engine changes are exactly one profile/source-count guard; all action, canonicalization, DFS, weighted-count and certificate bytes are inherited unchanged from the reviewed engines.','The eleven old state-limited two-by-four rows are reopened; all55 proof flags are zero. Existing whole-source gates remove no input row.','All four input normal-form sets are reconstructed independently by explicit multiset orbit keys. Pair/triple dimensions140/1252 and151/1355 fit the unchanged256/2048 capacities.','All four builds have actual zero exits and equal binary pairs; all five decompressed old44 stream prefixes including both DFS scope logs match exactly.','Fresh independent full scope, literal cup and action-to-table join match every closedS5 mathematical field.','The runner retains all55 sources, binds exact S5 control and root source review before S6, and treats any unexcluded record as a candidate rather than an exclusion.'],'scope':'Full review of the55-source S5 control and S6 preparation; no S6 numerical or whole19-budget exclusion is claimed.'}
 p=BASE/'outputs/m10_r3_nineteen_independent_review.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');logical=ROOT/'acyclic/outputs'/p.name;assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
