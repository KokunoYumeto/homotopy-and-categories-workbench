#!/usr/bin/env python3
"""Freeze only the exact5/32 ->7/32 analytic update, after root adoption."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, collections, copy, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
CERT = ROOT / 'monoid/certificates'
WORK = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT = WORK / 'budget_snapshots'

def ref(p):
    b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def dictionaries(obj):
    if isinstance(obj, dict):
        yield obj
        for value in obj.values():
            yield from dictionaries(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from dictionaries(value)

def has_binding(obj, expected):
    return any(d.get('sha256') == expected['sha256']
               and d.get('bytes') == expected['bytes']
               and 'path' in d
               and Path(d['path']).resolve() == Path(expected['path']).resolve()
               for d in dictionaries(obj))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root-review', type=Path, required=True)
    ap.add_argument('--root-sha256', required=True)
    args = ap.parse_args()
    previous = CERT / 'two_object19_5_complete_snapshot.json'
    assert ref(previous)['sha256'] == '5570f3ad6f77e4adbb07a032a96b1f1c24c1f36a10e009494c11058d6d568377'
    old = json.loads(previous.read_text())
    assert old['complete_budget_count'] == 5 and old['pending_profile_count'] == 27
    assert len(old['profiles']) == 91
    initial = CERT / 'two_object19_initial_inventory.json'
    assert ref(initial) == old['initial_inventory']
    start = json.loads(initial.read_text())
    assert start['pending_profile_count'] == 32
    for item in old['complete_receipts'] + old['closure_proofs']:
        assert ref(Path(item['path'])) == item

    proof_specs = [
        ('monoid/sections_thirteen_five_state_reductions.tex',
         '7b332ef32f408a807ffd4c61ae5cbb1e223d896b2c6839ba4a2a647757866a10'),
        ('monoid/sections_thirteen_five_state_complete.tex',
         '5a0637db3176a98c1c41617c9e09d2818e32ac36db90211e624805c597c402f4'),
        ('monoid/sections_thirteen_three_state_rational.tex',
         'f9ed12cb4b41ee1ce92a950adb82414d881b4ad5b0f0c46c5956518017a2683f'),
    ]
    proofs = []
    for path, digest in proof_specs:
        item = ref(ROOT / path)
        assert item['sha256'] == digest
        proofs.append(item)
    peer = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/thirteen_ordinary_proofs_independent_review_001.json')
    assert ref(peer)['sha256'] == 'eb30ef125a3ba3576cd89486c174848c2fa450b7c821d537a4a0f25027de972a'
    peer_data = json.loads(peer.read_text())
    assert peer_data['status'] == 'PASS_FULL_THIRTEEN_ORDINARY_SHAPE_ACTUAL_AND_RATIONAL_PROOFS'
    assert peer_data['full_mathematical_reads'] is True
    assert peer_data['proofs'] == proofs
    assert len(args.root_sha256) == 64
    root = args.root_review.resolve()
    assert ref(root)['sha256'] == args.root_sha256
    root_data = json.loads(root.read_text())
    assert root_data['status'].startswith('PASS') and 'ROOT' in root_data['status']
    assert all(has_binding(root_data, item) for item in proofs)
    assert has_binding(root_data, ref(peer))

    labels = {
        (13, 1, 5): 'CP2:A-oriented-nineteen-thirteen-one-five',
        (13, 2, 4): 'CP2:A-oriented-nineteen-thirteen-two-four',
    }
    budgets = [list(p) for p in labels]
    if 'new_excluded_budgets' in root_data:
        assert root_data['new_excluded_budgets'] == budgets
    controls = [
        WORK / 'ordinary13_forced_hulls/forced_three_row_hulls13_verified.json',
        WORK / 'ordinary13_forced_hulls/three_column_five_state_controls.json',
        WORK / 'ordinary13_five_algebra/three_four_pairs_verified.json',
        WORK / 'ordinary13_five_algebra/three_two_pairs_verified.json',
    ]
    for path in controls:
        assert json.loads(path.read_text())['status'].startswith('PASS')
    analytic_path = OUT / 'thirteen_two_budgets_complete.json'
    physical = OUT / 'two_object19_7_complete_snapshot.json'
    logical = CERT / 'two_object19_7_complete_snapshot.json'
    join_path = OUT / 'thirteen_snapshot_join.json'
    assert all(not p.exists() and not p.is_symlink()
               for p in (analytic_path, physical, logical, join_path))

    now = datetime.now(timezone.utc).isoformat()
    analytic = {
        'status': 'PASS_TWO_COMPLETE_NINETEEN_BUDGETS_AT_SOURCE_THIRTEEN',
        'utc': now, 'program': ref(Path(__file__).resolve()),
        'profiles': budgets, 'proofs': proofs, 'root_review': ref(root),
        'peer_review': ref(peer), 'small_exact_controls': [ref(p) for p in controls],
        'proof_labels': [{'profile': list(p), 'label': label} for p, label in labels.items()],
        'comparisons': [
            'Ordinary actual cone: exact source-shape reduction; integral full-core quotient wedge; finite-CW rank-two target; complete small algebra Tor arithmetic.',
            'Order-two opposite: actual idempotent corner reduction, rational three-state orbit obstruction for a nontrivial C2 action, or an actual retract for a trivial action.',
        ],
        'scope': 'Whole stated budgets only. No original order-thirteen monoid/action census or global nineteen-arrow completion is asserted.',
    }
    analytic_path.write_text(json.dumps(analytic, indent=2) + '\n')
    new = copy.deepcopy(old)
    changed = []
    for i, row in enumerate(new['profiles']):
        p = tuple(row['profile'])
        if p in labels:
            assert row['status'] == 'PENDING_SMALL_CORNER_ACTUAL_OR_RATIONAL'
            assert row['proof'] is None and row['finite_completion_receipt'] is None
            row['status'] = 'PROVED_COMPLETE_ANALYTIC_BUDGET'
            row['proof'] = labels[p]
            row['analytic_completion_receipt'] = ref(analytic_path)
            changed.append(i)
    assert changed == [76, 77]
    assert [i for i, (a, b) in enumerate(zip(old['profiles'], new['profiles'])) if a != b] == changed
    new.update(utc=now, program=ref(Path(__file__).resolve()), previous_snapshot=ref(previous),
               complete_budget_count=7, pending_profile_count=25,
               complete_profiles=old['complete_profiles'] + budgets,
               pending_profiles=[p for p in old['pending_profiles'] if p not in budgets],
               complete_receipts=old['complete_receipts'] + [ref(analytic_path)],
               closure_proofs=old['closure_proofs'] + proofs,
               changed_previous_row_indices=changed, new_complete_join=ref(analytic_path))
    complete = set(map(tuple, new['complete_profiles']))
    pending = set(map(tuple, new['pending_profiles']))
    assert len(complete) == 7 and len(pending) == 25 and not complete & pending
    assert complete | pending == set(map(tuple, start['pending_profiles']))
    new['status_counts'] = dict(collections.Counter(r['status'] for r in new['profiles']))
    new['scope'] = ('Exactly seven of the32 initial nineteen-arrow two-object budgets are complete;25 remain pending. '
                    'Only rows76/77 change in this analytic update;all other89 rows and historical snapshots remain unchanged. '
                    'The unrestricted proved lower bound remains19.')
    physical.write_text(json.dumps(new, indent=2) + '\n')
    logical.symlink_to(physical)
    assert ref(previous)['sha256'] == '5570f3ad6f77e4adbb07a032a96b1f1c24c1f36a10e009494c11058d6d568377'
    assert ref(initial) == old['initial_inventory']
    join = {
        'status': 'PASS_EXACT_TWO_ROW_FIVE_TO_SEVEN_NINETEEN_SNAPSHOT_JOIN',
        'utc': now, 'program': ref(Path(__file__).resolve()),
        'initial_inventory': ref(initial), 'previous_snapshot': ref(previous),
        'new_snapshot': ref(logical), 'new_analytic_budget_join': ref(analytic_path),
        'new_proofs': proofs, 'root_review': ref(root), 'peer_review': ref(peer),
        'changed_row_indices': changed, 'unchanged_rows': 89,
        'initial_residual_count': 32, 'complete_profiles': new['complete_profiles'],
        'pending_profiles': new['pending_profiles'],
        'scope': 'Only the two adopted source-thirteen analytic budget conclusions are added;no finite stream completion is inferred.',
    }
    join_path.write_text(json.dumps(join, indent=2) + '\n')
    for p in (analytic_path, logical, join_path):
        print(json.dumps(ref(p)))
    print(json.dumps({'complete': 7, 'pending': 25, 'changed_rows': changed}))

if __name__ == '__main__':
    main()
