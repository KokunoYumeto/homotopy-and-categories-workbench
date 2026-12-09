"""Independent full five-object hom-profile enumeration and proved gates."""
import argparse, itertools, json, math
from pathlib import Path
PAIRS=list(itertools.combinations(range(5),2))
def compositions(total,lower):
 if len(lower)==1:
  if total>=lower[0]:yield (total,)
  return
 for a in range(lower[0],total-sum(lower[1:])+1):
  for tail in compositions(total-a,lower[1:]):yield (a,)+tail
def fvector(h):
 d=dict(zip(PAIRS,h));return [5]+[sum(math.prod(d[a,b] for a,b in zip(v,v[1:])) for v in itertools.combinations(range(5),j+1)) for j in range(1,5)]
def flags(h):
 return {'four_double_skip':all(h[j]==2 for j in (0,4,7,9)),
  'short_composite_skip':min(h[j] for j in (1,5,8))==1,
  'long_composite_skip':sum(h[j]>=2 for j in (2,3,6))<2,
  'two_double_graph_skip':h[0]==h[4]==2 and (h[7]<4 or h[5]<4) or h[7]==h[9]==2 and (h[4]<4 or h[5]<4)}
def profiles(n):
 return {h:fvector(h) for h in compositions(n-5,[2 if j==i+1 else 1 for i,j in PAIRS]) if sum((-1)**d*f for d,f in enumerate(fvector(h)))==3}
def main():
 p=argparse.ArgumentParser();p.add_argument('largest',type=int);p.add_argument('output');a=p.parse_args();out=[]
 for n in range(19,a.largest+1):
  hs=profiles(n);short=[h for h in hs if not flags(h)['short_composite_skip']];graph=[h for h in short if not flags(h)['two_double_graph_skip']];long=[h for h in graph if not flags(h)['long_composite_skip']]
  r={'arrows':n,'euler_profiles':len(hs),'short_composite_profiles':len(short),'two_double_profiles':len(graph),'long_composite_profiles':len(long),'remaining_profiles':long};out.append(r);print(json.dumps(r),flush=True)
 Path(a.output).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
