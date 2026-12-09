#!/usr/bin/env python3
"""Fresh literal boundary ranks for the unexcluded small-control frontiers.

Zero H2 over the odd prime is a sufficient exact rational H2-zero witness;
positive finite-field ranks are deliberately not treated as rational ranks.
"""
from pathlib import Path
from datetime import datetime, timezone
import gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
PREFIX=BASE/'controls/m11_n3_s3_control'
PRIME=65521
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
control=ref(BASE/'controls_verified.json')
assert control['sha256']=='d3e10117d85c168e6b61bfad2351c71cfbd77dd29c4133c98114b2c7a1e3c693'
def rows(path):
 with gzip.open(path,'rt') as f:
  keys=next(f).rstrip('\n').split('\t')
  return [dict(zip(keys,line.rstrip('\n').split('\t'))) for line in f]
rights={int(x['right_index']):x for x in rows(str(PREFIX)+'.right_actions.tsv.gz')}
actions=[x for x in rows(str(PREFIX)+'.left_actions.tsv.gz') if int(x['reason'])>=2]
certificates=rows(str(PREFIX)+'.certificates.tsv.gz')
assert len(actions)==len(certificates)==284
class Rank:
 def __init__(self):self.pivots={}
 def add(self,column):
  v={i:a%PRIME for i,a in column.items() if a%PRIME}
  while v:
   i=max(v)
   if i not in self.pivots:
    inv=pow(v[i],-1,PRIME);self.pivots[i]={j:(a*inv)%PRIME for j,a in v.items()};return
   scale=v[i]
   for j,a in self.pivots[i].items():
    value=(v.get(j,0)-scale*a)%PRIME
    if value:v[j]=value
    elif j in v:del v[j]
 def rank(self):return len(self.pivots)
def boundary(chain,T,k=2):
 faces=[(chain[1:],1),(chain[:-1],(-1)**len(chain))]
 for i in range(len(chain)-1):
  z=T[chain[i+1]][chain[i]]
  if z>=k:faces.append((chain[:i]+(z,)+chain[i+2:],(-1)**(i+1)))
 result={}
 for face,a in faces:result[face]=result.get(face,0)+a
 return {face:a for face,a in result.items() if a}
result=[];assoc=0
for record_index,(a,c) in enumerate(zip(actions,certificates)):
 assert a['reason']==c['reason']
 if c['reason']!='4':continue
 n=len(c['source']);s=list(map(int,c['source']));t=list(map(int,c['target']))
 T=[[(-1 if z=='.' else ord(z)-48) for z in c['composition'][n*i:n*(i+1)]] for i in range(n)]
 for x in range(n):
  assert T[x][s[x]]==x and T[t[x]][x]==x
  for y in range(n):
   assert (T[x][y]>=0)==(s[x]==t[y])
   if s[x]==t[y]:
    assert s[T[x][y]]==s[y] and t[T[x][y]]==t[x]
    for z in range(n):
     if s[y]==t[z]:assert T[T[x][y]][z]==T[x][T[y][z]];assoc+=1
 C1=[(x,) for x in range(2,n)]
 C2=[(x,y) for x in range(2,n) for y in range(2,n) if t[x]==s[y]]
 C3=[(x,y,z) for x,y in C2 for z in range(2,n) if t[y]==s[z]]
 ix1={x:i for i,x in enumerate(C1)};ix2={x:i for i,x in enumerate(C2)}
 d2=Rank();d3=Rank()
 for x in C2:d2.add({ix1[f]:v for f,v in boundary(x,T).items()})
 for x in C3:
  b=boundary(x,T);square={}
  for f,v in b.items():
   for g,w in boundary(f,T).items():square[g]=square.get(g,0)+v*w
  assert all(v==0 for v in square.values())
  d3.add({ix2[f]:v for f,v in b.items()})
 h1=len(C1)-1-d2.rank();h2=len(C2)-d2.rank()-d3.rank()
 right=rights[int(a['right_index'])]
 item={'certificate_index':record_index,'source_local_index':int(right['source_index']),
       'right_index':int(a['right_index']),'target_index':int(a['target_index']),
       'chain_dimensions':[2,len(C1),len(C2),len(C3)],'boundary_ranks_mod_65521':[1,d2.rank(),d3.rank()],
       'H1_mod_65521':h1,'H2_mod_65521':h2,'rational_H2_zero_certified':h2==0,
       'action':a,'right_action':right,'literal':c}
 result.append(item)
 print(json.dumps({k:item[k] for k in ('certificate_index','source_local_index','H1_mod_65521','H2_mod_65521','rational_H2_zero_certified')}),flush=True)
assert len(result)==21
out={'status':'PASS_LITERAL_ODD_PRIME_RANK_CLASSIFICATION_NOT_AN_EXCLUSION_IF_POSITIVE',
     'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),'controls':control,
     'inputs':[ref(str(PREFIX)+suffix) for suffix in ('.right_actions.tsv.gz','.left_actions.tsv.gz','.certificates.tsv.gz')],
     'prime':PRIME,'frontier_records':len(result),'associativity_equations':assoc,
     'rational_H2_zero_records':sum(x['rational_H2_zero_certified'] for x in result),
     'unresolved_rational_H2_records':sum(not x['rational_H2_zero_certified'] for x in result),
     'records':result,
     'scope':'Odd-prime H2=0 implies rational H2=0 by integral-rank comparison. A positive odd-prime H2 remains unresolved here; no integral/rational CP2 assertion is made.'}
p=BASE/'small_control_frontier_low_homology.json';assert not p.exists();p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
