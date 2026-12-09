#!/usr/bin/env python3
"""All row/column-induced isomorphisms between the two faithful witnesses.

Any isomorphism preserves the characteristic minimal rectangular band. Its
restriction there is a row permutation and column permutation. Faithfulness
of the actor representation then determines it on the entire monoid, so the
720 cases tested per pair are exhaustive, not a heuristic invariant test.
"""
from pathlib import Path
from itertools import permutations,product
import json

ROOT=Path(__file__).resolve().parents[1]


def main():
    ids=(1412,1651);models={i:json.loads((ROOT/'certificates'/f'cp23_candidate_{i}.json').read_text()) for i in ids}
    rows=list(permutations(range(3)));cols=list(permutations(range(5)));result=[]
    for src,dst in product(ids,repeat=2):
        A=[tuple(map(tuple,a)) for a in models[src]['actors']];B=[tuple(map(tuple,a)) for a in models[dst]['actors']];where={a:i for i,a in enumerate(B)}
        maps=[]
        for p,q in product(rows,cols):
            pi=[p.index(i) for i in range(3)];qi=[q.index(j) for j in range(5)]
            conjugate=[(tuple(p[s[pi[i]]] for i in range(3)),tuple(q[t[qi[j]]] for j in range(5))) for s,t in A]
            if set(conjugate)!=set(B):continue
            phi=[where[a] for a in conjugate]
            assert sorted(phi)==list(range(23))
            for a,b in product(range(23),repeat=2):assert phi[models[src]['table'][a][b]]==models[dst]['table'][phi[a]][phi[b]]
            maps.append({'row_permutation':p,'column_permutation':q,'element_map':phi})
        result.append({'source':src,'target':dst,'row_column_pairs_tested':720,'isomorphisms':maps})
    out={'status':'PASS','pairs':result,'anti_isomorphisms_between_listed_models':0,
      'anti_isomorphism_obstruction':'Minimal band has 3 rows and 5 columns; opposition swaps these unequal invariants.'}
    (ROOT/'certificates/cp23_isomorphisms.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
