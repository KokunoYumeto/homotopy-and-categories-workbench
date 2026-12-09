#!/usr/bin/env python3
"""Fresh eight-state normal forms with an independent Burnside cardinality check.
The producer uses sorted directed-edge multisets; the verifier extracts the
core graph from literal transformations and recomputes its orbit signatures.
"""
from pathlib import Path
from itertools import combinations_with_replacement,permutations,product
from collections import Counter
import hashlib,json,math
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'certificates/p5_small_targets';OUT.mkdir(exist_ok=True)
S=8;records=[]
for single in range(S+1):
 for double in range((S-single)//2+1):
  t=S-single-2*double;h=single+double
  if not h:continue
  group=[a+b for a in permutations(range(single)) for b in permutations(range(single,h))]
  covered=set()
  for raw in combinations_with_replacement(range(h*h),t):
   if raw in covered:continue
   orbit={tuple(sorted(p[x//h]*h+p[x%h] for x in raw)) for p in group};covered.update(orbit);key=min(orbit)
   cores=[(j,j) for j in range(single)]+[(single+2*j,single+2*j+1) for j in range(double)]
   vertices=[j for j in range(single)]+[single+j for j in range(double) for _ in range(2)]
   maps=[]
   for row,col in product(range(2),repeat=2):
    f=[cores[j][col] for j in vertices]
    f.extend(cores[x//h if row==0 else x%h][col] for x in key);maps.append(f)
   records.append({'single_core':single,'double_core':double,'transients':t,'maps':maps})
assert len(records)==1212
p=OUT/'right_acts_8.json';p.write_text(json.dumps({'states':S,'acts':records},separators=(',',':'))+'\n')
q=OUT/'right_acts_8.tsv';q.write_text(''.join(' '.join(map(str,sum(r['maps'],[])))+'\n' for r in records))
# Independent verification: recover the labelled core graph, check equations,
# canonically compare all signatures, and count each stratum by Burnside.
actual=Counter();signatures=set();equations=0;nofixed=[]
for ri,r in enumerate(records):
 F=r['maps'];core=set(sum(F,[]));pairs=[]
 for x in sorted(core):
  pair=(F[0][x],F[1][x])
  if pair not in pairs:pairs.append(pair)
 singles=[a for a in pairs if a[0]==a[1]];doubles=[a for a in pairs if a[0]!=a[1]];pairs=singles+doubles
 a,b=len(singles),len(doubles);h=a+b;tail=sorted(set(range(S))-core);t=len(tail);v={x:i for i,pair in enumerate(pairs) for x in pair}
 edges=[(v[F[0][x]],v[F[2][x]]) for x in tail]
 signature=(a,b,min(tuple(sorted((p[x],p[y]) for x,y in edges)) for p0 in permutations(range(a)) for p1 in permutations(range(a,h)) for p in [p0+p1]))
 assert signature not in signatures;signatures.add(signature);actual[a,b,t]+=1
 assert (a,b,t)==(r['single_core'],r['double_core'],r['transients'])
 for i,j,k,l,x in product(range(2),range(2),range(2),range(2),range(S)):
  assert F[2*k+l][F[2*i+j][x]]==F[2*i+l][x];equations+=1
 if not any(all(f[x]==x for f in F) for x in range(S)):nofixed.append(ri)
strata=[]
for a,b,t in sorted(actual):
 h=a+b;fixed=0;ng=0
 for p0 in permutations(range(a)):
  for p1 in permutations(range(a,h)):
   p=p0+p1;visited=set();lengths=[]
   for point in product(range(h),repeat=2):
    if point in visited:continue
    x=point;length=0
    while x not in visited:visited.add(x);length+=1;x=(p[x[0]],p[x[1]])
    lengths.append(length)
   coefficients=[1]+[0]*t
   for length in lengths:
    for j in range(length,t+1):coefficients[j]+=coefficients[j-length]
   fixed+=coefficients[t];ng+=1
 assert fixed%ng==0 and fixed//ng==actual[a,b,t]
 strata.append({'single':a,'double':b,'transient':t,'Burnside_count':fixed//ng,'group_order':ng})
result={'status':'PASS','states':S,'ordinary_right_acts':len(records),'no_fixed_state_indices':nofixed,'no_fixed_state_count':len(nofixed),'literal_action_equations':equations,'strata':strata,'input_sha256':hashlib.sha256((OUT/'right_acts_8.json').read_bytes()).hexdigest(),'tsv_sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
(OUT/'right_acts_8_verified.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='strata'}))
