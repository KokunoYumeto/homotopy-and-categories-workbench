#!/usr/bin/env python3
"""Independently verify an entire exact relation-space lattice certificate.

Actor equations are built from double differences of matrix entries, without
the producer's augmentation matrices. Permutations act by explicit changes
of tensor basis using arbitrary-precision Python integers.
"""
from pathlib import Path
from itertools import product,permutations
from collections import defaultdict,Counter
from math import lcm,gcd
import argparse,json,time,hashlib
import flint

ROOT=Path(__file__).resolve().parents[1]


def canonical(rows,d):
    if not rows:return ()
    A,rank=flint.fmpq_mat(rows).rref();out=[]
    for i in range(rank):
        denom=lcm(*(int(A[i,j].denominator) for j in range(d)))
        row=[int(A[i,j]*denom) for j in range(d)];content=gcd(*row)
        row=tuple(x//content for x in row)
        if next(x for x in row if x)<0:row=tuple(-x for x in row)
        out.append(row)
    return tuple(out)


def main():
    p=argparse.ArgumentParser();p.add_argument('rows',type=int);p.add_argument('columns',type=int);a=p.parse_args();r,s=a.rows,a.columns;d=(r-1)*(s-1)
    path=ROOT/'certificates'/f'relation_lattice_{r}x{s}.json';D=json.loads(path.read_text());assert D['complete'] and D['shape']==[r,s]
    started=time.monotonic();by_relation=defaultdict(list);allcount=0
    for sig in product(range(r),repeat=r):
        for tau in product(range(s),repeat=s):
            equations=[]
            for j,i in product(range(1,s),range(1,r)):
                row=[0]*d
                for b,c,v in [(tau[j],i,1),(tau[0],i,-1),(j,sig[i],-1),(j,sig[0],1)]:
                    if b and c:row[(b-1)*(r-1)+c-1]+=v
                if any(row):equations.append(row)
            R=canonical(equations,d);allcount+=1
            if len(R)<d:by_relation[R].append((sig,tau))
    assert allcount==D['all_actors_tested'] and len(by_relation)==D['individual_relation_spaces']
    assert dict(Counter(map(len,by_relation)))=={int(k):v for k,v in D['individual_rank_counts'].items()}
    routes=[]
    for p,q in product(permutations(range(r)),permutations(range(s))):
        rule=[]
        for j,i in product(range(1,s),range(1,r)):
            out=Counter()
            for jj,ii,c in [(q[j],p[i],1),(q[j],p[0],-1),(q[0],p[i],-1),(q[0],p[0],1)]:
                if jj and ii:out[(jj-1)*(r-1)+ii-1]+=c
            rule.append([(index,c) for index,c in out.items() if c])
        routes.append(rule)
    allspaces={};records=D['orbits']
    for h in records:
        R=tuple(map(tuple,h['relation_basis']));assert canonical(R,d)==R
        forms=h['balanced_forms'];assert len(forms)==d-len(R)==h['H2_rational_rank']
        assert flint.fmpq_mat(forms).rank()==len(forms)
        assert all(sum(v*w for v,w in zip(row,f))==0 for row in R for f in forms)
        orbit=set()
        for rule in routes:
            moved=[]
            for row in R:
                v=[0]*d
                for i,c in enumerate(row):
                    if c:
                        for j,m in rule[i]:v[j]+=c*m
                moved.append(v)
            orbit.add(canonical(moved,d))
        assert len(orbit)==h['orbit_size'] and not (orbit&allspaces.keys())
        for S in orbit:allspaces[S]=h['orbit']
        actual=[];spanning=[]
        for V,actors in by_relation.items():
            if all(sum(v*w for v,w in zip(row,f))==0 for row in V for f in forms):
                actual.extend(actors)
                if len(spanning)<len(R):spanning=list(canonical(tuple(spanning)+V,d))
        assert sorted(actual)==sorted((tuple(sig),tuple(tau)) for sig,tau in h['actors'])
        assert tuple(spanning)==R
        if h['orbit']%50==0:print('orbits',h['orbit'],'spaces',len(allspaces),'seconds',round(time.monotonic()-started,2),flush=True)
    assert len(allspaces)==D['proper_relation_spaces'] and len(records)==D['orbit_count']
    assert () in allspaces and all(V in allspaces for V in by_relation)
    joins=0;trivial_hyperplane_joins=0
    for h in records:
        R=tuple(map(tuple,h['relation_basis']))
        if len(R)==d-1:
            # In codimension one every proper super-space equals R.
            trivial_hyperplane_joins+=len(by_relation)
            continue
        forms=h['balanced_forms']
        for V in by_relation:
            joins+=1
            if len(V)<=len(R) and all(sum(v*w for v,w in zip(row,f))==0 for row in V for f in forms):continue
            S=canonical(R+V,d)
            if len(S)<d:assert S in allspaces
        if h['orbit']%50==0:print('joins through',h['orbit'],'seconds',round(time.monotonic()-started,2),flush=True)
    result={'status':'PASS','shape':[r,s],'all_actor_pairs':allcount,'distinct_individual_relations':len(by_relation),
      'proper_relation_spaces':len(allspaces),'permutation_orbits':len(records),'explicit_join_checks':joins,
      'joins_settled_by_hyperplane_dimension':trivial_hyperplane_joins,
      'every_hull_actor_set_and_spanning_equality_checked':True,'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':time.monotonic()-started}
    (ROOT/'certificates'/f'relation_lattice_{r}x{s}_verified.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
