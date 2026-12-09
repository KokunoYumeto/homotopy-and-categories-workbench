#!/usr/bin/env python3
"""Independent exact two-row analytic update of the nineteen-arrow inventory."""
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
W = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
B = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/budget_snapshots')
J = B / 'bounded_twelve_snapshot_join.json'
OUT = W / 'bounded_twelve_snapshot_independent_review_001.json'
bindings = {}


def ref(p):
    p = Path(p)
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=sha256(b).hexdigest())


def checked(d):
    p = d['path']
    if p not in bindings:
        bindings[p] = ref(p)
    assert bindings[p] == d, p
    return Path(p)


def walk(v):
    if isinstance(v, dict):
        if 'path' in v and 'sha256' in v and 'bytes' in v:
            checked(v)
        for x in v.values():
            walk(x)
    elif isinstance(v, list):
        for x in v:
            walk(x)


assert not OUT.exists()
assert ref(J)['sha256'] == '8145409acc451dad502bfbf60450749436b0a77f04a672ce21ec5f9d1e9f6d38'
j = json.loads(J.read_text())
walk(j)
assert j['status'] == 'PASS_EXACT_TWO_ROW_THREE_TO_FIVE_NINETEEN_SNAPSHOT_JOIN'
old = json.loads(checked(j['previous_snapshot']).read_text())
new = json.loads(checked(j['new_snapshot']).read_text())
initial = json.loads(checked(j['initial_inventory']).read_text())
analytic = json.loads(checked(j['new_analytic_budget_join']).read_text())
root = json.loads(checked(j['root_review']).read_text())
for document in [old, new, analytic, root]:
    walk(document)
assert j['previous_snapshot']['sha256'] == '8e20197539a7c4b5975f40aa836077421076adcb0c99b920cdbbc6386cd6a756'
assert j['new_snapshot']['sha256'] == '5570f3ad6f77e4adbb07a032a96b1f1c24c1f36a10e009494c11058d6d568377'
assert root['status'] == 'PASS_ROOT_FULL_BOUNDED_TWELVE_ACTS_PROOF' and root['full_mathematical_read'] is True
assert analytic['status'] == 'PASS_TWO_COMPLETE_NINETEEN_BUDGETS_BY_BOUNDED_TWELVE_ACTS'
assert analytic['program'] == j['program'] == new['program']
assert analytic['proof'] == root['proof'] == j['new_proof']
assert analytic['root_review'] == j['root_review']
assert analytic['peer_reviews'] == j['peer_reviews'] == root['peers']
assert analytic['proof_label'] == 'CP2:A-nineteen-twelve-small-opposite'
own_proof = W / 'bounded_twelve_acts_independent_review_001.json'
assert ref(own_proof) in analytic['peer_reviews']
prior_peer = W / 'eleven_three_five_complete_independent_review_001.json'
assert ref(prior_peer)['sha256'] == 'eaee2408a457c0fd53bc927d15af804e8627fc6edc5ff911fbf00557b05c664c'
budgets = [[12, 1, 6], [12, 2, 5]]
assert analytic['profiles'] == root['new_excluded_budgets'] == budgets
assert len(old['profiles']) == len(new['profiles']) == 91
assert all(sum(row['profile']) == 19 for row in new['profiles'])
changed = [i for i, (a, b) in enumerate(zip(old['profiles'], new['profiles'])) if a != b]
assert changed == j['changed_row_indices'] == new['changed_previous_row_indices'] == [70, 71]
for i, budget in zip(changed, budgets):
    before, after = old['profiles'][i], new['profiles'][i]
    assert before['profile'] == after['profile'] == budget
    assert before['status'] == 'PENDING_SMALL_CORNER_ACTUAL_OR_RATIONAL'
    assert before['proof'] is None and before['finite_completion_receipt'] is None
    expected = deepcopy(before)
    expected['status'] = 'PROVED_COMPLETE_ANALYTIC_BUDGET'
    expected['proof'] = analytic['proof_label']
    expected['analytic_completion_receipt'] = j['new_analytic_budget_join']
    assert after == expected
assert j['unchanged_rows'] == 89
assert old['complete_budget_count'] == 3 and old['pending_profile_count'] == 29
assert new['complete_budget_count'] == 5 and new['pending_profile_count'] == 27
assert new['complete_profiles'] == old['complete_profiles'] + budgets == j['complete_profiles']
assert new['pending_profiles'] == [p for p in old['pending_profiles'] if p not in budgets] == j['pending_profiles']
completed = set(map(tuple, new['complete_profiles']))
pending = set(map(tuple, new['pending_profiles']))
assert len(completed) == 5 and len(pending) == 27 and not completed & pending
assert completed | pending == set(map(tuple, initial['pending_profiles']))
assert initial['pending_profile_count'] == j['initial_residual_count'] == 32
assert new['status_counts'] == dict(Counter(row['status'] for row in new['profiles']))
assert new['complete_receipts'] == old['complete_receipts'] + [j['new_analytic_budget_join']]
assert new['closure_proofs'] == old['closure_proofs'] + [j['new_proof']]
assert new['previous_snapshot'] == j['previous_snapshot'] and new['new_complete_join'] == j['new_analytic_budget_join']
allowed = {'utc', 'program', 'previous_snapshot', 'complete_budget_count', 'pending_profile_count',
           'complete_profiles', 'pending_profiles', 'profiles', 'status_counts', 'complete_receipts',
           'closure_proofs', 'changed_previous_row_indices', 'new_complete_join', 'scope'}
assert set(old) == set(new)
assert all(old[k] == new[k] for k in old.keys() - allowed)
assert new['unrestricted_proved_lower_bound'] == 19
record = dict(status='PASS_FULL_BOUNDED_TWELVE_SOURCE_AND_EXACT_TWO_BUDGET_SNAPSHOT',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              reviewed_finalizer=j['program'], full_source_read=True, exact_join=ref(J),
              previous_snapshot=j['previous_snapshot'], previous_snapshot_peer=ref(prior_peer),
              new_snapshot=j['new_snapshot'], analytic_join=j['new_analytic_budget_join'],
              new_proof=j['new_proof'], proof_peer=ref(own_proof), root_review=j['root_review'],
              fresh_bindings=len(bindings), changed_row_indices=changed, unchanged_rows=89,
              complete_budget_count=5, pending_budget_count=27, unrestricted_proved_lower_bound=19,
              complete_profiles=new['complete_profiles'], pending_profiles=new['pending_profiles'],
              findings=[
                  'The finalizer source was read in full. It binds the adopted full theorem and both peers before declaring an analytic receipt; it does not create a finite stream or treat an unfinished action search as complete.',
                  'Exactly rows70/71 change, with the two intended budgets and one shared analytic receipt. Their finite completion fields remain None. Every other one of the89 row dictionaries is byte-value unchanged after JSON parsing.',
                  'Every unrelated top-level field, all earlier closure proofs and completion receipts, and the initial32-budget partition are preserved. Five completed and27 pending budgets form an exact disjoint cover.',
                  'The ordinary/opposite-projective comparisons are already justified by the separately reviewed bounded-twelve theorem. This receipt only joins that proof to the cardinality inventory; the unrestricted lower bound stays19.'
              ])
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), changed=changed, complete=5, pending=27, bindings=len(bindings))))
