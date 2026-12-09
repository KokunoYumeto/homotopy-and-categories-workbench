#!/usr/bin/env python3
"""Literal, no-producer source witness for the central-idempotent cut."""
from pathlib import Path
import hashlib,json
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[2]
CAT=Path('/tmp/FINMON_CP2_triangular_inputs/sources_6.tsv')
PROOF=ROOT/'acyclic/notes/six_central_idempotent_reduction.tex'
OUT=ROOT/'acyclic/outputs/six_central_idempotent_source_verified.json'

def rec(p):
 p=Path(p);b=p.read_bytes()
 return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}

witnesses=[]
tested=[]
for line in CAT.read_text().splitlines():
 fields=line.split('\t');index,n=int(fields[0]),int(fields[1])
 assert n==6
 flat=[int(x,36)for x in fields[4]]
 assert len(flat)==36
 T=[flat[i*6:(i+1)*6]for i in range(6)]
 assert T[0]==list(range(6)) and all(T[i][0]==i for i in range(6))
 assert all(T[T[i][j]][k]==T[i][T[j][k]]for i in range(6)for j in range(6)for k in range(6))
 # Reconstruct the minimal ideal directly as a principal two-sided ideal.
 ideals=[{T[T[x][m]][y]for x in range(6)for y in range(6)}for m in range(6)]
 K=set.intersection(*ideals)
 assert len(K)==4 and all(T[x][x]==x for x in K)
 outside=sorted(set(range(6))-K);assert outside[0]==0 and len(outside)==2
 a=outside[1]
 passed=(T[a][a]==a and all(T[a][e]==T[e][a]==e for e in K))
 tested.append({'source_index':index,'outside_actor':a,'central_idempotent_type':passed})
 if not passed:continue
 P=sorted({0}|K);pi=[0 if x==a else x for x in range(6)]
 assert all(T[x][y]in P for x in P for y in P)
 assert all(pi[T[x][y]]==T[pi[x]][pi[y]]for x in range(6)for y in range(6))
 assert all(T[pi[x]][a]==T[a][x]for x in range(6))
 assert all(T[a][x]==T[x][a]for x in range(6))
 labels=None
 import itertools
 for order in itertools.permutations(sorted(K)):
  if all(T[order[2*i+j]][order[2*k+l]]==order[2*i+l]
         for i in range(2)for j in range(2)for k in range(2)for l in range(2)):
   labels=list(order);break
 assert labels is not None
 witnesses.append({'source_index':index,'identity':0,'a':a,'band_00_01_10_11':labels,
                   'unital_submonoid':P,'quotient_map':pi,'table_word':fields[4],
                   'associativity_equations':216,'quotient_functor_equations':36,
                   'naturality_corner_equations':6,'rectangular_band_equations':16})
assert len(tested)==5 and [w['source_index']for w in witnesses]==[3]
result={'status':'PASS_LITERAL_SIX_CENTRAL_IDEMPOTENT_SOURCE_AND_ALL_QUOTIENT_NATURALITY_EQUATIONS',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(__file__),'catalog':rec(CAT),
 'proof':rec(PROOF),'tested_sources':tested,'witnesses':witnesses,
 'dependencies':[rec(ROOT/'sections/cut_retracts.tex'),rec(ROOT/'sections/global_seventeen.tex')],
 'scope':'Literal source identification and corner equations only. The standalone proof supplies every-state extreme-cut argument; no unexecuted finite profile is declared complete.'}
with OUT.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(rec(OUT)))
