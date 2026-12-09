#!/usr/bin/env python3
"""Literal faithful actor-image inventory for the residual3x2 source families.

Outputs quotient witnesses and canonical target-catalog identifications only;
no target cup theorem or new numerical exclusion is inferred by this inventory.
"""
from pathlib import Path
from collections import Counter,defaultdict
import gzip,hashlib,itertools,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=BASE/'actor_hull_reductions';OUT.mkdir(exist_ok=False)
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
flags_path=BASE/'refined_small_corners/proof_flags_verified.json';flags=read(flags_path)
assert flags['status']=='PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS'
orders={x['order']:x for x in flags['orders']}
catalogs={};all_shapes={}
for m in [7,8,9,10]:
 ref=orders[m]['source'];path=Path(ref['path']);assert info(path)==ref
 rows=[]
 for line in path.read_text().splitlines():
  z=line.split('\t');sid,n,r,c=map(int,z[:4]);assert sid==len(rows) and n==m
  w=list(map(int,z[4]));T=[w[j*m:(j+1)*m] for j in range(m)];K=list(map(int,z[5]));assert len(K)==r*c
  rows.append({'id':sid,'m':m,'r':r,'c':c,'T':T,'K':K})
 catalogs[m]=rows;all_shapes[m]=Counter((x['r'],x['c']) for x in rows)

def actors(row):
 T,K,r,c,m=row['T'],row['K'],row['r'],row['c'],row['m'];ix={k:i for i,k in enumerate(K)}
 out=[]
 for a in range(m):
  sig=tuple(ix[T[a][K[i*c]]]//c for i in range(r))
  tau=tuple(ix[T[K[j]][a]]%c for j in range(c))
  for i in range(r):
   for j in range(c):
    assert T[a][K[i*c+j]]==K[sig[i]*c+j]
    assert T[K[i*c+j]][a]==K[i*c+tau[j]]
  out.append(sig+tau)
 return out
perms=list(itertools.product(itertools.permutations(range(3)),itertools.permutations(range(2))))
def canonical(A):
 best=None;bestmaps=None
 for rp,cp in perms:
  ri=[rp.index(i) for i in range(3)];ci=[cp.index(j) for j in range(2)]
  maps=[tuple(rp[a[ri[i]]] for i in range(3))+tuple(cp[a[3+ci[j]]] for j in range(2)) for a in A]
  key=tuple(sorted(set(maps)))
  if best is None or key<best:best=key;bestmaps=maps
 return best,bestmaps
faithful={};target_counts=Counter();target_refs=[]
for m,rows in catalogs.items():
 for row in rows:
  if (row['r'],row['c'])!=(3,2):continue
  A=actors(row)
  if len(set(A))!=m:continue
  key,maps=canonical(A);assert key not in faithful,('isomorphic faithful catalog duplicates',m,row['id'])
  faithful[key]=(row,maps);target_counts[m]+=1
  target_refs.append({'order':m,'source_index':row['id']})
counts=Counter();groups=defaultdict(list);equations=0;record_count=0;source_shapes={}
stream=OUT/'three_by_two_actor_hulls.jsonl.gz'
with gzip.open(stream,'wt',compresslevel=6) as f:
 for m,expected in [(9,80),(10,1424)]:
  residual=set(orders[m]['remaining_indices_before_other_theorems'])
  selected=[x for x in catalogs[m] if x['id'] in residual and (x['r'],x['c'])==(3,2)]
  assert len(selected)==expected,(m,len(selected))
  source_shapes[m]=[]
  for row in selected:
   A=actors(row);key,maps=canonical(A);n=len(key);target,tmaps=faithful[key]
   assert target['m']==n
   inv={a:i for i,a in enumerate(tmaps)};assert len(inv)==n
   rho=[inv[a] for a in maps]
   assert rho[0]==0 and set(rho)==set(range(n))
   for a in range(m):
    for b in range(m):
     assert rho[row['T'][a][b]]==target['T'][rho[a]][rho[b]];equations+=1
   assert set(rho[k] for k in row['K'])==set(target['K']) and len(set(rho[k] for k in row['K']))==6
   e=row['K'][0];he=rho[e]
   left_source={row['T'][a][e] for a in range(m)};left_target={target['T'][a][he] for a in range(n)}
   assert len(left_source)==len(left_target)==len(set(rho[x] for x in left_source))==3
   assert {rho[x] for x in left_source}==left_target
   rec={'source_order':m,'source_index':row['id'],'actor_image_order':n,'target_catalog_order':n,'target_catalog_index':target['id'],
    'quotient_map':rho,'canonical_actor_image':[list(x) for x in key],'band_bijective':True,'minimal_left_ideal_bijective':True}
   f.write(json.dumps(rec,separators=(',',':'))+'\n');record_count+=1;counts[m,n]+=1;groups[n,target['id']].append([m,row['id']]);source_shapes[m].append(row['id'])
assert record_count==1504
other=[]
for m in [9,10]:
 residual=set(orders[m]['remaining_indices_before_other_theorems'])
 byshape=defaultdict(list)
 for row in catalogs[m]:
  if row['id'] in residual and (row['r'],row['c'])!=(2,2):byshape[f"{row['r']}x{row['c']}"].append(row['id'])
 other.append({'order':m,'remaining_non_two_by_two_by_shape':dict(byshape)})
result={'status':'PASS_EXACT_FAITHFUL_THREE_BY_TWO_ACTOR_HULL_INVENTORY_NO_NEW_EXCLUSION','source_profiles':[{'source_order':m,'source_classes':len(source_shapes[m]),'source_indices':source_shapes[m],
 'image_order_counts':{str(n):counts[m,n] for n in [7,8,9,10] if counts[m,n]},'distinct_target_classes':len({(n,i) for (n,i),sources in groups.items() if any(x[0]==m for x in sources)})} for m in [9,10]],
 'faithful_target_catalog_counts':dict(target_counts),'faithful_target_catalog_indices':target_refs,
 'target_groups':[{'target_order':n,'target_index':i,'source_classes':len(sources),'sources':sources} for (n,i),sources in sorted(groups.items())],
 'records':record_count,'quotient_multiplication_equations':equations,'catalogs':[orders[m]['source'] for m in [7,8,9,10]],
 'source_scope':info(flags_path),'witness_stream':info(stream),'other_shape_inventory':other,'program':info(Path(__file__)),
 'canonicalization':'Conjugate every row transformation by all6 row permutations and every column transformation by both column permutations; take the lexicographically least sorted actor set. Faithfulness identifies every outside element by its actor pair. All target identifications are additionally checked as literal surjective monoid homomorphisms, bijective on the band and minimal left ideal.',
 'scope_note':'Exact inventory, not an exclusion theorem. A target all-state cup obstruction must be separately bound before using the actual H2-preserving quotient to omit its sources.'}
p=OUT/'three_by_two_actor_hulls_complete.json';p.write_text(json.dumps(result,indent=2)+'\n')
logical=ROOT/'monoid/certificates/three_by_two_actor_hulls_complete.json';assert not logical.exists();logical.symlink_to(p)
print(json.dumps({'receipt':info(p),'profiles':[{k:v for k,v in row.items() if k!='source_indices'} for row in result['source_profiles']],'faithful_counts':dict(target_counts),'target_classes':len(groups),'equations':equations,
 'other_shapes':[{x['order']:{k:len(v) for k,v in x['remaining_non_two_by_two_by_shape'].items()}} for x in other]}))
