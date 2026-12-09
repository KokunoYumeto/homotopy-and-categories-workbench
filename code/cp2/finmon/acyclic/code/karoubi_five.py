"""Explore five-level directed full-hom subcategories of CP23's Karoubi envelope."""
import hashlib,itertools,json,sys,time
from pathlib import Path
from certify_five import build,basis,certify
start=time.monotonic();source=Path(sys.argv[1]);D=json.loads(source.read_text());T=D['table'];m=len(T)
idempotents=[a for a in range(m) if T[a][a]==a]
H={(a,b):sorted({T[T[b][s]][a] for s in range(m)}) for a in idempotents for b in idempotents}
reps=[];classes=[]
for a in idempotents:
 for c in classes:
  b=c[0]
  if any(T[v][u]==a and T[u][v]==b for u in H[a,b] for v in H[b,a]):c.append(a);break
 else:classes.append([a]);reps.append(a)
print('idempotent isomorphism classes',classes,flush=True)
out=Path('FINMON_CP2/acyclic/outputs/karoubi_five.jsonl').open('w');count=0;patterns={};candidates=[]
for es in itertools.product(reps,repeat=5):
 if any(len(H[es[i],es[i+1]])<2 for i in range(4)):continue
 hom={(i,j):H[es[i],es[j]] for i in range(5) for j in range(i+1,5)}
 f=[5]+[sum(__import__('math').prod(len(hom[a,b]) for a,b in zip(v,v[1:])) for v in itertools.combinations(range(5),d+1)) for d in range(1,5)]
 if sum((-1)**i*x for i,x in enumerate(f))!=3:continue
 arrows=[(i,i,es[i]) for i in range(5)]+[(i,j,a) for (i,j),hs in hom.items() for a in hs];ai={x:i for i,x in enumerate(arrows)}
 products=[ai[(i,l,T[b][a])] for i,j,a in arrows[5:] for k,l,b in arrows[5:] if j==k]
 data={'profile':[len(x) for x in hom.values()],'products':products}
 _,_,chains,_,d,_=build(data);ranks={j:len(basis(d[j])) for j in range(1,5)}
 betti=[len(chains[0])-ranks[1]]+[len(chains[j])-ranks[j]-ranks.get(j+1,0) for j in range(1,5)]
 patterns[str(betti)]=patterns.get(str(betti),0)+1
 result={'idempotents':es,'arrows':len(arrows),'betti_mod2':betti,'table':data}
 if betti==[1,0,1,0,1]:
  result['certificate']=certify(data)
  if result['certificate']['primitive'] is None:candidates.append(result);print('CANDIDATE',es,len(arrows),flush=True)
 out.write(json.dumps(result,separators=(',',':'))+'\n');count+=1
out.close()
summary={'status':'COMPLETE','input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'idempotent_classes':classes,'euler3_tables_checked':count,'betti_patterns':patterns,'nonzero_square_candidates':len(candidates),'seconds':time.monotonic()-start}
Path('FINMON_CP2/acyclic/outputs/karoubi_five_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
