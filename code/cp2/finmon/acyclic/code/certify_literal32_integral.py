#!/usr/bin/env python3
"""Fresh integral finite-nerve certificate with a literal unit cup square.

Independent of the table search and the monoid integral checker. Chains are
enumerated by object sequences. Rational nullspace columns are made integral
and primitive; only a directly checked unit pairing is accepted. No claim of
saturated nullspace bases is needed for this certificate.
"""
from pathlib import Path
from itertools import combinations, product
from datetime import datetime, timezone
from functools import reduce
import argparse, gzip, hashlib, json, math
from flint import fmpz_mat

def rec(path):
    b=path.read_bytes()
    return dict(path=str(path),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))

ap=argparse.ArgumentParser()
ap.add_argument('literal',type=Path)
ap.add_argument('output',type=Path)
args=ap.parse_args()
literal=json.loads(args.literal.read_text())
profile=literal['table']['profile']
assert len(profile)==10 and all(type(x) is int and x>0 for x in profile)
endpoints=[(i,i) for i in range(5)]
hom={(i,i):[i] for i in range(5)}
for (i,j),size in zip(combinations(range(5),2),profile):
    hom[i,j]=list(range(len(endpoints),len(endpoints)+size))
    endpoints += [(i,j)]*size
assert len(endpoints)==literal['arrows']==32
values=iter(literal['table']['products'])
mul={}
for x,(i,j) in enumerate(endpoints):
    for y,(k,l) in enumerate(endpoints):
        if j!=k: continue
        value=y if i==j else x if k==l else next(values)
        assert type(value) is int and 0<=value<32
        assert endpoints[value]==(i,l)
        mul[x,y]=value
assert next(values,None) is None
assoc=0
for i,j,k,l in product(range(5),repeat=4):
    if (i,j) not in hom or (j,k) not in hom or (k,l) not in hom:continue
    for a,b,c in product(hom[i,j],hom[j,k],hom[k,l]):
        assert mul[mul[a,b],c]==mul[a,mul[b,c]]
        assoc+=1
chains=[[(i,) for i in range(5)]]
for degree in range(1,5):
    chains.append([w for objects in combinations(range(5),degree+1)
                   for w in product(*(hom[a,b] for a,b in zip(objects,objects[1:])))])
indices=[{w:i for i,w in enumerate(ch)} for ch in chains]
boundaries=[]
for degree in range(1,5):
    D=fmpz_mat(len(chains[degree-1]),len(chains[degree]))
    for col,w in enumerate(chains[degree]):
        if degree==1:
            i,j=endpoints[w[0]]
            D[i,col]-=1;D[j,col]+=1
            continue
        faces=[w[1:]]
        faces += [w[:j]+(mul[w[j],w[j+1]],)+w[j+2:] for j in range(degree-1)]
        faces += [w[:-1]]
        for j,f in enumerate(faces): D[indices[degree-1][f],col] += (-1)**j
    boundaries.append(D)
for i in range(3):
    assert boundaries[i]*boundaries[i+1]==fmpz_mat(boundaries[i].nrows(),boundaries[i+1].ncols())
smith=[]
for D in boundaries:
    S=D.snf()
    ds=[abs(int(S[i,i])) for i in range(min(S.nrows(),S.ncols())) if S[i,i]]
    smith.append(ds)
ranks=[len(d) for d in smith]
betti=[len(chains[d])-(ranks[d-1] if d else 0)-(ranks[d] if d<4 else 0) for d in range(5)]
assert betti==[1,0,1,0,1],betti
assert all(x==1 for ds in smith for x in ds),smith

def primitive_column(M,j):
    col=[int(M[i,j]) for i in range(M.nrows())]
    gcd=reduce(math.gcd,col,0)
    assert gcd>0
    return [x//gcd for x in col]

Z,dim=boundaries[3].nullspace()
assert dim==1
z=primitive_column(Z,0)
assert boundaries[3]*fmpz_mat(len(z),1,z)==fmpz_mat(len(chains[3]),1)
U,dim2=boundaries[2].transpose().nullspace()
assert dim2==len(chains[2])-ranks[2]
alpha=None;basis_pairings=[]
for j in range(dim2):
    u=primitive_column(U,j)
    assert boundaries[2].transpose()*fmpz_mat(len(u),1,u)==fmpz_mat(len(chains[3]),1)
    square=[u[indices[2][w[:2]]]*u[indices[2][w[2:]]] for w in chains[4]]
    pairing=sum(a*b for a,b in zip(square,z))
    basis_pairings.append(pairing)
    if abs(pairing)==1:
        alpha=u
        if pairing<0:z=[-v for v in z]
        break
assert alpha is not None,('NO_UNIT_BASIS_COLUMN',basis_pairings)
square=[alpha[indices[2][w[:2]]]*alpha[indices[2][w[2:]]] for w in chains[4]]
assert sum(a*b for a,b in zip(square,z))==1
y=[0]*len(chains[2])
for w,value in zip(chains[4],z):
    y[indices[2][w[:2]]]+=value*alpha[indices[2][w[2:]]]
assert boundaries[1]*fmpz_mat(len(y),1,y)==fmpz_mat(len(chains[1]),1)
assert sum(a*b for a,b in zip(alpha,y))==1

# Literal groupoid contraction: the unique0->4 arrow makes every arrow
# equal to the difference of chosen paths from0 in the localization.
assert len(hom[0,4])==1
p=[hom[0,i][0] for i in range(5)]
q=[hom[i,4][0] for i in range(5)]
for f,(i,j) in enumerate(endpoints):
    assert mul[mul[p[i],f],q[j]]==hom[0,4][0]==mul[p[j],q[j]]

certificate=dict(status='PASS_LITERAL32_INTEGRAL_HOMOLOGY_AND_UNIT_CUP_SQUARE',
    utc=datetime.now(timezone.utc).isoformat(),source=rec(args.literal.resolve()),
    checker=rec(Path(__file__).resolve()),objects=5,arrows=32,
    endpoints=endpoints,composition=[[a,b,c] for (a,b),c in sorted(mul.items())],
    chains=chains,boundaries=[[[int(D[i,j]) for j in range(D.ncols())] for i in range(D.nrows())] for D in boundaries],
    f_vector=list(map(len,chains)),boundary_ranks=ranks,smith_nonzero_diagonals=smith,
    integral_homology_free_ranks=betti,integral_homology_torsion=[[] for _ in range(5)],
    alpha=alpha,two_cycle=y,four_cycle=z,cup_square=square,
    alpha_two_cycle_pairing=1,square_four_cycle_pairing=1,
    associativity_equations=assoc,cocycle_equations=len(chains[3]),
    pi1=dict(paths_from0=p,paths_to4=q,unique_long_arrow=hom[0,4][0],literal_arrow_equations=32),
    nullspace_basis_columns_tested=len(basis_pairings),basis_pairings=basis_pairings,
    scope='A literal single-category certificate. Unit integral pairings verify primitiveness directly; no saturated-nullspace-basis assertion. No exhaustive-search premise is used.')
assert not args.output.exists()
with args.output.open('x') as stream:stream.write(json.dumps(certificate,indent=2)+'\n')
print(json.dumps({key:certificate[key] for key in ['status','f_vector','boundary_ranks','integral_homology_free_ranks','alpha_two_cycle_pairing','square_four_cycle_pairing','associativity_equations','basis_pairings']}))
print(json.dumps({'certificate':rec(args.output.resolve())}))
