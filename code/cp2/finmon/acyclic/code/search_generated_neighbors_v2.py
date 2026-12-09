"""Construction-only local search of five-level categories labelled by CP23.
Endpoint adjacent sets have two elements. The exact reduced fourth-boundary
kernel test first detects a nonzero pulled-back square over F2. Surviving
seeds are reconstructed and tested in all degrees before any model claim.
This program makes no exhaustive minimum assertion.
"""
import argparse,collections,itertools,json,random,time
from pathlib import Path
from certify_five import build,basis
from refine_longest_hom import refine
PAIRS=list(itertools.combinations(range(5),2))
def top(S,M,alpha):
 A,B,C,D=S;P=[[M[a][b] for b in B] for a in A];Q=[[M[b][c] for c in C] for b in B];R=[[M[c][d] for d in D] for c in C]
 p=[(alpha[A[0]][b]-alpha[A[1]][b])&1 for b in B];q=[(alpha[c][D[0]]-alpha[c][D[1]])&1 for c in C]
 if not any(p) or not any(q):return None
 rows={};cols=[];squares=[]
 for bi,b in enumerate(B):
  for ci,c in enumerate(C):
   z=0
   for ai in range(2):
    for di in range(2):
     for face in ((0,P[ai][bi],ci,di),(1,ai,Q[bi][ci],di),(2,ai,bi,R[ci][di])):
      ix=rows.setdefault(face,len(rows));z^=1<<ix
   cols.append(z);squares.append(p[bi]*q[ci])
 rank=len(basis(cols));aug=len(basis([x|(y<<len(rows)) for x,y in zip(cols,squares)]))
 return len(B)*len(C)-rank if aug>rank else None
def category(S,M):
 hom={(i,i+1):list(S[i]) for i in range(4)}
 for length in range(2,5):
  for i in range(5-length):hom[i,i+length]=sorted({M[a][b] for a in hom[i,i+length-1] for b in hom[i+length-1,i+length]})
 ar=[(i,i,0) for i in range(5)]+[(i,j,a) for i,j in PAIRS for a in hom[i,j]];ix={a:i for i,a in enumerate(ar)}
 table={'profile':[len(hom[p]) for p in PAIRS],'products':[ix[i,l,M[a][b]] for i,j,a in ar[5:] for k,l,b in ar[5:] if j==k]}
 _,comp,ch,idx,bd,checks=build(table);r={d:len(basis(bd[d])) for d in bd};betti=[len(ch[d])-r.get(d,0)-r.get(d+1,0) for d in range(5)]
 return {'adjacent_sets':S,'table':table,'monoid_labels':[a[2] for a in ar],'betti_mod2':betti,'f_vector':[len(ch[d]) for d in range(5)],'associativity_checks':checks,'arrows':len(ar)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=30000);p.add_argument('--seed',type=int,default=0);p.add_argument('--output',default='FINMON_CP2/acyclic/outputs/generated_neighbors_seed0');a=p.parse_args();rng=random.Random(a.seed);data=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'));M=data['table'];alpha=data['cocycle'];base=((1,3),(1,2,11,16,17,20,21),(4,18,19,22),(1,6));pool=[(42,base)];seen={};hist=collections.Counter();best=1000;started=time.monotonic();passing=0;interesting=[];out=Path(a.output+'.records.jsonl').open('w')
 for trial in range(a.samples):
  if trial==0:S=base
  else:
   # Keep a population of good but not necessarily identical seeds.
   parent=rng.choice(pool[:max(1,min(len(pool),40))])[1] if trial%4 else rng.choice(pool)[1];S=[list(x) for x in parent];level=rng.choices(range(4),weights=[1,3,3,1])[0];x=S[level];kind=rng.randrange(10)
   if level in (1,2) and kind==0 and len(x)>2:x.pop(rng.randrange(len(x)))
   elif level in (1,2) and kind==1 and len(x)<8:
    choices=[i for i in range(23) if i not in x];x.append(rng.choice(choices))
   else:
    at=rng.randrange(len(x));choices=[i for i in range(23) if i not in x];x[at]=rng.choice(choices)
   S=tuple(tuple(sorted(x)) for x in S)
  if S in seen:continue
  seen[S]=None;b4=top(S,M,alpha)
  if b4 is None:hist['pulled_square_zero']+=1;continue
  r=category(S,M);assert r['betti_mod2'][4]==b4;hist[str(r['betti_mod2'])]+=1
  if r['betti_mod2'][1]!=0:continue
  if r['betti_mod2'][2]>1:
   improved=refine(r)
   if improved is not None:r=improved
   else:
    explore=r['arrows']+b4-1+2*r['betti_mod2'][3]+2*(r['betti_mod2'][2]-1)
    if explore<=best+8:pool.append((explore,S));pool.sort(key=lambda x:x[0]);pool=pool[:300]
    continue
  passing+=1;score=r['arrows']+b4-1+2*r['betti_mod2'][3];r.update(score=score,trial=trial);seen[S]=score;out.write(json.dumps(r,separators=(',',':'))+'\n')
  if r['betti_mod2']==[1,0,1,0,1] and score<=39:
   Path(a.output+'.candidate_'+str(r['arrows'])+'_'+str(trial)+'.json').write_text(json.dumps(r,indent=2)+'\n')
  if score<best:
   best=score;interesting.append(r);Path(a.output+'.best.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'new_best_score':score,'arrows':r['arrows'],'betti':r['betti_mod2'],'sets':S,'trial':trial}),flush=True)
  if score<=best+8:
   pool.append((score,S));pool.sort(key=lambda x:x[0]);pool=pool[:300]
  if trial%1000==0:out.flush();print(json.dumps({'trial':trial,'distinct':len(seen),'passing':passing,'pool':len(pool),'best':best,'seconds':time.monotonic()-started}),flush=True)
 out.close();result={'status':'COMPLETE_CONSTRUCTION_SEARCH_ONLY','seed':a.seed,'requested_trials':a.samples,'distinct_seeds_tested':len(seen),'passing_H1_H2_and_nonzero_pulled_square':passing,'best_score':best,'histogram':dict(hist),'best_records':interesting,'seconds':time.monotonic()-started};Path(a.output+'.summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
