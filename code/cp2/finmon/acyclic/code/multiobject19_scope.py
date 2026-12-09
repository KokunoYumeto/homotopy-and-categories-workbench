#!/usr/bin/env python3
"""Fresh exact19 acyclic-support scope for4or5 objects; no composition claim.

Support/orbit enumeration follows the separately audited18 generator. Every
predicate is general or bound to the newly closed<=18 actual-retract baseline.
The special18 semisimple full-five-chain predicate is deliberately absent.
"""
from pathlib import Path
from itertools import combinations,permutations
from collections import Counter
import argparse,gzip,hashlib,json,math,time
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
ap=argparse.ArgumentParser();ap.add_argument('--objects',type=int,choices=[4,5],required=True);args=ap.parse_args()
K=args.objects;N=19;PAIRS=list(combinations(range(K),2));PERMS=list(permutations(range(K)))
OUT=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/scope19')/f'objects{K}_v1'

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()

def components(h,vertices):
 left=set(vertices);ans=[]
 while left:
  q=[left.pop()];s=set(q)
  while q:
   a=q.pop();new={b for b in left if h[a][b] or h[b][a]};left-=new;s|=new;q.extend(new)
  ans.append(tuple(sorted(s)))
 return ans

def transforms(flat):
 for p in PERMS:
  for dual in (False,True):
   q=tuple(flat[K*p[j]+p[i]] if dual else flat[K*p[i]+p[j]] for i in range(K) for j in range(K))
   if not any(q[K*i+j] for i in range(K) for j in range(i)):yield q,p,dual

def support_data():
 reps=Counter();total=0
 for mask in range(1,1<<len(PAIRS)):
  h=[[int(i==j) for j in range(K)] for i in range(K)]
  for bit,(i,j) in enumerate(PAIRS):h[i][j]=int(bool(mask&(1<<bit)))
  if len(components(h,range(K)))!=1:continue
  if any(h[i][j] and h[j][k] and not h[i][k] for i,j,k in combinations(range(K),3)):continue
  flat=tuple(x for row in h for x in row);rep=min(q for q,p,d in transforms(flat));reps[rep]+=1;total+=1
 return reps,total

def rank2(vectors):
 piv={}
 for x in vectors:
  while x:
   p=x.bit_length()-1
   if p in piv:x^=piv[p]
   else:piv[p]=x;break
 return len(piv)

def positive_compositions(total,count,prefix=()):
 if count==1:
  yield prefix+(total,);return
 for a in range(1,total-count+2):yield from positive_compositions(total-a,count-1,prefix+(a,))

def prepare_support(flat):
 h=[flat[K*i:K*i+K] for i in range(K)];edges=[(i,j) for i,j in PAIRS if h[i][j]]
 positions=[(i,i) for i in range(K)]+edges;index={q:i for i,q in enumerate(positions)}
 sym=[]
 for q,p,dual in transforms(flat):
  if q==flat:sym.append(tuple(index[(p[j],p[i]) if dual else (p[i],p[j])] for i,j in positions))
 assert len(sym)==len(set(sym)) and tuple(range(len(positions))) in sym
 edgeindex={e:i for i,e in enumerate(edges)}
 triangles=[(i,j,k) for i,j,k in combinations(range(K),3) if h[i][j] and h[j][k]]
 boundary=[sum(1<<edgeindex[e] for e in [(i,j),(i,k),(j,k)]) for i,j,k in triangles]
 h1=len(edges)-K+1-rank2(boundary)
 cuts=[]
 for mask in range(1,(1<<K)-1):
  a=tuple(i for i in range(K) if mask>>i&1);b=tuple(i for i in range(K) if not mask>>i&1)
  if not any(h[j][i] for i in a for j in b):cuts.append((a,b))
 comps={mask:components(h,[i for i in range(K) if mask>>i&1]) for mask in range(1,(1<<K)-1)}
 return {'edges':edges,'positions':positions,'symmetries':sym,'support_H1_F2':h1,'cuts':cuts,'components':comps}

