#!/usr/bin/env python3
"""Add only the newly closed6/4/8 piece; preserve every predecessor manifest."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
old=ROOT/'monoid/code/join_two_object18_current_v4.py';new=ROOT/'monoid/code/join_two_object18_current_v5.py'
block=""" elif profile==(6,4,8):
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
 else:
  q=OUT/f'm{m}_n{n}_s{s}_band.complete_verified.json'
"""
changes=[(" else:\n  q=OUT/f'm{m}_n{n}_s{s}_band.complete_verified.json'\n",block),
 ("q=Path(x['path']);d=bound.setdefault(str(q),info(q))","q=Path(x['path'])\n   if str(q) not in bound:bound[str(q)]=info(q)\n   d=bound[str(q)]")]
text=old.read_text()
for a,b in changes:assert text.count(a)==1;text=text.replace(a,b)
assert not new.exists();new.write_text(text)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
receipt={'status':'PASS_EXACT_TWO_EDIT_SEVENTEENTH_BUDGET_MANIFEST','parent':info(old),'new_source':info(new),'replacements':[{'old':a,'new':b} for a,b in changes],
 'cache_note':'Each immutable bound path is hashed once per complete join, rather than evaluating the default argument on every repeated reference. All subsequent stored SHA/length comparisons remain unchanged.','program':info(Path(__file__))}
(ROOT/'monoid/certificates/two_object18_current_v5_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(info(new)))
