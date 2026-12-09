#!/usr/bin/env python3
"""Add the independently closed graph-chain/nilpotent P5 nine-state piece."""
from pathlib import Path
import hashlib, json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
parent = HERE/'join_two_object18_current_v3.py'
child = HERE/'join_two_object18_current_v4.py'
def info(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
old = """  else:row['band_piece']={'status':'PENDING_SEPARATE_NINE_STATE_ENGINE','closed_receipt_exists':False}
"""
new = """  else:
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
"""
source = parent.read_text()
assert source.count(old) == 1 and not child.exists()
child.write_text(source.replace(old, new))
receipt = ROOT/'monoid/certificates/two_object18_current_v4_derivation.json'
assert not receipt.exists()
receipt.write_text(json.dumps({'status':'PASS_EXACT_ONE_REPLACEMENT',
    'parent':info(parent),'new_source':info(child),'replacements':[{'old':old,'new':new}],
    'program':info(Path(__file__))},indent=2)+'\n')
print(json.dumps(info(child)))
