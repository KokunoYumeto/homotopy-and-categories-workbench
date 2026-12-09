#!/usr/bin/env python3
"""Identify the integral split source and verify its full algebra literally."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
CAT=Path('/tmp/FINMON_CP2_triangular_inputs/sources_6.tsv')
PROOF=ROOT/'acyclic/notes/six_constant_idempotent_integral.tex'
OUT=ROOT/'acyclic/outputs/six_constant_idempotent_source_verified.json'

def rec(p):
 p=Path(p);b=p.read_bytes()
 return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}

tested=[];witnesses=[]
for line in CAT.read_text().splitlines():
 fields=line.split('\t');index,n=int(fields[0]),int(fields[1]);assert n==6
 flat=[int(x,36)for x in fields[4]];assert len(flat)==36
 T=[flat[i*6:(i+1)*6]for i in range(6)]
 assert T[0]==list(range(6))and all(T[i][0]==i for i in range(6))
 assert all(T[T[i][j]][k]==T[i][T[j][k]]for i in range(6)for j in range(6)for k in range(6))
 ideals=[{T[T[x][m]][y]for x in range(6)for y in range(6)}for m in range(6)]
 K=set.intersection(*ideals);assert len(K)==4
 a=next(x for x in range(1,6)if x not in K)
 choices=[e for e in sorted(K)if T[a][a]==a and T[e][e]==e
  and all(T[a][k]==T[e][k]and T[k][a]==T[k][e]for k in K)]
 tested.append({'source_index':index,'a':a,'matching_band_idempotents':choices})
 for e in choices:
  pi=[e if x==a else x for x in range(6)]
  P=sorted(set(range(6))-{a})
  assert all(T[x][y]in P for x in P for y in P)
  assert all(pi[T[x][y]]==T[pi[x]][pi[y]]for x in range(6)for y in range(6))
  def mul(v,w):
   z=[0]*6
   for i in range(6):
    for j in range(6):z[T[i][j]]+=v[i]*w[j]
   return z
  basis=[[int(i==j)for i in range(6)]for j in range(6)]
  h=[int(i==a)-int(i==e)for i in range(6)]
  p=[int(i==0)-h[i]for i in range(6)]
  assert mul(h,h)==h and mul(p,p)==p
  assert mul(h,p)==mul(p,h)==[0]*6
  assert all(mul(h,b)==mul(b,h)for b in basis)
  assert all(mul(h,basis[k])==mul(basis[k],h)==[0]*6 for k in K)
  assert mul(h,basis[a])==mul(basis[a],h)==h
  assert all(mul(p,basis[k])==mul(basis[k],p)==basis[k]for k in K)
  assert sum(h)==0 and sum(p)==1
  witnesses.append({'source_index':index,'identity':0,'a':a,'e':e,'band':sorted(K),
   'quotient_monoid_elements':P,'quotient_map':pi,'h':h,'p':p,
   'associativity_equations':216,'quotient_functor_equations':36,
   'centrality_equations':6,'integral_projector_and_band_equations':'PASS'})
assert len(tested)==5 and [w['source_index']for w in witnesses]==[1]
result={'status':'PASS_LITERAL_SIX_CONSTANT_IDEMPOTENT_INTEGRAL_SPLIT_SOURCE',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(__file__),'catalog':rec(CAT),
 'proof':rec(PROOF),'tested_sources':tested,'witnesses':witnesses,
 'scope':'Literal index1 identification and all corner/ring equations. Arbitrary-state integral basis and topology are established in the separately reviewed complete proof; no unexecuted finite scope is adopted.'}
with OUT.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(rec(OUT)))
