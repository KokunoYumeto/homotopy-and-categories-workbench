#!/usr/bin/env python3
"""Independent integral finite-nerve and cup check of the 47-arrow candidate.

No acyclic-search or certificate-producer module is imported. The file
format is read literally; every composition, chain and boundary is rebuilt.
"""
from pathlib import Path
from itertools import combinations,product
import argparse,gzip,hashlib,json,math,time
import flint

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--source',type=Path,default=ROOT.parent/'acyclic/outputs/five_object_cp2_coarsened_candidate_0_0.json')
parser.add_argument('--expected-arrows',type=int,default=47)
args=parser.parse_args();source=args.source.resolve()
started=time.monotonic();r=json.loads(source.read_text());profile=r['table']['profile'];objects=5
arrows=[(i,i) for i in range(objects)]
for p,n in zip(combinations(range(objects),2),profile):arrows.extend([p]*n)
n=len(arrows);assert n==args.expected_arrows;values=iter(r['table']['products']);comp={}
for a,(i,j) in enumerate(arrows):
    for b,(k,l) in enumerate(arrows):
        if j!=k:continue
        comp[a,b]=b if a<objects else a if b<objects else next(values)
        assert arrows[comp[a,b]]==(i,l)
assert next(values,None) is None
triples=0
for a,b,c in product(range(n),repeat=3):
    if (a,b) in comp and (b,c) in comp:
        assert comp[comp[a,b],c]==comp[a,comp[b,c]];triples+=1
chains=[[(i,) for i in range(objects)],[(a,) for a in range(objects,n)]]
for k in range(2,6):
    chains.append([w+(a,) for w in chains[-1] for a in range(objects,n) if arrows[w[-1]][1]==arrows[a][0]])
assert not chains[5];index=[{w:i for i,w in enumerate(row)} for row in chains]
boundaries=[None];smith=[];ranks=[0]
for k in range(1,5):
    A=flint.fmpz_mat(len(chains[k-1]),len(chains[k]))
    for col,w in enumerate(chains[k]):
        if k==1:
            i,j=arrows[w[0]];A[j,col]+=1;A[i,col]-=1
        else:
            A[index[k-1][w[1:]],col]+=1;A[index[k-1][w[:-1]],col]+=(-1)**k
            for h in range(k-1):A[index[k-1][w[:h]+(comp[w[h],w[h+1]],)+w[h+2:]],col]+=(-1)**(h+1)
    if k>1:assert boundaries[-1]*A==flint.fmpz_mat(boundaries[-1].nrows(),A.ncols())
    S=A.snf();diag=[abs(int(S[i,i])) for i in range(min(S.nrows(),S.ncols())) if S[i,i]]
    assert all(z==1 for z in diag);ranks.append(len(diag));smith.append(diag);boundaries.append(A)
betti=[len(chains[k])-ranks[k]-(ranks[k+1] if k<4 else 0) for k in range(5)]
assert betti==[1,0,1,0,1]
monoid=json.loads((ROOT/'certificates/cp23_literal.json').read_text());labels=r['monoid_labels'];U=monoid['cocycle'];T=monoid['table']
assert len(labels)==n and labels[:5]==[0]*5
assert all(labels[c]==T[labels[a]][labels[b]] for (a,b),c in comp.items())
u=[U[labels[a]][labels[b]] for a,b in chains[2]]
urow=flint.fmpz_mat(1,len(u),u);assert urow*boundaries[3]==flint.fmpz_mat(1,len(chains[3]))
square=[U[labels[a]][labels[b]]*U[labels[c]][labels[d]] for a,b,c,d in chains[4]]
cycle_data={}
for k,cochain in [(2,u),(4,square)]:
    H,P=boundaries[k].transpose().hnf(transform=True)
    assert P*boundaries[k].transpose()==H and abs(P.det())==1
    rank=sum(any(H[i,j] for j in range(H.ncols())) for i in range(H.nrows()))
    cycles=[[int(P[j,i]) for i in range(P.ncols())] for j in range(rank,P.nrows())]
    pairings=[sum(a*b for a,b in zip(c,cochain)) for c in cycles]
    assert math.gcd(*pairings)==1
    cycle_data[k]={'kernel_basis':cycles,'pairings':pairings,'content':1}
assert len(cycle_data[4]['kernel_basis'])==1 and abs(cycle_data[4]['pairings'][0])==1
certificate={'source':str(source.relative_to(ROOT.parent)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'objects':objects,'arrows':arrows,'chronological_products':[[a,b,c] for (a,b),c in sorted(comp.items())],
 'chains':chains[:5],'boundary_matrices':[[[int(A[i,j]) for j in range(A.ncols())] for i in range(A.nrows())] for A in boundaries[1:]],
 'smith_nonzero_diagonals':smith,'boundary_ranks':ranks[1:],'integer_betti':betti,'H0_H1_H2_H3_H4_torsion':[[],[],[],[],[]],
 'cocycle_degree2':u,'cup_square_degree4':square,'cycle_checks':cycle_data}
out=ROOT/f'certificates/acyclic{n}_integral_independent.json.gz'
with gzip.open(out,'wt') as stream:json.dump(certificate,stream,separators=(',',':'));stream.write('\n')
result={'status':'PASS','objects':5,'arrows':n,'associativity_triples_including_identities':triples,
 'nerve_f_vector':list(map(len,chains[:5])),'boundary_ranks':ranks[1:],'all_nonzero_Smith_invariants':1,
 'integral_homology_ranks':betti,'all_integral_homology_torsion_free':True,'degree2_cocycle_primitive':True,
 'square_on_integral_H4_generator':cycle_data[4]['pairings'][0],
 'fundamental_group':'Not asserted by this homology/cup checker; root checks the presentation separately.',
 'certificate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'seconds':time.monotonic()-started}
(ROOT/f'certificates/acyclic{n}_integral_independent_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
