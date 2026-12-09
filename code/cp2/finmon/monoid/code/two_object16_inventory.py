#!/usr/bin/env python3
"""Exact Hom-cardinality inventory after choosing a positive-H2 corner.
The arithmetic enumeration is independent of either action producer.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
p5={(5,7,4),(5,6,5),(5,5,6),(5,4,7),(5,3,8)}
finite={(8,4,4),(7,5,4),(6,6,4),(8,3,5),(7,4,5),(6,5,5),(7,3,6),(6,4,6)}
rows=[]
for m in range(5,16):
 for n in range(1,16):
  for s in range(1,16):
   if m+n+s!=16:continue
   if s==1:gate='singleton_join'
   elif s==2:gate='CP2:A-high-two-cross'
   elif s==3:gate='CP2:A-three-cross-reduction'
   elif n==1:
    gate='CP2:A-bounded-nine-acts' if m<=9 else 'CP2:A-ten-six-state-rational' if m==10 else 'CP2:A-four-state-small'
    assert m<=11 and (m!=11 or s==4)
   elif n==2:
    gate='exact_orbit_quotient+CP2:A-bounded-nine-acts' if m<=9 else 'exact_orbit_quotient+CP2:A-ten-six-state-rational'
    assert m<=10 and (m!=10 or s==4)
   elif (m,n,s) in p5:gate='CP2:A-P5-source-sixteen'
   elif (m,n,s) in finite:gate='CP2:A-triangular-sixteen-finite-profiles'
   elif (m,n,s)==(6,3,7):gate='CP2:A-baseline-right-zero-three-six+exact_orbit_quotient'
   else:assert (m,n,s)==(9,3,4);gate='CP2:A-right-zero-four-states'
   rows.append({'profile':[m,n,s],'gate':gate})
assert len(rows)==55
required={tuple(x['profile']) for x in rows if x['profile'][1]>=3 and x['profile'][2]>=4}
assert required==p5|finite|{(6,3,7),(9,3,4)}
result={'status':'PASS_COMPLETE_ARITHMETIC_INVENTORY','total_arrows':16,'profiles_after_positive_source_choice':55,'residual_profiles_with_both_corners_at_least3_and_states_at_least4':sorted(required),'rows':rows,'scope_note':'The group and projectivity arguments, individual theorem proofs and full action-certificate scopes are separate mathematical premises. This file certifies that their stated cardinality ranges exhaust the arithmetic cases. Identity padding is used separately to pass from <=16 to exactly16.'}
(ROOT/'certificates/two_object16_inventory.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profiles':len(rows),'residual_profiles':len(required)}))
