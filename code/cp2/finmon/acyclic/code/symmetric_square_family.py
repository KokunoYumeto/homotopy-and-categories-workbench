"""Six-object categorical symmetric squares of three-object spheres.
These are quotient categories, not assumed to realize topological quotients.
"""
import itertools,json,math,time,sys
from pathlib import Path
from certify_five import basis,transpose,nullspace,reduce,solve_columns

def categorical_symmetric_square(a,m):
 objects=list(itertools.combinations_with_replacement(range(3),2));oi={x:i for i,x in enumerate(objects)}
 arrows=list(itertools.combinations_with_replacement(range(len(a)),2));ai={x:i for i,x in enumerate(arrows)}
 source=[oi[tuple(sorted((a[x][0],a[y][0])))] for x,y in arrows];target=[oi[tuple(sorted((a[x][1],a[y][1])))] for x,y in arrows]
 products={}
 for i,(x,y) in enumerate(arrows):
  for j,(u,v) in enumerate(arrows):
   if target[i]!=source[j]:continue
   outputs={ai[tuple(sorted((m[x,f],m[y,g])))] for f,g in {(u,v),(v,u)} if (x,f) in m and (y,g) in m}
   assert outputs;products[i,j]=outputs
 parent=list(range(len(arrows)))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 changed=True
 while changed:
  changed=False;images={}
  for (i,j),outs in products.items():
   key=(root(i),root(j));rs={root(x) for x in outs}
   if key in images:rs.add(root(images[key]))
   r=min(rs);images[key]=r
   for s in rs:
    if s!=r:parent[s]=r;changed=True
 classes={}
 for j in range(len(arrows)):classes.setdefault(root(j),[]).append(j)
 classes=list(classes.values());q={j:i for i,c in enumerate(classes) for j in c}
 s=[source[c[0]] for c in classes];t=[target[c[0]] for c in classes];comp={}
 for (i,j),outs in products.items():
  rs={q[x] for x in outs};assert len(rs)==1
  key=(q[i],q[j]);value=rs.pop();assert key not in comp or comp[key]==value;comp[key]=value
 ids=[q[ai[(i,j)]] for i,j in objects]
 for x,y in comp:
  for z in range(len(classes)):
   if (y,z) in comp:assert comp[comp[x,y],z]==comp[x,comp[y,z]]
 chains={0:[(i,) for i in range(len(objects))],1:[(j,) for j in range(len(classes)) if j not in ids]}
 for d in range(2,6):chains[d]=[v+(j,) for v in chains[d-1] for j in range(len(classes)) if j not in ids and t[v[-1]]==s[j]]
 idx={d:{v:j for j,v in enumerate(vs)} for d,vs in chains.items()};bounds={1:[(1<<s[j])^(1<<t[j]) for j, in chains[1]]}
 for d in range(2,6):
  bounds[d]=[]
  for v in chains[d]:
   faces=[v[1:],v[:-1]]+[v[:j-1]+(comp[v[j-1],v[j]],)+v[j+1:] for j in range(1,d)];x=0
   for face in faces:x^=1<<idx[d-1][face]
   bounds[d].append(x)
 ranks={d:len(basis(vs)) for d,vs in bounds.items()};betti=[len(chains[d])-ranks.get(d,0)-ranks.get(d+1,0) for d in range(5)]
 result={'source':s,'target':t,'identities':ids,'multiplication':[[comp.get((i,j),-1) for j in range(len(classes))] for i in range(len(classes))],'f_vector':[len(chains[d]) for d in range(5)],'betti_mod2':betti}
 if betti==[1,0,1,0,1]:
  B=basis(transpose(bounds[2],len(chains[1])));alpha=next(v for v in nullspace(bounds[3],len(chains[2])) if reduce(v,B));sq=0
  for j,v in enumerate(chains[4]):
   if (alpha>>idx[2][v[:2]])&(alpha>>idx[2][v[2:]])&1:sq|=1<<j
  primitive=solve_columns(transpose(bounds[4],len(chains[3])),sq);result.update(alpha=hex(alpha),square=hex(sq),primitive=None if primitive is None else hex(primitive))
 return result

def canonical(columns,r):
 return min(tuple(sorted((perm[y],perm[x]) if swap else (perm[x],perm[y]) for x,y in columns)) for perm in itertools.permutations(range(r)) for swap in (False,True))
def is_sphere(columns,r):
 potential={0:0};done=False
 while not done:
  done=True
  for u,v in columns:
   if u in potential and v not in potential:potential[v]=potential[u]+1;done=False
   if v in potential and u not in potential:potential[u]=potential[v]-1;done=False
 if len(potential)<r:return False
 return math.gcd(*(potential[v]-potential[u]-1 for u,v in columns))==1

def main():
 maxq=int(sys.argv[1]) if len(sys.argv)>1 else 4;start=time.monotonic();allcounts={};output=Path('FINMON_CP2/acyclic/outputs/symmetric_square_family.jsonl').open('w')
 for q in range(2,maxq+1):
  r=q-1;seen=set();counts={}
  for columns in itertools.combinations_with_replacement(list(itertools.product(range(r),repeat=2)),q):
   if not is_sphere(columns,r):continue
   key=canonical(columns,r)
   if key in seen:continue
   seen.add(key)
   ar=[(0,0),(1,1),(2,2)]+[(0,1)]*2+[(1,2)]*q+[(0,2)]*r
   m={}
   for i,(s,t) in enumerate(ar):
    for j,(u,v) in enumerate(ar):
     if t==u:m[i,j]=j if i<3 else i if j<3 else 5+q+key[j-5][i-3]
   result=categorical_symmetric_square(ar,m);result.update(base_columns=key,base_arrows=len(ar));pattern=str(result['betti_mod2']);counts[pattern]=counts.get(pattern,0)+1
   output.write(json.dumps(result,separators=(',',':'))+'\n');output.flush()
   if result['betti_mod2']==[1,0,1,0,1]:print('CANDIDATE',q,key,'square nonzero',result['primitive'] is None,flush=True)
  allcounts[q]={'sphere_tables_up_to_relabeling':len(seen),'symmetric_square_betti_patterns':counts};print(q,allcounts[q],flush=True)
 output.close();summary={'status':'COMPLETE','family':'Hom01=2,Hom12=q,Hom02=q-1, three-object sphere, categorical symmetric square','counts':allcounts,'seconds':time.monotonic()-start};Path('FINMON_CP2/acyclic/outputs/symmetric_square_family_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':main()
