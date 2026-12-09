#!/usr/bin/env python3
import json,math
from functools import reduce
from pathlib import Path
import numpy as np,sympy as sp
ROOT=Path(__file__).parent


def augmentation(f,n):
    e=sp.zeros(n-1,1).row_join(sp.eye(n-1))
    return sp.Matrix.hstack(*[e[:,f[j]]-e[:,f[0]]for j in range(1,n)])


def square_test(record):
    p,q=record['p'],record['q'];a,b=p-1,q-1;d=a*b;t=record['table'];actions=record['actions']
    if not record['rational_H2_dimension']:return {'status':'zero_rational_H2'}
    phi=sp.Matrix(record['rational_phi']);den=sp.ilcm(*[v.q for v in phi]);phi=phi*den
    gg=reduce(math.gcd,[int(v)for v in phi]);phi=phi/gg
    A=[augmentation(z['L'],p)for z in actions];B=[augmentation(z['R'],q).T for z in actions]
    ex=sp.zeros(a,1).row_join(sp.eye(a));ey=sp.zeros(b,1).row_join(sp.eye(b))
    f=[phi*ex[:,z['L'][0]]for z in actions];g=[ey[:,z['R'][0]].T*phi for z in actions]
    K={j for j,z in enumerate(actions)if len(set(z['L']))==len(set(z['R']))==1};extra=[j for j in range(len(t))if j and j not in K];slot={v:i for i,v in enumerate(extra)}
    mat=sp.zeros(len(extra)**2*d,len(extra)*d);rhs=sp.zeros(mat.rows,1);row=0
    for m in extra:
        for n in extra:
            prod=t[m][n];sigma=f[m]*g[n];fixed=-f[prod]*g[prod]if prod in K else sp.zeros(b,a)
            for r in range(b):
                for c in range(a):
                    for s in range(b):mat[row,slot[n]*d+s*a+c]+=B[m][r,s]
                    for k in range(a):mat[row,slot[m]*d+r*a+k]+=A[n][k,c]
                    if prod in slot:mat[row,slot[prod]*d+r*a+c]-=1
                    rhs[row]=sigma[r,c]+fixed[r,c];row+=1
    try:
        v,params=mat.gauss_jordan_solve(rhs)
    except ValueError:return {'status':'nonzero_rational_square','phi':[[int(v)for v in phi.row(i)]for i in range(b)],'phi_rank':phi.rank()}
    v=v.subs({x:0 for x in params});assert mat*v==rhs
    return {'status':'zero_rational_square','phi':[[int(v)for v in phi.row(i)]for i in range(b)],'phi_rank':phi.rank(),
            'primitive':[str(x)for x in v],'primitive_denominator':int(sp.ilcm(*[x.q for x in v])),'extra_labels':extra}


def main():
    records=json.loads((ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').read_text())['records'];seen=set();out=[]
    for z in records:
        cid=z['isomorphism_class']
        if cid in seen:continue
        seen.add(cid);v={'isomorphism_class':cid,'candidate_index':z['candidate_index'],'size':z['size'],'p':z['p'],'q':z['q'],**square_test(z)};out.append(v)
        print(json.dumps({k:v for k,v in v.items()if k not in ['primitive','phi','extra_labels']}),flush=True)
        (ROOT/'AUDITS_1_20261209_rational_pair_square_result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
