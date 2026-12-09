#!/usr/bin/env python3
"""Exact cost inventory for the31 no-fixed-state P5 eight-state acts."""
from pathlib import Path
from collections import Counter
from itertools import product,permutations
from math import factorial,prod
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/'monoid/certificates/p5_small_targets/right_acts_8.json'
z=json.loads(P.read_text());rows=[]
for ri,record in enumerate(z['acts']):
 F=record['maps'];s=8
 if any(all(f[x]==x for f in F) for x in range(s)):continue
 core=set(sum(F,[]));pairs=sorted({(F[0][x],F[1][x]) for x in core})
 assert all(x!=y for x,y in pairs)
 v={x:i for i,p in enumerate(pairs) for x in p};b=len(pairs)
 types=[(v[F[0][x]],v[F[2][x]]) for x in range(s)]
 tail=[x for x in range(s) if x not in core]
 counts=Counter(types);tailcounts=Counter(types[x] for x in tail)
 end=0
 for sigma in product(range(b),repeat=b):
  end+=prod(counts[sigma[types[x][0]],sigma[types[x][1]]] for x in tail)
 aut=0
 for sigma in permutations(range(b)):
  if Counter({(sigma[i],sigma[j]):n for (i,j),n in tailcounts.items()})==tailcounts:
   aut+=prod(factorial(n) for n in tailcounts.values())
 gate='unique_double_core_sign' if b==1 else 'full_regular_core_wedge' if not tail else None
 rows.append({'right_index':ri,'double_cores':b,'transients':len(tail),
              'endomorphisms':end,'automorphisms':aut,'analytic_gate':gate})
assert len(rows)==31
out={'status':'PASS_EXACT_NORMAL_FORM_COST_INVENTORY','states':8,
     'input_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),
     'all_right_normal_forms':len(z['acts']),'no_fixed_state_forms':len(rows),
     'remaining_forms':sum(r['analytic_gate'] is None for r in rows),
     'maximum_remaining_centralizer':max(r['endomorphisms'] for r in rows if r['analytic_gate'] is None),
     'rows':rows}
(ROOT/'monoid/certificates/p5_double18_cost_inventory.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
