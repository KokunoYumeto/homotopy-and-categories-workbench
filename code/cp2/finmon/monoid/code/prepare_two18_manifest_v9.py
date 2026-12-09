#!/usr/bin/env python3
"""Add only the complete9/3/6 branch; preserve every historical manifest."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'monoid/code/join_two_object18_current_v8.py'
NEW=ROOT/'monoid/code/join_two_object18_current_v9.py'
OUT=ROOT/'monoid/certificates/two_object18_current_v9_derivation.json'
assert not NEW.exists() and not OUT.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
needle=' elif profile==(10,4,4):\n'
insert=""" elif profile==(9,3,6):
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
"""
text=OLD.read_text();assert text.count(needle)==1
NEW.write_text(text.replace(needle,insert+needle));assert NEW.read_text().replace(insert,'',1)==text
d={'status':'PASS_EXACT_ONE_ADDITIVE_BRANCH_DERIVATION','parent':info(OLD),'derived':info(NEW),
   'edits':[{'anchor':needle,'insert_before':insert}],'new_scope':[9,3,6],
   'preservation':'All earlier sources and output paths are unchanged. Invoke only with a new versioned21-budget snapshot path.',
   'deriver':info(Path(__file__))}
OUT.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(info(OUT)))
