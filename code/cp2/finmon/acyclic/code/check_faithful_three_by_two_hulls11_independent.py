#!/usr/bin/env python3
"""Closure-adjoining DFS, full conjugacy and literal table check; no producer import."""
from pathlib import Path
from itertools import product,permutations
from collections import Counter
from fractions import Fraction
from math import comb
import datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
def ref(p):
 p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def read(p):return json.loads(Path(p).read_text())
def bind(r):
 p=Path(r['path']);assert ref(p)==r;return p
def multiply(x,y):
 a,b=x[:3],x[3:];c,d=y[:3],y[3:]
 return tuple(a[c[i]]for i in range(3))+tuple(d[b[j]]for j in range(2))
def canonical(actors):
 images=[]
 for row in permutations(range(3)):
  for col in permutations(range(2)):
   changed=[]
   for x in actors:
    a=[-1]*3;b=[-1]*2
    for i in range(3):a[row[i]]=row[x[i]]
    for j in range(2):b[col[j]]=col[x[3+j]]
    changed.append(tuple(a+b))
   images.append(tuple(sorted(changed)))
 return min(images)
def second_rank(actors):
 # Fraction row reduction of every balanced augmentation relation.
 vectors=[(0,0),(1,0),(0,1)];relations=[]
 for x in actors:
  slope=x[4]-x[3]
  for i in [1,2]:relations.append([Fraction(vectors[x[i]][j]-vectors[x[0]][j]-slope*vectors[i][j])for j in range(2)])
 rank=0
 for j in range(2):
  at=next((i for i in range(rank,len(relations))if relations[i][j]),None)
  if at is None:continue
  relations[rank],relations[at]=relations[at],relations[rank];q=relations[rank][j];relations[rank]=[v/q for v in relations[rank]]
  for i in range(len(relations)):
   if i!=rank:
    q=relations[i][j];relations[i]=[a-q*b for a,b in zip(relations[i],relations[rank])]
  rank+=1
 return 2-rank

