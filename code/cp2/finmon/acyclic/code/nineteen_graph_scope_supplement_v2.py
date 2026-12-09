#!/usr/bin/env python3
"""Literal graph-block/pendant predicates on the frozen19 residual ledgers."""
from pathlib import Path
import hashlib,json,datetime,collections
B=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/scope19')
OUT=BASE/'graph_supplement_v2';OUT.mkdir(exist_ok=False)
def ref(p):
 p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def height(h,V):
 d={}
 for i in V:d[i]=max([d[j]+1 for j in V if j<i and h[j][i]]+[0])
 return max(d.values(),default=0)
def direct(h,V):
 c=lambda i:h[i][i]
 E=[(i,j)for i in V for j in V if i<j and h[i][j]]
 if all(c(i)<=2 for i in V)and height(h,V)<=3:return {'gate':'semisimple_height_three','vertices':list(V)}
 for p in V:
  D=tuple(i for i in V if i!=p);inc=[i for i in D if h[i][p]];out=[i for i in D if h[p][i]]
  if D and inc+out and(not inc or not out)and c(p)<=8 and all(c(i)<=2 for i in D)and height(h,D)<=1:
   return {'gate':'semisimple_height_one_block_eight','vertices':list(V),'corner':p,'opposite_block':list(D),'direction':'source'if not inc else'sink'}
 for p in V:
  D=tuple(i for i in V if i!=p)
  if D and c(p)<=8 and all(c(i)<=3 and h[p][i]+h[i][p]>0 for i in D)and all(not h[i][j]and not h[j][i]for i in D for j in D if i!=j):
   return {'gate':'star_eight_three_leaves','vertices':list(V),'center':p,'leaves':list(D)}
 if len(V)>=2 and len(E)==len(V)-1:
  degrees={i:sum(i in e for e in E)for i in V}
  if all(c(i)<=5 for i in V if degrees[i]>1):
   good=[]
   for i,j in E:
    a,b,s=c(i),c(j),h[i][j]
    why=[]
    if s<=2:why.append('at_most_two_cross')
    if max(a,b)<=4:why.append('both_H2_zero')
    if a+b+s<=11:why.append('total_at_most_eleven')
    if min(a,b)<=2 and max(a,b)<=11:why.append('projective_endpoint_eleven_act')
    if sorted((a,b))==[3,5]:why.append('P5_small_graph')
    if min(a,b)<=3 and max(a,b)<=8:why.append('eight_three_graph')
    if not why:break
    good.append({'edge':[i,j],'conditions':why})
   if len(good)==len(E):return {'gate':'tree_edges_with_eight_three','vertices':list(V),'edge_witnesses':good}
 for p in V:
  D=tuple(i for i in V if i!=p);neigh=[i for i in D if h[p][i]or h[i][p]]
  if len(neigh)==1 and c(p)<=11 and c(neigh[0])<=2 and all(c(i)<=2 for i in D)and height(h,D)<=3:
   return {'gate':'pendant_eleven_semisimple_deletion','vertices':list(V),'pendant':p,'neighbor':neigh[0],'deletion':list(D)}
 return None
def predicate(h):
 cache={}
 def visit(V):
  if V in cache:return cache[V]
  witness=direct(h,V)
  if witness:cache[V]={'rational_pendant_deletions':[],'final':witness};return cache[V]
  for p in V:
   D=tuple(i for i in V if i!=p);neigh=[i for i in D if h[p][i]or h[i][p]]
   if len(neigh)==1 and h[p][neigh[0]]+h[neigh[0]][p]==1 and h[neigh[0]][neigh[0]]<=4:
    next_witness=visit(D)
    if next_witness:
     cache[V]={'rational_pendant_deletions':[{'pendant':p,'neighbor':neigh[0],'retained':list(D)}]+next_witness['rational_pendant_deletions'],'final':next_witness['final']};return cache[V]
  cache[V]=None;return None
 return visit(tuple(range(len(h))))
results=[]
for k,digest in [(4,'c2059b67df1fc31079e48b889f657697887c3d827de7deeacc6ab3092faae00f'),(5,'c6cd2e3f6c9117c73588f9c5af8f3de1b781abf593dd368a9f229874d8e65f57')]:
 src=BASE/f'objects{k}_v1';ledger=src/'residual_profiles.tsv';assert ref(ledger)['sha256']==digest
 lines=ledger.read_text().splitlines(keepends=True);records=[];selected=[];remaining=[];why=collections.Counter()
 for index,line in enumerate(lines):
  p=list(map(int,line.split()));assert len(p)==k*k and sum(p)==19
  h=[p[k*i:k*i+k]for i in range(k)];w=predicate(h);records.append({'original_index':index,'selected':bool(w),'witness':w})
  if w:selected.append(index);why[w['final']['gate']]+=1
  else:remaining.append(index)
 new=OUT/f'objects{k}_residual_profiles.tsv';new.write_text(''.join(lines[i]for i in remaining))
 summary=json.loads((src/'scope_summary.json').read_text())
 result={'objects':k,'arrows':19,'previous_scope':ref(src/'scope_summary.json'),'original_ledger':ref(ledger),'original_residual_profiles':len(lines),'selected_indices':selected,'removed_profiles':len(selected),'remaining_indices':remaining,'remaining_profiles':len(remaining),'new_ledger':ref(new),'complete_canonical_profiles':summary['canonical_profiles'],'complete_proved_profiles':summary['proved_profiles']+len(selected),'gate_counts':dict(why),'remaining_max_corner':max((max(list(map(int,lines[i].split()))[(k+1)*j]for j in range(k))for i in remaining),default=0),'predicate_records':records}
 results.append(result)
proof=B/'acyclic/notes/nineteen_graph_block_reductions.tex';data={'status':'COMPLETE_LITERAL_GRAPH_BLOCK_SCOPE_SUPPLEMENT_REQUIRES_INDEPENDENT_ADOPTION','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(__file__),'proof':ref(proof),'dependencies':[ref(B/'converse/scope19/initial_reductions.tex'),ref(B/'sections/five18_scope_reductions.tex'),ref(B/'converse/scope18/affine_act_gates.tex'),ref(B/'converse/scope18/rational_pendant_reduction.tex')],'object_scopes':results,'scope':'Every new proof is a bounded rational cup-zero gate. Recursive deletions are rational equivalences; they never invoke an actual-homotopy smaller-arrow bound.'}
p=OUT/'graph_scope_supplement.json';p.write_text(json.dumps(data,indent=2)+'\n');logical=B/'acyclic/outputs/nineteen_graph_scope_supplement.json';assert not logical.exists();logical.symlink_to(p)
print(json.dumps({'receipt':ref(p),'scopes':[{j:x[j]for j in ['objects','removed_profiles','remaining_profiles','remaining_max_corner','gate_counts']}for x in results]}))
