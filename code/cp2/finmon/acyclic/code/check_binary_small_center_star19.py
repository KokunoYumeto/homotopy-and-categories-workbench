#!/usr/bin/env python3
"""Independent small-center case split and exact77-to68 star scope."""
from pathlib import Path
from datetime import datetime,timezone
import collections,hashlib,itertools,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
HERE=ROOT/'converse/scope19'
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def verify(r):
 x=ref(r['path']);assert x['sha256']==r['sha256'] and('bytes'not in r or x['bytes']==r['bytes']);return Path(r['path'])
data_path=HERE/'six_center_binary_minimal_ideals_literal.json';data=json.loads(data_path.read_text())
assert data['status']=='PASS_ALL_SMALL_CENTER_MINIMAL_IDEAL_CASES'
actual=[];counts={};assoc=0
for n in range(1,7):
 p=verify(data['catalogs'][n-1]);counts[str(n)]={'projective_left':0,'contractible':0,'right_ideal_two':0}
 for sid,line in enumerate(p.read_text().splitlines()[1:]):
  w=line.split('\t')[0];assert len(w)==n*n;T=[[int(x)for x in w[i*n:(i+1)*n]]for i in range(n)]
  assert all(0<=v<n for row in T for v in row)
  for a,b,c in itertools.product(range(n),repeat=3):assert T[T[a][b]][c]==T[a][T[b][c]];assoc+=1
  assert all(T[a][0]==T[0][a]==a for a in range(n))
  # Intersection of all principal two-sided ideals, independently of the
  # producer's minimum-cardinality-ideal selection.
  ideals=[{T[a][T[x][b]]for a,b in itertools.product(range(n),repeat=2)}for x in range(n)]
  K=set(range(n))
  for ideal in ideals:K.intersection_update(ideal)
  assert K and any(K==x for x in ideals)
  e=min(x for x in K if T[x][x]==x)
  left={T[a][e]for a in range(n)};right={T[e][a]for a in range(n)};group=left&right
  assert group=={T[e][T[a][e]]for a in range(n)}
  r=len({tuple(sorted({T[x][a]for a in range(n)}))for x in K})
  c=len({tuple(sorted({T[a][x]for a in range(n)}))for x in K})
  assert len(K)==r*c*len(group) and len(left)==r*len(group) and len(right)==c*len(group)
  if r==1:gate='projective_left';assert left==group
  elif c==1 and len(group)==1:gate='contractible';assert right==group=={e}
  else:gate='right_ideal_two';assert len(right)==2 and(r,c,len(group))in((2,2,1),(2,1,2)) and len(K)<n
  counts[str(n)][gate]+=1
  actual.append({'order':n,'index':sid,'minimal_ideal':sorted(K),'idempotent':e,'Me':sorted(left),'eM':sorted(right),'eMe':sorted(group),'rows':r,'columns':c,'gate':gate})
assert actual==data['all_rows'] and counts==data['counts'] and len(actual)==2510
functions=list(itertools.product(range(2),repeat=2));images=[]
for subset in itertools.chain.from_iterable(itertools.combinations(functions,k)for k in range(1,5)):
 if(0,1)not in subset:continue
 if any(tuple(g[f[x]]for x in range(2))not in subset for f in subset for g in subset):continue
 fixed=[x for x in range(2)if all(f[x]==x for f in subset)]
 transitive=all({f[x]for f in subset}=={0,1}for x in range(2))
 assert fixed or transitive
 images.append({'actors':[list(f)for f in subset],'fixed_points':fixed,'transitive':transitive})
