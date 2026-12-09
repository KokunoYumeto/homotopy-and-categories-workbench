#!/usr/bin/env python3
"""Independent literal verifier: does not import a certificate constructor.

Rebuilds projectives as sublattices of Z[M], checks the entire resolution
integrally, all bar comparison equations, and integral cup evaluations.
"""
from pathlib import Path
from collections import Counter
from itertools import product
import json, hashlib, time, argparse
import sympy as s
from sympy.matrices.normalforms import smith_normal_form

ROOT=Path(__file__).resolve().parents[1]


def main():
    start=time.monotonic()
    parser=argparse.ArgumentParser();parser.add_argument('--certificate',default='cp23_literal.json')
    options=parser.parse_args();path=ROOT/'certificates'/options.certificate
    record=json.loads(path.read_text())
    T=record['table'];n=len(T);assert n==23
    assert len({tuple(map(tuple,a)) for a in record['actors']})==n
    for a in range(n):
        assert T[a][0]==T[0][a]==a and len(T[a])==n
    for a,b,c in product(range(n),repeat=3):
        assert T[T[a][b]][c]==T[a][T[b][c]]
    for a,b in product(range(n),repeat=2):
        u,v=record['actors'][a];x,y=record['actors'][b]
        assert record['actors'][T[a][b]]==[[u[z] for z in x],[y[z] for z in v]]
    def ringmul(v,w):
        r=[0]*n
        for a in range(n):
            for b in range(n):r[T[a][b]]+=v[a]*w[b]
        return s.Matrix(r)
    def left(a,v):
        ans=[0]*n
        for b in range(n):ans[T[a][b]]+=v[b]
        return s.Matrix(ans)
    matrices={};action={};generators={};augment={}
    for name,p in record['projectives'].items():
        e=s.Matrix(p['idempotent'])
        assert ringmul(e,e)==e
        B=s.Matrix.hstack(*map(s.Matrix,p['basis_vectors']))
        assert B.rank()==B.cols
        D=smith_normal_form(B,domain=s.ZZ)
        assert all(abs(D[i,i])==1 for i in range(B.cols))
        assert B*s.Matrix(p['generator_coordinates'])==e
        for j,z in enumerate(p['basis_labels']): assert B[:,j]==left(z,e)
        # Each translate of e has integer basis coordinates, proving equality
        # with the full projective R e, not just an invariant sublattice.
        for z in range(n):
            coeff,params=B.gauss_jordan_solve(left(z,e))
            assert not params.rows and all(v.q==1 for v in coeff)
        acts=[]
        for z,A in enumerate(p['action_matrices']):
            A=s.Matrix(A)
            assert B*A==s.Matrix.hstack(*(left(z,B[:,j]) for j in range(B.cols)))
            acts.append(A)
        matrices[name]=B;action[name]=acts;generators[name]=e;augment[name]=sum(e)
        assert augment[name] in (0,1)
    terms=record['terms'];maps=list(map(s.Matrix,record['differentials']))
    assert len(terms)==len(maps)==5
    total_actions=[[s.diag(*(action[name][z] for name in row)) for z in range(n)] for row in terms]
    ranks=[];smith=[]
    for degree,A in enumerate(maps):
        assert A.cols==sum(matrices[name].cols for name in terms[degree])
        D=smith_normal_form(A,domain=s.ZZ)
        inv=[abs(int(D[i,i])) for i in range(min(D.shape)) if D[i,i]]
        assert all(v==1 for v in inv)
        smith.append(inv);ranks.append(len(inv))
        if degree:
            assert maps[degree-1]*A==s.zeros(maps[degree-1].rows,A.cols)
            for z in range(n):assert total_actions[degree-1][z]*A==A*total_actions[degree][z]
        else:
            assert A==s.ones(1,A.cols)
            for z in range(n):assert A*total_actions[0][z]==A
    assert ranks[0]==1 and ranks[-1]==maps[-1].cols
    for degree in range(4):assert ranks[degree]+ranks[degree+1]==maps[degree].cols
    coinvariant_dims=[sum(augment[name] for name in row) for row in terms]
    assert coinvariant_dims==[1,0,1,0,1]
    # Every induced differential is zero because consecutive dimensions
    # are never both nonzero.  Z tensor_R R e is the image of epsilon(e).
    F=[[{(z,tuple(w)):coef for z,w,coef in chain} for chain in row] for row in record['bar_comparison']]
    def clean(c): return {k:v for k,v in c.items() if v}
    def barboundary(chain,degree):
        out=Counter()
        for (z,w),v in chain.items():
            assert len(w)==degree and all(0<t<n for t in w)
            if degree==0:out[(0,())]+=v;continue
            out[(T[z][w[0]],w[1:])]+=v
            out[(z,w[:-1])]+=(-1)**degree*v
            for i in range(degree-1):
                p=T[w[i]][w[i+1]]
                if p:out[(z,w[:i]+(p,)+w[i+2:])]+=(-1)**(i+1)*v
        return clean(out)
    def combination(chains,coefficients):
        ans=Counter()
        for chain,c in zip(chains,coefficients):
            for k,v in chain.items():ans[k]+=c*v
        return clean(ans)
    def baraction(z,chain):
        ans=Counter()
        for (a,w),v in chain.items():ans[(T[z][a],w)]+=v
        return clean(ans)
    for degree,row in enumerate(F):
        assert len(row)==maps[degree].cols
        for j,chain in enumerate(row):
            expected={(0,()):int(maps[0][0,j])} if degree==0 else combination(F[degree-1],maps[degree][:,j])
            assert barboundary(chain,degree)==expected
            for z in range(n):assert baraction(z,chain)==combination(row,total_actions[degree][z][:,j])
    u=record['cocycle'];assert len(u)==n and all(len(row)==n for row in u)
    assert all(u[0][a]==u[a][0]==0 for a in range(n))
    for a,b,c in product(range(n),repeat=3):assert u[b][c]-u[T[a][b]][c]+u[a][T[b][c]]-u[a][b]==0
    cups={}
    for degree in (2,4):
        vals=[sum(v*u[w[0]][w[1]]*(u[w[2]][w[3]] if degree==4 else 1)
                  for (_,w),v in chain.items()) for chain in F[degree]]
        assert vals==record['cup_values_on_projective_bases'][str(degree)]
        offset=0;tensor=[]
        for name in terms[degree]:
            r=matrices[name].cols;part=vals[offset:offset+r];offset+=r
            if augment[name]:assert len(set(part))==1;tensor.append(part[0])
            else:assert not any(part)
        cups[degree]=tensor
    assert len(cups[2])==len(cups[4])==1 and abs(cups[2][0])==1
    if options.certificate=='cp23_literal.json':assert cups=={2:[-1],4:[1]}
    # An explicit universal-group certificate: all 15 band elements are
    # idempotent, and m*x00 belongs to this band for every m.  Hence all
    # group-completion generators are 1.
    band=set(range(1,16))
    assert all(T[k][k]==k for k in band)
    assert all(T[m][1] in band for m in range(n))
    aperiodic=[]
    for a in range(n):
        p=a
        for t in range(1,n+1):
            q=T[p][a]
            if q==p:aperiodic.append(t);break
            p=q
        else:raise AssertionError(('nonaperiodic',a))
    result={'status':'PASS','associativity_triples':n**3,'actor_product_equations':n**2,
       'resolution_lattice_dimensions':[A.cols for A in maps],
       'differential_ranks':ranks,'nonzero_Smith_invariants':smith,
       'coinvariant_dimensions':coinvariant_dims,'integral_homology':{'0':'Z','2':'Z','4':'Z','all_other_degrees':'0'},
       'bar_comparison_chain_equations':sum(map(len,F)),
       'bar_equivariance_equations':n*sum(map(len,F)),
       'cocycle_equations':n**3,'cup_pairings':cups,'universal_group':'trivial',
       'power_stabilization_exponents':aperiodic,
       'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'homotopy_type':'CP2' if abs(cups[4][0])==1 else ('S2 wedge S4' if cups[4][0]==0 else 'Hopf attachment of coefficient '+str(cups[4][0])),
       'seconds':time.monotonic()-start}
    outfile='cp23_verified.json' if options.certificate=='cp23_literal.json' else path.stem+'_verified.json'
    (ROOT/'certificates'/outfile).write_text(json.dumps(result,indent=2,default=int)+'\n')
    print(json.dumps(result,indent=2,default=int))


if __name__=='__main__':main()