def main():
 scope_path=ROOT/'monoid/certificates/three_by_two_faithful_hulls11_scope.json';scope=read(scope_path)
 assert scope['status']=='PASS_COMPLETE_POSITIVE_THREE_BY_TWO_FAITHFUL_HULL_SCOPE_THROUGH11';bind(scope['program'])
 records=read(bind(scope['complete_hull_data']));old=read(bind(scope['previous_faithful_catalog']))
 identity=(0,1,2,0,1);band=frozenset((i,i,i,j,j)for i in range(3)for j in range(2));base=band|{identity}
 t=[0,0,1];universe=[]
 for a in product(range(3),repeat=3):
  for b in product(range(2),repeat=2):
   if len({t[a[i]]-(b[1]-b[0])*t[i]for i in range(3)})==1:universe.append(a+b)
 universe=tuple(sorted(universe));assert len(universe)==24 and base<=set(universe)
 assert universe==tuple(tuple(x)for x in scope['compatible_actor_monoid'])
 assert all(multiply(a,b)in universe for a in universe for b in universe)
 closure_calls=0
 def closure(seed):
  nonlocal closure_calls
  closure_calls+=1;A=set(seed)
  while True:
   added={multiply(a,b)for a in A for b in A}-A
   if not added:return frozenset(A)
   A.update(added)
   if len(A)>11:return None
 start=closure(base);seen={start};todo=[start]
 while todo:
  A=todo.pop()
  if len(A)==11:continue
  for a in universe:
   if a not in A:
    B=closure(A|{a})
    if B is not None and B not in seen:seen.add(B);todo.append(B)
 counts=Counter(map(len,seen));assert dict(counts)=={int(k):v for k,v in scope['literal_closed_subsets'].items()}
 assert {str(7+j):comb(17,j)for j in range(5)}==scope['literal_candidate_subsets']
 multiplicity=Counter(canonical(A)for A in seen)
 reflection=base|{(2,1,0,1,0)};assert closure(reflection)==reflection
 key=canonical(reflection);assert key not in multiplicity;multiplicity[key]=1
 expected=sorted(multiplicity,key=lambda x:(len(x),x))
 assert len(expected)==101 and Counter(map(len,expected))==Counter({int(k):v for k,v in scope['ordinary_faithful_hull_counts'].items()})
 assert [tuple(tuple(a)for a in r['canonical_actor_set'])for r in records]==expected
 old_classes={};old_counts=Counter();old_source_rows=0
 for catalog in old['catalogs']:
  for line in bind(catalog).read_text().splitlines():
   z=line.split('\t');sid,n,r,c=map(int,z[:4])
   if (r,c)!=(3,2):continue
   old_source_rows+=1;word=list(map(int,z[4]));T=[word[n*i:n*i+n]for i in range(n)];K=list(map(int,z[5]));assert len(K)==6
   coord={x:divmod(i,2)for i,x in enumerate(K)}
   for i,a in enumerate(K):
    for j,b in enumerate(K):assert T[a][b]==K[2*(i//2)+j%2]
   actors=[]
   for m in range(n):
    rows=[];cols=[]
    for i in range(3):
     pairs=[coord[T[m][K[2*i+j]]]for j in range(2)];assert pairs[0][0]==pairs[1][0]and [p[1]for p in pairs]==[0,1];rows.append(pairs[0][0])
    for j in range(2):
     pairs=[coord[T[K[2*i+j]][m]]for i in range(3)];assert [p[0]for p in pairs]==[0,1,2]and len({p[1]for p in pairs})==1;cols.append(pairs[0][1])
    actors.append(tuple(rows+cols))
   if len(set(actors))==n:
    key=canonical(actors);assert key not in old_classes;old_classes[key]={'order':n,'source_index':sid};old_counts[n]+=1
 assert old_counts==Counter({7:1,8:5,9:16,10:29})and {x for x in expected if len(x)<=10}==set(old_classes)
 products=associative=0
 for index,(key,r)in enumerate(zip(expected,records)):
  n=len(key);actors=[tuple(x)for x in r['ordered_actors']];T=r['table'];assert r['index']==index and r['order']==n and r['minimal_rows']==3 and r['minimal_columns']==2
  assert len(actors)==len(set(actors))==n and set(actors)==set(key)and actors[0]==identity and set(actors[1:7])==band
  assert r['H2_Q']==second_rank(actors)>0 and r['old_faithful_catalog_class']==old_classes.get(key)
  assert r['construction']['normalized_subsets']==multiplicity[key]
  assert r['construction']['construction']==('three_row_values_simultaneous_reflection'if key==canonical(reflection)else'two_row_value_classes')
  for a in range(n):
   assert T[0][a]==T[a][0]==a
   for b in range(n):
    assert actors[T[a][b]]==multiply(actors[a],actors[b]);products+=1
    for c in range(n):assert T[T[a][b]][c]==T[a][T[b][c]];associative+=1
  for a in range(n):
   assert tuple((T[a][1+2*i]-1)//2 for i in range(3))==actors[a][:3]
   assert tuple((T[1+j][a]-1)%2 for j in range(2))==actors[a][3:]
 assert products==scope['literal_product_equations']==10615 and associative==scope['associativity_equations']==110117
 proof=ROOT/'monoid/sections_three_by_two_faithful_hulls11.tex'
 result={'status':'PASS_INDEPENDENT_CLOSURE_DFS_AND_FULL_FAITHFUL_HULL_COVER_REVIEW','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'proof':ref(proof),'scope_receipt':ref(scope_path),'hull_data':scope['complete_hull_data'],'old_source_catalogs':old['catalogs'],'old_scope':scope['previous_faithful_catalog'],'compatible_actors':24,'closure_calls':closure_calls,'closed_subsets':dict(sorted(counts.items())),'classes':dict(sorted(Counter(map(len,expected)).items())),'total_hulls':101,'old_faithful_classes':dict(sorted(old_counts.items())),'old_three_by_two_source_rows_reconstructed':old_source_rows,'product_equations':products,'associativity_equations':associative,'method':'Independently generate closed submonoids by adjoining one actor and repeatedly closing products, pruning only size>11; every target closed submonoid is reached by adding its own elements. Full twelve relabellings are implemented by moving old positions to new positions, not the producer inverse-permutation formula. Fraction row reduction verifies balanced H2. Rebuild all earlier literal actor images and all101 multiplication tables without importing producer code.','proof_review':'Full hostile read PASS. Nonzero balanced row functional has two or three distinct values; affine slopes0,+1,-1 give precisely the24-element compatible semigroup or the simultaneous-reflection extension. Characteristic minimal band makes full actor conjugacy equivalent to ordinary monoid isomorphism. The integral band-bijective quotient transfers H1/H2 and F2 second classes, so the stated all-square problem is sufficient; no higher-homology or proper-retract target exclusion is asserted.','scope':'Faithful image cover only. This does not enumerate original eleven-element sources or decide any collage square. No new CP2 exclusion is claimed.'}
 out=BASE/'outputs/three_by_two_faithful_hulls11_independent_review.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
 q=ROOT/'acyclic/outputs'/out.name;assert not q.exists();q.symlink_to(out)
 q=ROOT/'acyclic/code'/Path(__file__).name
 if not q.exists():q.symlink_to(Path(__file__))
 print(json.dumps({'status':result['status'],'receipt':ref(out),'closure_calls':closure_calls,'classes':result['classes']}),flush=True)
if __name__=='__main__':main()
