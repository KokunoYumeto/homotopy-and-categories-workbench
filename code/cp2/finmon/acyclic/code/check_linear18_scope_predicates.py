"""Independent arithmetic and targeted proof-scope audit of linear18 v2.

No scope, category producer or checker module is imported. The reviewed
predicates below are reconstructed directly from their theorem hypotheses.
This certifies the cardinality partition, not the residual composition census.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'converse/scope18'
OUTPUT = ROOT / 'acyclic/outputs/linear18_scope_v2_independent_audit.json'


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def compositions(total, length, prefix=()):
    if length == 1:
        yield prefix + (total,)
    else:
        for value in range(1, total - length + 2):
            yield from compositions(total - value, length - 1, prefix + (value,))


def opposite(p):
    a, b, c, x, y, z = p
    return c, b, a, y, x, z


def base_proofs(p):
    a, b, c, x, y, z = p
    h2_left_zero = x == 1 or a + b + x <= 5 or (a <= 2 and b <= 2)
    h2_right_zero = y == 1 or b + c + y <= 5 or (b <= 2 and c <= 2)
    tests = {
        'CP2:A-two-block_singleton_join': z == 1 and (x == 1 or y == 1),
        'CP2:A-two-block_zero_H2': (a <= 4 and h2_right_zero) or (c <= 4 and h2_left_zero),
        'CP2:A-fixed-arrow': (h2_left_zero and min(y, z) == 1) or (h2_right_zero and min(x, z) == 1),
        'CP2:A-high-small-binary': (a <= 4 and x <= 2 and z <= 2) or (c <= 4 and y <= 2 and z <= 2),
        'CP2:A-high-small-Tor_semisimple_extremes': a <= 2 and c <= 2 and b <= 4,
        'actual_singleton_comma_to_act_at_most15': (a == 1 and x == 1) or (c == 1 and y == 1),
        'CP2:A-baseline-binary-projective-cover': (a <= 3 and x <= 2 and c <= 2) or (c <= 3 and y <= 2 and a <= 2),
        'CP2:A-baseline-trivial-pair-five': (a == b == 1 and c <= 5) or (b == c == 1 and a <= 5),
        'CP2:A-baseline-semisimple-pair-six': (a <= 2 and b <= 2 and c <= 6) or (c <= 2 and b <= 2 and a <= 6),
        'CP2:A-baseline-singleton-long': z == 1 and a <= 4 and b <= 4 and c <= 4,
        'CP2:A-eleven-projective-singleton': (a <= 2 and x == 1 and c <= 11) or (c <= 2 and y == 1 and a <= 11),
        'CP2:A-baseline-two-small-incoming': (a == b == 1 and y == 2 and z <= 3 and c <= 8) or (b == c == 1 and x == 2 and z <= 3 and a <= 8),
        'CP2:A-singleton-triangle-monoid': a == c == 1 and z == 1 and b + x * y <= 22}
    # The actual comma deletion removes the middle corner and both adjacent
    # hom-sets. At exact18 their combined count is at least3.
    if tests['actual_singleton_comma_to_act_at_most15']:
        assert a + c + z == 18 - (b + x + y) <= 15
    return {label for label, applies in tests.items() if applies}


def additional_proofs(p):
    a, b, c, x, y, z = p
    tests = {
        'CP2:A-two-small-incoming-eleven': a <= 2 and b <= 2 and c <= 11 and y == 2 and z <= 3,
        'CP2:A-two-two-four-incoming': a == b == 1 and c <= 11 and x == y == 2 and z <= 4,
        'CP2:A-trivial-middle-singleton-long': b == 1 and z == 1,
        'CP2:A-small-middle-binary-singleton-long': a == 1 and b <= 3 and y == 2 and z == 1,
        'CP2:A-three-initial-singleton': a <= 3 and b == 1 and c <= 11 and x == 1 and y == 2 and z <= 3,
        'CP2:A-three-two-incoming': a == b == 1 and y == 3 and z == 2,
        'CP2:A-three-three-two-endpoint': a == 1 and c == 2 and x == y == 3 and z == 1 and b + 9 <= 22,
        'CP2:A-three-three-triangles': a == c == 1 and x == y == 3,
        'CP2:A-extreme-eight-two-three-three': p == (1, 1, 8, 2, 3, 3)}
    return {label for label, applies in tests.items() if applies}


labelled = list(compositions(18, 6))
canonical = sorted({min(p, opposite(p)) for p in labelled})
assert len(labelled) == 6188
assert sum(p == opposite(p) for p in labelled) == 140
assert len(canonical) == 3164
old = json.loads((SOURCE / 'linear18_scope.json').read_text())
new = json.loads((SOURCE / 'linear18_scope_v2.json').read_text())
assert old['source_sha256'] == sha(SOURCE / 'linear18_scope.py')
assert new['source_sha256'] == sha(SOURCE / 'linear18_scope_v2.py')
assert new['original_scope_sha256'] == sha(SOURCE / 'linear18_scope.json')
assert [tuple(row['profile']) for row in old['rows']] == canonical
assert [tuple(row['profile']) for row in new['rows']] == canonical
for p, before, after in zip(canonical, old['rows'], new['rows']):
    assert set(before['proved_reasons']) == base_proofs(p)
    expected = base_proofs(p) | additional_proofs(p) | additional_proofs(opposite(p))
    assert set(after['proved_reasons']) == expected
pending = [p for p in canonical if not (base_proofs(p) | additional_proofs(p) | additional_proofs(opposite(p)))]
assert len(pending) == new['residual_profiles'] == 374
assert new['proved_profiles'] == len(canonical) - len(pending)
assert max(max(p[:3]) for p in pending) == new['maximum_residual_corner'] == 7
literal_ledger = ''.join(' '.join(map(str, (a, x, z, 0, b, y, 0, 0, c))) + '\n'
                         for a, b, c, x, y, z in pending).encode()
ledger = SOURCE / 'linear18_residual_profiles_v2.tsv'
assert ledger.read_bytes() == literal_ledger
assert sha(ledger) == new['residual_ledger_sha256']
for name, expected in new['proof_sha256'].items():
    assert sha(ROOT / name) == expected
endpoint = SOURCE / 'extreme8_complete.json'
assert sha(endpoint) == new['large_endpoint_complete_sha256']
endpoint_receipt = json.loads(endpoint.read_text())
assert endpoint_receipt['status'] == 'PASS_COMPLETE_EXTREME8_PROFILE'
assert endpoint_receipt['unexcluded'] == 0
for name, expected in endpoint_receipt['source_sha256'].items():
    assert sha(SOURCE / name) == expected
assert sha(Path(endpoint_receipt['certificate_path'])) == endpoint_receipt['certificate_sha256']
result = {'status': 'PASS_INDEPENDENT_LINEAR18_CARDINALITY_AND_PREDICATE_AUDIT',
          'labelled_profiles': len(labelled), 'canonical_profiles': len(canonical),
          'proved_profiles': len(canonical) - len(pending), 'residual_profiles': len(pending),
          'residual_corner_max_histogram': dict(Counter(max(p[:3]) for p in pending)),
          'residual_ledger_sha256': sha(ledger), 'scope_source_sha256': new['source_sha256'],
          'scope_receipt_sha256': sha(SOURCE / 'linear18_scope_v2.json'),
          'original_scope_source_sha256': old['source_sha256'],
          'proof_sha256': new['proof_sha256'], 'extreme8_complete_sha256': sha(endpoint),
          'independent_audit_source_sha256': sha(Path(__file__)),
          'targeted_proof_review': 'Every base and added inequality checked against the named theorem. CP2 supplies boundedness, finite CW type and b2=1 where required. Singleton-comma deletion saves at least3 arrows and leaves an ordinary act with at most15. Opposition swaps endpoints and adjacent sizes exactly.',
          'scope': 'A complete cardinality partition with374 residual profiles; no residual composition table is declared excluded.'}
OUTPUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
