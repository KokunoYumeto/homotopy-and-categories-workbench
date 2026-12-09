#!/usr/bin/env python3
"""Finite exact verification of four small three-object composition regimes.

Enumerates all literal composition functions, quotienting only by explicit
permutations of the two input sets and the output set. A table is rejected by
zero ordinary H_2, or by an exact primitive for the exterior square of the
augmentation-extension cocycle. Every surviving orbit gets a rational witness.
"""
import argparse
import copy
import itertools
import json
from pathlib import Path
import sympy as sp


def normalize_word(word):
    relabel={}
    return tuple(relabel.setdefault(x,len(relabel)) for x in word)


def canonical(vals,a,b):
    return min(normalize_word([vals[x*b+y] for x in rp for y in cp])
               for rp in itertools.permutations(range(a))
               for cp in itertools.permutations(range(b)))


def wedge(v,w):
    return sp.Matrix([v[i]*w[j]-v[j]*w[i] for i in range(len(v)) for j in range(i+1,len(v))])


def matrices(a,b,e,vals):
    p=[vals[x*b:(x+1)*b] for x in range(a)]
    ve=[sp.zeros(e-1,1)]+[sp.eye(e-1)[:,k] for k in range(e-1)]
    wa=list(itertools.combinations(range(a-1),2))
    ca=len(wa);ce=(e-1)*(e-2)//2
    ordinary=sp.Matrix.hstack(*[ve[p[x][y]]-ve[p[x][0]]-ve[p[0][y]]+ve[p[0][0]]
                                 for x in range(1,a) for y in range(1,b)])
    delta=sp.zeros(a*b*ce,a*ca+(b+e)*ce)
    eta2=sp.zeros(a*b*ce,1)
    for y in range(b):
        T=sp.Matrix.hstack(*[ve[p[x][y]]-ve[p[0][y]] for x in range(1,a)])
        W=sp.Matrix.hstack(*[wedge(T[:,i],T[:,j]) for i,j in wa]) if ca else sp.zeros(ce,0)
        for x in range(a):
            start=(x*b+y)*ce
            delta[start:start+ce,x*ca:(x+1)*ca]=W
            for k in range(ce):
                delta[start+k,a*ca+y*ce+k]+=1
                delta[start+k,a*ca+b*ce+p[x][y]*ce+k]-=1
            eta2[start:start+ce,0]=wedge(ve[p[x][y]],ve[p[0][y]])
    return ordinary,delta,eta2


def analyze(a,b,e,vals):
    ordinary,delta,eta2=matrices(a,b,e,vals)
    h2=(a-1)*(b-1)-ordinary.rank()
    if not h2:
        rows=next(rows for rows in itertools.combinations(range(ordinary.rows),ordinary.cols)
                  if ordinary[list(rows),:].det()!=0)
        return {'reason':'ordinary_H2_zero','ordinary_rank':ordinary.rank(),
                'full_column_rank_rows':list(rows),'determinant':str(ordinary[list(rows),:].det())}
    if delta.row_join(eta2).rank()>delta.rank():
        return {'reason':'both_obstructions_survive','ordinary_H2_rank':h2}
    solution,parameters=delta.gauss_jordan_solve(eta2)
    solution=solution.subs({x:0 for x in parameters})
    assert delta*solution==eta2
    return {'reason':'exterior_square_exact','ordinary_H2_rank':h2,
            'primitive':[str(x) for x in solution]}


REGIMES=[(2,2,3),(2,2,4),(2,3,3),(3,2,3),(3,2,4),(4,2,3)]


def verify_regimes(out):
    assert [(r['a'],r['b'],r['e']) for r in out]==REGIMES, 'regime coverage'
    for regime in out:
        a,b,e=regime['a'],regime['b'],regime['e']
        actual={}
        for vals in itertools.product(range(e),repeat=a*b):
            key=canonical(vals,a,b)
            actual[key]=actual.get(key,0)+1
        recorded={tuple(r['table']):r for r in regime['records']}
        assert len(recorded)==len(regime['records'])
        assert set(recorded)==set(actual), 'orbit coverage'
        assert sum(actual.values())==regime['literal_functions']==e**(a*b), 'literal coverage'
        for key,size in actual.items():
            rec=recorded[key]
            assert rec['orbit_size']==size
            ordinary,delta,eta2=matrices(a,b,e,key)
            if rec['reason']=='ordinary_H2_zero':
                selected=ordinary[rec['full_column_rank_rows'],:]
                assert selected.rows==selected.cols==(a-1)*(b-1), 'wrong rank minor'
                assert selected.det()==sp.Rational(rec['determinant'])!=0, 'false ordinary-homology obstruction'
            elif rec['reason']=='exterior_square_exact':
                primitive=sp.Matrix([sp.Rational(v) for v in rec['primitive']])
                assert delta*primitive==eta2, 'false exterior-square primitive'
            else:raise AssertionError('unverified orbit')


def run():
    out=[]
    for a,b,e in REGIMES:
        orbits={}
        count=0
        for vals in itertools.product(range(e),repeat=a*b):
            key=canonical(vals,a,b)
            orbits[key]=orbits.get(key,0)+1
            count+=1
        assert count==e**(a*b)==sum(orbits.values())
        records=[]
        for vals,size in sorted(orbits.items()):
            result=analyze(a,b,e,vals)
            assert result['reason']!='both_obstructions_survive',(a,b,e,vals)
            records.append({'table':list(vals),'orbit_size':size,**result})
        out.append({'a':a,'b':b,'e':e,'literal_functions':count,'orbit_count':len(orbits),'records':records})
    # The supplied five-object candidate's front composition, recoded directly
    # from its already authorized literal values, lies just outside the bound.
    positive=(0,0,1,1,1,2,0,2)
    assert analyze(2,4,3,positive)['reason']=='both_obstructions_survive'
    verify_regimes(out)
    controls=[]
    missing=copy.deepcopy(out);missing[0]['records'].pop()
    try:verify_regimes(missing)
    except AssertionError as exc:controls.append(['omitted_orbit',str(exc)])
    else:raise AssertionError('omitted-orbit control was accepted')
    # A forged primitive must be rejected by direct multiplication.
    tested=False
    forged=copy.deepcopy(out)
    for regime in forged:
        for record in regime['records']:
            if record['reason']!='exterior_square_exact':continue
            _,delta,eta2=matrices(regime['a'],regime['b'],regime['e'],record['table'])
            col=next((j for j in range(delta.cols) if any(delta[:,j])),None)
            if col is None:continue
            bad=sp.Matrix([sp.Rational(v) for v in record['primitive']]);bad[col]+=1
            assert delta*bad!=eta2
            record['primitive']=[str(x) for x in bad]
            tested=True;break
        if tested:break
    assert tested
    try:verify_regimes(forged)
    except AssertionError as exc:controls.append(['altered_primitive',str(exc)])
    else:raise AssertionError('altered-primitive control was accepted')
    return {'regimes':out,'positive_control':'both obstructions survive at (2,4,3)',
            'must_fail_controls':controls}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    out=run();Path(args.output).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in r.items() if k!='records'} for r in out['regimes']],indent=2))
