#!/usr/bin/env python3
"""Complete4x2/two-extra and3x3/one-extra actor-image covers through11.

This enumerates faithful actor hulls, not all original monoids of order11.
No finite-category exclusion is inferred from the census alone.
"""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
import collections,hashlib,itertools,json,math,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hulls11')
OUT.mkdir(exist_ok=False)
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def rank(rows,dimension):
 basis={}
 for row in rows:
  v=list(map(F,row))
  for pivot,b in sorted(basis.items()):
   if v[pivot]:
    factor=v[pivot];v=[x-factor*y for x,y in zip(v,b)]
  if any(v):
   pivot=next(i for i,x in enumerate(v) if x);scale=v[pivot];basis[pivot]=[x/scale for x in v]
   if len(basis)==dimension:break
 return len(basis)

all_records=[];scopes=[];controls=[];started=time.monotonic();total_associativity=0;total_products=0
old_catalogs={9:Path('/tmp/FINMON_CP2_positive_nine/sources_9.tsv'),10:Path('/workspace/library-files/FINMON_CP2_work/monoid_source10/band_sources_10.tsv')}
for (r,c,max_extra) in ((4,2,2),(3,3,1)):
 row_maps=list(itertools.product(range(r),repeat=r));col_maps=list(itertools.product(range(c),repeat=c))
 actors=[(a,b) for a in row_maps for b in col_maps];actor_id={a:i for i,a in enumerate(actors)}
 unit=actor_id[(tuple(range(r)),tuple(range(c)))]
 band=[actor_id[((i,)*r,(j,)*c)] for i in range(r) for j in range(c)]
 base=set(band+[unit]);extras=[i for i in range(len(actors)) if i not in base]
 def product(a,b):
  sa,ta=actors[a];sb,tb=actors[b]
  return actor_id[(tuple(sa[sb[i]] for i in range(r)),tuple(tb[ta[j]] for j in range(c)))]
 squares={a:product(a,a) for a in extras}
 conjugations=[]
 for pr in itertools.permutations(range(r)):
  for pc in itertools.permutations(range(c)):
   image=[]
   for sigma,tau in actors:
    a=[0]*r;b=[0]*c
    for i in range(r):a[pr[i]]=pr[sigma[i]]
    for j in range(c):b[pc[j]]=pc[tau[j]]
    image.append(actor_id[(tuple(a),tuple(b))])
   assert set(image[k] for k in base)==base and image[unit]==unit
   conjugations.append(image)
 def canonical(E):return min(tuple(sorted(g[a] for a in E)) for g in conjugations)
 dimension=(r-1)*(c-1)
 relations={}
 def entry(j,i):return None if j==0 or i==0 else (j-1)*(r-1)+(i-1)
 for a in extras:
  sigma,tau=actors[a];equations=[]
  for j in range(1,c):
   for i in range(1,r):
    row=[0]*dimension
    for q,coefficient in [(entry(tau[j],i),1),(entry(tau[0],i),-1),(entry(j,sigma[i]),-1),(entry(j,sigma[0]),1)]:
     if q is not None:row[q]+=coefficient
    equations.append(row)
  relations[a]=equations
 tried=collections.Counter();closed=collections.Counter();positive=collections.Counter();orbits={};orbit_multiplicity=collections.Counter()
 for count in range(max_extra+1):
  for E in itertools.combinations(extras,count):
   order=len(base)+count;tried[order]+=1;allowed=base|set(E)
   if any(squares[a] not in allowed for a in E):continue
   if any(product(a,b) not in allowed for a in E for b in E if a!=b):continue
   closed[order]+=1
   h2=dimension-rank([row for a in E for row in relations[a]],dimension)
   if not h2:continue
   positive[order]+=1;key=canonical(E)
   if key in orbits:assert orbits[key]==h2
   else:orbits[key]=h2
   orbit_multiplicity[key]+=1
 expected={len(base)+j:math.comb(len(extras),j) for j in range(max_extra+1)}
 assert dict(tried)==expected
 records=[]
 for key in sorted(orbits,key=lambda x:(len(x),x)):
  elements=[unit]+band+list(key);m=len(elements);index={a:i for i,a in enumerate(elements)}
  T=[[index[product(a,b)] for b in elements] for a in elements]
  for a in range(m):
   assert T[0][a]==a and T[a][0]==a
   for b in range(m):
    total_products+=1
    for d in range(m):assert T[T[a][b]][d]==T[a][T[b][d]];total_associativity+=1
  K=list(range(1,1+r*c))
  for i in range(r):
   for j in range(c):
    for k in range(r):
     for l in range(c):assert T[K[c*i+j]][K[c*k+l]]==K[c*i+l]
  assert len(set(actors[a] for a in elements))==m
  coordinates={k:divmod(i,c) for i,k in enumerate(K)}
  literal=[]
  for a in range(m):
   sigma=tuple(coordinates[T[a][K[c*i]]][0] for i in range(r))
   tau=tuple(coordinates[T[K[j]][a]][1] for j in range(c))
   assert (sigma,tau)==actors[elements[a]];literal.append({'row':list(sigma),'column':list(tau)})
  record={'global_index':len(all_records),'shape':[r,c],'order':m,
   'shape_local_index':len(records),'canonical_extra_actor_indices':list(key),
   'identity_actor_index':unit,'minimal_band_actor_indices':band,'actor_indices':elements,
   'actors':literal,'table':T,'minimal_band':K,'rational_H2_rank':orbits[key],
   'labelled_closed_actor_subsets_in_class':orbit_multiplicity[key]}
  records.append(record);all_records.append(record)
 counts=collections.Counter(x['order'] for x in records)
 expected_old={m:set(tuple(x['canonical_extra_actor_indices']) for x in records if x['order']==m) for m in (9,10)}
 for m,path in old_catalogs.items():
  old_keys=set();matched=[]
  with path.open() as f:
   for line in f:
    z=line.rstrip('\n').split('\t')
    if tuple(map(int,z[2:4]))!=(r,c):continue
    assert int(z[1])==m
    values=[]
    for a in range(m):
     row=tuple(ord(x)-48 for x in z[6][r*a:r*(a+1)])
     col=tuple(ord(x)-48 for x in z[7][c*a:c*(a+1)])
     values.append(actor_id[(row,col)])
    if len(set(values))!=m:continue
    assert set(band).issubset(values) and unit in values
    T=[[ord(x)-48 for x in z[4][m*a:m*(a+1)]] for a in range(m)]
    for a in range(m):
     for b in range(m):assert values[T[a][b]]==product(values[a],values[b])
    key=canonical([x for x in values if x not in base]);old_keys.add(key)
    matched.append({'old_source_index':int(z[0]),'canonical_extra_actor_indices':list(key),
                    'literal_line_sha256':hashlib.sha256(line.encode()).hexdigest()})
  assert old_keys==expected_old[m],(r,c,m,len(old_keys),len(expected_old[m]))
  controls.append({'shape':[r,c],'order':m,'full_catalog':ref(path),'faithful_old_classes':len(old_keys),'matches':matched,'exact_canonical_actor_sets_equal':True})
 scope={'shape':[r,c],'all_possible_actor_pairs':len(actors),'required_band_plus_identity':len(base),
        'candidate_extra_actors':len(extras),'maximum_extra_actors':max_extra,
        'literal_subsets_tested':dict(tried),'closed_subsets':dict(closed),'positive_H2_closed_subsets':dict(positive),
        'ordinary_conjugacy_classes_by_order':dict(counts),'ordinary_classes':len(records),
        'row_column_permutation_group_order':len(conjugations)}
 scopes.append(scope);print(json.dumps(scope),flush=True)

data=OUT/'faithful_hulls.json';data.write_text(json.dumps({'records':all_records},indent=2)+'\n')
result={'status':'PASS_COMPLETE_FAITHFUL_ACTOR_COVERS_4X2_AND_3X3_THROUGH11',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),'data':ref(data),
 'shapes':scopes,'literal_hull_classes':len(all_records),'table_products_checked':total_products,
 'associativity_equations_checked':total_associativity,'exact_old_catalog_controls':controls,
 'seconds':time.monotonic()-started,
 'scope':'Every positive-rational-H2 faithful actor image through order11 with minimal4x2 or3x3 band is enumerated. This is not a census of all original monoids of order11 and implies no finite collage exclusion. Equal-order and proper-image branches require their separate proof/finite gates.'}
p=OUT/'scope_verified.json';p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
