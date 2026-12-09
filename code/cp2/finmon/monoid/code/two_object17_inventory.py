#!/usr/bin/env python3
"""Exact17-arrow arithmetic and conservative current finite-scope status.
Rows are positive-source scopes, after choosing a positive-H2 corner by
opposition. A scope is complete only after producer+independent scope+literal
bar+exact-table-linkage checks; dependencies on opposite P5 scopes remain explicit.
"""
from pathlib import Path
import json,datetime
ROOT=Path(__file__).resolve().parents[2];MON=ROOT/'monoid';GEN=Path('/tmp/FINMON_CP2_triangular17_runs');P5=Path('/tmp/FINMON_CP2_p5_seventeen');R9=Path('/tmp/FINMON_CP2_positive_nine')
def read(p):
 try:return json.loads(p.read_text())
 except (OSError,ValueError):return None
def piece(prefix):
 run=read(Path(str(prefix)+'.out'));scope=read(Path(str(prefix)+'.scope_verified.json'));lit=read(Path(str(prefix)+'.literal_verified.json'));join=read(Path(str(prefix)+'.stream_join_verified.json'))
 good=run and run.get('status')=='COMPLETE' and run.get('unexcluded')==0 and all(x and x.get('status')=='PASS' for x in [scope,lit,join])
 if good:
  assert run['retained']==lit['records']==join['retained_literal_categories_matched']
  assert run.get('biset_state_orbits',run.get('state_orbits'))==join['action_orbits_read']
  for key in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','raw_actions','state_orbits','wrong_H1','wrong_H2','proper_biset_retracts']:
   if key in run and key in scope:assert run[key]==scope[key],(prefix,key)
  assert run['square_zero']==scope.get('square_zero',scope.get('retained_zero_square'))
  assert run['positive_H3']==scope.get('positive_H3',scope.get('retained_positive_H3'))
 return {'prefix':str(prefix),'complete':bool(good),'producer_complete':bool(run and run.get('status')=='COMPLETE'),'scope_pass':bool(scope and scope.get('status')=='PASS'),'literal_pass':bool(lit and lit.get('status')=='PASS'),'exact_linkage_pass':bool(join and join.get('status')=='PASS'),'producer':run}
triples=[(m,n,17-m-n) for m in range(5,16) for n in range(1,17-m) if 17-m-n>=1];assert len(triples)==66
residual=[t for t in triples if t[1]>=3 and t[2]>=4];assert len(residual)==21
rows=[]
for m,n,s in residual:
 z={'positive_source_profile':[m,n,s]}
 if (m,n,s) in [(5,3,9),(6,3,8)]:z.update(status='PROVED_ANALYTIC',theorem='CP2:A-baseline-right-zero-three-six')
 elif (m,n,s)==(10,3,4):z.update(status='PROVED_ANALYTIC',theorem='CP2:A-right-zero-four-states')
 elif (m,n,s)==(5,5,7):z.update(status='PROVED_PRIOR_COMPLETE',theorem='CP2:A-five-five-seven')
 else:
  if m==5:pieces=[piece(P5/f'p5_n{n}_s{s}')]
  else:
   suffix='_full_retract' if (m,n,s) in [(7,3,7),(9,3,5),(9,4,4)] else '_large_end' if (m,n,s)==(6,4,7) else ''
   pieces=[piece(GEN/f'm{m}_n{n}_s{s}{suffix}')]
   if n==5:pieces.append(piece(P5/f'p5_n{m}_s{s}'))
   if m==9:
    pieces += [piece(R9/f'c2_rees_{b}_n{n}_s{s}') for b in [0,1]]
  z.update(status='PROVED_FINITE_SCOPE' if all(q['complete'] for q in pieces) else 'PENDING_COMPLETE_CHECKS',finite_pieces=pieces)
 rows.append(z)
result={'status':'EXACT_ARITHMETIC_AND_CONSERVATIVE_STATUS','arithmetic_total':66,'ordinary_or_order_two_opposite_corner_gate':'CP2:A-act-cones-through-seventeen','small_cross_gate':'CP2:A-three-cross-reduction and CP2:A-high-two-cross','residual_profiles':21,'completed_residual_positive_source_scopes':sum(r['status']!='PENDING_COMPLETE_CHECKS' for r in rows),'residual_scope_rows':rows,'scope_note':'This does not claim all two-object17 profiles until every residual row is proved. Strong two-object support uses the separate reviewed strong-support theorem.'}
(MON/'certificates/two_object17_inventory.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='residual_scope_rows'}))
