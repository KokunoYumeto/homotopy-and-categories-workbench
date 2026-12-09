#!/usr/bin/env python3
"""Exact sections of A^3 -> full three-dimensional row modules, c=2 only."""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
import collections,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hulls11')
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
data_path=BASE/'faithful_hulls.json';assert ref(data_path)['sha256']=='49c24ab096657c3493ee0137b26be8a89c8cf48c71a4b50f823373e58f5fe9ee'
data=json.loads(data_path.read_text())['records'];records=[];counts=collections.Counter()
def solve(equations,variables):
 basis={}
 for raw in equations:
  row=list(map(F,raw))
  for p,b in sorted(basis.items()):
   if row[p]:factor=row[p];row=[x-factor*y for x,y in zip(row,b)]
  pivot=next((i for i in range(variables) if row[i]),None)
  if pivot is None:
   if row[-1]:return None,len(basis)
   continue
  scale=row[pivot];basis[pivot]=[x/scale for x in row]
 solution=[F(0)]*variables
 for p,b in sorted(basis.items(),reverse=True):solution[p]=b[-1]-sum(b[j]*solution[j] for j in range(p+1,variables))
 assert all(sum(F(a)*x for a,x in zip(row[:-1],solution))==F(row[-1]) for row in equations)
 return solution,len(basis)
for hull in data:
 if hull['shape']!=[4,2]:continue
 T=hull['table'];K=set(hull['minimal_band']);outside=[a for a in range(len(T)) if a not in K];q=len(outside);pos={a:i for i,a in enumerate(outside)};d=3
 V=[];L=[]
 for a in outside:
  sigma=hull['actors'][a]['row'];v=[[int(sigma[j+1]==i+1)-int(sigma[0]==i+1) for j in range(d)] for i in range(d)]
  reg=[[0]*q for _ in range(q)]
  for j,b in enumerate(outside):
   if T[a][b] in pos:reg[pos[T[a][b]]][j]=1
  V.append(v);L.append(reg)
 P=[[V[a][i][j] for j in range(d) for a in range(q)] for i in range(d)]
 variables=q*d*d;equations=[]
 for i in range(d):
  for j in range(d):
   row=[0]*(variables+1)
   for k in range(q*d):row[k*d+j]=P[i][k]
   row[-1]=int(i==j);equations.append(row)
 for a in range(q):
  for block in range(d):
   for i in range(q):
    for j in range(d):
     row=[0]*(variables+1)
     for k in range(q):row[(block*q+k)*d+j]+=L[a][i][k]
     for k in range(d):row[(block*q+i)*d+k]-=V[a][k][j]
     equations.append(row)
 solution,rank=solve(equations,variables);section=None
 if solution is not None:section=[[str(solution[i*d+j]) for j in range(d)] for i in range(q*d)]
 counts[hull['order'],solution is not None]+=1
 records.append({'hull_index':hull['global_index'],'order':hull['order'],'shape':[4,2],'outside':outside,
   'full_row_dimension':3,'contracted_algebra_dimension':q,'projective_section_found':solution is not None,
   'section':section,'equations':len(equations),'variables':variables,'elimination_pivots':rank,
   'literal_table_sha256':hashlib.sha256(json.dumps(T,separators=(',',':')).encode()).hexdigest()})
assert len(records)==153
result={'status':'EXACT_FOUR_ROW_PROJECTIVITY_SECTIONS_PRODUCED','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(Path(__file__)),'hull_data':ref(data_path),'proof':ref(ROOT/'monoid/sections_projective_rows_actor_hulls.tex'),
 'records':records,'counts':[{'order':m,'section_found':p,'sources':v} for (m,p),v in sorted(counts.items())],
 'scope':'Fullr-minus-one=3 row module over the contracted algebra. Positive sections require separate literal coefficient verification before use. No3x3 hull or finite action is classified; failed section searches are not used as exclusions.'}
out=BASE/'four_row_projectivity_sections.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)));print(json.dumps(result['counts']),flush=True)
