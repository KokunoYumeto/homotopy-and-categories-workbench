"""Literal audit of the displayed38 model; no constructor/checker imports."""
import collections, hashlib, itertools, json
from pathlib import Path
ROOT=Path('FINMON_CP2');A=ROOT/'acyclic';source=A/'outputs/five_object_cp2_generated38_candidate.json'
record=json.loads(source.read_text());M=json.load(open(ROOT/'monoid/certificates/cp23_literal.json'))['table']
H={(0,1):[3,5],(0,2):[1,2,3,5],(0,3):[1,4,5],(0,4):[1],
   (1,2):[5,16,17,18,20],(1,3):[1,5,11,18,19,21],(1,4):[1,6,11],
   (2,3):[1,18,21,22],(2,4):[1,6,11],(3,4):[6,19]}
arrows=[(i,i,0) for i in range(5)]+[(i,j,m) for (i,j),labels in sorted(H.items()) for m in labels]
assert len(arrows)==38;ix={a:i for i,a in enumerate(arrows)};T={}
for a,(i,j,m) in enumerate(arrows):
    for b,(k,l,n) in enumerate(arrows):
        if j==k:T[a,b]=ix[i,l,M[m][n]]
assert [len(H[p]) for p in sorted(H)]==record['table']['profile']
assert [T[a,b] for a in range(5,38) for b in range(5,38) if (a,b) in T]==record['table']['products']
assert [x[2] for x in arrows]==record['monoid_labels']
checks=0
for a,b,c in itertools.product(range(38),repeat=3):
    if (a,b) in T and (b,c) in T:assert T[T[a,b],c]==T[a,T[b,c]];checks+=1
chains={1:[(a,) for a in range(5,38)]}
for d in range(2,5):chains[d]=[w+(a,) for w in chains[d-1] for a in range(5,38) if arrows[w[-1]][1]==arrows[a][0]]
alpha={w:0 for w in chains[2]}
groups=[([5],[19,22,24,25,28],1),([6],[27],1),([8,19],[31,32,34,35],1),
        ([9],[31,32,35],1),([10,15,17],[34],1),([12],[36],-1),([13,21,25,31],[36],1)]
for aa,bb,c in groups:
    for a,b in itertools.product(aa,bb):assert (a,b) in alpha and not alpha[a,b];alpha[a,b]=c
for a,b,c in chains[3]:assert alpha[b,c]-alpha[T[a,b],c]+alpha[a,T[b,c]]-alpha[a,b]==0
left={5:1,6:-1};middle_left={16:-1,17:1,18:-1,19:1};middle_right={29:-1,30:1,31:1,32:-1};right={36:1,37:-1}
y={(a,b):x*v for a,x in left.items() for b,v in middle_left.items()}
w={(c,d):x*v for c,x in middle_right.items() for d,v in right.items()}
z={q:0 for q in chains[4]}
for aa,bb in itertools.product(y,w):z[aa+bb]=y[aa]*w[bb]
def boundary(chain):
    out=collections.Counter()
    for word,coef in chain.items():
        d=len(word);out[word[1:]]+=coef;out[word[:-1]]+=(-1)**d*coef
        for i in range(1,d):out[word[:i-1]+(T[word[i-1],word[i]],)+word[i+1:]]+=(-1)**i*coef
    return {q:c for q,c in out.items() if c}
assert not boundary(y) and not boundary(w) and not boundary(z)
assert sum(c*alpha[q] for q,c in y.items())==1
assert sum(c*alpha[q] for q,c in w.items())==1
assert sum(c*alpha[q[:2]]*alpha[q[2:]] for q,c in z.items())==1
cert=json.load(open(A/'outputs/cp2_five_38_integral_certificate.json'))
assert [alpha[q] for q in chains[2]]==cert['alpha']
assert [z[q] for q in chains[4]]==cert['four_cycle']
out={'status':'PASS','arrows':38,'displayed_homsets_and_all_products_match_literal_category':True,
     'associativity_equations':checks,'displayed_alpha_cocycle_equations':len(chains[3]),
     'displayed_y_w_z_boundaries_zero':True,'alpha_y_pairing':1,'alpha_w_pairing':1,'square_z_pairing':1,
     'displayed_alpha_and_z_equal_full_integral_certificate':True,
     'category_input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'manuscript_sha256_at_check':hashlib.sha256((A/'notes/five_object_model.tex').read_bytes()).hexdigest()}
(A/'outputs/model38_display_verified.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
