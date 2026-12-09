#!/usr/bin/env python3
"""Independent exact5-to7 analytic budget update; no producer imports."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json

W = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
B = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/budget_snapshots')
J = B / 'thirteen_snapshot_join.json'
OUT = W / 'thirteen_snapshot_independent_review_001.json'
bindings = {}


def ref(p):
    p = Path(p)
    b = p.read_bytes()
    result = dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
    bindings[str(p)] = result
    return result


def checked(value):
    p = value['path']
    if p not in bindings:
        ref(p)
    assert bindings[p] == value, p
    return Path(p)


def walk(value):
    if isinstance(value, dict):
        if {'path', 'bytes', 'sha256'} <= value.keys():
            checked({k: value[k] for k in ('path', 'bytes', 'sha256')})
        for v in value.values():
            walk(v)
    elif isinstance(value, list):
        for v in value:
            walk(v)


assert not OUT.exists()
j = json.loads(J.read_text())
assert j['status'] == 'PASS_EXACT_TWO_ROW_FIVE_TO_SEVEN_NINETEEN_SNAPSHOT_JOIN'
walk(j)
old = json.loads(checked(j['previous_snapshot']).read_text())
new = json.loads(checked(j['new_snapshot']).read_text())
initial = json.loads(checked(j['initial_inventory']).read_text())
analytic = json.loads(checked(j['new_analytic_budget_join']).read_text())
root = json.loads(checked(j['root_review']).read_text())
peer = json.loads(checked(j['peer_review']).read_text())
for d in [old, new, analytic, root, peer]:
    walk(d)
assert j['previous_snapshot']['sha256'] == '5570f3ad6f77e4adbb07a032a96b1f1c24c1f36a10e009494c11058d6d568377'
assert j['new_snapshot']['sha256'] == 'caab49761ce212dd3de70f24a51d6bb1136f0f9b875137afdc5e310d67c0ffd3'
assert j['peer_review']['sha256'] == 'eb30ef125a3ba3576cd89486c174848c2fa450b7c821d537a4a0f25027de972a'
assert j['root_review']['sha256'] == '8bdb177dbea3e711ed72e4c873af2816a4884ceb7fae1fd3e35fd516e4fc8e4b'
assert peer['status'] == 'PASS_FULL_THIRTEEN_ORDINARY_SHAPE_ACTUAL_AND_RATIONAL_PROOFS'
assert peer['full_mathematical_reads'] is True
assert analytic['status'] == 'PASS_TWO_COMPLETE_NINETEEN_BUDGETS_AT_SOURCE_THIRTEEN'
assert analytic['program'] == new['program'] == j['program']
assert analytic['proofs'] == j['new_proofs'] == peer['proofs']
assert analytic['peer_review'] == j['peer_review'] and analytic['root_review'] == j['root_review']
budgets = [[13, 1, 5], [13, 2, 4]]
labels = ['CP2:A-oriented-nineteen-thirteen-one-five', 'CP2:A-oriented-nineteen-thirteen-two-four']
assert analytic['profiles'] == budgets
assert analytic['proof_labels'] == [dict(profile=p, label=l) for p, l in zip(budgets, labels)]
assert len(old['profiles']) == len(new['profiles']) == 91
changed = [i for i, (a, b) in enumerate(zip(old['profiles'], new['profiles'])) if a != b]
assert changed == j['changed_row_indices'] == new['changed_previous_row_indices'] == [76, 77]
for i, budget, label in zip(changed, budgets, labels):
    before, after = old['profiles'][i], new['profiles'][i]
    assert before['profile'] == after['profile'] == budget
    assert before['status'] == 'PENDING_SMALL_CORNER_ACTUAL_OR_RATIONAL'
    assert before['proof'] is None and before['finite_completion_receipt'] is None
    expected = deepcopy(before)
    expected.update(status='PROVED_COMPLETE_ANALYTIC_BUDGET', proof=label,
                    analytic_completion_receipt=j['new_analytic_budget_join'])
    assert after == expected
assert j['unchanged_rows'] == 89
assert old['complete_budget_count'] == 5 and old['pending_profile_count'] == 27
assert new['complete_budget_count'] == 7 and new['pending_profile_count'] == 25
assert new['complete_profiles'] == old['complete_profiles'] + budgets == j['complete_profiles']
assert new['pending_profiles'] == [p for p in old['pending_profiles'] if p not in budgets] == j['pending_profiles']
completed, pending = set(map(tuple, new['complete_profiles'])), set(map(tuple, new['pending_profiles']))
assert len(completed) == 7 and len(pending) == 25 and not completed & pending
assert completed | pending == set(map(tuple, initial['pending_profiles']))
assert initial['pending_profile_count'] == j['initial_residual_count'] == 32
assert new['status_counts'] == dict(Counter(r['status'] for r in new['profiles']))
assert new['complete_receipts'] == old['complete_receipts'] + [j['new_analytic_budget_join']]
assert new['closure_proofs'] == old['closure_proofs'] + j['new_proofs']
assert new['previous_snapshot'] == j['previous_snapshot'] and new['new_complete_join'] == j['new_analytic_budget_join']
allowed = {'utc', 'program', 'previous_snapshot', 'complete_budget_count', 'pending_profile_count',
           'complete_profiles', 'pending_profiles', 'profiles', 'status_counts', 'complete_receipts',
           'closure_proofs', 'changed_previous_row_indices', 'new_complete_join', 'scope'}
assert set(old) == set(new)
assert all(old[k] == new[k] for k in old.keys() - allowed)
assert new['unrestricted_proved_lower_bound'] == 19
prior_peer = ref(W / 'bounded_twelve_snapshot_independent_review_001.json')
assert prior_peer['sha256'] == '1731a0e75188bc0b8c6d79ff6615b523cdfec71e54d6b30b719ad39f5a6a7788'
record = dict(status='PASS_FULL_THIRTEEN_FINALIZER_AND_EXACT_TWO_BUDGET_DELTA',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              reviewed_finalizer=j['program'], full_source_read=True, join=ref(J),
              previous_snapshot=j['previous_snapshot'], previous_snapshot_peer=prior_peer,
              new_snapshot=j['new_snapshot'], analytic_join=j['new_analytic_budget_join'],
              proofs=j['new_proofs'], proof_peer=j['peer_review'], root_review=j['root_review'],
              fresh_bindings=len(bindings), changed_rows=changed, unchanged_rows=89,
              complete_budget_count=7, pending_budget_count=25, unrestricted_proved_lower_bound=19,
              complete_profiles=new['complete_profiles'], pending_profiles=new['pending_profiles'],
              findings=['The complete finalizer source was read. It binds both full analytic proofs, all three proof files, their exact peer/root reviews and prior small algebra controls before creating the shared analytic receipt.',
                        'Exactly rows76/77 change. The other89 full row dictionaries, earlier completion/proof records and all unrelated top-level fields are unchanged.',
                        'The two new finite_completion_receipt fields remain None. No unfinished finite computation is promoted. All32 initial residual budgets are partitioned into exactly7complete and25pending.',
                        'The separately proved actual ordinary case and the rational three-state/C2 orbit case remain distinct proof labels; the unrestricted lower bound stays19.'])
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), complete=7, pending=25,
                      changed=changed, bindings=len(bindings))))
