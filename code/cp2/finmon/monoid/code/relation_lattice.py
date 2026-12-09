#!/usr/bin/env python3
"""Exact lattice of actor balancing relations, newly implemented in this run.

Scope: every transformation of the r rows and every transformation of the s
columns. The proper relation spaces are closed under sums, modulo the full
row/column permutation group. No monoid table census is assumed.
"""
from pathlib import Path
from itertools import product,permutations
from collections import Counter
from math import lcm,gcd
import argparse,json,time
import flint,numpy as np

ROOT=Path(__file__).resolve().parents[1]


def rref(rows,d):
    if not rows:return ()
    R,rank=flint.fmpq_mat(rows).rref();out=[]
    for i in range(rank):
        den=lcm(*(int(R[i,j].denominator) for j in range(d)))
        v=[int(R[i,j]*den) for j in range(d)];g=gcd(*v)
        v=tuple(x//g for x in v)
        if next(x for x in v if x)<0:v=tuple(-x for x in v)
        out.append(v)
    return tuple(out)


def nullspace(R,d):
    piv=[next(i for i,x in enumerate(v) if x) for v in R];out=[]
    for j in range(d):
        if j in piv:continue
        den=lcm(*(R[k][i] for k,i in enumerate(piv))) if piv else 1
        v=[0]*d;v[j]=den
        for k,i in enumerate(piv):v[i]=-R[k][j]*(den//R[k][i])
        g=gcd(*v);out.append(tuple(x//g for x in v))
    return tuple(out)


def augmentation(a):
    n=len(a)
    return tuple(tuple(int(a[j]==i)-int(a[0]==i) for j in range(1,n)) for i in range(1,n))


def relations(sig,tau,r,s):
    A=augmentation(sig);B=augmentation(tau);out=[];v=r-1;w=s-1;d=v*w
    for j,i in product(range(w),range(v)):
        row=[0]*d
        for k in range(w):row[k*v+i]+=B[k][j]
        for k in range(v):row[j*v+k]-=A[k][i]
        if any(row):out.append(row)
    return rref(out,d)


def main():
    p=argparse.ArgumentParser();p.add_argument('rows',type=int);p.add_argument('columns',type=int);p.add_argument('--state');a=p.parse_args()
    r,s=a.rows,a.columns;d=(r-1)*(s-1);started=time.monotonic()
    individual=set();actor_rels=[];actors=[]
    for sig in product(range(r),repeat=r):
        for tau in product(range(s),repeat=s):
            R=relations(sig,tau,r,s);actors.append((sig,tau));actor_rels.append(R)
            if len(R)<d:individual.add(R)
    indiv=sorted(individual,key=lambda x:(len(x),x));print('individual',len(indiv),dict(Counter(map(len,indiv))),flush=True)
    group=np.array([np.kron(augmentation(q),augmentation(p)) for p in permutations(range(r)) for q in permutations(range(s))],dtype=np.int64)
    allspaces={()};representatives=[()];orbitsizes=[1];at=0;join_count=0
    statepath=Path(a.state) if a.state else None
    if statepath and statepath.exists():
        saved=json.loads(statepath.read_text())
        representatives=[tuple(map(tuple,R)) for R in saved['representatives']]
        orbitsizes=saved['orbitsizes'];at=saved['at'];join_count=saved['join_count']
        for R in representatives[1:]:
            transformed=np.matmul(group,np.array(R,dtype=np.int64).T).transpose(0,2,1)
            allspaces.update(rref(x.tolist(),d) for x in transformed)
        assert len(allspaces)==sum(orbitsizes)
    while at<len(representatives):
        R=representatives[at];forms=nullspace(R,d);at+=1
        # A hyperplane has no larger proper join. This is an exact
        # dimension argument, not a computational rank heuristic.
        if len(R)==d-1:
            join_count+=len(indiv)-1
            continue
        for V in indiv[1:]:
            join_count+=1
            if len(V)<=len(R) and all(all(sum(x*y for x,y in zip(row,f))==0 for f in forms) for row in V):continue
            S=rref(R+V,d)
            if len(S)==d or S in allspaces:continue
            assert max(abs(x) for row in S for x in row)*d<2**62
            transformed=np.matmul(group,np.array(S,dtype=np.int64).T).transpose(0,2,1)
            orbit={rref(x.tolist(),d) for x in transformed}
            assert S in orbit and not (orbit&allspaces)
            representatives.append(S);orbitsizes.append(len(orbit));allspaces.update(orbit)
        if statepath and (at%10==0 or at==len(representatives)):
            statepath.write_text(json.dumps({'shape':[r,s],'representatives':representatives,'orbitsizes':orbitsizes,'at':at,'join_count':join_count},separators=(',',':'))+'\n')
        print('processed',at,'of',len(representatives),'spaces',len(allspaces),'seconds',round(time.monotonic()-started,2),flush=True)
    records=[]
    for no,R in enumerate(representatives):
        forms=nullspace(R,d)
        inds=[i for i,V in enumerate(actor_rels) if all(all(sum(x*y for x,y in zip(row,f))==0 for f in forms) for row in V)]
        # Containment in one direction was checked above. The reverse rank
        # check proves that the full hull realizes exactly R.
        basis=rref(tuple(row for i in inds for row in actor_rels[i]),d)
        assert basis==R
        records.append({'orbit':no,'relation_basis':R,'balanced_forms':forms,'orbit_size':orbitsizes[no],
          'H2_rational_rank':d-len(R),'actors':[actors[i] for i in inds]})
    ans={'shape':[r,s],'coefficient_field':'Q','all_actors_tested':len(actors),
      'individual_relation_spaces':len(indiv),'individual_rank_counts':dict(Counter(map(len,indiv))),
      'proper_relation_spaces':len(allspaces),'orbit_count':len(records),'joins_considered':join_count,
      'orbits':records,'complete':True,'seconds':time.monotonic()-started}
    path=ROOT/'certificates'/f'relation_lattice_{r}x{s}.json';path.write_text(json.dumps(ans,separators=(',',':'))+'\n')
    print('complete',r,s,'spaces',len(allspaces),'orbits',len(records),'seconds',ans['seconds'],flush=True)


if __name__=='__main__':main()
