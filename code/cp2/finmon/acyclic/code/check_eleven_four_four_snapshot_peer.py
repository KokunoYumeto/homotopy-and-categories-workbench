#!/usr/bin/env python3
"""Independently reconstruct only the immutable seven-to-eight budget delta."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
W = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
B = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/budget_snapshots')
OUT = W / 'eleven_four_four_snapshot_independent_review_001.json'
SEEN = {}

def ref(p):
    p = Path(p); key = str(p)
    if key not in SEEN:
        h = hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
        SEEN[key] = dict(path=key, bytes=p.stat().st_size, sha256=h.hexdigest())
    return SEEN[key]

def read(p):
    ref(p)
    return json.loads(Path(p).read_text())

def bind(v):
    if isinstance(v, dict):
        if 'path' in v and 'sha256' in v:
            a = ref(v['path']); assert a['sha256'] == v['sha256']
            assert 'bytes' not in v or a['bytes'] == v['bytes']
        for x in v.values():
            bind(x)
    elif isinstance(v, list):
        for x in v:
            bind(x)

def contains(v, target):
    if isinstance(v, dict):
        if v.get('sha256') == target['sha256'] and v.get('bytes') == target['bytes'] and 'path' in v:
            if Path(v['path']).resolve() == Path(target['path']).resolve():
                return True
        return any(contains(x, target) for x in v.values())
    return isinstance(v, list) and any(contains(x, target) for x in v)

def main():
    assert not OUT.exists()
    join_path = B / 'eleven_four_four_snapshot_join.json'; join = read(join_path); bind(join)
    assert ref(join_path)['sha256'] == 'd6d3890875292f4aeb61b42678c715d126dff1bc5d25872acea1a3c3f447ba2f'
    assert join['status'] == 'PASS_EXACT_SEVEN_TO_EIGHT_NINETEEN_SNAPSHOT_JOIN'
    assert join['program']['sha256'] == 'e59807545b00fc77359135ef29eb8aee52017ff986716a2623d3d839522edd7d'
    old = read(join['previous_snapshot']['path']); new = read(join['new_snapshot']['path'])
    initial = read(join['initial_inventory']['path']); analytic = read(join['new_analytic_budget_join']['path'])
    for x in [old, new, initial, analytic]:
        bind(x)
    assert ref(join['previous_snapshot']['path'])['sha256'] == 'caab49761ce212dd3de70f24a51d6bb1136f0f9b875137afdc5e310d67c0ffd3'
    assert ref(join['new_snapshot']['path'])['sha256'] == '83ae788e7223e6de64aede6af97f2773e64dd60899133271da0267e3617170a5'
    assert len(old['profiles']) == len(new['profiles']) == 91
    changed = [i for i, (a, b) in enumerate(zip(old['profiles'], new['profiles'])) if a != b]
    assert changed == [66] == join['changed_row_indices'] == new['changed_previous_row_indices']
    assert join['unchanged_rows'] == 90
    assert old['profiles'][66]['profile'] == [11, 4, 4]
    assert old['profiles'][66]['status'] == 'PENDING_ORIENTED_COLLAGE'
    expected_row = dict(old['profiles'][66])
    expected_row.update(status='PROVED_COMPLETE_ANALYTIC_BUDGET', proof='CP2:A-oriented-nineteen-eleven-four-four',
                        analytic_completion_receipt=join['new_analytic_budget_join'])
    assert new['profiles'][66] == expected_row
    assert old['profiles'][66]['finite_completion_receipt'] is None and new['profiles'][66]['finite_completion_receipt'] is None
    assert new['previous_snapshot'] == join['previous_snapshot'] and new['initial_inventory'] == old['initial_inventory'] == join['initial_inventory']
    assert (old['complete_budget_count'], old['pending_profile_count']) == (7, 25)
    assert (new['complete_budget_count'], new['pending_profile_count']) == (8, 24)
    assert new['complete_profiles'] == old['complete_profiles'] + [[11, 4, 4]] == join['complete_profiles']
    assert new['pending_profiles'] == [p for p in old['pending_profiles'] if p != [11, 4, 4]] == join['pending_profiles']
    complete = set(map(tuple, new['complete_profiles'])); pending = set(map(tuple, new['pending_profiles']))
    assert len(complete) == 8 and len(pending) == 24 and not complete & pending
    assert complete | pending == set(map(tuple, initial['pending_profiles'])) and initial['pending_profile_count'] == 32
    assert new['complete_receipts'] == old['complete_receipts'] + [join['new_analytic_budget_join']]
    assert new['closure_proofs'] == old['closure_proofs'] + [analytic['proof']]
    assert new['status_counts'] == dict(Counter(row['status'] for row in new['profiles']))
    assert new['new_complete_join'] == join['new_analytic_budget_join']
    allowed = {'utc','program','profiles','previous_snapshot','complete_budget_count','pending_profile_count','complete_profiles',
               'pending_profiles','complete_receipts','closure_proofs','changed_previous_row_indices','new_complete_join','status_counts','scope'}
    assert {k:v for k,v in old.items() if k not in allowed} == {k:v for k,v in new.items() if k not in allowed}
    assert analytic['status'] == 'PASS_COMPLETE_NINETEEN_BUDGET_ELEVEN_FOUR_FOUR'
    assert analytic['profiles'] == [[11,4,4]] and analytic['proof_label'] == expected_row['proof']
    assert analytic['proof']['sha256'] == '5f3b5989a989e5ee8fdf6f02c7090e7febbeb7b9bee668d75714335ab5a1ceb8'
    control = read(analytic['small_action_control']['path']); bind(control)
    assert control['proof'] == analytic['proof'] and control['total_labelled_actions'] == 1962 and control['action_equations'] == 122080
    for key in ['root_review', 'peer_review']:
        assert analytic[key] == join[key]
        review = read(join[key]['path']); bind(review)
        assert review['status'].startswith('PASS') and contains(review, analytic['proof'])
        if key == 'root_review':
            assert 'ROOT' in review['status'] and contains(review, analytic['small_action_control'])
    result = dict(status='PASS_EXACT_SEVEN_TO_EIGHT_BUDGET_SNAPSHOT_INDEPENDENT_AUDIT',
                  utc=datetime.now(timezone.utc).isoformat(), program=ref(__file__),
                  full_finalizer_source_read=True, finalizer=join['program'], input_join=ref(join_path),
                  previous_snapshot=join['previous_snapshot'], new_snapshot=join['new_snapshot'],
                  analytic_budget=join['new_analytic_budget_join'], root_proof_review=join['root_review'],
                  independent_full_math_review=join['peer_review'], changed_rows=changed, unchanged_rows=90,
                  complete_budget_count=8, pending_profile_count=24, finite_fields_remain_null=True,
                  unrelated_metadata_unchanged=True, verified_bindings=list(SEEN.values()),
                  scope='Exact one-budget analytic delta and proof/control bindings only. The full mathematical peer is the separately bound converse review. No new numerical enumeration, unknown process outcome or global nineteen-arrow exclusion is asserted.')
    with OUT.open('x') as f:
        json.dump(result, f, indent=2); f.write('\n')
    print(json.dumps(dict(status=result['status'], receipt=ref(OUT), fresh_bindings=len(SEEN))), flush=True)

if __name__ == '__main__':
    main()
