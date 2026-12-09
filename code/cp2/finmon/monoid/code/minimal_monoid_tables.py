#!/usr/bin/env python3
"""Publish and check both ordinary isomorphism classes at the minimum."""
from pathlib import Path
from itertools import product
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'certificates/cp23_candidate_1412.json';r=json.loads(source.read_text());T=r['table'];n=len(T)
assert n==23
op=[[T[y][x] for y in range(n)] for x in range(n)]
models=[]
for name,A in [('CP23',T),('CP23_opposite',op)]:
    assert A[0]==list(range(n)) and all(A[x][0]==x for x in range(n))
    assert all(A[A[x][y]][z]==A[x][A[y][z]] for x,y,z in product(range(n),repeat=3))
    ideals=[{A[A[a][x]][b] for a,b in product(range(n),repeat=2)} for x in range(n)]
    K=set.intersection(*ideals);assert len(K)==15 and K==set(range(1,16))
    left={tuple(sorted(A[a][x] for a in range(n))) for x in K}
    left_sets={frozenset(A[a][x] for a in range(n)) for x in K}
    right_sets={frozenset(A[x][a] for a in range(n)) for x in K}
    model={'name':name,'identity':0,'order':n,'table':A,'minimal_ideal':sorted(K),
      'principal_left_ideal_sizes':sorted({len(S) for S in left_sets}),
      'principal_right_ideal_sizes':sorted({len(S) for S in right_sets}),
      'number_minimal_left_ideals':len(left_sets),'number_minimal_right_ideals':len(right_sets)}
    path=ROOT/'certificates'/f'{name}_table.tsv'
    with path.open('w',newline='') as stream:
        out=csv.writer(stream,delimiter='\t');out.writerow(['left\\right']+list(range(n)))
        for x,row in enumerate(A):out.writerow([x]+row)
    model['table_file']=path.name;model['table_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();models.append(model)
assert models[0]['principal_left_ideal_sizes']!=models[1]['principal_left_ideal_sizes']
answer={'status':'PASS','ordinary_isomorphism_classes':2,'classes_up_to_isomorphism_and_anti_isomorphism':1,
        'classification_proof':'sections_global.tex, A:monoid-minimum23-classification',
        'original_integral_CP2_certificate':source.name,'original_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'opposite_homotopy_comparison':'Reverse every nerve simplex and its barycentric coordinates; this gives a realization homeomorphism.',
        'models':models}
path=ROOT/'certificates/minimal_monoids.json';path.write_text(json.dumps(answer,indent=2)+'\n')
print(json.dumps({k:v for k,v in answer.items() if k!='models'},indent=2))
