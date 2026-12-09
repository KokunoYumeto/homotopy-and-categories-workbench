#!/usr/bin/env python3
import json,itertools
from pathlib import Path
import numpy as np,sympy as sp
ROOT=Path(__file__).parent

def augmented(f,n):
    e=np.concatenate([np.zeros((n-1,1),dtype=int),np.eye(n-1,dtype=int)],axis=1)
    return np.column_stack([e[:,f[i]]-e[:,f[0]]for i in range(1,n)])

def conjugate(f,perm):
    inverse=[perm.index(i)for i in range(len(perm))]
    return tuple(perm[f[inverse[i]]]for i in range(len(perm)))

def canonical(actions,p,q):
    extras=[(z['L'],z['R'])for z in actions if not(len(set(z['L']))==len(set(z['R']))==1)]
    def code(f,n):
        out=0
        for a in f:out=out*n+a
        return out
    return min(tuple(sorted(code(conjugate(L,px),p)*q**q+code(conjugate(R,py),q)for L,R in extras))for px in itertools.permutations(range(p))for py in itertools.permutations(range(q)))

def main():
    amb=json.loads((ROOT/'AUDITS_1_20261209_mod3_ambient_pairs_result.json').read_text())['ambients']
    maps=json.loads((ROOT/'AUDITS_1_20261209_pair_census_maps.json').read_text())
    candidates=[json.loads(z)for z in (ROOT/'AUDITS_1_20261209_pair_census_candidates.jsonl').read_text().splitlines()]
    sur=json.loads((ROOT/'AUDITS_1_20261209_pair_square_survivors.json').read_text())
    records=[];classes={}
    for s in sur:
        c=candidates[s['candidate_index']];a=amb[s['ambient_index']];p,q=a['p'],a['q']
        labels=[0]+a['minimal_ideal']+[maps[s['ambient_index']]['extra_labels'][i]for i in c['nonideal_indices']]
        assert len(labels)==len(set(labels))==s['size'];pos={v:i for i,v in enumerate(labels)}
        table=[[pos[a['table'][u][v]]for v in labels]for u in labels]
        actions=[a['actions'][i]for i in labels]
        equations=[]
        for z in actions:
            F=augmented(z['L'],p);G=augmented(z['R'],q)
            equations.extend(np.kron(F.T,np.eye(q-1,dtype=int))-np.kron(np.eye(p-1,dtype=int),G.T))
        ns=sp.Matrix(equations).nullspace();dimension=len(ns)
        key=canonical(actions,p,q);cid=classes.setdefault((p,q,key),len(classes))
        rec={**s,'p':p,'q':q,'rational_H2_dimension':dimension,'isomorphism_class':cid,'canonical_nonideal_codes':list(key),
             'identity':0,'table':table,'actions':actions,'X':a['X'],'Y':a['Y']}
        if ns:rec['rational_phi']=[[str(ns[0][r+(q-1)*col])for col in range(p-1)]for r in range(q-1)]
        records.append(rec);print(json.dumps({k:v for k,v in rec.items()if k not in ['table','actions','X','Y','rational_phi','canonical_nonideal_codes']}),flush=True)
    result={'scope':'remaining reduced finite-field square candidates','records':records,'isomorphism_classes':len(classes)}
    (ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
