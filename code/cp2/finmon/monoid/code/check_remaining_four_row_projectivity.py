#!/usr/bin/env python3
"""Check supplied sections using literal products and full four-row columns."""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
import collections,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hulls11')
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
certificate=BASE/'four_row_projectivity_sections.json';cert=json.loads(certificate.read_text())
data_path=Path(cert['hull_data']['path']);assert ref(data_path)==cert['hull_data']
hulls=json.loads(data_path.read_text())['records'];lookup={h['global_index']:h for h in hulls if h['shape']==[4,2]}
assert set(lookup)=={x['hull_index'] for x in cert['records']} and len(cert['records'])==153
checked=[];equations=0;by_order=collections.Counter()
for record in cert['records']:
 hull=lookup[record['hull_index']];T=hull['table'];K=hull['minimal_band'];m=len(T)
 assert record['shape']==[4,2] and record['order']==m and record['full_row_dimension']==3
 assert hashlib.sha256(json.dumps(T,separators=(',',':')).encode()).hexdigest()==record['literal_table_sha256']
 outside=[a for a in range(m) if a not in K];q=len(outside);assert outside==record['outside'] and q==record['contracted_algebra_dimension'];index={a:i for i,a in enumerate(outside)}
 if not record['projective_section_found']:
  assert record['section'] is None;continue
 X=[[F(x) for x in row] for row in record['section']];assert len(X)==3*q and all(len(row)==3 for row in X)
 coords={K[2*i+j]:(i,j) for i in range(4) for j in range(2)}
 def image(a,j):
  v=[F(0)]*4;v[coords[T[a][K[2*(j+1)]]][0]]+=1;v[coords[T[a][K[0]]][0]]-=1;return v
 for k in K:
  for j in range(3):assert image(k,j)==[0]*4;equations+=4
 for j in range(3):
  projected=[F(0)]*4
  for block in range(3):
   for a in outside:
    vector=image(a,block);coefficient=X[block*q+index[a]][j]
    projected=[u+coefficient*v for u,v in zip(projected,vector)]
  expected=[F(0)]*4;expected[j+1]=1;expected[0]=-1
  assert projected==expected;equations+=4
 for a in outside:
  for j in range(3):
   actual=[F(0)]*(3*q)
   for block in range(3):
    for b in outside:
     c=T[a][b]
     if c in index:actual[block*q+index[c]]+=X[block*q+index[b]][j]
   v=image(a,j);expected=[sum(X[k][i]*v[i+1] for i in range(3)) for k in range(3*q)]
   assert actual==expected;equations+=3*q
 checked.append({'hull_index':hull['global_index'],'order':m,'outside':outside,'row_dimension':3,'module_section_equations_pass':True});by_order[m]+=1
assert len(checked)==sum(x['sources'] for x in cert['counts'] if x['section_found'])
result={'status':'PASS_LITERAL_FULL_THREE_DIMENSIONAL_ROW_SECTIONS_TWO_COLUMNS_ONLY','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(Path(__file__)),'producer':cert['program'],'certificate':ref(certificate),'hull_data':ref(data_path),
 'proof':ref(ROOT/'monoid/sections_projective_rows_actor_hulls.tex'),'coverage':153,'projective_hulls':checked,
 'projective_counts_by_order':dict(by_order),'literal_coefficient_equations':equations,
 'method':'No linear-system solver or producer import. Reconstructs the free-cover and equivariance equalities from each literaltable in the fullfour-row permutation column, using exactFractions.',
 'scope':'Verified sections give unconditional rational second-product vanishing oppositeR3 by the reviewed projective-row/two-column theorem. No3x3 claim. Nonprojective-section failures supply no exclusion.'}
out=BASE/'four_row_projectivity_verified.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)));print(json.dumps({'projective_counts':dict(by_order),'coefficient_equations':equations}),flush=True)
