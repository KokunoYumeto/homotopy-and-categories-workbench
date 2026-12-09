#!/usr/bin/env python3
"""Check a literal integral projective prefix; reconstruct all module actions.

Only the input JSON is read, and no constructor is imported. The basis of
R(e-f) is proved from the nested idempotents, then exactness is checked by
Smith normal forms and every R-linearity equation is checked using bounded
integer NumPy arithmetic. Optional bar comparisons are checked on generators
with every displayed translate, which proves full equivariance.
"""
from pathlib import Path
from itertools import product
from collections import Counter
import argparse,json,hashlib,time,math,gzip
import numpy as np,flint

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('certificate');a=p.parse_args();path=ROOT/'certificates'/a.certificate
    started=time.monotonic()
    if path.suffix=='.gz':
        with gzip.open(path,'rt',encoding='utf-8') as stream:r=json.load(stream)
    else:r=json.loads(path.read_text())
    T=r['table'];n=len(T)
    assert T[0]==list(range(n)) and all(T[a][0]==a for a in range(n))
    TT=np.array(T,dtype=np.int64)
    for a in range(n):assert np.array_equal(TT[TT[a],:],TT[a,TT])
    projs={}
    for name,p in r['projectives'].items():
        e,f=p['e'],p['f'];assert T[e][e]==e
        if f>=0:assert T[f][f]==T[e][f]==T[f][e]==f
        high={T[a][e] for a in range(n)};low=set() if f<0 else {T[a][f] for a in range(n)}
        labels=sorted(high-low);assert labels==p['basis_labels'];index={b:i for i,b in enumerate(labels)}
        assert p['idempotent']==[int(i==e)-int(i==f) for i in range(n)]
        for j,b in enumerate(labels):assert p['basis_vectors'][j]==[int(i==b)-(int(i==T[b][f]) if f>=0 else 0) for i in range(n)]
        # Associativity and ef=fe=f show b(e-f)=b-bf. The leading b
        # belongs to Me\Mf and the subtracted bf belongs to Mf. Hence
        # these vectors are independent and every translate is one or zero.
        act=[[index.get(T[a][b],-1) for b in labels] for a in range(n)]
        if 'partial_action' in p:assert act==p['partial_action']
        projs[name]={'labels':labels,'action':act,'augment':int(f<0),'e':e,'f':f}
    terms=r['terms'];dims=[sum(len(projs[p]['labels']) for p in row) for row in terms]
    matrices=[np.array(A,dtype=np.int64) for A in r['differentials']];assert len(matrices)==len(terms)
    def whole_action(row,a):
        out=[];offset=0
        for p in row:
            out.extend(-1 if z<0 else offset+z for z in projs[p]['action'][a]);offset+=len(projs[p]['labels'])
        return out
    actions=[[whole_action(row,a) for a in range(n)] for row in terms]
    def act_rows(A,action):
        out=np.zeros_like(A)
        for i,j in enumerate(action):
            if j>=0:out[j]+=A[i]
        return out
    ranks=[]
    for degree,A in enumerate(matrices):
        assert A.shape[1]==dims[degree]
        maxabs=int(np.max(np.abs(A),initial=0));assert maxabs*max(A.shape,default=1)<2**60
        Z=flint.fmpz_mat(A.shape[0],A.shape[1],[int(x) for x in A.flat]);D=Z.snf()
        inv=[abs(int(D[i,i])) for i in range(min(D.nrows(),D.ncols())) if D[i,i]]
        assert all(x==1 for x in inv);ranks.append(len(inv))
        if degree:
            previous=matrices[degree-1]
            if int(np.max(np.abs(previous),initial=0))*maxabs*A.shape[0]<2**60:
                assert not np.any(previous@A)
            else:
                # Some exact Hermite bases have large entries. Do not
                # attempt a machine-integer product beyond its bound.
                prevZ=flint.fmpz_mat(previous.shape[0],previous.shape[1],[int(x) for x in previous.flat])
                assert prevZ*Z==flint.fmpz_mat(prevZ.nrows(),Z.ncols())
            for a in range(n):
                lhs=act_rows(A,actions[degree-1][a]);rhs=np.zeros_like(A)
                for j,k in enumerate(actions[degree][a]):
                    if k>=0:rhs[:,j]=A[:,k]
                assert np.array_equal(lhs,rhs)
        else:
            assert A.shape[0]==1 and np.all(A==1)
    assert ranks[0]==1
    for degree in range(len(matrices)-1):assert ranks[degree]+ranks[degree+1]==dims[degree]
    if r['finite_resolution']:assert ranks[-1]==dims[-1]
    tensor=[];tensor_dims=[sum(projs[p]['augment'] for p in row) for row in terms]
    for degree,A in enumerate(matrices[1:],start=1):
        src=[];off=0
        for pn in terms[degree]:
            P=projs[pn]
            if P['augment']:src.append(off+P['labels'].index(P['e']))
            off+=len(P['labels'])
        tgt=[];off=0
        for pn in terms[degree-1]:
            P=projs[pn];d=len(P['labels'])
            if P['augment']:tgt.append(range(off,off+d))
            off+=d
        B=[[sum(int(A[i,j]) for i in block) for j in src] for block in tgt]
        saved=r['tensor_differentials'][degree-1]
        assert saved['shape']==[len(tgt),len(src)] and saved['entries']==B
        tensor.append(flint.fmpz_mat(len(tgt),len(src),[x for row in B for x in row]))
    tranks=[0]+[A.rank() for A in tensor]
    betti=[tensor_dims[d]-tranks[d]-(tranks[d+1] if d+1<len(tranks) else 0) for d in range(len(terms)-int(not r['finite_resolution']))]
    result={'status':'PASS','order':n,'associativity_triples':n**3,'projective_dimensions':dims,'differential_ranks':ranks,
       'all_images_saturated':True,'finite_resolution':r['finite_resolution'],'exact_through_degree':len(terms)-1 if r['finite_resolution'] else len(terms)-2,
       'coinvariant_dimensions':tensor_dims,'rational_betti':betti,'coefficient_ring':'Z',
       'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':time.monotonic()-started}
    if 'bar_comparison' in r:
        F=[[{(int(z),tuple(w)):int(v) for z,w,v in chain} for chain in row] for row in r['bar_comparison']]
        def cleaned(out):return {k:v for k,v in out.items() if v}
        def left(z,C):
            out=Counter()
            for (b,w),v in C.items():out[(T[z][b],w)]+=v
            return cleaned(out)
        def combination(chains,coeffs):
            out=Counter()
            for C,c in zip(chains,coeffs):
                if c:
                    for k,v in C.items():out[k]+=int(c)*v
            return cleaned(out)
        def boundary(C,degree):
            out=Counter()
            for (b,w),v in C.items():
                assert len(w)==degree and all(0<m<n for m in w)
                if not degree:out[(0,())]+=v;continue
                out[(T[b][w[0]],w[1:])]+=v;out[(b,w[:-1])]+=(-1)**degree*v
                for i in range(degree-1):
                    middle=T[w[i]][w[i+1]]
                    if middle:out[(b,w[:i]+(middle,)+w[i+2:])]+=(-1)**(i+1)*v
            return cleaned(out)
        generators_checked=0;translates_checked=0
        for degree,row in enumerate(F):
            assert len(row)==dims[degree];offset=0
            for pn in terms[degree]:
                P=projs[pn];col=offset+P['labels'].index(P['e']);C=row[col]
                support=combination([left(P['e'],C)]+([] if P['f']<0 else [left(P['f'],C)]),[1]+([] if P['f']<0 else [-1]))
                assert support==C
                expected={(0,()):1} if degree==0 else combination(F[degree-1],matrices[degree][:,col])
                assert boundary(C,degree)==expected;generators_checked+=1
                for j,z in enumerate(P['labels']):assert row[offset+j]==left(z,C);translates_checked+=1
                offset+=len(P['labels'])
        u=r['cocycle'];U=np.array(u,dtype=np.int64)
        assert len(u)==n and all(len(row)==n for row in u)
        assert all(u[0][a]==u[a][0]==0 for a in range(n))
        assert int(np.max(np.abs(U),initial=0))*4<2**60
        for x in range(n):assert not np.any(U-U[TT[x],:]+U[x,TT]-U[x,:,None])
        cochains={}
        for degree in (2,4):
            values=[sum(v*u[w[0]][w[1]]*(u[w[2]][w[3]] if degree==4 else 1) for (_,w),v in C.items()) for C in F[degree]]
            assert values==r['cup_values_on_projective_bases'][str(degree)]
            off=0;cochain=[]
            for pn in terms[degree]:
                P=projs[pn];d=len(P['labels']);part=values[off:off+d];off+=d
                if P['augment']:assert len(set(part))==1;cochain.append(part[0])
                else:assert not any(part)
            cochains[degree]=cochain
        contents={};cycles={};integral_homology={}
        for degree in (2,4):
            D=tensor[degree-1];H,Q=D.transpose().hnf(transform=True)
            assert Q*D.transpose()==H and abs(Q.det())==1
            rank=sum(any(H[i,j] for j in range(H.ncols())) for i in range(H.nrows()))
            K=flint.fmpz_mat(Q.nrows(),Q.nrows()-rank,[int(Q[j,i]) for i in range(Q.nrows()) for j in range(rank,Q.nrows())])
            assert D*K==flint.fmpz_mat(D.nrows(),K.ncols())
            vals=[sum(cochains[degree][i]*int(K[i,j]) for i in range(K.nrows())) for j in range(K.ncols())]
            contents[degree]=math.gcd(*vals);cycles[degree]={'basis':[[int(K[i,j]) for j in range(K.ncols())] for i in range(K.nrows())],'evaluations':vals}
            if degree<len(tensor):
                inv=Q.inv().transpose();left=flint.fmpz_mat(K.ncols(),K.nrows(),[int(inv[i,j]) for i in range(rank,inv.nrows()) for j in range(inv.ncols())])
                nextmap=left*tensor[degree];S=nextmap.snf()
                diag=[abs(int(S[i,i])) for i in range(min(S.nrows(),S.ncols())) if S[i,i]]
                integral_homology[degree]={'rank':K.ncols()-len(diag),'torsion':[x for x in diag if x>1]}
        result.update(bar_comparison_generators_checked=generators_checked,bar_comparison_translates_checked=translates_checked,
          cocycle_triples=n**3,tensor_cochains=cochains,cycle_certificates=cycles,cup_contents=contents,integral_homology=integral_homology)
        result['seconds']=time.monotonic()-started
    stem=path.name.removesuffix('.gz').removesuffix('.json')
    out=path.with_name(stem+'_verified.json');out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
