#!/usr/bin/env python3
"""Add one explicit separately proved-subset receipt type to the partial join."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
oldpath=CODE/'join_two_object18_current.py';old=oldpath.read_text();text=old
needle='''  if q.exists():
   d=read(q);assert d['status']=='PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE' '''.rstrip()
assert text.count(needle)==1
replacement='''  refined=OUT/f'm{m}_n{n}_s{s}_band.rowsign_complete_verified.json'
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
   d=read(q);assert d['status']=='PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE' '''.rstrip()
text=text.replace(needle,replacement)
newpath=CODE/'join_two_object18_current_v2.py';newpath.write_text(text)
result={'status':'EXACT_SEPARATE_PARTIAL_JOIN_EXTENSION',
 'old_source':{'path':str(oldpath),'sha256':hashlib.sha256(old.encode()).hexdigest()},
 'new_source':{'path':str(newpath),'sha256':hashlib.sha256(text.encode()).hexdigest()},
 'replacements':[{'old':needle,'new':replacement}],
 'scope':'Adds only an explicit complete refined receipt with full original counts separated from independent finite and theorem-omitted partitions. Frozen old joins and snapshots remain unchanged.'}
(ROOT/'monoid/certificates/two_object18_current_v2_derivation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'new_source':result['new_source']}))
