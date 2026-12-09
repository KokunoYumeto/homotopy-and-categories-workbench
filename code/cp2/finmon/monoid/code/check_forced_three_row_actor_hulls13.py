#!/usr/bin/env python3
"""Independent closure-adjoining census and literal length-one row resolutions."""
from pathlib import Path
from itertools import product
from fractions import Fraction as Q
from datetime import datetime, timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/ordinary13_forced_hulls')
SOURCE=BASE/'forced_three_row_hulls13_scout.json'
OUT=BASE/'forced_three_row_hulls13_verified.json'
assert not OUT.exists()
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert ref(SOURCE)['sha256']=='7d844a6e2d9a6749d758e411d736d99c41cde6ccb760433f656e44be515308ab'
data=json.loads(SOURCE.read_text())
actors=[]
for row in product(range(3),repeat=3):
 for col in product(range(2),repeat=2):
  values=[int(i==2) for i in row]
  if values[1]==values[0] and values[2]-values[0]==col[1]-col[0]:actors.append((row,col))
def times(a,b):
 return tuple(a[0][b[0][i]] for i in range(3)),tuple(b[1][a[1][j]] for j in range(2))
assert len(actors)==24
positions={a:i for i,a in enumerate(actors)}
mult=[[positions[times(a,b)] for b in actors] for a in actors]
unit=((0,1,2),(0,1));band={((i,i,i),(j,j)) for i,j in product(range(3),range(2))}
p0=((0,0,2),(0,1));p1=((1,1,2),(0,1));r0=((2,2,0),(1,0));r1=((2,2,1),(1,0))
start=frozenset(positions[a] for a in band|{unit,p0,p1,r0,r1})
def close(seed):
 S=set(seed)
 while True:
  grown=S|{mult[a][b] for a in S for b in S}
  if len(grown)>13:return None
  if grown==S:return frozenset(S)
  S=grown
assert close(start)==start
seen={start};todo=[start];attempts=0
while todo:
 S=todo.pop()
 for a in range(24):
  if a in S:continue
  attempts+=1;T=close(S|{a})
  if T is not None and T not in seen:seen.add(T);todo.append(T)
assert len(seen)==4
literal_sets={frozenset(positions[(tuple(a['row']),tuple(a['column']))] for a in row['actors']) for row in data['records']}
assert literal_sets==seen

def rank(columns):
 if not columns:return 0
 basis={}
 for raw in columns:
  v=list(map(Q,raw))
  for k,b in sorted(basis.items()):
   if v[k]:
    c=v[k];v=[x-c*y for x,y in zip(v,b)]
  k=next((i for i,x in enumerate(v) if x),None)
  if k is not None:
   c=v[k];basis[k]=[x/c for x in v]
 return len(basis)

checks=0;assoc=0;results=[]
def same(x,y):
 global checks
 assert len(x)==len(y)
 for a,b in zip(x,y):assert a==b;checks+=1

for rec in data['records']:
 aa=[(tuple(a['row']),tuple(a['column'])) for a in rec['actors']]
 loc={a:i for i,a in enumerate(aa)};n=len(aa)
 table=[[loc[times(a,b)] for b in aa] for a in aa]
 assert table==rec['table']
 for a,b,c in product(range(n),repeat=3):assert table[table[a][b]][c]==table[a][table[b][c]];assoc+=1
 K={loc[a] for a in band};outside=[a for a in range(n) if a not in K];q=len(outside);pos={a:i for i,a in enumerate(outside)}
 def vector(a):return [Q(int(i==pos[loc[a]])) for i in range(q)]
 def add(a,b):return [x+y for x,y in zip(a,b)]
 def sub(a,b):return [x-y for x,y in zip(a,b)]
 def half(a):return [x/2 for x in a]
 def prod(a,b):
  out=[Q(0)]*q
  for i,j in product(range(q),repeat=2):
   z=table[outside[i]][outside[j]]
   if z in pos:out[pos[z]]+=a[i]*b[j]
  return out
 def act(a,v):
  out=[Q(0),Q(0)]
  for z,coefficient in zip(outside,a):
   sigma=[]
   for i in range(3):
    target=table[z][loc[((i,i,i),(0,0))]]
    sigma.append(aa[target][0][0])
   for i,j in product(range(2),repeat=2):out[i]+=coefficient*(int(sigma[j+1]==i+1)-int(sigma[0]==i+1))*v[j]
  return out
 E0=half(sub(vector(p0),vector(r0)));E1=half(sub(vector(p1),vector(r1)));F=sub(vector(unit),vector(p0))
 same(prod(E0,E0),E0);same(prod(F,F),F)
 B=[E0,E1]
 if n==13:
  xx=next(a for a in aa if a[0]==(0,0,1));yy=next(a for a in aa if a[0]==(1,1,0))
  Z=half(sub(vector(xx),vector(yy)));B.append(Z)
 assert rank(B)==len(B)
 all_ideal=[prod([Q(int(i==j)) for i in range(q)],E0) for j in range(q)]
 assert rank(all_ideal)==len(B) and rank(all_ideal+B)==len(B)
 images=[act(b,[0,1]) for b in B]
 same(images[0],[0,1]);same(images[1],[-1,1]);assert rank(images)==2
 # The map is restriction of a -> a v; check all basis-equivariance equations independently.
 for ai in range(q):
  a=[Q(int(i==ai)) for i in range(q)]
  for b in B:same(act(prod(a,b),[0,1]),act(a,act(b,[0,1])))
 if n==13:
  same(images[2],[1,0]);kernel=sub(sub(E0,E1),Z);assert rank([kernel])==1
  same(act(kernel,[0,1]),[0,0])
  for ai,aidx in enumerate(outside):
   a=[Q(int(i==ai)) for i in range(q)];scalar=int(aidx==loc[unit])
   same(prod(a,F),[scalar*x for x in F]);same(prod(a,kernel),[scalar*x for x in kernel])
  assert rank([prod([Q(int(i==j)) for i in range(q)],F) for j in range(q)])==1
  result={'hull_index':rec['index'],'order':n,'projective_dimension_bound':1,
          'Ae_basis':[[str(x) for x in b] for b in B],'projective_kernel_idempotent':[str(x) for x in F],
          'embedded_kernel_vector':[str(x) for x in kernel]}
 else:
  result={'hull_index':rec['index'],'order':n,'projective_dimension_bound':0,
          'Ae_basis':[[str(x) for x in b] for b in B]}
 result['Ae_idempotent']=[str(x) for x in E0]
 results.append(result)
result={'status':'PASS_COMPLETE_FOUR_FORCED_FAITHFUL_HULLS_AND_FULL_ROW_PROJECTIVE_PRESENTATIONS',
 'utc':datetime.now(timezone.utc).isoformat(),'model':'GPT-6 Astra Pro','effort_setting':'not exposed',
 'program':ref(Path(__file__)),'scout':ref(SOURCE),
 'proof':ref(ROOT/'monoid/sections_three_row_seven_outside_acts.tex'),
 'independent_generation':'Closure-adjoining DFS, all24 actors, no subset list or producer import.',
 'closure_extensions':attempts,'complete_labeled_hulls':len(seen),
 'associativity_equations':assoc,'rational_coefficient_equations':checks,'presentations':results,
 'scope':'All faithful images containing four forced profiles and at most13 elements; their full row modules have pd<=1. Original order13 monoids are not enumerated; their actual quotient transfer is separately proved in the bound theorem.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(OUT)));print(json.dumps({'hulls':len(seen),'associativity':assoc,'coefficient_checks':checks}))
