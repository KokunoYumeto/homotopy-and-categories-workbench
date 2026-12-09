"""Construct the categorical orbit quotient of a three-object S2 model squared."""
import itertools,json,time
from pathlib import Path
# Sphere S: two arrows 0->1, two 1->2, one0->2; all composites0->2.
a=[(0,0),(1,1),(2,2),(0,1),(0,1),(1,2),(1,2),(0,2)]
m={}
for i,(s,t) in enumerate(a):
 for j,(u,v) in enumerate(a):
  if t==u:m[i,j]=j if i<3 else i if j<3 else 7
objects=list(itertools.combinations_with_replacement(range(3),2));oi={x:i for i,x in enumerate(objects)}
arrows=list(itertools.combinations_with_replacement(range(8),2));ai={x:i for i,x in enumerate(arrows)}
sources=[oi[tuple(sorted((a[x][0],a[y][0])))] for x,y in arrows];targets=[oi[tuple(sorted((a[x][1],a[y][1])))] for x,y in arrows]
products={}
for i,(x,y) in enumerate(arrows):
 for j,(u,v) in enumerate(arrows):
  if targets[i]!=sources[j]:continue
  outputs=set()
  for f,g in {(u,v),(v,u)}:
   if (x,f) in m and (y,g) in m:outputs.add(ai[tuple(sorted((m[x,f],m[y,g])))])
  assert outputs
  products[i,j]=outputs
parents=list(range(len(arrows)))
def root(x):
 while parents[x]!=x:parents[x]=parents[parents[x]];x=parents[x]
 return x
changed=True
while changed:
 changed=False;images={}
 for (i,j),outs in products.items():
  key=(root(i),root(j));rs={root(x) for x in outs}
  if key in images:rs.add(root(images[key]))
  r=min(rs);images[key]=r
  for s in rs:
   if s!=r:parents[s]=r;changed=True
classes={}
for j in range(len(arrows)):classes.setdefault(root(j),[]).append(j)
classes=list(classes.values());q={j:i for i,c in enumerate(classes) for j in c}
s=[sources[c[0]] for c in classes];t=[targets[c[0]] for c in classes]
comp={}
for (i,j),outs in products.items():
 rs={q[x] for x in outs};assert len(rs)==1
 key=(q[i],q[j]);value=rs.pop();assert key not in comp or comp[key]==value;comp[key]=value
ids=[q[ai[(i,j)]] for i,j in objects]
for x,y in comp:
 for z in range(len(classes)):
  if (y,z) in comp:assert comp[comp[x,y],z]==comp[x,comp[y,z]]
chains={0:[(i,) for i in range(len(objects))],1:[(j,) for j in range(len(classes)) if j not in ids]}
for d in range(2,7):chains[d]=[v+(j,) for v in chains[d-1] for j in range(len(classes)) if j not in ids and t[v[-1]]==s[j]]
idx={d:{v:j for j,v in enumerate(vs)} for d,vs in chains.items()}
boundary={1:[(1<<s[j])^(1<<t[j]) for j, in chains[1]]}
for d in range(2,7):
 boundary[d]=[]
 for v in chains[d]:
  faces=[v[1:],v[:-1]]+[v[:j-1]+(comp[v[j-1],v[j]],)+v[j+1:] for j in range(1,d)];x=0
  for face in faces:x^=1<<idx[d-1][face]
  boundary[d].append(x)
from certify_five import basis,transpose,nullspace,reduce,solve_columns
r={d:len(basis(vs)) for d,vs in boundary.items()};betti=[len(chains[d])-r.get(d,0)-r.get(d+1,0) for d in range(6)]
f=[len(chains[d]) for d in range(6)];print('objects',objects,'arrows',len(classes),'f',f,'betti',betti)
result={'description':'Categorical S2 symmetric-square orbit quotient','objects':objects,'source':s,'target':t,'identities':ids,'multiplication':[[comp.get((i,j),-1) for j in range(len(classes))] for i in range(len(classes))],'arrow_classes':[[arrows[j] for j in c] for c in classes],'f_vector':f,'betti_mod2':betti}
if betti==[1,0,1,0,1,0]:
 B=basis(transpose(boundary[2],len(chains[1])));alpha=next(v for v in nullspace(boundary[3],len(chains[2])) if reduce(v,B));sq=0
 for j,v in enumerate(chains[4]):
  if (alpha>>idx[2][v[:2]])&(alpha>>idx[2][v[2:]])&1:sq|=1<<j
 primitive=solve_columns(transpose(boundary[4],len(chains[3])),sq)
 result.update(alpha=hex(alpha),square=hex(sq),primitive=None if primitive is None else hex(primitive));print('square nonzero',primitive is None)
Path('FINMON_CP2/acyclic/outputs/symmetric_square_category.json').write_text(json.dumps(result,indent=2)+'\n')
