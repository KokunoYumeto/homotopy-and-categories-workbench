#!/usr/bin/env python3
"""Targeted homology checks for the independently generated extension family."""
import argparse
import importlib.util
import json
from pathlib import Path
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ

ROOT=Path(__file__).parent
def own_module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/file)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
algebra=own_module('own_resolution','AUDITS_1_20261209_monoid_resolution.py')
chains=own_module('own_chains','AUDITS_1_20261209_category_arithmetic.py')
experiment=own_module('own_transformations','AUDITS_1_20261209_faithful_extensions.py')


def h2_dimension(record):
    X=experiment.transformations(3);Y=experiment.transformations(5)
    ex=[np.zeros(2,dtype=int)]+[np.eye(2,dtype=int)[:,k]for k in range(2)]
    ey=[np.zeros(4,dtype=int)]+[np.eye(4,dtype=int)[:,k]for k in range(4)]
    rows=[]
    for l,r in record['pairs']:
        L=X[l];R=Y[r]
        F=np.column_stack([ex[L[k]]-ex[L[0]]for k in range(1,3)])
        G=np.column_stack([ey[R[k]]-ey[R[0]]for k in range(1,5)])
        rows.extend(np.kron(F.T,np.eye(4,dtype=int))-np.kron(np.eye(2,dtype=int),G.T))
    return 8-sp.Matrix(np.array(rows).tolist()).rank()


def invariants(levels,M):
    D=algebra.tor_complex(M,levels)
    ranks=[int(sp.Matrix(A.tolist()).rank())if A.size else 0 for A in D]
    betti=[len(lev['P']['idempotents'])-ranks[n]-ranks[n+1]for n,lev in enumerate(levels)]
    torsion={}
    for n,A in enumerate(D[1:-1],1):
        S=smith_normal_form(sp.Matrix(A.tolist()),domain=ZZ)
        torsion[n-1]=[int(abs(S[k,k]))for k in range(min(S.shape))if abs(S[k,k])>1]
    return D,betti,torsion


def inspect(record):
    dim=int(h2_dimension(record))
    if dim!=1:return {'H2_rational_dimension':dim,'status':'wrong_second_homology'}
    M=algebra.Monoid(record)
    algebra.group_certificate(M)
    actions=[np.ones((1,1),dtype=object)for _ in range(M.n)]
    K=np.ones((1,1),dtype=object);levels=[]
    for degree in range(8):
        if actions[0].shape[0]>300:
            return {'H2_rational_dimension':dim,'status':'unresolved_large_kernel','degree':degree,
                    'kernel_rank':actions[0].shape[0]}
        try:P,Q,S,ker,proj,acts=algebra.M.cover(actions) if False else M.cover(actions)
        except AssertionError as exc:
            return {'H2_rational_dimension':dim,'status':'unresolved_integral_elimination','reason':str(exc)}
        levels.append({'P':P,'Q':Q,'section':S,'kernel':ker,'projection':proj,'D':K@Q})
        D,betti,torsion=invariants(levels,M)
        known=len(levels) if not ker.shape[1] else len(levels)-1
        expected={0:1,1:0,2:1,3:0,4:1}
        if any(betti[n]!=expected.get(n,0)for n in range(known)) or any(v for n,v in torsion.items()if n<known):
            return {'H2_rational_dimension':dim,'status':'wrong_integral_homology',
                    'known_through':known-1,'betti':betti,'torsion':torsion,
                    'resolution_terminates':not ker.shape[1]}
        if not ker.shape[1]:
            if len(levels)<5:return {'H2_rational_dimension':dim,'status':'missing_H4','betti':betti}
            inc,pr,_=chains.unit_contract(D)
            square,_,_=algebra.cup_square(M,levels,pr[2][0,:],inc[4][:,0])
            return {'H2_rational_dimension':dim,'status':'CP2'if abs(square)==1 else 'nonprimitive_cup_square',
                    'betti':betti,'cup_square':square,'resolution_length':degree}
        K=ker;actions=acts
    return {'H2_rational_dimension':dim,'status':'unresolved_resolution_length'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('input');parser.add_argument('--output',required=True);args=parser.parse_args()
    source=json.loads(Path(args.input).read_text());records=[]
    for n,record in enumerate(source['classes']):
        out={'class_index':n,'canonical_nonideal_codes':record['canonical_nonideal_codes'],**inspect(record)}
        records.append(out);print(json.dumps(out),flush=True)
        Path(args.output).write_text(json.dumps({'scope':source['scope'],'records':records},indent=2)+'\n')
