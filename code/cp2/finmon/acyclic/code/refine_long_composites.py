"""Take maximal length-three refinements of balanced CP23 short relations.
Relations are imposed only in length two and then closed under concatenation;
all length-four paths with the same monoid label are identified.  This gives
a finite five-object category with an explicit functor to the CP23 monoid.
"""
import argparse,collections,itertools,json,time
from pathlib import Path
from certify_five import build,basis
SETS=[[1,3],[1,2,11,16,17,20,21],[1,4,18,19,22],[1,6]]
PAIRS=list(itertools.combinations(range(5),2))
def construct(parts,M):
 paths={};blocks={};classes={};representatives={};labels={}
 def label(i,path):
  value=SETS[i][path[0]]
  for j,x in enumerate(path[1:],i+1):value=M[value][SETS[j][x]]
  return value
 for length in range(1,5):
  for i in range(5-length):
   j=i+length;ps=list(itertools.product(*(range(len(SETS[k])) for k in range(i,j))));paths[i,j]=ps;index={p:q for q,p in enumerate(ps)}
   if length==1:cs=[[p] for p in ps]
   elif length==2:cs=[[tuple(p) for p in block] for block in parts[i]]
   elif length==4:
    groups=collections.defaultdict(list)
    for p in ps:groups[label(i,p)].append(p)
    cs=list(groups.values())
   else:
    parent=list(range(len(ps)))
    def root(q):
     while parent[q]!=q:parent[q]=parent[parent[q]];q=parent[q]
     return q
    for cut in range(length-1):
     seen={}
     for p in ps:
      key=(p[:cut],blocks[i+cut,i+cut+2][p[cut:cut+2]],p[cut+2:]);q=root(index[p])
      if key in seen:parent[q]=root(seen[key])
      else:seen[key]=q
    groups=collections.defaultdict(list)
    for p in ps:groups[root(index[p])].append(p)
    cs=list(groups.values())
   classes[i,j]=cs;blocks[i,j]={p:q for q,c in enumerate(cs) for p in c};representatives[i,j]=[c[0] for c in cs];labels[i,j]=[label(i,c[0]) for c in cs]
   for q,c in enumerate(cs):assert all(label(i,p)==labels[i,j][q] for p in c)
 arrows=[(i,i,None) for i in range(5)];ix={};monoid_labels=[0]*5
 for i,j in PAIRS:
  for q,p in enumerate(representatives[i,j]):ix[i,j,q]=len(arrows);arrows.append((i,j,p));monoid_labels.append(labels[i,j][q])
 products=[]
 for i,j,p in arrows[5:]:
  for k,l,q in arrows[5:]:
   if j==k:products.append(ix[i,l,blocks[i,l][p+q]])
 table={'profile':[len(classes[p]) for p in PAIRS],'products':products};_,comp,ch,idx,bd,checks=build(table);rank={d:len(basis(bd[d])) for d in bd};betti=[len(ch[d])-rank.get(d,0)-rank.get(d+1,0) for d in range(5)]
 return {'table':table,'monoid_labels':monoid_labels,'betti_mod2':betti,'f_vector':[len(ch[d]) for d in range(5)],'short_partitions':parts,'path_classes':{str(p):classes[p] for p in PAIRS},'associativity_checks':checks}
def main():
 p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=500);a=p.parse_args();start=time.monotonic();M=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'))['table'];models=json.load(open('FINMON_CP2/acyclic/outputs/split_composite_top_cycle_seed0.json'))['best_models'];out=[];hist=collections.Counter()
 for k,model in enumerate(models[:a.limit]):
  r=construct(model['partitions'],M);r['source_index']=k;hist[str(r['betti_mod2'])]+=1
  if k<3 or r['betti_mod2']==[1,0,1,0,1]:
   out.append(r);print(k,r['table']['profile'],r['betti_mod2'],flush=True)
  if r['betti_mod2']==[1,0,1,0,1]:
   Path('FINMON_CP2/acyclic/outputs/five_object_cp2_candidate_'+str(k)+'.json').write_text(json.dumps(r,indent=2)+'\n')
 result={'status':'COMPLETE','tested':min(a.limit,len(models)),'betti_histogram':dict(hist),'models':out,'seconds':time.monotonic()-start};Path('FINMON_CP2/acyclic/outputs/refine_long_composites.json').write_text(json.dumps(result,indent=2)+'\n');print(dict(hist),flush=True)
if __name__=='__main__':main()