def reasons(h,data):
 corners=[h[i][i] for i in range(K)];edges=data['edges'];ans=[]
 if data['support_H1_F2']:return ['support_fundamental_group_surjection']
 if max(corners)==1:return ['acyclic_dimension_or_exact_five_object_arrow_minimum32']
 parallel=[(i,j) for i,j in edges if h[i][j]>1];excess=sum(h[i][j]-1 for i,j in edges)
 if not parallel:ans.append('singleton_support_on_at_most_five_vertices')
 def height(objs):
  length={}
  for i in objs:length[i]=max([length[j]+1 for j in objs if j<i and h[j][i]]+[0])
  return max(length.values(),default=0)
 if max(corners)<=2 and height(range(K))<=3:ans.append('semisimple_height_at_most_three')
 if excess<=2 and max(corners)<=4:ans.append('CP2:A-high-two-parallel')
 vanished=[corners[i]<=4 or any(i!=j and (h[i][j]==1 or h[j][i]==1) for j in range(K)) for i in range(K)]
 if all(vanished) and not any(b==c or h[b][c] for a,b in parallel for c,d in parallel):ans.append('CP2:A-high-parallel-cut')
 cache={0:True}
 def h2zero(objs):
  mask=sum(1<<i for i in objs)
  if mask in cache:return cache[mask]
  assert len(objs)<=4
  for comp in data['components'][mask]:
   if len(comp)==1:
    if corners[comp[0]]>4:cache[mask]=False;return False
    continue
   size=sum(h[i][j] for i in comp for j in comp)
   if size<=2*len(comp)+1:continue
   if all(h[i][j]<=1 for i in comp for j in comp if i!=j):continue
   if all(corners[i]<=2 for i in comp)and height(comp)<=1:continue
   if any(all(h[q][j]==1 for j in comp)or all(h[j][q]==1 for j in comp)for q in comp):continue
   deleted=False
   for v in comp:
    inc=[i for i in comp if i!=v and h[i][v]];out=[i for i in comp if i!=v and h[v][i]]
    comma=(len(inc)==1 and h[inc[0]][v]==1 and corners[inc[0]]==1)or(len(out)==1 and h[v][out[0]]==1 and corners[out[0]]==1)
    neigh=inc+out
    pendant=len(neigh)==1 and h[v][neigh[0]]+h[neigh[0]][v]==1 and corners[neigh[0]]<=4
    if (comma or pendant)and h2zero(tuple(i for i in comp if i!=v)):deleted=True;break
   if deleted:continue
   cache[mask]=False;return False
  cache[mask]=True;return True
 for a,b in data['cuts']:
  if all(h[i][j]==1 for i in a for j in b):ans.append('full_singleton_join')
  az,bz=h2zero(a),h2zero(b)
  if az and bz:ans.append('CP2:A-two-block_recursive_H2')
  if len(b)==1:
   v=b[0]
   if corners[v]<=4 and all(1<=h[i][v]<=2 for i in a):ans.append('CP2:A-high-small-binary_sink')
   if az and any(h[i][v]==1 for i in a):ans.append('CP2:A-fixed-arrow_sink_recursive_H2')
  if len(a)==1:
   v=a[0]
   if corners[v]<=4 and all(1<=h[v][j]<=2 for j in b):ans.append('CP2:A-high-small-binary_source')
   if bz and any(h[v][j]==1 for j in b):ans.append('CP2:A-fixed-arrow_source_recursive_H2')
 for v in range(K):
  inc=[i for i in range(K)if i!=v and h[i][v]];out=[i for i in range(K)if i!=v and h[v][i]]
  comma=(len(inc)==1 and h[inc[0]][v]==1 and corners[inc[0]]==1)or(len(out)==1 and h[v][out[0]]==1 and corners[out[0]]==1)
  if comma:ans.append('actual_singleton_comma_below19')
  if (not inc or not out)and inc+out and corners[v]>1 and all(h[i][v]+h[v][i]==1 for i in inc+out):ans.append('actual_trivial_extreme_corner_below19')
  neigh=inc+out
  if len(neigh)==1:
   q=neigh[0];stalk=h[v][q]+h[q][v]
   if corners[v]==corners[q]==1 and stalk>=2:ans.append('CP2:A-trivial-pendant-parallel-circle')
   if corners[v]==1 and stalk==1:
    other=any(h[r][q]==1 for r in range(K)if r not in (v,q))if out else any(h[q][r]==1 for r in range(K)if r not in (v,q))
    if other:ans.append('actual_singleton_pendant_fold_below19')
 if len(edges)==K-1:
  degree=[sum(i in e for e in edges)for i in range(K)]
  if any(corners[v]<=11 and all(corners[w]<=4 and (corners[w]<=2 or all(h[i][w]+h[w][i]<=2 for i in range(K)if i!=w))for w in range(K)if w!=v)for v in range(K)):
   ans.append('CP2:A-tree-small-binary-corners')
  if max(corners)<=11 and sum(c>2 for c in corners)<=1:ans.append('CP2:A-tree-one-large-corner-eleven')
  internal=[i for i in range(K)if degree[i]>1]
  if all(corners[i]<=5 for i in internal):
   good=True
   for i,j in edges:
    a,b,s=corners[i],corners[j],h[i][j]
    good &= (s<=2 or max(a,b)<=4 or a+b+s<=11 or (min(a,b)<=2 and max(a,b)<=11) or sorted((a,b))==[3,5])
   if good:ans.append('tree_edges_with_H3_zero_intersections')
  for v in range(K):
   if degree[v]==K-1 and corners[v]<=11 and all(corners[w]<=2 for w in range(K)if w!=v):ans.append('star_to_bounded_eleven_act')
 return sorted(set(ans))

