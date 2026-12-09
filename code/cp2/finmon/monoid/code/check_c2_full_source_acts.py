#!/usr/bin/env python3
"""Independent forced-point reverse DFS for all order10 right-act extensions.

This checker does not import the act producer. It derives forced images from
ideal products, chooses remaining point images in reverse state order, and
tests the square relation. Canonicalization uses every state permutation,
rather than the producer's preselected ideal-automorphism group.
"""
from pathlib import Path
import collections,hashlib,itertools,json,math,time
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
producer_path=OUT/'full_source_acts_produced.json';producer=read(producer_path)
assert producer['status']=='PRODUCED_ALL_C2_FULL_SOURCE_ACT_INPUTS' and len(producer['families'])==34
assert sha(Path(producer['upstream']['path']))==producer['upstream']['sha256']
started=time.monotonic();results=[];all_equations=0;all_nodes=0
for family in producer['families']:
 for k in ['source_word','ideal_input','right_input','records']:
  d=family[k];assert sha(Path(d['path']))==d['sha256'],d['path']
 m,s=family['order'],family['states'];data=read(Path(family['records']['path']))
 T=data['table'];word=Path(family['source_word']['path']).read_text().strip()
 assert word==''.join(str(x) for row in T for x in row)
 assert len(T)==m and all(len(row)==m for row in T)
 assert all(T[T[a][b]][c]==T[a][T[b][c]] for a,b,c in itertools.product(range(m),repeat=3))
 base=read(Path(family['ideal_input']['path']));perms=list(itertools.permutations(range(s)))
 powers=[s**i for i in range(s)]
 def key(R):return tuple(sum(x*p for x,p in zip(f,powers)) for f in R[1:])
 def renamed_key(R,p):
  words=[]
  for f in R[1:]:
   changed=[0]*s
   for x in range(s):changed[p[x]]=p[f[x]]
   words.append(sum(x*w for x,w in zip(changed,powers)))
  return tuple(words)
 recorded={};record_scopes=collections.Counter();record_weights=collections.Counter()
 flat=Path(family['right_input']['path']).read_text().splitlines()
 assert len(flat)==len(data['normal_forms'])==family['state_isomorphism_classes']
 for i,(record,line) in enumerate(zip(data['normal_forms'],flat)):
  R=record['maps'];assert record['index']==i and len(R)==m and R[0]==list(range(s))
  assert line==' '.join(str(x) for f in R[1:] for x in f)
  assert all(len(f)==s and all(0<=x<s for x in f) for f in R)
  assert not any(all(f[x]==x for f in R) for x in range(s))
  for a,b,x in itertools.product(range(m),range(m),range(s)):
   assert R[b][R[a][x]]==R[T[a][b]][x];all_equations+=1
  k=key(R);assert k==min(renamed_key(R,p) for p in perms) and k not in recorded
  aut=sum(renamed_key(R,p)==k for p in perms)
  assert aut==record['automorphisms']
  j=record['ideal_index'];assert R[:9]==base['normal_forms'][j]['maps']
  ideal_aut=base['normal_forms'][j]['automorphisms']
  assert record['ideal_automorphisms']==ideal_aut and ideal_aut%aut==0
  assert record['extra_actor_orbit_weight']==ideal_aut//aut
  recorded[k]=record;record_scopes[j]+=1;record_weights[j]+=ideal_aut//aut
 expected=set();raw_total=0;scopes=[];nodes=0
 for ideal in base['normal_forms']:
  R=ideal['maps'];raw=0;local=set()
  if m==9:
   k=min(renamed_key(R,p) for p in perms);local.add(k);raw=1
  else:
   forced=[None]*s;consistent=True
   for x in range(s):
    for a in range(1,9):
     at=R[a][x];value=R[T[a][9]][x]
     if forced[at] is not None and forced[at]!=value:consistent=False
     forced[at]=value
   domains=[]
   for x in range(s):
    domains.append([y for y in range(s) if (forced[x] is None or forced[x]==y)
      and all(R[a][y]==R[T[9][a]][x] for a in range(1,9))])
   A=[-1]*s
   def dfs(position):
    nonlocal_placeholder=None
    global all_nodes
    nonlocal_vars[0]+=1;all_nodes+=1
    if position<0:
     q=T[9][9];target=A if q==9 else R[q]
     if any(A[A[x]]!=target[x] for x in range(s)):return
     nonlocal_vars[1]+=1
     full=R+[A[:]];local.add(min(renamed_key(full,p) for p in perms));return
    for y in domains[position]:
     A[position]=y
     ok=True;q=T[9][9]
     for x in range(s):
      if A[x]<0 or A[A[x]]<0:continue
      target=A[x] if q==9 else R[q][x]
      if A[A[x]]!=target:ok=False;break
     if ok:dfs(position-1)
    A[position]=-1
   nonlocal_vars=[0,0]
   if consistent:dfs(s-1)
   nodes+=nonlocal_vars[0];raw=nonlocal_vars[1]
  assert not (expected&local),'duplicate complete right orbit between ideal strata'
  expected.update(local);raw_total+=raw;j=ideal['index']
  assert raw==record_weights[j] and len(local)==record_scopes[j]
  scopes.append({'ideal_index':j,'raw_extra_actors':raw,'state_orbits':len(local),
   'orbit_weight_sum':record_weights[j],'ideal_automorphisms':ideal['automorphisms']})
 assert expected==set(recorded)
 assert scopes==data['ideal_scopes'] and raw_total==family['raw_extra_actors_over_ideal_forms']
 result={'status':'PASS_COMPLETE_FULL_C2_SOURCE_RIGHT_ACTS','order':m,'source_index':family['source_index'],
  'states':s,'state_isomorphism_classes':len(expected),'raw_extra_actors_over_ideal_forms':raw_total,
  'independent_reverse_DFS_nodes':nodes,'producer_family':family,
  'ideal_scopes':scopes}
 p=OUT/f'full_m{m}_i{family["source_index"]}_s{s}.independent_verified.json'
 p.write_text(json.dumps(result,indent=2)+'\n');results.append({**result,'receipt':info(p)})
 print(json.dumps({'m':m,'i':family['source_index'],'s':s,'classes':len(expected),'status':'PASS'}),flush=True)
complete={'status':'PASS_ALL34_C2_FULL_SOURCE_RIGHT_ACT_INPUTS','families':results,
 'literal_action_equations':all_equations,'independent_reverse_DFS_nodes':all_nodes,
 'producer_manifest':info(producer_path),'checker':info(Path(__file__)),
 'seconds':time.monotonic()-started,'scope_note':'Complete full right-act inputs only; no opposite biset scope is claimed checked here.'}
(OUT/'full_source_acts_independent_verified.json').write_text(json.dumps(complete,indent=2)+'\n')
print(json.dumps({'status':complete['status'],'families':len(results),'equations':all_equations,'seconds':complete['seconds']}))
