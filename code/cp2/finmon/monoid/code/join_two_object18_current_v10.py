#!/usr/bin/env python3
"""Publish an exact partial coverage join; unfinished runs are never exclusions."""
from pathlib import Path
import argparse,datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work')
OUT=BASE/'monoid_two18_oriented';INPUTS=BASE/'monoid_two18_inputs'
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
bound={}
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   q=Path(x['path'])
   if str(q) not in bound:bound[str(q)]=info(q)
   d=bound[str(q)]
   assert d['sha256']==x['sha256'],str(q)
   if 'bytes' in x:assert d['bytes']==x['bytes'],str(q)
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
inventory_path=INPUTS/'oriented18_cost_inventory.json';inventory=read(inventory_path)
expected={(5,4,9),(5,5,8),(5,6,7),(5,7,6),(6,4,8),(6,5,7),(6,6,6),(6,7,5),
 (7,3,8),(7,4,7),(7,5,6),(7,6,5),(7,7,4),(8,3,7),(8,4,6),(8,5,5),(8,6,4),
 (9,3,6),(9,4,5),(9,5,4),(10,3,5),(10,4,4)}
assert {tuple(x['profile']) for x in inventory['profiles']}==expected
assert len(inventory['profiles'])==22
c2path=BASE/'monoid_two18_c2/complete_scope_independent_review_bindings.json';c2=read(c2path)
assert c2['status']=='PASS_C2_SOURCE18_COMPLETE_JOIN_AND_INDEPENDENT_REFEREE_BINDINGS';verify(c2)
c2full=read(Path(c2['own_complete_scope']['path']));verify(c2full)
c2profiles={tuple(x['profile']):x for x in c2full['profiles']}
rootbuildpath=ROOT/'outputs/oriented18_root_reproducible_builds.json';rootbuild=read(rootbuildpath);verify(rootbuild)
firstpath=OUT/'first_two_v1_runs_binding_verified.json';first=read(firstpath);verify(first)
mixedpath=BASE/'monoid_two18_p5/p5_mixed_s8.row_complete_verified.json';mixed=read(mixedpath);verify(mixed)
doublepath=BASE/'monoid_two18_p5/p5_p5_s8.complete_verified.json';double=read(doublepath);verify(double)
assert str(mixed['status']).startswith('PASS') and str(double['status']).startswith('PASS')
rootjoinpath=ROOT/'outputs/post12_two_object_root_joins.json';rootjoin=read(rootjoinpath);verify(rootjoin)
assert str(rootjoin['status']).startswith('PASS')
rows=[]
for source in inventory['profiles']:
 profile=tuple(source['profile']);m,n,s=profile
 row={'profile':list(profile),'band_source_classes':source['band_sources'],
      'nontrivial_group_source_classes':source['separate_C2_sources'],
      'required_opposite_classes':source['required_opposite_monoids']}
 if source['separate_C2_sources']:
  assert profile in c2profiles and c2profiles[profile]['source_classes']==source['separate_C2_sources']
  row['nontrivial_group_piece']={'status':'COMPLETE_VERIFIED','receipt':info(c2path),'counts':c2profiles[profile]}
 else:row['nontrivial_group_piece']={'status':'NOT_REQUIRED'}
 if profile==(5,5,8):
  row['band_piece']={'status':'COMPLETE_VERIFIED_UNRESTRICTED_PROFILE',
   'receipts':[info(mixedpath),info(doublepath),info(rootjoinpath)]}
 elif profile==(5,4,9):
  q=OUT/'p5_n4_s9.complete_verified.json'
  if q.exists():
   d=read(q);assert str(d['status']).startswith('PASS');verify(d)
   row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE','receipt':info(q),'counts':d['producer']}
  else:
   q=OUT/'nilpotent_four_corner/p5_n4_s9_nilpotent.forced_complete_verified.json'
   if q.exists():
    d=read(q);verify(d)
    assert d['status']=='PASS_COMPLETE_JOINTLY_ORIENTED_P5_NINE_STATE_WITH_GRAPH_CHAIN_GATE'
    assert tuple(d['profile'])==profile and source['band_sources']==1 and source['required_opposite_monoids']==6
    a=d['producer'];b=d['independent_checks']['scope']['result']
    lit=d['independent_checks']['literal']['result'];link=d['independent_checks']['stream_join']['result']
    assert a['status']=='COMPLETE' and b['status']==lit['status']==link['status']=='PASS'
    assert a['all_target_monoids']==b['complete_ordinary_target_catalog']==35
    assert a['nonprojective_targets']==6 and a['right_normal_forms']==b['right_normal_forms']==62
    assert b['enumerated_scopes']==54
    gates={'acyclic_target_single_double_core':6,'four_corner_graph_chains':270,'row_independent_core':42}
    assert a['analytic_scope_gates']==b['analytic_scope_gates']==gates
    assert b['enumerated_scopes']+sum(gates.values())==62*6
    for k in ['raw_actions','state_orbits','wrong_H1','wrong_H2']:assert a[k]==b[k]
    assert a['raw_actions']==1003537 and a['state_orbits']==189281
    assert a['state_orbits']==a['wrong_H1']+a['wrong_H2']+a['retained']
    assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==link['retained_literal_categories_matched']==71601
    assert a['square_zero']==b['retained_zero_square']==lit['square_zero']==71601
    assert a['positive_H3']==b['retained_positive_H3']==lit['positive_H3']==0
    assert a['state_orbits']==link['action_orbits_read'] and a['unexcluded']==lit['unexcluded_records']==0
    assert d['producer_execution']['observed_exit_code']==0
    for checked in d['independent_checks'].values():assert checked['execution']['observed_exit_code']==0
    reviews=[ROOT/'outputs/p5_nilpotent_root_closed_nine.json',
             ROOT/'acyclic/outputs/p5_nilpotent_engines_independent_review_forced_nine.json']
    for rp in reviews:
     review=read(rp);assert str(review['status']).startswith('PASS');verify(review)
    assert str(q) in bound and bound[str(q)]['sha256']==sha(q)
    row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_WITH_GRAPH_CHAIN_GATE',
     'receipt':info(q),'independent_final_reviews':[info(rp) for rp in reviews],
     'finite_counts':a,'finite_opposite_classes':1,'proved_graph_opposite_classes':5,
     'right_opposite_scope_partition':{'total':372,'finite':54,**gates},
     'scope_note':'Complete catalog of six required opposite monoids: the five graph-chain cases are excluded by proof; the unique nilpotent case is independently enumerated. Earlier incomplete scalar scope attempts are unused.'}
   else:row['band_piece']={'status':'PENDING_SEPARATE_NINE_STATE_ENGINE','closed_receipt_exists':False}
 elif profile==(6,4,8):
  q=OUT/'combined_small_corners/m6_n4_s8_combined.digit_complete_verified.json'
  d=read(q);verify(d)
  assert d['status']=='PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_COMBINED_SMALL_CORNER_PARTITION' and tuple(d['profile'])==profile
  a=d['producer'];b=d['independent_checks']['scope'];lit=d['independent_checks']['literal'];link=d['independent_checks']['stream_join']
  assert a['status']=='COMPLETE' and b['status']==lit['status']==link['status']=='PASS'
  assert a['source_monoids']==source['band_sources']==5 and a['nonprojective_targets_including_P5']==source['required_opposite_monoids']==6
  assert source['separate_C2_sources']==d['separate_C2_source_classes_still_required_for_profile']==0
  assert d['source_class_partition']['all']==5 and d['source_class_partition']['semicentral_after_graph']==1
  assert d['source_class_partition']['integral_pair_after_previous']==1 and d['source_class_partition']['finite_source_classes']==3
  for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','proper_biset_retracts','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:assert a[k]==b[k],(profile,k)
  assert a['biset_state_orbits']==sum(a[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])==70824
  assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==link['retained_literal_categories_matched']==3676
  assert a['square_zero']==lit['square_zero']==3674 and a['positive_H3']==lit['positive_H3']==2
  assert a['biset_state_orbits']==link['action_orbits_read']==b['full_left_stream_records']
  assert a['right_action_state_orbits']==link['right_action_orbits_read']==394
  assert a['unexcluded']==lit['unexcluded_records']==0
  assert b['analytically_omitted_left_records']==b['analytically_omitted_left_scopes']==b['omitted_reported_raw_weights']==0
  assert len(d['executions'])==4 and all(x['observed_exit_code']==0 for x in d['executions'].values())
  row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_WITH_COMBINED_SOURCE_CUTS','receipt':info(q),'counts':a,
   'source_class_partition':d['source_class_partition'],'digit_control':d['digit_control'],
   'scope_note':'All six opposite classes are covered by the proved graph and nilpotent-action reductions plus independently complete residual scopes. Both failed lookup-based scope attempts are preserved and unused.'}
 elif profile==(7,3,8):
  q=ROOT/'monoid/certificates/seven_three_eight_analytic_complete.json';d=read(q);verify(d)
  assert d['status']=='PASS_COMPLETE_ORIENTED_SEVEN_THREE_EIGHT_ANALYTIC_SOURCE_PARTITION' and tuple(d['profile'])==profile
  assert d['positive_source_classes']==source['band_sources']==43
  assert d['nontrivial_minimal_group_source_classes']==source['separate_C2_sources']==0
  assert d['remaining_source_indices']==[] and len(d['source_rows'])==43
  assert [x['source_index'] for x in d['source_rows']]==list(range(43))
  expected_partition={'projective_or_local_graph':28,'semicentral_retract':1,'integral_idempotent_pair':5,
   'stable_first_syzygy':1,'triangular_graph_quotient':6,'pure_two_column_band_graph':1,'pure_two_by_three_all_states':1}
  assert d['source_class_partition']==expected_partition and sum(expected_partition.values())==43
  assert d['canonical_positive_set_exact_equality'] is True and d['all_source_associativity_equations']==14749
  assert len(d['required_opposite_classes'])==source['required_opposite_monoids']==1 and d['ordinary_target_classes']==7
  row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_BY_ANALYTIC_SOURCE_PARTITION','receipt':info(q),
   'source_class_partition':expected_partition,'remaining_source_indices':[],
   'scope_note':'All43source classes have exact sufficient proofs. The two actual arrow-reducing cuts use the proved<=17baseline; no partial action computation is a premise.'}
 elif profile==(8,3,7):
  q=ROOT/'monoid/certificates/eight_three_seven_analytic_complete.json';d=read(q);verify(d)
  assert d['status']=='PASS_COMPLETE_ORIENTED_EIGHT_THREE_SEVEN_ANALYTIC_SOURCE_PARTITION' and tuple(d['profile'])==profile
  assert d['positive_source_classes']==source['band_sources']==510
  assert d['nontrivial_minimal_group_source_classes']==source['separate_C2_sources']==0
  assert d['remaining_source_indices']==[] and len(d['source_rows'])==510
  assert [x['source_index'] for x in d['source_rows']]==list(range(510))
  expected_partition={'general_two_by_two_actor_quotient':492,'six_two_by_three_all_state_sources':6,
   'integral_idempotent_pair':1,'semicentral_retract':2,'two_column_two_outside_graph':9}
  assert d['source_class_partition']==expected_partition and sum(expected_partition.values())==510
  assert d['new_cuts_on_frozen_complement']=={'general_two_by_two_actor_quotient':56,'six_two_by_three_all_state_sources':6,'two_column_two_outside_graph':7}
  assert d['canonical_positive_set_exact_equality'] is True and d['all_source_associativity_equations']==261120
  assert d['two_by_two_quotient_multiplication_equations']==31488
  assert len(d['required_opposite_classes'])==source['required_opposite_monoids']==1 and d['ordinary_target_classes']==7
  row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_BY_ANALYTIC_SOURCE_PARTITION','receipt':info(q),
   'source_class_partition':expected_partition,'remaining_source_indices':[],
   'scope_note':'All510source classes have exact sufficient proofs. Three actual arrow-reducing cases use the proved<=17baseline; the other507use uniform product or bounded graph obstructions. No partial action computation is a premise.'}
 elif profile==(9,3,6):
  q=ROOT/'monoid/certificates/nine_three_six_complete.json';d=read(q);verify(d)
  assert d['status']=='PASS_COMPLETE_ORIENTED_NINE_THREE_SIX_ANALYTIC_BAND_AND_C2_JOIN' and tuple(d['profile'])==profile
  assert d['positive_band_source_classes']==source['band_sources']==8044
  assert d['nontrivial_minimal_group_source_classes']==source['separate_C2_sources']==2
  assert d['total_positive_source_classes']==8046
  assert d['remaining_band_source_indices']==[] and len(d['source_rows'])==8044
  assert [x['source_index'] for x in d['source_rows']]==list(range(8044))
  expected_partition={'general_two_by_two_actor_quotient':7784,'general_two_by_three_actor_quotient':129,
   'projective_row_actor_image':125,'original_local_three_dimensional_algebra':3,'source8038_all_states':1,
   'pure_two_by_four_six_state_rank_one_top':1,'pure_two_column_all_states':1}
  assert d['source_class_partition']==expected_partition and sum(expected_partition.values())==8044
  assert d['all_source_associativity_equations']==8044*729 and d['actual_quotient_multiplication_equations']==8042*81
  assert len(d['required_opposite_classes'])==source['required_opposite_monoids']==1 and d['ordinary_target_classes']==7
  assert d['C2_profile_counts']==c2profiles[profile]
  assert d['C2_profile_counts']['retained']==546 and d['C2_profile_counts']['square_zero']==406 and d['C2_profile_counts']['positive_H3']==140
  row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_BY_FULL_ANALYTIC_BAND_UNION_AND_C2_JOIN','receipt':info(q),
   'source_class_partition':expected_partition,'remaining_source_indices':[],'C2_profile_counts':d['C2_profile_counts'],
   'scope_note':'Complete8044band-source proof union and both nontrivial-group sources. Local boundedness applies only to original sources; all actor-image transfers use unconditional target products. No partial stream is a premise.'}
 elif profile==(10,3,5):
  q=ROOT/'monoid/certificates/ten_three_five_complete.json';d=read(q);verify(d)
  assert d['status']=='PASS_COMPLETE_ORIENTED_TEN_THREE_FIVE_BUDGET' and tuple(d['profile'])==profile
  assert d['band_source_classes']==source['band_sources']==157131
  assert d['nontrivial_minimal_group_source_classes']==source['separate_C2_sources']==14
  assert d['source_classes']==157145 and d['finite_source_classes']==44 and d['remaining_source_indices']==[]
  partition=d['source_class_partition'];assert sum(partition.values())==157131 and partition['finite_projected_scope']==44
  assert d['ordinary_target_classes']==7 and len(d['required_opposite_classes'])==source['required_opposite_monoids']==1
  assert d['C2_profile_counts']==c2profiles[profile]
  assert d['C2_profile_counts']['retained']==1563 and d['C2_profile_counts']['square_zero']==1241 and d['C2_profile_counts']['positive_H3']==322
  finite=read(Path(d['finite_scope']['path']));verify(finite)
  assert finite['status']=='PASS_FINAL44_S5_FINITE_SCOPE' and tuple(finite['profile'])==profile
  assert finite['projection']==d['projection'] and finite['producer']==d['producer']
  a=finite['producer'];b=finite['independent_checks']['scope'];lit=finite['independent_checks']['literal'];link=finite['independent_checks']['stream_join']
  assert a['status']=='COMPLETE' and b['status']==lit['status']==link['status']=='PASS'
  assert all(e['observed_exit_code']==0 for e in finite['executions'].values())
  assert a['source_monoids']==44 and a['right_action_state_orbits']==11344 and a['biset_state_orbits']==32450
  assert a['retained']==a['square_zero']==lit['records']==link['retained_literal_categories_matched']==3474
  assert a['positive_H3']==a['unexcluded']==lit['unexcluded_records']==0
  assert a['biset_state_orbits']==b['full_left_stream_records']==link['action_orbits_read']
  row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_WITH_EXACT44_FINITE_REMAINDER_AND_C2_JOIN','receipt':info(q),
   'source_class_partition':partition,'finite_source_classes':44,'remaining_source_indices':[],
   'finite_counts':a,'C2_profile_counts':d['C2_profile_counts'],
   'scope_note':'All157131band sources are exhausted by the exact proved complement and44independently checked finite sources. All14nontrivial-group sources are joined separately. Every retained literal category has its checked square or H3 obstruction. Historical incomplete attempts are not premises.'}
 elif profile==(10,4,4):
  q=ROOT/'monoid/certificates/ten_four_four_complete_join.json';joined=read(q);verify(joined)
  assert joined['status']=='PASS_DERIVED_COMPLETE_ORIENTED_BUDGET_WITH_COMPLETE_SEPARATE_C2_SOURCES' and tuple(joined['profile'])==profile
  d=read(Path(joined['complete_receipt']['path']));verify(d)
  assert d['status']=='PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_COMBINED_SMALL_CORNER_PARTITION'
  a=d['producer'];b=d['independent_checks']['scope'];lit=d['independent_checks']['literal'];link=d['independent_checks']['stream_join']
  assert a['status']=='COMPLETE' and b['status']==lit['status']==link['status']=='PASS'
  assert a['source_monoids']==source['band_sources']==157131
  assert a['nonprojective_targets_including_P5']==source['required_opposite_monoids']==6
  assert d['separate_C2_source_classes_still_required_for_profile']==source['separate_C2_sources']==14
  assert joined['C2_profile_counts']==c2profiles[profile]
  assert c2profiles[profile]['retained']==2458 and c2profiles[profile]['square_zero']==2066 and c2profiles[profile]['positive_H3']==392
  for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','proper_biset_retracts','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:assert a[k]==b[k],(profile,k)
  assert a['biset_state_orbits']==sum(a[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])==10551481
  assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==link['retained_literal_categories_matched']==1189875
  assert a['square_zero']==lit['square_zero']==1189875 and a['positive_H3']==lit['positive_H3']==0
  assert a['biset_state_orbits']==link['action_orbits_read']==b['full_left_stream_records']
  assert a['right_action_state_orbits']==link['right_action_orbits_read']==1422246
  assert a['unexcluded']==lit['unexcluded_records']==0
  assert b['analytically_omitted_left_records']==b['analytically_omitted_left_scopes']==b['omitted_reported_raw_weights']==0
  assert len(d['executions'])==4 and all(x['observed_exit_code']==0 for x in d['executions'].values())
  row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_WITH_COMBINED_SOURCE_CUTS_AND_C2_JOIN','receipt':info(q),
   'band_complete_receipt':joined['complete_receipt'],'counts':a,'C2_profile_counts':joined['C2_profile_counts'],
   'source_class_partition':d['source_class_partition'],
   'scope_note':'Full157131band-source piece and all14nontrivial-minimal-group source pieces are independently closed; no later stable or pure-band refinement is needed.'}
 else:
  q=OUT/f'm{m}_n{n}_s{s}_band.complete_verified.json'
  refined=OUT/f'm{m}_n{n}_s{s}_band.rowsign_complete_verified.json'
  if not refined.exists():refined=OUT/f'm{m}_n{n}_s{s}_band.rowsign_mask_complete_verified.json'
  if not q.exists() and refined.exists():
   d=read(refined);assert d['status']=='PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_PROVED_ROW_SIGN_SUBSET'
   verify(d);assert tuple(d['profile'])==profile
   a=d['producer'];b=d['independent_checks']['scope'];lit=d['independent_checks']['literal'];link=d['independent_checks']['stream_join']
   assert a['status']=='COMPLETE' and b['status']==lit['status']==link['status']=='PASS'
   assert a['source_monoids']==source['band_sources'] and a['nonprojective_targets_including_P5']==source['required_opposite_monoids']
   for k in ['raw_right_actions_over_band_forms','right_action_state_orbits']:assert a[k]==b[k]
   assert b['left_action_scopes']+b['analytically_omitted_left_scopes']==a['left_action_scopes']
   assert b['biset_state_orbits']+b['analytically_omitted_left_records']==a['biset_state_orbits']==b['full_left_stream_records']
   assert b['raw_left_actions']+b['omitted_reported_raw_weights']==a['raw_left_actions']
   for reason,k in [(-1,'proper_biset_retracts'),(0,'wrong_H1'),(1,'wrong_H2'),(2,'square_zero'),(3,'positive_H3')]:
    assert b[k]+b['analytically_omitted_reasons'].get(str(reason),0)==a[k]
   assert a['biset_state_orbits']==sum(a[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
   assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==link['retained_literal_categories_matched']
   assert a['biset_state_orbits']==link['action_orbits_read'] and a['unexcluded']==lit['unexcluded_records']==0
   assert d['scope_execution']['observed_exit_code']==0
   row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE_WITH_PROVED_SUBSET','receipt':info(refined),
    'full_original_counts':a,'independent_finite_counts':d['finite_left_partition'],
    'proved_omitted_counts':d['proved_omitted_left_partition']}
  elif q.exists():
   d=read(q);assert d['status']=='PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE'
   verify(d);assert tuple(d['profile'])==profile
   a=d['producer'];b=d['independent_checks']['scope'];lit=d['independent_checks']['literal'];link=d['independent_checks']['stream_join']
   assert a['status']=='COMPLETE' and b['status']==lit['status']==link['status']=='PASS'
   assert a['source_monoids']==source['band_sources'] and a['nonprojective_targets_including_P5']==source['required_opposite_monoids']
   for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
      'raw_left_actions','biset_state_orbits','proper_biset_retracts','wrong_H1','wrong_H2',
      'square_zero','positive_H3','analytic_scope_gates']:assert a[k]==b[k],(profile,k)
   assert a['biset_state_orbits']==sum(a[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
   assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==link['retained_literal_categories_matched']
   assert a['biset_state_orbits']==link['action_orbits_read']
   assert a['unexcluded']==lit['unexcluded_records']==0
   for k in ['square_zero','positive_H3']:assert a[k]==lit[k]
   row['band_piece']={'status':'COMPLETE_VERIFIED_ORIENTED_PIECE','receipt':info(q),'counts':a}
  else:
   pre=OUT/f'm{m}_n{n}_s{s}_band.prelaunch_verified.json'
   row['band_piece']={'status':'STARTED_NOT_CLOSED' if pre.exists() else 'NOT_STARTED',
                      'closed_receipt_exists':False}
   if pre.exists():row['band_piece']['prelaunch_snapshot']=info(pre)
 row['whole_oriented_budget_complete']=row['band_piece']['status'].startswith('COMPLETE_')
 rows.append(row)
closed=[x['profile'] for x in rows if x['whole_oriented_budget_complete']]
pending=[x['profile'] for x in rows if not x['whole_oriented_budget_complete']]
result={'status':'PASS_EXACT_PARTIAL_JOIN_NO_GLOBAL_EIGHTEEN_CLOSURE',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
 'profile_inventory':info(inventory_path),'required_oriented_budgets':22,
 'complete_oriented_budgets':len(closed),'remaining_oriented_budgets':len(pending),
 'closed_profiles':closed,'pending_profiles':pending,'profiles':rows,
 'complete_C2_source_pieces':34,'C2_complete_scope':info(c2path),
 'root_reproducible_builds':info(rootbuildpath),'first_two_v1_bindings':info(firstpath),
 'root_mixed_and_first_two_join':info(rootjoinpath),'distinct_file_bindings_rehashed':len(bound),
 'scope_note':'Closure is conditional on the proved joint orientation and verified <=17 baseline. A completed oriented budget is not an isolated unrestricted ordered-profile exclusion. No global two-object18 theorem is claimed until all22 budgets are closed.'}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['status','complete_oriented_budgets','remaining_oriented_budgets','closed_profiles']}),flush=True)
