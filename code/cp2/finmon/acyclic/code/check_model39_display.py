"""Literal audit of the displayed39-arrow category, alpha, y and W.
The displayed data are entered independently here; no constructor,
homology producer, search or other checker module is imported.
"""
import collections,hashlib,itertools,json
from pathlib import Path
ROOT=Path('FINMON_CP2');A=ROOT/'acyclic';source=A/'outputs/five_object_cp2_generated39_candidate.json';record=json.loads(source.read_text());M=json.load(open(ROOT/'monoid/certificates/cp23_literal.json'))['table']
H={(0,1):[1,3],(0,2):[1,2,3,5],(0,3):[1,4,5],(0,4):[1],(1,2):[1,11,16,17,20,21],(1,3):[1,5,11,14,15,19,21],(1,4):[1,11],(2,3):[18,19,21,22],(2,4):[1,6,11],(3,4):[1,6]}
arrows=[(i,i,0) for i in range(5)]+[(i,j,m) for (i,j),labels in sorted(H.items()) for m in labels];assert len(arrows)==39;ix={a:i for i,a in enumerate(arrows)};T={}
for a,(i,j,m) in enumerate(arrows):
 for b,(k,l,n) in enumerate(arrows):
  if j==k:T[a,b]=ix[i,l,M[m][n]]
assert [len(H[p]) for p in sorted(H)]==record['table']['profile'];assert [T[a,b] for a in range(5,39) for b in range(5,39) if (a,b) in T]==record['table']['products'];assert [x[2] for x in arrows]==record['monoid_labels']
checks=0
for a,b,c in itertools.product(range(39),repeat=3):
 if (a,b) in T and (b,c) in T:assert T[T[a,b],c]==T[a,T[b,c]];checks+=1
chains={1:[(a,) for a in range(5,39)]}
for d in range(2,5):chains[d]=[w+(a,) for w in chains[d-1] for a in range(5,39) if arrows[w[-1]][1]==arrows[a][0]]
alpha={w:0 for w in chains[2]}
groups=[([6],[16,19,20,23,24,25,26,27,29],1),([8,19],[31,32,33,35,36],1),([9],[31,32,33,36],1),([10,18,20],[35],1),([12,24],[38],-1),([13,22,25,27,32],[38],1)]
for aa,bb,c in groups:
 for a,b in itertools.product(aa,bb):assert (a,b) in alpha and alpha[a,b]==0;alpha[a,b]=c
for a,b,c in chains[3]:assert alpha[b,c]-alpha[T[a,b],c]+alpha[a,T[b,c]]-alpha[a,b]==0
W=[[0,1,-1,0],[0,-1,1,0],[-1,0,-1,1],[1,0,1,-1],[1,0,1,-1],[-1,0,-1,1]];z={w:0 for w in chains[4]}
for ai,a in enumerate([5,6]):
 for bi,b in enumerate(range(15,21)):
  for ci,c in enumerate(range(30,34)):
   for di,d in enumerate([37,38]):z[a,b,c,d]=(-1)**(ai+di)*W[bi][ci]
y={(5,15):1,(5,16):-1,(6,15):-1,(6,16):1}
def boundary(chain):
 out=collections.Counter()
 for w,coef in chain.items():
  d=len(w);out[w[1:]]+=coef;out[w[:-1]]+=(-1)**d*coef
  for i in range(1,d):out[w[:i-1]+(T[w[i-1],w[i]],)+w[i+1:]]+=(-1)**i*coef
 return {w:c for w,c in out.items() if c}
assert not boundary(y) and not boundary(z)
assert sum(c*alpha[w] for w,c in y.items())==1
assert sum(c*alpha[w[:2]]*alpha[w[2:]] for w,c in z.items())==1
cert=json.load(open(A/'outputs/cp2_five_39_integral_certificate.json'));assert [alpha[w] for w in chains[2]]==cert['alpha'];assert [z[w] for w in chains[4]]==cert['four_cycle']
out={'status':'PASS','arrows':39,'displayed_homsets_and_all_products_match_literal_category':True,'associativity_equations':checks,'displayed_alpha_cocycle_equations':len(chains[3]),'displayed_two_cycle_boundary_zero':True,'displayed_top_cycle_boundary_zero':True,'alpha_y_pairing':1,'square_z_pairing':1,'displayed_alpha_and_z_equal_full_integral_certificate':True,'category_input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'manuscript_sha256_at_check':hashlib.sha256((A/'notes/five_object_model.tex').read_bytes()).hexdigest()};(A/'outputs/model39_display_verified.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
