"""Refine short composite arrows while preserving the CP23 integral top cycle.

Each new arrow retains its monoid label.  Long composites use that label, so
associativity is automatic and independently rechecked on constructed tables.
Balanced partitions keep every separate face of the known integral cycle zero.
"""
import argparse,collections,functools,itertools,json,random,time
from pathlib import Path
from certify_five import build,basis
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--samples',type=int,default=10000);ap.add_argument('--seed',type=int,default=0);args=ap.parse_args();rng=random.Random(args.seed);start=time.monotonic()
 data=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'));M=data['table'];sets=[[1,3],[1,2,11,16,17,20,21],[1,4,18,19,22],[1,6]]
 Z=collections.Counter()
 for lead,w,c in data['bar_comparison'][4][0]:Z[tuple(w)]+=c
 A,B,C,D=sets;W=[[Z[A[0],b,c,D[0]] for c in C] for b in B]
 pairs=list(itertools.combinations(range(5),2));hom={(i,i+1):sets[i] for i in range(4)}
 for length in range(2,5):
  for i in range(5-length):hom[i,i+length]=sorted({M[a][b] for a in hom[i,i+length-1] for b in hom[i+length-1,i+length]})
 systems=[]
 for level in range(3):
  X,Y=sets[level:level+2];paths=list(itertools.product(range(len(X)),range(len(Y))));groups=collections.defaultdict(list)
  for p,(x,y) in enumerate(paths):groups[M[X[x]][Y[y]]].append(p)
  weights=[]
  for x,y in paths:
   if level==0:vec=tuple((1 if x==0 else -1)*v for v in W[y])
   elif level==1:vec=(W[x][y],)
   else:vec=tuple((1 if y==0 else -1)*W[b][x] for b in range(len(B)))
   weights.append(vec)
  components=[]
  for label,ids in groups.items():
   balanced=[]
   for mask in range(1,1<<len(ids)):
    if all(sum(weights[ids[j]][q] for j in range(len(ids)) if mask>>j&1)==0 for q in range(len(weights[0]))):balanced.append(mask)
   @functools.lru_cache(None)
   def best(mask,balanced=tuple(balanced)):
    if not mask:return 0
    bit=mask&-mask;return max(1+best(mask^block) for block in balanced if block&bit and block&mask==block)
   # Bind a separate recursive function to avoid closure rebinding across groups.
   def make_best(balanced):
    @functools.lru_cache(None)
    def f(mask):
     if not mask:return 0
     bit=mask&-mask;return max(1+f(mask^block) for block in balanced if block&bit and block&mask==block)
    return f
   best=make_best(tuple(balanced));full=(1<<len(ids))-1;best(full);components.append((label,ids,balanced,best))
  systems.append((paths,components))
 def partition(system):
  paths,components=system;mapping=[-1]*len(paths);labels=[];blocks=[]
  for label,ids,balanced,best in components:
   mask=(1<<len(ids))-1
   while mask:
    bit=mask&-mask;possible=[block for block in balanced if block&bit and block&mask==block and 1+best(mask^block)==best(mask)];block=rng.choice(possible);ix=len(labels);labels.append(label);members=[]
    for j in range(len(ids)):
     if block>>j&1:mapping[ids[j]]=ix;members.append(paths[ids[j]])
    blocks.append(members);mask^=block
  return mapping,labels,blocks
 def h4(parts):
  u,v,w=[p[0] for p in parts];P,Q,R=[len(p[1]) for p in parts];aa,bb,cc,dd=map(len,sets)
  o1=bb*cc*dd;o2=o1+P*cc*dd;o3=o2+aa*Q*dd;o4=o3+aa*bb*R;columns=[]
  for a,b,c,d in itertools.product(range(aa),range(bb),range(cc),range(dd)):
   columns.append((1<<((b*cc+c)*dd+d))^(1<<(o1+(u[a*bb+b]*cc+c)*dd+d))^(1<<(o2+(a*Q+v[b*cc+c])*dd+d))^(1<<(o3+(a*bb+b)*R+w[c*dd+d]))^(1<<(o4+(a*bb+b)*cc+c)))
  return aa*bb*cc*dd-len(basis(columns))
 def category(parts):
  arrows=[(i,i,0,0) for i in range(5)];maps={};lookup={}
  for i,j in pairs:
   labels=parts[i][1] if j==i+2 else hom[i,j]
   maps[i,j]=[]
   for q,m in enumerate(labels):maps[i,j].append(len(arrows));lookup[i,j,m,q if j==i+2 else 0]=len(arrows);arrows.append((i,j,m,q if j==i+2 else 0))
  products=[]
  for a,(i,j,m,q) in enumerate(arrows[5:],5):
   for b,(k,l,n,r) in enumerate(arrows[5:],5):
    if j!=k:continue
    if l==i+2:
     x=sets[i].index(m);y=sets[i+1].index(n);target=maps[i,l][parts[i][0][x*len(sets[i+1])+y]]
    else:target=lookup[i,l,M[m][n],0]
    products.append(target)
  table={'profile':[len(maps[p]) for p in pairs],'products':products};_,comp,ch,ix,bd,checks=build(table);rank={d:len(basis(bd[d])) for d in bd};betti=[len(ch[d])-rank.get(d,0)-rank.get(d+1,0) for d in range(5)]
  # Pull back the verified monoid cocycle and evaluate its square on the retained
  # literal integral top chain, which is unchanged on the four adjacent levels.
  value=sum(coef*data['cocycle'][w[0]][w[1]]*data['cocycle'][w[2]][w[3]] for w,coef in Z.items())
  return {'table':table,'monoid_labels':[x[2] for x in arrows],'betti_mod2':betti,'f_vector':[len(ch[d]) for d in range(5)],'pullback_square_on_top_cycle':value,'partitions':[p[2] for p in parts],'associativity_checks':checks}
 hist=collections.Counter();seen=set();bestvalue=1000;bestmodels=[];candidates=[]
 for iteration in range(args.samples):
  parts=[partition(system) for system in systems];key=tuple(tuple(p[0]) for p in parts)
  if key in seen:continue
  seen.add(key);value=h4(parts);hist[value]+=1
  if value<bestvalue or value==1:
   r=category(parts);r['iteration']=iteration;bestmodels.append(r);bestvalue=min(bestvalue,value);print('BEST',iteration,'H4',value,'profile',r['table']['profile'],'betti',r['betti_mod2'],'square',r['pullback_square_on_top_cycle'],flush=True)
   if r['betti_mod2']==[1,0,1,0,1]:candidates.append(r)
 result={'status':'COMPLETE','attempted_samples':args.samples,'distinct_partitions':len(seen),'seed':args.seed,'H4_histogram':dict(hist),'best_models':bestmodels,'candidates':candidates,'seconds':time.monotonic()-start}
 out=Path('FINMON_CP2/acyclic/outputs/split_composite_top_cycle_seed'+str(args.seed)+'.json');out.write_text(json.dumps(result,indent=2)+'\n');print('SUMMARY',len(seen),dict(hist),'candidates',len(candidates),flush=True)
if __name__=='__main__':main()
