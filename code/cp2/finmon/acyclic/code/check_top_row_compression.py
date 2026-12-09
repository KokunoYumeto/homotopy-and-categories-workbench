"""Independent full-vs-reduced fourth-boundary verification; no search imports."""
import argparse,collections,gzip,hashlib,itertools,json,random,time
from pathlib import Path
PAIRS=list(itertools.combinations(range(5),2))
def rank(vs):
 piv={}
 for x in vs:
  while x:
   j=x.bit_length()-1
   if j in piv:x^=piv[j]
   else:piv[j]=x;break
 return len(piv)
def matrices(h,u,v,w):
 A,B,C,D=h[0],h[4],h[7],h[9];U,V,W=h[1],h[5],h[8]
 offsets=[0,B*C*D];offsets.append(offsets[-1]+U*C*D);offsets.append(offsets[-1]+A*V*D);offsets.append(offsets[-1]+A*B*W)
 full=[]
 for a,b,c,d in itertools.product(range(A),range(B),range(C),range(D)):
  faces=[(b*C+c)*D+d,offsets[1]+(u[a*B+b]*C+c)*D+d,offsets[2]+(a*V+v[b*C+c])*D+d,offsets[3]+(a*B+b)*W+w[c*D+d],offsets[4]+(a*B+b)*C+c]
  z=0
  for f in faces:z^=1<<f
  full.append(z)
 internal=offsets[4]-offsets[1];mask=(1<<internal)-1;reduced=[]
 for a,b,c,d in itertools.product(range(1,A),range(B),range(C),range(1,D)):
  z=0
  for aa,dd in itertools.product((0,a),(0,d)):z^=full[((aa*B+b)*C+c)*D+dd]
  assert z&((1<<offsets[1])-1)==0 and z>>offsets[4]==0
  reduced.append((z>>offsets[1])&mask)
 bf=A*B*C*D-rank(full);br=(A-1)*B*C*(D-1)-rank(reduced);assert bf==br,(h,u,v,w,bf,br)
 return bf

def extract(r):
 h=tuple(r['profile']);ends=[(i,i) for i in range(5)];hom={}
 for p,z in zip(PAIRS,h):hom[p]=list(range(len(ends),len(ends)+z));ends.extend([p]*z)
 T={};it=iter(r['products'])
 for a in range(5,len(ends)):
  for b in range(5,len(ends)):
   if ends[a][1]==ends[b][0]:T[a,b]=next(it)
 result=[]
 for j in range(3):
  offset=hom[j,j+2][0];result.append(tuple(T[a,b]-offset for a in hom[j,j+1] for b in hom[j+1,j+2]))
 return h,*result

def main():
 p=argparse.ArgumentParser();p.add_argument('tables');p.add_argument('profiles');p.add_argument('output');p.add_argument('--random-per-profile',type=int,default=100);a=p.parse_args();start=time.monotonic();seen=set();records=0;hist=collections.Counter()
 with gzip.open(a.tables,'rt') as f:
  for line in f:
   records+=1;key=extract(json.loads(line))
   if key in seen:continue
   seen.add(key);b=matrices(*key);assert b==1;hist[b]+=1
 profiles=[r['profile'] for r in map(json.loads,Path(a.profiles).read_text().splitlines()) if not any(r[k] for k in ('four_double_skip','binary_act_skip','short_composite_skip','long_composite_skip','two_double_graph_skip'))];rng=random.Random(7301);random_hist=collections.Counter()
 for h in profiles:
  for j in range(a.random_per_profile):
   u=[rng.randrange(h[1]) for _ in range(h[0]*h[4])];v=[rng.randrange(h[5]) for _ in range(h[4]*h[7])];w=[rng.randrange(h[8]) for _ in range(h[7]*h[9])];random_hist[matrices(h,u,v,w)]+=1
 out={'status':'PASS','literal_records':records,'distinct_literal_adjacent_maps':len(seen),'literal_H4_histogram':dict(hist),'residual_profiles':len(profiles),'random_seed':7301,'random_maps_checked':a.random_per_profile*len(profiles),'random_H4_histogram':dict(random_hist),'comparison':'Full fourth boundary versus exterior-kernel restriction with all identically zero outer rows removed','seconds':time.monotonic()-start};Path(a.output).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
