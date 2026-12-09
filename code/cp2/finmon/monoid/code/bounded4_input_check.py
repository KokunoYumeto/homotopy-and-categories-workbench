#!/usr/bin/env python3
"""Independently certify every bounded4 input against all 65,536 actors."""
from pathlib import Path
from itertools import product,permutations
import argparse,hashlib,json,time

ROOT=Path(__file__).resolve().parents[1]


def check(no):
    path=ROOT/'certificates'/f'bounded4_{no}_input.json';p=json.loads(path.read_text());start=time.monotonic()
    A=[tuple(map(tuple,z)) for z in p['actors']];L=p['balanced_matrix'];T=p['table'];n=len(A);idx={a:i for i,a in enumerate(A)}
    def bal(s,t):return all(L[t[j]][i]-L[t[0]][i]-L[j][s[i]]+L[j][s[0]]==0 for j,i in product(range(1,4),repeat=2))
    allactors={(s,t) for s,t in product(product(range(4),repeat=4),repeat=2) if bal(s,t)}
    assert set(A)==allactors and len(A)==len(allactors)
    assert A[0]==(tuple(range(4)),)*2 and A[1:17]==[((i,)*4,(j,)*4) for i,j in product(range(4),repeat=2)]
    for x,y in product(range(n),repeat=2):
        s,t=A[x];a,b=A[y]
        assert A[T[x][y]]==(tuple(s[a[i]] for i in range(4)),tuple(b[t[j]] for j in range(4)))
    assert all(T[T[x][y]][z]==T[x][T[y][z]] for x,y,z in product(range(n),repeat=3))
    bad=[]
    def u(x,y):return L[A[x][1][0]][A[y][0][0]]
    for x in range(n):
        powers=[0];positions={0:0};y=x
        while y not in positions:positions[y]=len(powers);powers.append(y);y=T[y][x]
        G=powers[positions[y]:];e=next(z for z in G if all(T[z][h]==h==T[h][z] for h in G));g=T[e][x]
        if sum(u(h,g)-u(e,e) for h in G)%len(G):bad.append(x)
    assert bad==p['forbidden_actors']
    sym=[]
    for rows,cols,op in product(permutations(range(4)),permutations(range(4)),range(2)):
        mapping=[]
        for sigma,tau in A:
            if op:sigma,tau=tau,sigma
            s=[0]*4;t=[0]*4
            for i in range(4):s[rows[i]]=rows[sigma[i]];t[cols[i]]=cols[tau[i]]
            a=(tuple(s),tuple(t))
            if a not in idx:break
            mapping.append(idx[a])
        else:sym.append({'rows':list(rows),'columns':list(cols),'opposite':op,'map':mapping})
    assert sym==p['permutation_opposite_symmetries']
    for x,(sigma,tau) in enumerate(A):
        for row,(j,i) in enumerate(product(range(1,4),repeat=2)):
            coefficients=[]
            for b,a in product(range(1,4),repeat=2):
                # Evaluate the double-difference equation on one matrix unit.
                coeff=int(tau[j]==b and i==a)-int(tau[0]==b and i==a)
                coeff-=int(j==b and sigma[i]==a)-int(j==b and sigma[0]==a)
                coefficients.append(coeff)
            assert coefficients==p['raw_relations'][x][row] and sum(c*c for c in coefficients)<=8
    expected=[n,len(bad),len(sym),6]+bad+sum(T,[])+[x for s,t in A for x in s+t]
    expected += [x for a in p['raw_relations'] for row in a for x in row]
    expected += [x for a in sym for x in a['map']]
    assert list(map(int,path.with_suffix('.txt').read_text().split()))==expected
    answer={'status':'PASS','orbit':no,'all_actors_tested':65536,'hull_order':n,'forbidden_actors':len(bad),
            'all_row_column_opposite_symmetries':len(sym),'all_raw_relations_norm_squared_at_most':8,
            'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':time.monotonic()-start}
    path.with_name(path.stem+'_verified.json').write_text(json.dumps(answer,indent=2)+'\n');print(json.dumps(answer),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('orbits',nargs='+',type=int);a=p.parse_args()
    for no in a.orbits:check(no)
