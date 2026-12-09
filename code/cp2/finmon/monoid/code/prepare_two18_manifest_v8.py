#!/usr/bin/env python3
"""One exact additive branch; preserve all earlier manifests and sources."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'monoid/code/join_two_object18_current_v7.py'
NEW=ROOT/'monoid/code/join_two_object18_current_v8.py'
OUT=ROOT/'monoid/certificates/two_object18_current_v8_derivation.json'
assert not NEW.exists() and not OUT.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
needle=' elif profile==(10,4,4):\n'
insert=""" elif profile==(8,3,7):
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
"""
text=OLD.read_text();assert text.count(needle)==1
NEW.write_text(text.replace(needle,insert+needle))
assert NEW.read_text().replace(insert,'',1)==text
d={'status':'PASS_EXACT_ONE_ADDITIVE_BRANCH_DERIVATION','parent':info(OLD),'derived':info(NEW),
   'edits':[{'anchor':needle,'insert_before':insert}],
   'new_scope':[8,3,7],'preservation':'No earlier source or output was rewritten. Invoke only with a new versioned20-budget output path.',
   'deriver':info(Path(__file__))}
OUT.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(info(OUT)))
