"""Independently join the single newly proved3x4 profile to audited v2."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'converse/scope18'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


prior_path = ROOT / 'acyclic/outputs/linear18_scope_v2_independent_audit.json'
prior = json.loads(prior_path.read_text())
assert prior['status'] == 'PASS_INDEPENDENT_LINEAR18_CARDINALITY_AND_PREDICATE_AUDIT'
v2_path = HERE / 'linear18_scope_v2.json'
assert sha(v2_path) == prior['scope_receipt_sha256']
assert sha(HERE / 'linear18_scope_v2.py') == prior['scope_source_sha256']
v2 = json.loads(v2_path.read_text())
v3_path = HERE / 'linear18_scope_v3.json'
v3 = json.loads(v3_path.read_text())
assert v3['previous_scope_sha256'] == sha(v2_path)
assert v3['source_sha256'] == sha(HERE / 'linear18_scope_v3.py')
assert len(v2['rows']) == len(v3['rows']) == 3164
new_profiles = []
residual = []
for before, after in zip(v2['rows'], v3['rows']):
    assert before['profile'] == after['profile']
    a, b, c, x, y, z = before['profile']
    applies = a == c == 1 and z == 2 and ((x == 3 and y == 4) or (x == 4 and y == 3))
    expected = set(before['proved_reasons'])
    if applies:
        assert (a, b, c, x, y, z) == (1, 7, 1, 3, 4, 2)
        expected.add('CP2:A-three-four-two-triangles')
        if not before['proved_reasons']:
            new_profiles.append(before['profile'])
    assert set(after['proved_reasons']) == expected
    if not expected:
        residual.append(after['profile'])
assert new_profiles == v3['newly_proved_profiles'] == [[1, 7, 1, 3, 4, 2]]
assert len(residual) == v3['residual_profiles'] == 373
ledger = HERE / 'linear18_residual_profiles_v3.tsv'
expected_bytes = ''.join(' '.join(map(str, (a, x, z, 0, b, y, 0, 0, c))) + '\n'
                         for a, b, c, x, y, z in residual).encode()
assert ledger.read_bytes() == expected_bytes
assert sha(ledger) == v3['residual_ledger_sha256']
proof = ROOT / 'sections/three_by_four_rank_two.tex'
assert sha(proof) == v3['supplemental_proof_sha256']
source_join = ROOT / 'monoid/certificates/three_by_four_rank_two_scope_verified.json'
assert sha(source_join) == v3['supplemental_complete_source_join_sha256']
join = json.loads(source_join.read_text())
assert join['status'] == 'PASS_COMPLETE_THREE_BY_FOUR_RANK_TWO_SOURCE_SCOPE'
assert len(join['all_rank_two_orbits']) == 23
for item in join['inputs']:
    assert sha(ROOT / item['path']) == item['sha256']
assert sha(ROOT / 'monoid/code/check_three_by_four_rank_two_scope.py') == join['checker_sha256']
out = {'status': 'PASS_INDEPENDENT_LINEAR18_V3_EXTENSION',
       'canonical_profiles': 3164, 'proved_profiles': 2791, 'residual_profiles': 373,
       'new_profile': new_profiles[0], 'previous_independent_audit_sha256': sha(prior_path),
       'v3_scope_sha256': sha(v3_path), 'v3_source_sha256': v3['source_sha256'],
       'residual_ledger_sha256': sha(ledger), 'supplemental_proof_sha256': sha(proof),
       'supplemental_complete_source_join_sha256': sha(source_join),
       'extension_auditor_source_sha256': sha(Path(__file__)),
       'scope': 'Exactly one previously residual profile is removed by the checked three-by-four two-long-arrow triangle corollary. Every other row/reason and all373 remaining ledger rows are exact. No residual composition census is claimed complete.'}
(ROOT / 'acyclic/outputs/linear18_scope_v3_independent_audit.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
