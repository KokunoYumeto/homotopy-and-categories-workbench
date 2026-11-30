#!/usr/bin/env python3
"""Reconstruct a 32-arrow model from mathematical cochains surviving in the source.
Run: python reconstruct_acyclic32.py [output.json]
Requires z3-solver and sympy. No inherited program or literal table is imported.
The hom sizes and fixed cocycle/cycle coefficients are constraints, not assumed certificates.
"""
import sys,json,itertools,hashlib
from pathlib import Path
from collections import defaultdict
import z3
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form
profile=(2,3,2,1,4,4,2,4,3,2)
ends=[(i,i) for i in range(5)]
hom={(i,i):[i] for i in range(5)}
for (i,j),n in zip(itertools.combinations(range(5),2),profile):
 hom[i,j]=list(range(len(ends),len(ends)+n));ends.extend([(i,j)]*n)
assert len(ends)==32
pairs=[(a,b) for a in range(32) for b in range(32) if ends[a][1]==ends[b][0]]
unknown=[(a,b) for a,b in pairs if a>=5 and b>=5]
triples=[(a,b,c) for a,b in unknown for c in range(5,32) if ends[b][1]==ends[c][0]]
f=z3.Function('compose',z3.IntSort(),z3.IntSort(),z3.IntSort())
solver=z3.Solver()
for a,b in pairs:
 choices=hom[ends[a][0],ends[b][1]]
 if a<5: solver.add(f(a,b)==b)
 elif b<5: solver.add(f(a,b)==a)
 else: solver.add(z3.Or([f(a,b)==v for v in choices]))
for a,b,c in triples: solver.add(f(f(a,b),c)==f(a,f(b,c)))
alpha=defaultdict(int)
for aa,bb,value in [([5],[15,16,17,19,21],1),([7,15],[23,26,27],1),([8,13],[24,28],-1),([11,18,24],[30],-1)]:
 for a,b in itertools.product(aa,bb):
  assert (a,b) in unknown
  alpha[a,b]=value
A=z3.K(z3.IntSort(),z3.IntVal(0))
for (a,b),value in sorted(alpha.items()):A=z3.Store(A,32*a+b,value)
def av(a,b):return z3.Select(A,32*a+b)
for a,b,c in triples:solver.add(av(b,c)-av(f(a,b),c)+av(a,f(b,c))-av(a,b)==0)
r=dict(zip(hom[1,2],(1,-2,-1,2)))
s=dict(zip(hom[2,3],(3,-1,-1,-1)))
for v in hom[0,2]:solver.add(z3.Sum([r[b]*(z3.If(f(5,b)==v,1,0)-z3.If(f(6,b)==v,1,0)) for b in r])==0)
for v in hom[1,3]:solver.add(z3.Sum([r[b]*s[c]*z3.If(f(b,c)==v,1,0) for b,c in itertools.product(r,s)])==0)
for v in hom[2,4]:solver.add(z3.Sum([s[c]*(z3.If(f(c,30)==v,1,0)-z3.If(f(c,31)==v,1,0)) for c in s])==0)
chains=[[(i,) for i in range(5)],[(a,) for a in range(5,32)]]
for d in range(2,5):chains.append(sorted(w+(b,) for w in chains[-1] for b in range(5,32) if ends[w[-1]][1]==ends[b][0]))
index=[{w:i for i,w in enumerate(v)} for v in chains]
assert list(map(len,chains))==[5,27,89,128,64]
y=defaultdict(int);top=defaultdict(int)
for b in r:y[5,b]=r[b];y[6,b]=-r[b]
for b,c in itertools.product(r,s):
 for a,d,sign in [(5,30,1),(5,31,-1),(6,30,-1),(6,31,1)]:top[a,b,c,d]=sign*r[b]*s[c]
tries=0
while True:
 result=solver.check();print('solver',result,'attempt',tries+1,flush=True)
 if result!=z3.sat:raise RuntimeError(str(result))
 model=solver.model();table={(a,b):model.eval(f(a,b)).as_long() for a,b in pairs};tries+=1
 for a,b,c in itertools.product(range(32),repeat=3):
  if (a,b) in table and (b,c) in table:assert table[table[a,b],c]==table[a,table[b,c]]
 boundary=[]
 for d in range(1,5):
  B=Matrix.zeros(len(chains[d-1]),len(chains[d]))
  for col,w in enumerate(chains[d]):
   if d==1:
    u,v=ends[w[0]];B[u,col]-=1;B[v,col]+=1
   else:
    faces=[w[1:]]+[w[:j]+(table[w[j],w[j+1]],)+w[j+2:] for j in range(d-1)]+[w[:-1]]
    for j,face in enumerate(faces):B[index[d-1][face],col]+=(-1)**j
  boundary.append(B)
 for B,C in zip(boundary,boundary[1:]):assert B*C==Matrix.zeros(B.rows,C.cols)
 diag=[]
 for B in boundary:
  D=smith_normal_form(B,domain=ZZ);diag.append([abs(int(D[j,j])) for j in range(min(D.shape)) if D[j,j]])
 ranks=list(map(len,diag));print('ranks',ranks,'torsion',[v for ds in diag for v in ds if v!=1],flush=True)
 if ranks==[4,23,65,63] and all(v==1 for ds in diag for v in ds):break
 solver.add(z3.Or([f(a,b)!=table[a,b] for a,b in unknown]))
alpha_v=Matrix([alpha[w] for w in chains[2]])
y_v=Matrix([y[w] for w in chains[2]])
top_v=Matrix([top[w] for w in chains[4]])
square=Matrix([alpha[w[:2]]*alpha[w[2:]] for w in chains[4]])
assert boundary[2].T*alpha_v==Matrix.zeros(128,1)
assert boundary[1]*y_v==Matrix.zeros(27,1)
assert boundary[3]*top_v==Matrix.zeros(128,1)
assert (alpha_v.T*y_v)[0]==1 and (square.T*top_v)[0]==1
# A unique 0-to-4 arrow contracts the fundamental groupoid presentation.
assert hom[0,4]==[12]
for a,(i,j) in enumerate(ends):
 p_i=hom[0,i][0];p_j=hom[0,j][0];q_j=hom[j,4][0]
 assert table[table[p_i,a],q_j]==table[p_j,q_j]==12
out={'status':'PASS_RECONSTRUCTED_ACYCLIC32_CP2','profile':profile,'arrows':32,
 'ends':ends,'composition':[[a,b,table[a,b]] for a,b in pairs],
 'chains':chains,'boundaries':[[list(map(int,B.row(i))) for i in range(B.rows)] for B in boundary],
 'f_vector':list(map(len,chains)),'boundary_ranks':ranks,'smith_nonzero':diag,
 'alpha':[int(v) for v in alpha_v],'two_cycle':[int(v) for v in y_v],'four_cycle':[int(v) for v in top_v],
 'alpha_two_cycle_pairing':1,'square_four_cycle_pairing':1,'pi1_unique_long_arrow':True,
 'solver_attempts':tries,'solver_version':z3.get_version_string(),
 'scope':'One reconstructed upper model. No through31 exclusion or 32-arrow classification.'}
dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'certificates/cp2/acyclic32_reconstructed.json'
dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2)+'\n')
print('PASS',dest,'sha256',hashlib.sha256(dest.read_bytes()).hexdigest())
