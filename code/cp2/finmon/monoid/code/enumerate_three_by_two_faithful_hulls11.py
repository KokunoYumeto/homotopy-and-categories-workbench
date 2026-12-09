#!/usr/bin/env python3
"""Complete faithful positive3x2 actor-image hulls of orders<=11.

The mathematical scope uses a nonzero balanced row functional: two distinct
values give the24-element compatible transformation monoid; three distinct
values give the pure7 or its simultaneous-reflection8 extension.  No source
monoid census or finite collage exclusion is claimed by this inventory.
"""
from pathlib import Path
from itertools import product,combinations,permutations
from collections import Counter
import datetime,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT=BASE/'three_by_two_faithful_hulls11';OUT.mkdir(exist_ok=False)
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def compose(a,b):
    return tuple(a[b[i]]for i in range(3))+tuple(b[3+a[3+j]]for j in range(2))
identity=(0,1,2,0,1)
band=tuple((i,i,i,j,j)for i in range(3)for j in range(2))
base=frozenset(band+(identity,));assert len(base)==7
universe=tuple(a+b for a in product(range(3),repeat=3)for b in product(range(2),repeat=2))
values=(0,0,1)
compatible=tuple(a for a in universe if all(values[a[i]]-values[a[0]]==(a[4]-a[3])*(values[i]-values[0])for i in range(3)))
assert len(compatible)==24 and base<=set(compatible)
assert all(compose(a,b)in compatible for a in compatible for b in compatible)
extra=tuple(a for a in compatible if a not in base);assert len(extra)==17
relabellings=list(product(permutations(range(3)),permutations(range(2))))
def canonical(A):
    images=[]
    for p,q in relabellings:
        pi=tuple(p.index(i)for i in range(3));qi=tuple(q.index(j)for j in range(2))
        images.append(tuple(sorted(tuple(p[a[pi[i]]]for i in range(3))+tuple(q[a[3+qi[j]]]for j in range(2))for a in A)))
    return min(images)
def h2_dimension(A):
    unit=((0,0),(1,0),(0,1));equations=[]
    for a in A:
        chi=a[4]-a[3]
        for j in [1,2]:
            row=tuple(unit[a[j]][k]-unit[a[0]][k]-chi*int(k==j-1)for k in range(2))
            if any(row):equations.append(row)
    if not equations:return 2
    u=equations[0]
    return 0 if any(u[0]*v[1]!=u[1]*v[0]for v in equations)else 1
classes={};tried=Counter();closed=Counter()
for size in range(5):
    for chosen in combinations(extra,size):
        A=base|frozenset(chosen);tried[len(A)]+=1
        if not all(compose(a,b)in A for a in A for b in A):continue
        assert h2_dimension(A)>0;closed[len(A)]+=1
        key=canonical(A);classes.setdefault(key,{'construction':'two_row_value_classes','normalized_subsets':0})['normalized_subsets']+=1
reflection=(2,1,0,1,0);three=base|{reflection}
assert len(three)==8 and all(compose(a,b)in three for a in three for b in three)
assert h2_dimension(three)==1
key=canonical(three);assert key not in classes
classes[key]={'construction':'three_row_values_simultaneous_reflection','normalized_subsets':1}
assert sum(tried.values())==3214

# Exact control against all earlier faithful positive source classes through10.
oldpath=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/actor_hull_reductions/three_by_two_actor_hulls_complete.json')
old=json.loads(oldpath.read_text());expected_old={};old_counts=Counter()
for ref in old['catalogs']:
    path=Path(ref['path']);assert info(path)==ref
    for line in path.read_text().splitlines():
        z=line.split('\t');sid,m,r,c=map(int,z[:4])
        if(r,c)!=(3,2):continue
        w=list(map(int,z[4]));T=[w[m*i:m*i+m]for i in range(m)]
        K=list(map(int,z[5]));lookup={x:divmod(i,2)for i,x in enumerate(K)}
        A=[]
        for a in range(m):
            sig=tuple(lookup[T[a][K[2*i]]][0]for i in range(3))
            tau=tuple(lookup[T[K[j]][a]][1]for j in range(2))
            A.append(sig+tau)
        if len(set(A))!=m:continue
        key=canonical(A);assert key not in expected_old
        expected_old[key]={'order':m,'source_index':sid};old_counts[m]+=1
assert dict(old_counts)=={7:1,8:5,9:16,10:29}
assert {key for key in classes if len(key)<=10}==set(expected_old)
records=[];counts=Counter();assoc=0;product_equations=0
for index,key in enumerate(sorted(classes,key=lambda x:(len(x),x))):
    n=len(key);assert 7<=n<=11
    ordered=(identity,)+band+tuple(x for x in key if x not in base)
    assert len(ordered)==n and set(ordered)==set(key)
    lookup={a:i for i,a in enumerate(ordered)}
    T=[[lookup[compose(a,b)]for b in ordered]for a in ordered]
    for a in range(n):
        assert T[0][a]==T[a][0]==a
        for b in range(n):
            assert ordered[T[a][b]]==compose(ordered[a],ordered[b]);product_equations+=1
            for c in range(n):assert T[T[a][b]][c]==T[a][T[b][c]];assoc+=1
    assert all(T[1+2*i+j][1+2*k+l]==1+2*i+l for i in range(3)for j in range(2)for k in range(3)for l in range(2))
    for a in range(n):
        assert tuple((T[a][1+2*i]-1)//2 for i in range(3))==ordered[a][:3]
        assert tuple((T[1+j][a]-1)%2 for j in range(2))==ordered[a][3:]
    h2=h2_dimension(key);assert h2>0;counts[n]+=1
    records.append({'index':index,'order':n,'minimal_rows':3,'minimal_columns':2,
                    'canonical_actor_set':key,'ordered_actors':ordered,'table':T,
                    'H2_Q':h2,'construction':classes[key],
                    'old_faithful_catalog_class':expected_old.get(key)})
data=OUT/'faithful_hulls.json';data.write_text(json.dumps(records,indent=2)+'\n')
result={'status':'PASS_COMPLETE_POSITIVE_THREE_BY_TWO_FAITHFUL_HULL_SCOPE_THROUGH11',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
        'compatible_actor_monoid_size':24,'minimal_base_size':7,'extra_actor_count':17,
        'literal_candidate_subsets':dict(tried),'literal_closed_subsets':dict(closed),
        'ordinary_faithful_hull_counts':dict(counts),'total_hulls':len(records),
        'previous_faithful_catalog':info(oldpath),'old_census_exact_counts':dict(old_counts),
        'old_literal_actor_set_agreement':True,'literal_product_equations':product_equations,
        'associativity_equations':assoc,'complete_hull_data':info(data),
        'compatible_actor_monoid':compatible,
        'scope':'Faithful minimal3x2 actor-image monoids of order<=11 with positive rationalH2. Complete conditional on the proved row-functional two/three-value reduction. No full source11 census, collage action enumeration, higher-homology comparison or new CP2 exclusion is asserted.'}
receipt=OUT/'scope_verified.json';receipt.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':info(receipt),'ordinary_hull_counts':dict(counts),'candidate_subsets':sum(tried.values()),'equations':assoc}),flush=True)
