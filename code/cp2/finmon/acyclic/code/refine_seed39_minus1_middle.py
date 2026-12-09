"""Preserve the seed39_minus1 primitive cycle while refining only middle composites."""
import argparse,collections,itertools,json,random,time
from pathlib import Path
import coarsen_balanced_partitions as core
import refine_long_composites as longcore
def main():
 p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=300);p.add_argument('--seed',type=int,default=0);a=p.parse_args();rng=random.Random(a.seed);start=time.monotonic();seed=json.load(open('FINMON_CP2/acyclic/outputs/seed39_minus1_primitive_cycle.json'));M=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'))['table'];core.S=seed['adjacent_sets'];longcore.SETS=core.S;S=core.S;W=seed['W'];original=[]
 for level in range(3):
  group=collections.defaultdict(list)
  for x,y in itertools.product(range(len(S[level])),range(len(S[level+1]))):group[M[S[level][x]][S[level+1][y]]].append([x,y])
  original.append(list(group.values()))
 hist=collections.Counter();seen=set();best=[];minsize=1000;candidate_count=0
 for trial in range(a.samples):
  middle=[]
  for block in original[1]:
   plus=[v for v in block if W[v[0]][v[1]]==1];minus=[v for v in block if W[v[0]][v[1]]==-1];zero=[v for v in block if not W[v[0]][v[1]]];assert len(plus)==len(minus) and len(plus)+len(minus)+len(zero)==len(block);rng.shuffle(minus);middle.extend([[x,y] for x,y in zip(plus,minus)]);middle.extend([[z] for z in zero])
  parts=[original[0],middle,original[2]]
  if core.h4(parts)!=1:hist['initial H4 '+str(core.h4(parts))]+=1;continue
  changed=True
  while changed:
   changed=False;labels=[M[S[1][b[0][0]]][S[2][b[0][1]]] for b in parts[1]];merges=[(i,j) for i,j in itertools.combinations(range(len(parts[1])),2) if labels[i]==labels[j]];rng.shuffle(merges)
   for i,j in merges:
    blocks=[b for q,b in enumerate(parts[1]) if q!=j];blocks[i]=parts[1][i]+parts[1][j];q=[parts[0],blocks,parts[2]]
    if core.h4(q)==1:parts=q;changed=True;break
  key=tuple(sorted(tuple(sorted(tuple(p) for p in b)) for b in parts[1]))
  if key in seen:continue
  seen.add(key);r=core.category(parts,M)
  if r['betti_mod2']==[1,0,1,1,1]:r=longcore.construct(parts,M)
  r['preserved_four_cycle']=seed['four_cycle'];r['cycle_source']='seed39_minus1_primitive_cycle.json';r['trial']=trial;hist[str(r['betti_mod2'])]+=1;n=5+sum(r['table']['profile'])
  if n<minsize:minsize=n;best.append(r);print('BEST',trial,n,r['table']['profile'],r['betti_mod2'],flush=True)
  if r['betti_mod2']==[1,0,1,0,1]:
   candidate_count+=1
   if candidate_count<=3:Path('FINMON_CP2/acyclic/outputs/five_object_cp2_seed39_minus1_candidate_'+str(candidate_count)+'.json').write_text(json.dumps(r,indent=2)+'\n')
 result={'status':'COMPLETE','samples':a.samples,'seed':a.seed,'distinct':len(seen),'histogram':dict(hist),'candidate_count':candidate_count,'best_models':best,'seconds':time.monotonic()-start};Path('FINMON_CP2/acyclic/outputs/refine_seed39_minus1_middle.json').write_text(json.dumps(result,indent=2)+'\n');print(dict(hist),flush=True)
if __name__=='__main__':main()