def main():
 start=time.monotonic();OUT.mkdir(parents=True,exist_ok=False)
 baseline=ROOT/'converse/scope18/global_eighteen_complete_independent.json';base=json.loads(baseline.read_text());assert base['status']=='PASS_COMPLETE_GLOBAL_EXCLUSION_THROUGH_EIGHTEEN_ARROWS' and base['unrestricted_lower_bound']==19
 proof=ROOT/'acyclic/notes/nineteen_acyclic_profile_rules.tex'
 dependencies=[baseline,proof,ROOT/'code/four18_scope.py',ROOT/'code/five18_scope.py',ROOT/'sections/base_reductions.tex',ROOT/'converse/high_objects/local_lemmas.tex',ROOT/'converse/high_objects/strong_reductions.tex',ROOT/'sections/five18_scope_reductions.tex',ROOT/'sections/tree_single_large_corner.tex',ROOT/'acyclic/notes/tree_binary_small_corners.tex',ROOT/'converse/scope18/rational_pendant_reduction.tex',ROOT/'converse/scope18/trivial_extreme_corner_retract.tex',ROOT/'sections/singleton_pendant_retracts.tex',ROOT/'acyclic/notes/five_object_model32.tex',ROOT/'acyclic/sections_A7.tex']
 bindings=[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}for p in dependencies]
 (OUT/'proof_bindings.json').write_text(json.dumps({'status':'BOUND_PROVED_PREDICATES_AND_GLOBAL18_BASELINE','source':{'path':str(Path(__file__)),'sha256':sha(Path(__file__))},'dependencies':bindings},indent=2)+'\n')
 supports,total=support_data();summary=[];incidence=Counter();count=proved=raw_total=weighted_total=0;residual=[]
 with gzip.open(OUT/'all_profiles.jsonl.gz','wt',compresslevel=6) as full:
  for si,(flat,multiplicity) in enumerate(sorted(supports.items())):
   data=prepare_support(flat);positions=data['positions'];sym=data['symmetries'];rows=weight=closed=0
   expected=math.comb(N-1,len(positions)-1)
   for values in positive_compositions(N,len(positions)):
    orbit=[tuple(values[i] for i in g) for g in sym]
    if values!=min(orbit):continue
    stabilizer=sum(q==values for q in orbit);assert len(sym)%stabilizer==0
    weight+=len(sym)//stabilizer;rows+=1
    h=[[0]*K for i in range(K)]
    for (i,j),v in zip(positions,values):h[i][j]=v
    why=reasons(h,data);p=[v for row in h for v in row];count+=1;proved+=bool(why);closed+=bool(why);incidence.update(why)
    full.write(json.dumps({'hom_matrix':p,'support_index':si,'support_automorphism_orbit_weight':len(sym)//stabilizer,'proof_reasons':why},separators=(',',':'))+'\n')
    if not why:residual.append(p)
   assert weight==expected
   raw_total+=multiplicity*expected;weighted_total+=weight
   summary.append({'support_index':si,'hom_support':flat,'topological_labelings_and_opposite_supports':multiplicity,'automorphisms_and_anti_automorphisms':len(sym),'edges':len(data['edges']),'support_H1_F2':data['support_H1_F2'],'labelled_decorations':expected,'canonical_decorations':rows,'proved_profiles':closed,'residual_profiles':rows-closed,'orbit_weight_sum':weight})
   print(json.dumps({'support':si,'supports':len(supports),'canonical':count,'residual':len(residual),'seconds':time.monotonic()-start}),flush=True)
 ledger=OUT/'residual_profiles.tsv';ledger.write_text(''.join(' '.join(map(str,p))+'\n' for p in residual))
 result={'status':'COMPLETE_CARDINALITY_REDUCTION_NOT_A_COMPOSITION_EXCLUSION','objects':K,'arrows':N,'proof_bindings_sha256':sha(OUT/'proof_bindings.json'),'topologically_labeled_connected_supports':total,'support_orbits_with_opposition':len(supports),'topologically_labeled_decorations':raw_total,'support_representative_labelled_decorations':weighted_total,'canonical_profiles':count,'proved_profiles':proved,'residual_profiles':len(residual),'residual_corner_max_histogram':dict(Counter(max(p[(K+1)*i] for i in range(K)) for p in residual)),'maximum_residual_corner':max((max(p[(K+1)*i] for i in range(K)) for p in residual),default=0),'proof_reason_incidence':dict(incidence),'support_records':summary,'source_sha256':sha(Path(__file__)),'full_profile_stream_sha256':sha(OUT/'all_profiles.jsonl.gz'),'residual_ledger_sha256':sha(ledger),'seconds':time.monotonic()-start,'scope_note':'Every connected acyclic support on the declared4or5objects and every positive decoration totaling19arrows; canonical support followed by its full automorphism/anti-automorphism orbit. General proof predicates only. Numerical residual composition searches and independent profile audit remain required.'}
 assert all(sha(Path(x['path']))==x['sha256']for x in bindings)
 (OUT/'scope_summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='support_records'}),flush=True)

if __name__=='__main__':main()
