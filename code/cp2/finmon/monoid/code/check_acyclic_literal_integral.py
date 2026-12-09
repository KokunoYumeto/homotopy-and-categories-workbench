#!/usr/bin/env python3
"""Independent integral homology and primitive-square check of a literal nerve.

No search or cocycle-producer module is imported. This accepts arbitrary
literal five-object acyclic categories, without monoid labels or cochains.
"""
from pathlib import Path
from itertools import combinations,product
import argparse,gzip,hashlib,json,math,time
import flint

p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True)
p.add_argument('--expected-arrows',type=int,required=True)
p.add_argument('--out-prefix',type=Path,required=True);a=p.parse_args()
start=time.monotonic();source=a.source.resolve();data=json.loads(source.read_text())
profile=data['table']['profile'];assert len(profile)==10 and all(isinstance(x,int) and x>=0 for x in profile)
objects=5;arrows=[(i,i) for i in range(objects)]
for pair,count in zip(combinations(range(objects),2),profile):arrows.extend([pair]*count)
n=len(arrows);assert n==a.expected_arrows
if 'arrows' in data:assert data['arrows']==n
values=iter(data['table']['products']);comp={}
for x,(i,j) in enumerate(arrows):
 for y,(k,l) in enumerate(arrows):
  if j!=k:continue
  z=y if x<objects else x if y<objects else next(values)
  assert isinstance(z,int) and 0<=z<n and arrows[z]==(i,l)
  comp[x,y]=z
assert next(values,None) is None
associativity=0
for x,y,z in product(range(n),repeat=3):
 if (x,y) in comp and (y,z) in comp:
  assert comp[comp[x,y],z]==comp[x,comp[y,z]];associativity+=1
chains=[[(i,) for i in range(objects)],[(x,) for x in range(objects,n)]]
for degree in range(2,6):
 chains.append([w+(x,) for w in chains[-1] for x in range(objects,n) if arrows[w[-1]][1]==arrows[x][0]])
assert not chains[5];index=[{w:i for i,w in enumerate(c)} for c in chains]
boundary=[None];ranks=[0];smith=[]
for degree in range(1,5):
 B=flint.fmpz_mat(len(chains[degree-1]),len(chains[degree]))
 for col,w in enumerate(chains[degree]):
  if degree==1:
   i,j=arrows[w[0]];B[j,col]+=1;B[i,col]-=1
  else:
   B[index[degree-1][w[1:]],col]+=1
   B[index[degree-1][w[:-1]],col]+=(-1)**degree
   for k in range(degree-1):
    face=w[:k]+(comp[w[k],w[k+1]],)+w[k+2:]
    B[index[degree-1][face],col]+=(-1)**(k+1)
 if degree>1:assert boundary[-1]*B==flint.fmpz_mat(boundary[-1].nrows(),B.ncols())
 D=B.snf();diag=[abs(int(D[i,i])) for i in range(min(D.nrows(),D.ncols())) if D[i,i]]
 assert all(diag[i+1]%diag[i]==0 for i in range(len(diag)-1))
 boundary.append(B);ranks.append(len(diag));smith.append(diag)
betti=[len(chains[k])-ranks[k]-(ranks[k+1] if k<4 else 0) for k in range(5)]
# The kernel of each next boundary is saturated. Therefore torsion of H_k
# equals torsion of coker(d_{k+1}), with the remaining image a free quotient.
torsion=[[x for x in smith[k] if x>1] if k<4 else [] for k in range(5)]
homology_ok=betti==[1,0,1,0,1] and not any(torsion)

def left_integer_kernel(B):
 H,P=B.hnf(transform=True)
 assert P*B==H and abs(P.det())==1
 zero=[i for i in range(H.nrows()) if all(H[i,j]==0 for j in range(H.ncols()))]
 basis=[[int(P[i,j]) for j in range(P.ncols())] for i in zero]
 for row in basis:
  assert flint.fmpz_mat(1,len(row),row)*B==flint.fmpz_mat(1,B.ncols())
 return basis,{'hnf':[[int(H[i,j]) for j in range(H.ncols())] for i in range(H.nrows())],
               'unimodular_transform':[[int(P[i,j]) for j in range(P.ncols())] for i in range(P.nrows())],
               'zero_rows':zero}
def xgcd(x,y):
 old_r,r=x,y;old_s,s=1,0;old_t,t=0,1
 while r:
  q=old_r//r;old_r,r=r,old_r-q*r;old_s,s=s,old_s-q*s;old_t,t=t,old_t-q*t
 if old_r<0:old_r,old_s,old_t=-old_r,-old_s,-old_t
 assert old_s*x+old_t*y==old_r
 return old_r,old_s,old_t
