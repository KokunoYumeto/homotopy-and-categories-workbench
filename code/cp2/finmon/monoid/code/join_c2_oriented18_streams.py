#!/usr/bin/env python3
"""Independent exact literal table join for the two Rees-C2-nine sources."""
from pathlib import Path
import argparse,gzip,hashlib,json,time,math
p=argparse.ArgumentParser();p.add_argument('--source-word',type=Path,required=True);p.add_argument('--right-input',type=Path,required=True);p.add_argument('--target-catalog',type=Path,required=True);p.add_argument('--states',type=int,required=True);p.add_argument('--target-order',type=int,required=True);p.add_argument('--prefix',type=Path,required=True);a=p.parse_args();start=time.monotonic();S,N=a.states,a.target_order;word=a.source_word.read_text().strip();M=math.isqrt(len(word));assert M in [9,10] and len(word)==M*M;K=M+N;size=K+S;assert size in [17,18]
word=a.source_word.read_text().strip();A=[[int(x) for x in word[M*i:M*(i+1)]] for i in range(M)];targets=[]
for line in a.target_catalog.read_text().splitlines()[1:]:
 w=line.split('\t')[0];targets.append([[int(x) for x in w[N*i:N*(i+1)]] for i in range(N)])
rights=[]
for line in a.right_input.read_text().splitlines():
 v=list(map(int,line.split()));assert len(v)==(M-1)*S;rights.append([list(range(S))]+[v[S*i:S*(i+1)] for i in range(M-1)])
def decode(v):
 r=[]
 for _ in range(S):r.append(v%S);v//=S
 assert v==0
 return r
src=[0,1]+[0]*(M-1)+[1]*(N-1)+[0]*S;dst=[0,1]+[0]*(M-1)+[1]*(N-1)+[1]*S;sw=''.join(map(str,src));tw=''.join(map(str,dst));mi=[0]+list(range(2,M+1));ni=[1]+list(range(M+1,M+N));read=checked=0;reasons={};digest=hashlib.sha256()
with gzip.open(str(a.prefix)+'.actions.tsv.gz','rt') as acts,gzip.open(str(a.prefix)+'.certificates.tsv.gz','rt') as cert:
 assert next(acts)=='right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n';assert next(cert)=='source\ttarget\tcomposition\treason\talpha\tprimitive\n'
 for line in acts:
  z=line.strip().split('\t');read+=1;reason=int(z[4])
  if reason<2:continue
  R=rights[int(z[0])];B=targets[int(z[1])];L=[list(range(S))]+[decode(int(x)) for x in z[2].split(',')];T=[[-1]*size for _ in range(size)]
  for x in range(size):T[x][src[x]]=x;T[dst[x]][x]=x
  for i in range(M):
   for j in range(M):T[mi[i]][mi[j]]=mi[A[i][j]]
  for i in range(N):
   for j in range(N):T[ni[i]][ni[j]]=ni[B[i][j]]
  for x in range(S):
   for j in range(1,M):T[K+x][mi[j]]=K+R[j][x]
   for j in range(1,N):T[ni[j]][K+x]=K+L[j][x]
  table=''.join('.' if x<0 else chr(48+x) for row in T for x in row);c=next(cert).rstrip('\n').split('\t');assert c[:4]==[sw,tw,table,str(reason)];checked+=1;reasons[reason]=reasons.get(reason,0)+1;digest.update(('\t'.join(c[:4])+'\n').encode())
 assert next(cert,None) is None
r={'status':'PASS','profile':[M,N,S],'action_orbits_read':read,'retained_literal_categories_matched':checked,'reasons':reasons,'ordered_literal_prefix_sha256':digest.hexdigest(),'seconds':time.monotonic()-start,'inputs':{k:{'path':str(v),'sha256':hashlib.sha256(v.read_bytes()).hexdigest()} for k,v in {'source_word':a.source_word,'right_input':a.right_input,'target_catalog':a.target_catalog,'actions':Path(str(a.prefix)+'.actions.tsv.gz'),'certificates':Path(str(a.prefix)+'.certificates.tsv.gz')}.items()}};Path(str(a.prefix)+'.stream_join_verified.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
