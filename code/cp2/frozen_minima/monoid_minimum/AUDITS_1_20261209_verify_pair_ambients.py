#!/usr/bin/env python3
"""Coverage and action verifier for the independently generated affine ambients."""
import argparse,itertools,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent


def rank(matrix):
    a=np.array(matrix,dtype=int).copy()%3
    if a.ndim==1:a=a.reshape(1,-1)
    i=0
    for j in range(a.shape[1]):
        rows=np.flatnonzero(a[i:,j])
        if not len(rows):continue
        k=i+int(rows[0]);a[[i,k]]=a[[k,i]];a[i]=a[i]*a[i,j]%3
        factors=a[:,j].copy();factors[i]=0;a=(a-factors[:,None]*a[i])%3;i+=1
        if i==len(a):break
    return i


def inv(matrix):
    n=len(matrix);a=np.concatenate([matrix,np.eye(n,dtype=int)],axis=1)%3
    for j in range(n):
        k=j+int(np.flatnonzero(a[j:,j])[0]);a[[j,k]]=a[[k,j]];a[j]=a[j]*a[j,j]%3
        factors=a[:,j].copy();factors[j]=0;a=(a-factors[:,None]*a[j])%3
    assert np.array_equal(a[:,:n],np.eye(n,dtype=int));return a[:,n:]


def code(v):
    result=0
    for x in v:result=3*result+int(x)
    return result


def mask(codes):return sum(1<<int(v)for v in codes)
def indices(v,n):return [i for i in range(n)if v>>i&1]


def verify(data):
    amb=data['ambients'];assert all(z['ambient_index']==i for i,z in enumerate(amb))
    by={}
    for z in amb:by.setdefault((z['p'],z['q'],z['rank']),{}).setdefault(tuple(map(tuple,z['X'])),[]).append(z)
    expected_keys={(p,q,r)for p,q in [(3,3),(3,4),(3,5),(3,6),(3,7),(4,4),(4,5)]for r in range(2,min(p,q))}
    assert set(by)==expected_keys
    spaces={};coverage=[];checked_actions=0;checked_products=0
    for r in [2,3]:
        pts=np.array(list(itertools.product(range(3),repeat=r)),dtype=int)
        matrices=np.array(list(itertools.product(range(3),repeat=r*r)),dtype=int).reshape(-1,r,r)
        gl=[T for T in matrices if rank(T)==r];spaces[r]=(pts,matrices,gl)
        assert len(gl)=={2:48,3:11232}[r]
    for (p,q,r),xs in sorted(by.items()):
        pts,matrices,gl=spaces[r];weights=np.array([3**i for i in reversed(range(r))]);n=len(pts)
        # The affine-basis case is normalized by a proved coordinate change.
        if p==r+1:
            normalized=tuple(sorted([(0,)*r]+[tuple(int(i==j)for i in range(r))for j in range(r)]))
            assert set(xs)=={normalized}
        else:
            assert (p,r)==(4,2)
            covered=set()
            for X in xs:
                Xarr=np.array(X);orbit=set()
                for T in gl:
                    linear=Xarr@T.T
                    for a in pts:orbit.add(mask(((linear+a)%3)@weights))
                assert not(covered&orbit);covered.update(orbit)
            allsets={mask(c)for c in itertools.combinations(range(n),p)}
            assert covered==allsets
        for Xtuple,records in xs.items():
            X=np.array(Xtuple,dtype=int);Xmask=mask(X@weights);autos=[]
            for T in gl:
                if any(mask(((X@T.T+a)%3)@weights)==Xmask for a in pts):autos.append(inv(T).T)
            permutations=set()
            for T in autos:
                for scalar in [1,2]:
                    linear=pts@(scalar*T).T
                    for a in pts:permutations.add(tuple(((linear+a)%3)@weights))
            eligible={mask((0,)+c)for c in itertools.combinations(range(1,n),q-1)if rank(pts[list(c)])==r}
            covered=set()
            for z in records:
                Y=np.array(z['Y']);ymask=mask(Y@weights);ii=indices(ymask,n)
                orbit={mask(perm[j]for j in ii)for perm in permutations};normalized={m for m in orbit if m&1}
                assert not(covered&normalized),'duplicated affine orbit';covered.update(normalized)
            assert covered==eligible,'missing affine point-set orbit'
            coverage.append({'p':p,'q':q,'rank':r,'X':X.tolist(),'point_sets_checked':len(eligible),'orbits':len(records)})
            # Independent ambient coverage: enumerate every linear matrix over
            # the field, rather than the generator's images of an affine basis.
            xlookup=np.full(n,-1,dtype=int);xlookup[X@weights]=np.arange(p)
            tx=np.einsum('nij,kj->nki',matrices,X)%3;valid=[]
            for a in X:
                L=xlookup[((tx+a)%3)@weights];take=np.flatnonzero(np.all(L>=0,axis=1))
                valid.extend((matrices[i],tuple(L[i]))for i in take)
            assert len({L for _,L in valid})==len(valid)
            for z in records:
                Y=np.array(z['Y']);ylookup=np.full(n,-1,dtype=int);ylookup[Y@weights]=np.arange(q);pairs=set()
                for T,L in valid:
                    for b in Y:
                        R=ylookup[((Y@T+b)%3)@weights]
                        if np.all(R>=0):pairs.add((L,tuple(R)))
                recorded=[(tuple(a['L']),tuple(a['R']))for a in z['actions']]
                assert len(recorded)==len(set(recorded))==z['size'];assert set(recorded)==pairs
                assert recorded[0]==(tuple(range(p)),tuple(range(q)))
                position={v:i for i,v in enumerate(recorded)}
                K=[i for i,(L,R)in enumerate(recorded)if len(set(L))==len(set(R))==1]
                assert K==z['minimal_ideal']and len(K)==p*q
                for i,(L,R)in enumerate(recorded):
                    for j,(LL,RR)in enumerate(recorded):
                        product=(tuple(L[k]for k in LL),tuple(RR[k]for k in R))
                        assert z['table'][i][j]==position[product]
                checked_actions+=len(recorded);checked_products+=len(recorded)**2
    return {'ambient_count':len(amb),'coverage':coverage,'action_pairs_checked':checked_actions,'products_checked':checked_products}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--drop-orbit',action='store_true');args=parser.parse_args()
    data=json.loads((ROOT/'AUDITS_1_20261209_mod3_ambient_pairs_result.json').read_text())
    if args.drop_orbit:
        del data['ambients'][0]
        for i,z in enumerate(data['ambients']):z['ambient_index']=i
    result=verify(data)
    (ROOT/'AUDITS_1_20261209_ambient_verification_result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='coverage'}),flush=True)

if __name__=='__main__':main()