u=None;square=None;pairing=None;cochain_data={}
if homology_ok:
 cocycles,cocycle_hnf=left_integer_kernel(boundary[3])
 cycles2,cycle2_hnf=left_integer_kernel(boundary[2].transpose())
 cycles4,cycle4_hnf=left_integer_kernel(boundary[4].transpose())
 assert len(cycles4)==1
 pairings=[[sum(c*z for c,z in zip(u,z)) for z in cycles2] for u in cocycles]
 chosen=next(j for j in range(len(cycles2)) if any(row[j] for row in pairings))
 column=[row[chosen] for row in pairings];g=0;coeff=[0]*len(cocycles)
 for i,value in enumerate(column):
  new_g,x,y=xgcd(g,value);coeff=[x*c for c in coeff];coeff[i]+=y;g=new_g
 assert g>0 and sum(x*y for x,y in zip(coeff,column))==g
 u=[sum(coeff[k]*cocycles[k][j] for k in range(len(cocycles))) for j in range(len(chains[2]))]
 assert flint.fmpz_mat(1,len(u),u)*boundary[3]==flint.fmpz_mat(1,len(chains[3]))
 primitive_pairings=[sum(x*y for x,y in zip(u,z)) for z in cycles2]
 assert math.gcd(*primitive_pairings)==1
 square=[u[index[2][w[:2]]]*u[index[2][w[2:]]] for w in chains[4]]
 pairing=sum(x*y for x,y in zip(square,cycles4[0]))
 cochain_data={'cocycle_kernel_basis':cocycles,'cycle2_kernel_basis':cycles2,'cycle4_generator':cycles4[0],
  'cocycle_kernel_hnf':cocycle_hnf,'cycle2_kernel_hnf':cycle2_hnf,'cycle4_kernel_hnf':cycle4_hnf,
  'chosen_cycle_column':chosen,'bezout_coefficients':coeff,'primitive_cocycle_pairings':primitive_pairings,
  'primitive_cocycle_degree2':u,'AW_square_degree4':square,'square_pairing':pairing}

# A purely literal simple-connectivity witness when every object lies between
# 0 and4 and Hom(0,4) is a singleton. In the groupoid completion, q_j a p_i
# equals the unique0->4 arrow, forcing every arrow to equal p_j p_i^{-1}.
hom={(i,j):[x for x,pair in enumerate(arrows) if pair==(i,j)] for i in range(5) for j in range(i,5)}
pi1=False;pi1_witness=None
if len(hom[0,4])==1 and all(hom[0,i] and hom[i,4] for i in range(5)):
 forward=[hom[0,i][0] for i in range(5)];back=[hom[i,4][0] for i in range(5)];omega=hom[0,4][0]
 for x,(i,j) in enumerate(arrows):assert comp[comp[forward[i],x],back[j]]==omega
 pi1=True;pi1_witness={'paths_from0':forward,'paths_to4':back,'unique_long_arrow':omega,
  'literal_triple_composites_checked':n,'reason':'All generators in the groupoid completion equal the corresponding spanning-path difference.'}

status='PASS_INTEGRAL_PRIMITIVE_SQUARE' if homology_ok and abs(pairing)==1 else 'FAIL_CP2_INTEGRAL_TEST'
if status=='PASS_INTEGRAL_PRIMITIVE_SQUARE' and pi1:status='PASS_CP2_HOMOTOPY_TYPE'
certificate={'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'objects':objects,'arrows':arrows,'chronological_products':[[x,y,z] for (x,y),z in sorted(comp.items())],
 'chains':chains[:5],
 'boundary_matrices':[[[int(B[i,j]) for j in range(B.ncols())] for i in range(B.nrows())] for B in boundary[1:]],
 'smith_nonzero_diagonals':smith,'boundary_ranks':ranks[1:],'integer_betti':betti,
 'integral_homology_torsion':torsion,'cohomology_and_cup':cochain_data,'pi1_witness':pi1_witness}
a.out_prefix.parent.mkdir(parents=True,exist_ok=True)
certpath=Path(str(a.out_prefix)+'.certificate.json.gz');receiptpath=Path(str(a.out_prefix)+'.verified.json')
assert not certpath.exists() and not receiptpath.exists()
with gzip.open(certpath,'wt') as f:json.dump(certificate,f,separators=(',',':'));f.write('\n')
result={'status':status,'objects':5,'arrows':n,'source':str(source),
 'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checker_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'associativity_triples_including_identities':associativity,'nerve_f_vector':list(map(len,chains[:5])),
 'boundary_ranks':ranks[1:],'integral_homology_ranks':betti,'integral_homology_torsion':torsion,
 'primitive_degree2_generator_verified':homology_ok,'square_on_primitive_H4_generator':pairing,
 'trivial_fundamental_group_by_unique_long_arrow':pi1,
 'certificate':{'path':str(certpath),'bytes':certpath.stat().st_size,'sha256':hashlib.sha256(certpath.read_bytes()).hexdigest()},
 'seconds':time.monotonic()-start}
receiptpath.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