key=lambda r:tuple(map(tuple,r['actors']))
assert sorted(images,key=key)==sorted(data['binary_transformation_monoids'],key=key)
supp_path=HERE/'star19_binary_small_center_supplement.json';supp=json.loads(supp_path.read_text())
for k in ('program','proof','literal_data','previous_proof','previous_literal','previous_scope','previous_ledger','capacity_partition','new_ledger','unchanged_numerical_ledger'):verify(supp[k])
assert supp['literal_data']==ref(data_path)
previous=json.loads(Path(supp['previous_scope']['path']).read_text())
rows=[list(map(int,l.split()))for l in Path(supp['previous_ledger']['path']).read_text().splitlines()]
assert len(rows)==77 and len(previous['remaining_original_indices'])==77
tests=[];proved=[];remain=[];remaining_original=[]
for i,h in enumerate(rows):
 assert len(h)==9 and sum(h)==19 and h[3]==h[5]==h[6]==h[7]==0
 original=previous['remaining_original_indices'][i];witnesses=[]
 for swap in (False,True):
  leaf1,leaf2=(1,2)if not swap else(2,1)
  profile=[h[0],h[3*leaf1+leaf1],h[3*leaf2+leaf2],h[leaf1],h[leaf2]]
  a,b,c,s,t=profile;hit=a<=6 and b==1 and s==2 and c<=11
  tests.append({'previous_index':i,'original_index':original,'leaf_swap':swap,'profile':profile,'matches':hit})
  if hit:witnesses.append({'leaf_swap':swap,'profile':profile,'proof':'CP2:A-six-center-binary-trivial-leaf-nineteen'})
 if witnesses:proved.append({'previous_index':i,'original_index':original,'hom_matrix':h,'witnesses':witnesses})
 else:remain.append(h);remaining_original.append(original)
assert tests==supp['tested_leaf_predicates'] and proved==supp['proved_rows']
assert len(tests)==154 and len(proved)==9 and [x['original_index']for x in proved]==[0,5,10,14,16,39,43,47,50]
assert remaining_original==supp['remaining_original_indices'] and len(remain)==68
assert Path(supp['new_ledger']['path']).read_bytes()==''.join(' '.join(map(str,h))+'\n'for h in remain).encode()
capacity=json.loads(Path(supp['capacity_partition']['path']).read_text());star=next(x for x in capacity['parts']if x['support']=='star')
eligible=star['engine_original_indices'];mapping={original:i for i,original in enumerate(eligible)}
required=[i for i in remaining_original if i in mapping];large=[i for i in remaining_original if i not in mapping]
assert required==supp['required_numerical_original_indices'] and [mapping[i]for i in required]==supp['required_numerical_local_indices']
assert [i for i in eligible if i not in required]==supp['proof_redundant_numerical_original_indices']
assert large==supp['remaining_large_corner_original_indices']==[85,86,89,90,91] and len(required)==63
out=BASE/'binary_small_center_star19_independent_001.json';assert not out.exists()
result={'status':'PASS_FULL_BINARY_SMALL_CENTER_PROOFS_AND_INDEPENDENT_STAR19_SCOPE','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'five_center_proof':ref(HERE/'five_center_binary_trivial_leaf.tex'),'six_center_proof':ref(HERE/'six_center_binary_trivial_leaf.tex'),
 'literal_receipt':ref(data_path),'supplement':ref(supp_path),'previous_scope':supp['previous_scope'],'original_ledger':supp['previous_ledger'],'new_ledger':supp['new_ledger'],
 'catalogs':data['catalogs'],'catalog_classes_reconstructed':2510,'literal_associativity_equations':assoc,'case_counts':counts,
 'binary_transformation_monoids':images,'predicate_tests':tests,'proved_rows':proved,'remaining_original_indices':remaining_original,
 'required_numerical_original_indices':required,'required_numerical_local_indices':[mapping[i]for i in required],'remaining_large_corner_original_indices':large,
 'proof_review':['A binary act without a global fixed point is transitive. For any idempotent with at most two elements in eM, the equivariant map em to sm is well-defined and surjective, hence bijective.','Left multiplication by e retracts the regular right action category onto that of eM. The regular action category has an initial object, so the retract is contractible.','A fixed binary point gives a proper natural cut retraction and the established eighteen-arrow exclusion.','One-row minimal ideals give an actual rational orbit quotient. Its ordinary-act wedge summands inherit bounded homology and the bounded-eleven cup obstruction.','A one-column trivial-group minimal ideal makes the center contractible; the actual wedge and primitive integral square force a smaller actual CP2 edge.','The remaining center-order-at-most-six cases have a two-element minimal right ideal by rcg+1<=6. Deleting the binary trivial leaf is an actual homotopy equivalence.','Every154 leaf-order predicate, nine witness profiles, unchanged63 numerical local indices and exact68 residual bytes match.'],
 'scope':'Nine additional proof rows only. The live71-profile star input is unchanged; five large-corner rows remain outside this numerical subset.'}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)))
