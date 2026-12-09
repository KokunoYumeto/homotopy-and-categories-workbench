"""Exhaust all adjacent-subset categories inside the explicit CP23 top support."""
import itertools,json,time
from pathlib import Path
from certify_five import build,basis,transpose,solve_columns,nullspace,reduce
D=json.loads(Path('FINMON_CP2/monoid/certificates/cp23_literal.json').read_text());T=D['table'];U=D['cocycle'];A=[1,3];Dlast=[1,6];Bpool=[1,2,11,16,17,20,21];Cpool=[1,4,18,19,22];pairs=list(itertools.combinations(range(5),2))
def subsets(S):
 for size in range(2,len(S)+1):yield from itertools.combinations(S,size)
start=time.monotonic();count=0;patterns={};candidates=[];best=None;out=Path('FINMON_CP2/acyclic/outputs/top_support_all_squares.jsonl').open('w')
for B in subsets(Bpool):
 for C in subsets(Cpool):
  sets=[A,B,C,Dlast];hom={(i,i+1):list(sets[i]) for i in range(4)}
  for length in range(2,5):
   for i in range(5-length):hom[i,i+length]=sorted({T[a][b] for a in hom[i,i+length-1] for b in hom[i+length-1,i+length]})
  ar=[(i,i,0) for i in range(5)]+[(i,j,a) for i,j in pairs for a in hom[i,j]];index={a:i for i,a in enumerate(ar)};prods=[index[i,l,T[a][b]] for i,j,a in ar[5:] for k,l,b in ar[5:] if j==k]
  data={'profile':[len(hom[p]) for p in pairs],'products':prods};_,_,ch,ix,d,_=build(data);rank={j:len(basis(d[j])) for j in d};betti=[len(ch[j])-rank.get(j,0)-rank.get(j+1,0) for j in range(5)];patterns[str(betti)]=patterns.get(str(betti),0)+1;count+=1
  if betti[1]!=0 or betti[3]!=0 or betti[4]!=1 or betti[2]==0:continue
  cob=basis(transpose(d[2],len(ch[1])));classes=[]
  for x in nullspace(d[3],len(ch[2])):
   if reduce(x,cob):classes.append(x);cob=basis(list(cob.values())+[x])
  nonzero=[]
  for alpha in classes:
   sq=sum((((alpha>>ix[2][w[:2]])&(alpha>>ix[2][w[2:]])&1)<<j) for j,w in enumerate(ch[4]));primitive=solve_columns(transpose(d[4],len(ch[3])),sq)
   if primitive is None:nonzero.append(hex(alpha))
  rec={'B':B,'C':C,'arrows':len(ar),'betti_mod2':betti,'nonzero_square_classes':nonzero,'table':data};out.write(json.dumps(rec,separators=(',',':'))+'\n')
  if nonzero:
   print('NONZERO SQUARE',len(ar),betti,B,C,flush=True)
   if betti[2]==1:candidates.append(rec)
out.close();summary={'status':'COMPLETE','scope':'All B subsets of seven-element pool and C subsets of five-element pool, each size>=2, endpoints fixed','tables':count,'betti_patterns':patterns,'cp2_candidates':len(candidates),'seconds':time.monotonic()-start};Path('FINMON_CP2/acyclic/outputs/top_support_all_squares_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
