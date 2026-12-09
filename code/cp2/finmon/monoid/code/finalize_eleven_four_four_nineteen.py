#!/usr/bin/env python3
"""One immutable analytic budget delta; execute only after full root/peer reviews."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, collections, copy, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
CERT = ROOT / 'monoid/certificates'
WORK = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')


def ref(path):
    path = Path(path)
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def has_ref(obj, expected):
    if isinstance(obj, dict):
        if obj.get('sha256') == expected['sha256'] and obj.get('bytes') == expected['bytes'] and 'path' in obj:
            if Path(obj['path']).resolve() == Path(expected['path']).resolve():
                return True
        return any(has_ref(v, expected) for v in obj.values())
    return isinstance(obj, list) and any(has_ref(v, expected) for v in obj)


def main():
    ap = argparse.ArgumentParser()
    for prefix in ('root', 'peer'):
        ap.add_argument('--'+prefix+'-review', type=Path, required=True)
        ap.add_argument('--'+prefix+'-sha256', required=True)
    args = ap.parse_args()
    previous = CERT / 'two_object19_7_complete_snapshot.json'
    assert ref(previous)['sha256'] == 'caab49761ce212dd3de70f24a51d6bb1136f0f9b875137afdc5e310d67c0ffd3'
    old = json.loads(previous.read_text())
    assert len(old['profiles']) == 91 and old['complete_budget_count'] == 7 and old['pending_profile_count'] == 25
    initial = Path(old['initial_inventory']['path'])
    assert ref(initial) == old['initial_inventory']
    initial_data = json.loads(initial.read_text())
    assert initial_data['pending_profile_count'] == 32
    for item in old['complete_receipts'] + old['closure_proofs']:
        assert ref(item['path']) == item
    proof = ROOT / 'monoid/sections_eleven_four_four.tex'
    assert ref(proof)['sha256'] == '5f3b5989a989e5ee8fdf6f02c7090e7febbeb7b9bee668d75714335ab5a1ceb8'
    control = WORK / 'eleven_four_four/left_actions_verified.json'
    assert ref(control)['sha256'] == '915a98e16c7444a35059ab3930f59d3b999fa60ba0123a1801e7086414d42791'
    data = json.loads(control.read_text())
    assert data['status'] == 'PASS_COMPLETE_LITERAL_LEFT_ACTION_CASE_SPLIT_THROUGH_FOUR_STATES'
    assert data['proof'] == ref(proof) and data['total_labelled_actions'] == 1962 and data['action_equations'] == 122080
    assert ref(data['literal_actions']['path']) == data['literal_actions']
    assert ref(data['program']['path']) == data['program']
    review_refs = {}
    for prefix in ('root', 'peer'):
        path = getattr(args, prefix+'_review').resolve()
        item = ref(path)
        assert item['sha256'] == getattr(args, prefix+'_sha256')
        review = json.loads(path.read_text())
        assert review['status'].startswith('PASS') and has_ref(review, ref(proof))
        if prefix == 'root':
            assert 'ROOT' in review['status'] and has_ref(review, ref(control))
        review_refs[prefix+'_review'] = item
    out = WORK / 'budget_snapshots'
    analytic_path = out / 'eleven_four_four_complete.json'
    snapshot_path = out / 'two_object19_8_complete_snapshot.json'
    logical = CERT / snapshot_path.name
    join_path = out / 'eleven_four_four_snapshot_join.json'
    assert all(not p.exists() and not p.is_symlink() for p in (analytic_path, snapshot_path, logical, join_path))
    now = datetime.now(timezone.utc).isoformat()
    analytic = dict(status='PASS_COMPLETE_NINETEEN_BUDGET_ELEVEN_FOUR_FOUR',
                    utc=now, program=ref(__file__), profiles=[[11,4,4]],
                    proof=ref(proof), proof_label='CP2:A-oriented-nineteen-eleven-four-four',
                    small_action_control=ref(control), **review_refs,
                    scope='One entire analytic budget, from the six small-target action cases and projective-target orbit comparison. No order-eleven source census or global nineteen-arrow completion is asserted.')
    analytic_path.write_text(json.dumps(analytic, indent=2)+'\n')
    new = copy.deepcopy(old)
    row = new['profiles'][66]
    assert row['profile'] == [11,4,4] and row['status'] == 'PENDING_ORIENTED_COLLAGE'
    assert row['proof'] is None and row['finite_completion_receipt'] is None
    row.update(status='PROVED_COMPLETE_ANALYTIC_BUDGET', proof=analytic['proof_label'],
               analytic_completion_receipt=ref(analytic_path))
    assert [i for i,(a,b) in enumerate(zip(old['profiles'],new['profiles'])) if a != b] == [66]
    new.update(utc=now, program=ref(__file__), previous_snapshot=ref(previous),
               complete_budget_count=8, pending_profile_count=24,
               complete_profiles=old['complete_profiles']+[[11,4,4]],
               pending_profiles=[p for p in old['pending_profiles'] if p != [11,4,4]],
               complete_receipts=old['complete_receipts']+[ref(analytic_path)],
               closure_proofs=old['closure_proofs']+[ref(proof)],
               changed_previous_row_indices=[66], new_complete_join=ref(analytic_path))
    complete, pending = map(lambda key:set(map(tuple,new[key])), ('complete_profiles','pending_profiles'))
    assert len(complete) == 8 and len(pending) == 24 and not complete & pending
    assert complete | pending == set(map(tuple, initial_data['pending_profiles']))
    new['status_counts'] = dict(collections.Counter(row['status'] for row in new['profiles']))
    new['scope'] = 'Exactly8 of the32 initial two-object nineteen-arrow budgets are complete;24 remain pending. Only row66 changes here, and all90 other rows and all historical snapshots remain unchanged. The unrestricted proved lower bound remains19.'
    snapshot_path.write_text(json.dumps(new, indent=2)+'\n')
    logical.symlink_to(snapshot_path)
    assert ref(previous)['sha256'] == 'caab49761ce212dd3de70f24a51d6bb1136f0f9b875137afdc5e310d67c0ffd3'
    join = dict(status='PASS_EXACT_SEVEN_TO_EIGHT_NINETEEN_SNAPSHOT_JOIN',
                utc=now, program=ref(__file__), previous_snapshot=ref(previous),
                initial_inventory=ref(initial), new_snapshot=ref(logical),
                new_analytic_budget_join=ref(analytic_path), **review_refs,
                changed_row_indices=[66], unchanged_rows=90,
                complete_profiles=new['complete_profiles'], pending_profiles=new['pending_profiles'],
                scope='Only the reviewed(11,4,4) analytic theorem is added; no unfinished numerical result is used.')
    join_path.write_text(json.dumps(join, indent=2)+'\n')
    for path in (analytic_path, logical, join_path):
        print(json.dumps(ref(path)))


if __name__ == '__main__':
    main()
