"""Four directed Karoubi levels of the CP22 corner plus its 3-state sink."""
import hashlib,itertools,json,sys,time
from pathlib import Path
from certify_five import build,basis,certify
source=Path(sys.argv[1]);D=json.loads(source.read_text());T=D['table'];actors=D['actors'];P=[0]+list(range(1,6))+list(range(11,23));assert len(P)==18
# M=P^op, so comp[a followed by b] is product b*a in M = a*b in N.
prod=lambda a,b:T[b][a]
ids=[a for a in P if prod(a,a)==a]
H={(a,b):sorted({prod(prod(b,s),a) for s in P}) for a in ids for b in ids}
classes=[]
for a in ids:
 for c in classes:
  b=c[0]
  if any(prod(v,u)==a and prod(u,v)==b for u in H[a,b] for v in H[b,a]):c.append(a);break
 else:classes.append([a])
reps=[c[0] for c in classes];fixed={e:[s for s in range(3) if actors[e][0][s]==s] for e in reps}
print('idempotent classes',classes,'fixed',fixed,flush=True)
counts={};retained=[];out=Path('FINMON_CP2/acyclic/outputs/act_cone_five.jsonl').open('w')
for es in itertools.product(reps,repeat=4):
 hom={(i,j):(H[es[i],es[j]] if j<4 else fixed[es[i]]) for i in range(5) for j in range(i+1,5)}
 if any(len(hom[i,i+1])<2 for i in range(4)):continue
 f=[5]+[sum(__import__('math').prod(len(hom[a,b]) for a,b in zip(v,v[1:])) for v in itertools.combinations(range(5),d+1)) for d in range(1,5)]
 if sum((-1)**i*x for i,x in enumerate(f))!=3:continue
 arrows=[(i,i,es[i] if i<4 else 0) for i in range(5)]+[(i,j,a) for (i,j),hs in hom.items() for a in hs];ai={x:i for i,x in enumerate(arrows)}
 products=[ai[(i,l,prod(b,a) if l<4 else actors[a][0][b])] for i,j,a in arrows[5:] for k,l,b in arrows[5:] if j==k]
 data={'profile':[len(x) for x in hom.values()],'products':products}
 _,_,chains,_,d,_=build(data);r={j:len(basis(d[j])) for j in range(1,5)};betti=[5-r[1]]+[len(chains[j])-r[j]-r.get(j+1,0) for j in range(1,5)]
 counts[str(betti)]=counts.get(str(betti),0)+1;result={'idempotents':es,'arrows':len(arrows),'betti_mod2':betti,'table':data}
 if betti==[1,0,1,0,1]:
  result['certificate']=certify(data)
  if result['certificate']['primitive'] is None:retained.append(result);print('CANDIDATE',es,len(arrows),flush=True)
 out.write(json.dumps(result,separators=(',',':'))+'\n')
out.close();summary={'status':'COMPLETE','input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'idempotent_classes':classes,'betti_patterns':counts,'nonzero_square_candidates':len(retained)}
Path('FINMON_CP2/acyclic/outputs/act_cone_five_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
