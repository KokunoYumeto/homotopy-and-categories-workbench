#!/usr/bin/env python3
"""Add only the closed10/3/5 branch; all historical snapshots stay immutable."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'monoid/code/join_two_object18_current_v9.py'
NEW=ROOT/'monoid/code/join_two_object18_current_v10.py'
OUT=ROOT/'monoid/certificates/two_object18_current_v10_derivation.json'
assert not NEW.exists() and not OUT.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
needle=' elif profile==(10,4,4):\n'
insert=""" elif profile==(10,3,5):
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
"""
text=OLD.read_text();assert text.count(needle)==1
NEW.write_text(text.replace(needle,insert+needle));assert NEW.read_text().replace(insert,'',1)==text
d={'status':'PASS_EXACT_ONE_ADDITIVE_BRANCH_DERIVATION','parent':info(OLD),'derived':info(NEW),
   'edits':[{'anchor':needle,'insert_before':insert}],'new_scope':[10,3,5],
   'preservation':'Only the final budget branch is added. All earlier rows and historical output paths are unchanged. The legacy top-level status string is retained byte-for-byte; exact complete_oriented_budgets=22 and remaining_oriented_budgets=0 express this snapshot completion. Global object-count closure is a separate theorem.',
   'deriver':info(Path(__file__))}
OUT.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(info(OUT)))
