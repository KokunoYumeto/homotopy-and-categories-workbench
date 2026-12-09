#!/usr/bin/env python3
"""Separate immutable18/22 and19/22 coverage joins; historical paths untouched."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def derive(parent,child,old,new,out):
 assert not child.exists() and not out.exists();s=parent.read_text();assert s.count(old)==1;s=s.replace(old,new);child.write_text(s)
 d={'status':'PASS_EXACT_SINGLE_BRANCH_MANIFEST_EXTENSION','parent':info(parent),'new_source':info(child),'replacements':[{'old':old,'new':new}],'program':info(Path(__file__))}
 out.write_text(json.dumps(d,indent=2)+'\n')
seven=''' elif profile==(7,3,8):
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
'''
ten=''' elif profile==(10,4,4):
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
'''
anchor=" else:\n  q=OUT/f'm{m}_n{n}_s{s}_band.complete_verified.json'"
for version,block in [(6,seven),(7,ten)]:
 derive(ROOT/f'monoid/code/join_two_object18_current_v{version-1}.py',ROOT/f'monoid/code/join_two_object18_current_v{version}.py',anchor,block+anchor,ROOT/f'monoid/certificates/two_object18_current_v{version}_derivation.json')
print(json.dumps({'sources':[info(ROOT/f'monoid/code/join_two_object18_current_v{v}.py') for v in [6,7]]}))
