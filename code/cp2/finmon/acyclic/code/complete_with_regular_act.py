"""Complete the five-level top-support model by the CP23 row presheaf."""
import itertools,json,time
from pathlib import Path
from certify_five import basis,transpose,nullspace,reduce,solve_columns
D=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'));T=D['table'];sigma=T;pairs=list(itertools.combinations(range(5),2))
def model(B,C,Q):
 sets=[[1,3],B,C,[1,6]];hom={(i,i+1):list(sets[i]) for i in range(4)}
 for length in range(2,5):
  for i in range(5-length):hom[i,i+length]=sorted({T[a][b] for a in hom[i,i+length-1] for b in hom[i+length-1,i+length]})
 states={4:list(Q)}
 for i in range(4):states[i]=sorted({sigma[m][q] for m in hom[i,4] for q in Q})
 # Category source labels are (source,target,monoid label); cross-sink labels are states.
 ar=[(i,i,0) for i in range(6)]+[(i,j,a) for i,j in pairs for a in hom[i,j]]+[(i,5,x) for i in range(5) for x in states[i]];ix={x:j for j,x in enumerate(ar)};n=len(ar);comp={}
 for a,(i,j,x) in enumerate(ar):
  for b,(k,l,y) in enumerate(ar):
   if j!=k:continue
   if a<6:c=b
   elif b<6:c=a
   elif l==5:c=ix[i,l,sigma[x][y]]
   else:c=ix[i,l,T[x][y]]
   comp[a,b]=c
 for a,b in comp:
  for c in range(n):
   if (b,c) in comp:assert comp[comp[a,b],c]==comp[a,comp[b,c]]
 ch={0:[(i,) for i in range(6)],1:[(a,) for a in range(6,n)]}
 for d in range(2,7):ch[d]=[w+(a,) for w in ch[d-1] for a in range(6,n) if ar[w[-1]][1]==ar[a][0]]
 idx={d:{w:j for j,w in enumerate(ws)} for d,ws in ch.items()};bd={1:[(1<<ar[a][0])^(1<<ar[a][1]) for a, in ch[1]]}
 for d in range(2,7):
  bd[d]=[]
  for w in ch[d]:
   faces=[w[1:],w[:-1]]+[w[:j-1]+(comp[w[j-1],w[j]],)+w[j+1:] for j in range(1,d)];v=0
   for f in faces:v^=1<<idx[d-1][f]
   bd[d].append(v)
 rank={j:len(basis(bd[j])) for j in bd};betti=[len(ch[j])-rank.get(j,0)-rank.get(j+1,0) for j in range(6)];result={'B':B,'C':C,'last_states':Q,'stalks':states,'arrows':n,'betti_mod2':betti,'f_vector':[len(ch[j]) for j in range(6)],'source':[a[0] for a in ar],'target':[a[1] for a in ar],'multiplication':[[comp.get((a,b),-1) for b in range(n)] for a in range(n)]}
 if betti==[1,0,1,0,1,0]:
  delta1=basis(transpose(bd[2],len(ch[1])));alpha=next(v for v in nullspace(bd[3],len(ch[2])) if reduce(v,delta1));sq=sum((((alpha>>idx[2][w[:2]])&(alpha>>idx[2][w[2:]])&1)<<j) for j,w in enumerate(ch[4]));primitive=solve_columns(transpose(bd[4],len(ch[3])),sq);result.update(alpha=hex(alpha),square=hex(sq),primitive=None if primitive is None else hex(primitive))
 return result
out=[]
for B,C in [([1,2,11,16,17,20,21],[4,18,19,22]),([2,11,16,17,20,21],[1,4,18,19,22]),([1,2,11,16,17,20,21],[1,4,18,19,22])]:
 patterns={}
 for rsize in (1,2):
  for Q in itertools.combinations(range(23),rsize):
   r=model(B,C,Q);pattern=str(r['betti_mod2']);patterns[pattern]=patterns.get(pattern,0)+1
   if r['betti_mod2']==[1,0,1,0,1,0]:out.append(r);print('CANDIDATE',Q,r['arrows'],'square nonzero',r.get('primitive','absent') is None,flush=True)
 print('MODEL',B,C,patterns,flush=True)
Path('FINMON_CP2/acyclic/outputs/complete_with_regular_act.json').write_text(json.dumps(out,indent=2)+'\n')
