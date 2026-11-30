#!/usr/bin/env python3
"""Verify the literal 32-arrow model without importing its search or certificate matrices.
Run: python check_acyclic32.py INPUT.json OUTPUT.json
The checker uses integer elementary chain contractions, not Smith forms.
"""
import sys,json,hashlib,itertools
from pathlib import Path
from collections import defaultdict
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);data=json.loads(src.read_text())
ends=[tuple(v) for v in data['ends']];mul={(a,b):v for a,b,v in data['composition']}
assert len(ends)==32 and ends[:5]==[(i,i) for i in range(5)]
expected={(a,b) for a,b in itertools.product(range(32),repeat=2) if ends[a][1]==ends[b][0]}
assert set(mul)==expected
for (a,b),v in mul.items():
 assert ends[v]==(ends[a][0],ends[b][1])
 if a<5:assert v==b
 if b<5:assert v==a
assoc=0
for a,b,c in itertools.product(range(32),repeat=3):
 if (a,b) in mul and (b,c) in mul:
  assert mul[mul[a,b],c]==mul[a,mul[b,c]];assoc+=1
assert assoc==481
# Reverse lexicographic arrow order differs from the producer's chain ordering.
chains=[[(i,) for i in reversed(range(5))],[(a,) for a in reversed(range(5,32))]]
for d in range(2,5):chains.append(sorted([(a,)+w for w in chains[-1] for a in range(5,32) if ends[a][1]==ends[w[0]][0]],reverse=True))
assert not any(ends[a][1]==ends[w[0]][0] for w in chains[4] for a in range(5,32))
idx=[{w:i for i,w in enumerate(v)} for v in chains]
size=list(map(len,chains));assert size==[5,27,89,128,64]
D=[None]
for n in range(1,5):
 mat=[[0]*size[n] for _ in range(size[n-1])]
 for j,w in enumerate(chains[n]):
  if n==1:faces=[(ends[w[0]][1],),(ends[w[0]][0],)]
  else:faces=[w[1:]]+[w[:i]+(mul[w[i],w[i+1]],)+w[i+2:] for i in range(n-1)]+[w[:-1]]
  for i,v in enumerate(faces):mat[idx[n-1][v]][j]+=1 if i%2==0 else -1
 D.append(mat)
def times(mat,v):return [sum(a*b for a,b in zip(row,v)) for row in mat]
for n in range(1,4):
 for col in zip(*D[n+1]):assert not any(times(D[n],col))
alpha=defaultdict(int)
for left,right,val in [([5],[15,16,17,19,21],1),([7,15],[23,26,27],1),([8,13],[24,28],-1),([11,18,24],[30],-1)]:
 for a,b in itertools.product(left,right):alpha[a,b]=val
r={13:1,14:-2,15:-1,16:2};s={23:3,24:-1,25:-1,26:-1}
y=defaultdict(int);z=defaultdict(int)
for b,c in r.items():y[5,b]=c;y[6,b]=-c
for b,c in itertools.product(r,s):
 for a,d,sign in [(5,30,1),(5,31,-1),(6,30,-1),(6,31,1)]:z[a,b,c,d]=sign*r[b]*s[c]
A=[alpha[w] for w in chains[2]];Y=[y[w] for w in chains[2]];Z=[z[w] for w in chains[4]]
assert not any(times(list(map(list,zip(*D[3]))),A))
assert not any(times(D[2],Y)) and not any(times(D[4],Z))
assert sum(a*b for a,b in zip(A,Y))==1
assert sum(alpha[w[:2]]*alpha[w[2:]]*c for w,c in zip(chains[4],Z))==1
# Remove a unit boundary pivot. The Schur complement is an integral chain
# contraction. Adjacent matrices lose the corresponding source/target basis.
trace=[];current=size[:]
for n in range(1,5):
 while True:
  pivot=next(((i,j) for i,row in enumerate(D[n]) for j,v in enumerate(row) if abs(v)==1),None)
  if pivot is None:break
  i,j=pivot;p=D[n][i][j];A0=D[n]
  D[n]=[[A0[a][b]-A0[a][j]*A0[i][b]//p for b in range(current[n]) if b!=j] for a in range(current[n-1]) if a!=i]
  if n>1:D[n-1]=[[v for b,v in enumerate(row) if b!=i] for row in D[n-1]]
  if n<4:D[n+1]=[row for a,row in enumerate(D[n+1]) if a!=j]
  current[n]-=1;current[n-1]-=1;trace.append([n,i,j,p])
 assert not any(v for row in D[n] for v in row),('nonunit residual',n,D[n])
assert current==[1,0,1,0,1]
assert [sum(t[0]==n for t in trace) for n in range(1,5)]==[4,23,65,63]
# π1 presentation: cancel all arrows using a common unique extreme arrow.
H={(i,j):[a for a,e in enumerate(ends) if e==(i,j)] for i in range(5) for j in range(i,5)}
assert H[0,4]==[12]
for a,(i,j) in enumerate(ends):assert mul[mul[H[0,i][0],a],H[j,4][0]]==mul[H[0,j][0],H[j,4][0]]==12
out={'status':'PASS_ACYCLIC32_BY_LITERAL_UNIT_CONTRACTIONS','input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'associativity_equations':assoc,'f_vector':size,'contractions_by_degree':[4,23,65,63],'unit_contraction_trace':trace,'remaining_chain_ranks':current,'all_remaining_differentials_zero':True,'alpha_y':1,'square_z':1,'pi1_unique_extreme_arrow':True,'scope':'Upper model and exact five-object minimum only; no arrow-minimality assertion.'}
dst.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='unit_contraction_trace'}));print('output_sha256',hashlib.sha256(dst.read_bytes()).hexdigest())
