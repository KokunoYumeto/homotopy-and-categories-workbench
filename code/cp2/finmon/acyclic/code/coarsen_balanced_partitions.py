"""Coarsen balanced two-step relations while preserving exactly one top cycle."""
import argparse,collections,itertools,json,random,time
from pathlib import Path
from certify_five import build,basis
from refine_long_composites import construct as maximal_long
S=[[1,3],[1,2,11,16,17,20,21],[1,4,18,19,22],[1,6]];PAIRS=list(itertools.combinations(range(5),2))
def maps(parts):return [{tuple(p):i for i,b in enumerate(P) for p in b} for P in parts]
def h4(parts):
 U,V,W=maps(parts);P,Q,R=map(len,parts);A,B,C,D=map(len,S);o1=B*C*D;o2=o1+P*C*D;o3=o2+A*Q*D;o4=o3+A*B*R;columns=[]
 for a,b,c,d in itertools.product(range(A),range(B),range(C),range(D)):
  columns.append((1<<((b*C+c)*D+d))^(1<<(o1+(U[a,b]*C+c)*D+d))^(1<<(o2+(a*Q+V[b,c])*D+d))^(1<<(o3+(a*B+b)*R+W[c,d]))^(1<<(o4+(a*B+b)*C+c)))
 return A*B*C*D-len(basis(columns))
def category(parts,M):
 H={(i,i+1):S[i] for i in range(4)}
 for length in range(2,5):
  for i in range(5-length):H[i,i+length]=sorted({M[a][b] for a in H[i,i+length-1] for b in H[i+length-1,i+length]})
 shortmaps=maps(parts);arrows=[(i,i,0) for i in range(5)];ix={};shortix={}
 for i,j in PAIRS:
  labels=[M[S[i][block[0][0]]][S[i+1][block[0][1]]] for block in parts[i]] if j==i+2 else H[i,j]
  for q,m in enumerate(labels):
   if j==i+2:shortix[i,q]=len(arrows)
   else:ix[i,j,m]=len(arrows)
   arrows.append((i,j,m))
 products=[]
 for i,j,m in arrows[5:]:
  for k,l,n in arrows[5:]:
   if j!=k:continue
   products.append(shortix[i,shortmaps[i][S[i].index(m),S[i+1].index(n)]] if l==i+2 else ix[i,l,M[m][n]])
 table={'profile':[len(parts[i]) if j==i+2 else len(H[i,j]) for i,j in PAIRS],'products':products};_,comp,ch,idx,bd,checks=build(table);ranks={d:len(basis(bd[d])) for d in bd};betti=[len(ch[d])-ranks.get(d,0)-ranks.get(d+1,0) for d in range(5)]
 return {'table':table,'monoid_labels':[m for i,j,m in arrows],'betti_mod2':betti,'short_partitions':parts,'associativity_checks':checks,'f_vector':[len(ch[d]) for d in range(5)]}
def main():
 p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=1000);p.add_argument('--seed',type=int,default=0);a=p.parse_args();rng=random.Random(a.seed);start=time.monotonic();M=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'))['table'];models=json.load(open('FINMON_CP2/acyclic/outputs/split_composite_top_cycle_seed0.json'))['best_models'];hist=collections.Counter();best=10000;records=[];seen=set();candidates=[]
 original=[]
 for i in range(3):
  groups=collections.defaultdict(list)
  for x,y in itertools.product(range(len(S[i])),range(len(S[i+1]))):groups[M[S[i][x]][S[i+1][y]]].append([x,y])
  original.append(list(groups.values()))
 print('original H4',h4(original),'middle-only refined',h4([original[0],models[0]['partitions'][1],original[2]]),flush=True)
 for sample in range(a.samples):
  parts=[[list(block) for block in P] for P in rng.choice(models)['partitions']]
  changed=True
  while changed:
   changed=False;merges=[]
   for level,P in enumerate(parts):
    labels=[M[S[level][b[0][0]]][S[level+1][b[0][1]]] for b in P]
    for i,j in itertools.combinations(range(len(P)),2):
     if labels[i]==labels[j]:merges.append((level,i,j))
   rng.shuffle(merges)
   # Alternate unbiased order and a preference for restoring outside composites.
   if sample%2:merges.sort(key=lambda z:z[0]==1)
   for level,i,j in merges:
    trial=[list(P) for P in parts];trial[level]=[b for q,b in enumerate(parts[level]) if q!=j];trial[level][i]=parts[level][i]+parts[level][j]
    if h4(trial)==1:parts=trial;changed=True;break
  key=tuple(tuple(sorted(tuple(sorted(tuple(x) for x in b)) for b in P)) for P in parts)
  if key in seen:continue
  seen.add(key);r=category(parts,M);r['sample']=sample;hist[str(r['betti_mod2'])]+=1;score=r['betti_mod2'][2]+r['betti_mod2'][3]
  if score<best or r['betti_mod2']==[1,0,1,0,1]:
   best=min(best,score);records.append(r);print('BEST',sample,r['table']['profile'],r['betti_mod2'],flush=True)
  if r['betti_mod2']==[1,0,1,0,1]:
   candidates.append(r);Path('FINMON_CP2/acyclic/outputs/five_object_cp2_coarsened_candidate_'+str(a.seed)+'_'+str(sample)+'.json').write_text(json.dumps(r,indent=2)+'\n')
  if score<=5 and score>1:
   q=maximal_long(parts,M);q['sample']=sample;q['maximal_long']=True;hist['maximal '+str(q['betti_mod2'])]+=1
   if q['betti_mod2']==[1,0,1,0,1]:candidates.append(q);Path('FINMON_CP2/acyclic/outputs/five_object_cp2_long_candidate_'+str(a.seed)+'_'+str(sample)+'.json').write_text(json.dumps(q,indent=2)+'\n');print('LONG CANDIDATE',sample,q['table']['profile'],flush=True)
 result={'status':'COMPLETE','samples':a.samples,'seed':a.seed,'distinct_coarsenings':len(seen),'histogram':dict(hist),'best_models':records,'candidates':candidates,'seconds':time.monotonic()-start};Path('FINMON_CP2/acyclic/outputs/coarsen_balanced_seed'+str(a.seed)+'.json').write_text(json.dumps(result,indent=2)+'\n');print(dict(hist),flush=True)
if __name__=='__main__':main()
