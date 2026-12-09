#!/usr/bin/env python3
"""No-import reconstruction of the two new linear proof predicates and ledger."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
SCOPE = ROOT / 'converse/scope19/linear19_binary_middle_supplement.json'
OUT = WORK / 'linear19_binary_middle_scope_independent_review_001.json'


def ref(path):
    b = path.read_bytes()
    return dict(path=str(path), bytes=len(b), sha256=sha256(b).hexdigest())


def checked(item):
    path = Path(item['path'])
    assert ref(path) == item
    return path


assert not OUT.exists()
assert ref(SCOPE)['sha256'] == '13dfaf4d36a8ef215af7d7f96fd3752aea4526867e11b794d460c90156a28280'
scope = json.loads(SCOPE.read_text())
assert scope['status'] == 'PASS_EXACT_BINARY_LONG_SMALL_MIDDLE_NINETEEN_SUPPLEMENT'
for field in ['program', 'literal_data', 'previous_scope', 'previous_ledger',
              'capacity_partition', 'new_ledger', 'unchanged_numerical_ledger']:
    checked(scope[field])
for item in scope['proofs']:
    checked(item)
peer_path = WORK / 'linear_middle_binary_proofs_independent_review_001.json'
assert ref(peer_path)['sha256'] == '9262607c293f85c8e98bac925fcecfafca0ce356f7bf7a799dd4ec4a93baf1a8'
peer = json.loads(peer_path.read_text())
assert peer['proofs'] == scope['proofs'] and peer['full_mathematical_read'] is True
previous = json.loads(checked(scope['previous_scope']).read_text())
assert previous['new_ledger'] == scope['previous_ledger']
raw = checked(scope['previous_ledger']).read_bytes().splitlines(keepends=True)
originals = previous['remaining_original_indices']
assert len(raw) == len(originals) == 631 and len(set(raw)) == 631
capacity = json.loads(checked(scope['capacity_partition']).read_text())
part = next(p for p in capacity['parts'] if p['support'] == 'linear')
capacity_rows = {r['original_index']: r['hom_matrix'] for r in part['all_pending_rows']}
assert len(capacity_rows) == 633
engine_lines = checked(scope['unchanged_numerical_ledger']).read_bytes().splitlines(keepends=True)
assert part['ledgers']['engine_profiles'] == scope['unchanged_numerical_ledger']
engine_originals = part['engine_original_indices']
assert len(engine_lines) == len(engine_originals) == 617
engine_index = {original: local for local, original in enumerate(engine_originals)}
assert len(engine_index) == 617
for original, line in zip(engine_originals, engine_lines):
    assert list(map(int, line.split())) == capacity_rows[original]

labels = ['CP2:A-linear-singleton-long-binary-any-corners',
          'CP2:A-linear-four-middle-binary-short-long']
bits, proved, kept, remaining, large = [], [], [], [], []
gate_rows = {label: set() for label in labels}
for local, (original, line) in enumerate(zip(originals, raw)):
    h = list(map(int, line.split()))
    assert len(h) == 9 and sum(h) == 19 and h == capacity_rows[original]
    assert h[3] == h[6] == h[7] == 0
    assert all(h[i] >= 1 for i in [0, 1, 2, 4, 5, 8])
    matrix = [h[3 * i:3 * i + 3] for i in range(3)]
    witnesses = []
    for opposite in (False, True):
        m = [[matrix[2 - j][2 - i] for j in range(3)] for i in range(3)] if opposite else matrix
        a, b, c = (m[i][i] for i in range(3))
        x, y, z = m[0][1], m[1][2], m[0][2]
        profile = [a, b, c, x, y, z]
        hits = [z == 1 and y <= 2,
                a <= 2 and b <= 4 and c <= 11 and y == 2 and z <= 3]
        for label, hit in zip(labels, hits):
            bits.append(dict(previous_index=local, original_index=original,
                             opposite=opposite, profile=profile, gate=label, matches=hit))
            if hit:
                witnesses.append(dict(opposite=opposite, profile=profile, proof=label))
                gate_rows[label].add(original)
    if witnesses:
        proved.append(dict(previous_index=local, original_index=original,
                           hom_matrix=h, witnesses=witnesses))
    else:
        kept.append(line)
        remaining.append(original)
        if max(h[0], h[4], h[8]) > 7:
            large.append(original)

assert bits == scope['tested_orientation_predicates']
assert len(bits) == scope['predicate_boolean_count'] == 2524
assert proved == scope['proved_rows'] and len(proved) == scope['proved_profiles'] == 72
assert {k: sorted(v) for k, v in gate_rows.items()} == scope['gate_original_indices']
assert [len(gate_rows[k]) for k in labels] == [44, 39]
assert len(gate_rows[labels[0]] & gate_rows[labels[1]]) == 11
assert checked(scope['new_ledger']).read_bytes() == b''.join(kept)
assert remaining == scope['remaining_original_indices'] and len(remaining) == scope['remaining_profiles'] == 559
assert scope['canonical_full_linear_profiles'] == 4368 and scope['proved_profiles_total'] == 4368 - 559
required = [o for o in remaining if o in engine_index]
indices = [engine_index[o] for o in required]
redundant = sorted(set(engine_originals) - set(required))
assert required == scope['required_numerical_original_indices'] and len(required) == 550
assert indices == scope['required_numerical_local_indices']
assert redundant == scope['proof_redundant_numerical_original_indices'] and len(redundant) == 67
assert large == scope['remaining_large_corner_original_indices'] and len(large) == 9
assert not set(remaining) & set(part['capacity_original_indices'])
assert scope['remaining_small_corner_capacity_original_indices'] == []
assert sorted(set(previous['remaining_large_corner_original_indices']) - set(large)) == [77, 78, 132, 308, 492]
assert set(required).isdisjoint(large) and set(required) | set(large) == set(remaining)
record = dict(status='PASS_EXACT_TWO_LINEAR_BINARY_PROOF_SUPPLEMENT',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              supplement=ref(SCOPE), previous_scope=scope['previous_scope'],
              previous_ledger=scope['previous_ledger'], capacity_partition=scope['capacity_partition'],
              proof_review=ref(peer_path), proofs=scope['proofs'], literal_data=scope['literal_data'],
              predicate_boolean_count=2524, tested_orientation_predicates=bits,
              gate_original_indices={k: sorted(v) for k, v in gate_rows.items()},
              proved_rows=proved, proved_profiles=72, new_ledger=scope['new_ledger'],
              remaining_original_indices=remaining, remaining_profiles=559,
              unchanged_numerical_ledger=scope['unchanged_numerical_ledger'],
              required_numerical_original_indices=required, required_numerical_local_indices=indices,
              proof_redundant_numerical_original_indices=redundant,
              remaining_large_corner_original_indices=large,
              scope='All oriented predicates, witnesses, exact complement bytes, and original/local maps reconstructed without importing the generator. No live numerical ledger changed, and no finite completion is inferred.')
with OUT.open('x') as stream:
    json.dump(record, stream, indent=2)
    stream.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), predicates=2524,
                      proved=72, remaining=559, required_finite=550, large=9)))
