"""Independent exact18 star arithmetic and targeted proof-hypothesis audit.

No scope or category producer is imported. All base/frontier predicates are
reconstructed from the reviewed theorem statements. This is a cardinality
partition only; the61 residual composition profiles remain unexcluded.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'converse/scope18'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def positive_compositions(total, length, prefix=()):
    if length == 1:
        yield prefix + (total,)
    else:
        for value in range(1, total - length + 2):
            yield from positive_compositions(total - value, length - 1, prefix + (value,))


def swap(p):
    a, b, c, s, t = p
    return a, c, b, t, s


def edge_h2(a, b, s):
    return s == 1 or a + b + s <= 5 or (a <= 2 and b <= 2)


def bounded_edge_products(a, b, s):
    return (s <= 2 or (a <= 4 and b <= 4) or a + b + s <= 11 or
            (a <= 2 and b <= 11) or (b <= 2 and a <= 11) or
            (a <= 3 and b <= 6) or (b <= 3 and a <= 6))


def base(p):
    a, b, c, s, t = p
    tests = {
        'CP2:A-star-small-center-eighteen': a <= 4,
        'CP2:A-two-block_all_corner_H2zero': a <= 4 and b <= 4 and c <= 4,
        'CP2:A-two-block_zero_edge_and_leaf': (c <= 4 and edge_h2(a, b, s)) or (b <= 4 and edge_h2(a, c, t)),
        'CP2:A-star-coned-binary': (c <= 4 and t == 1 and s <= 2) or (b <= 4 and s == 1 and t <= 2),
        'star_Mayer_Vietoris_H3center_zero_bounded_edges': a <= 5 and bounded_edge_products(a, b, s) and bounded_edge_products(a, c, t),
        'CP2:A-star-leaves-bounded-eleven': a <= 11 and b <= 4 and c <= 4 and (b <= 2 or s <= 2) and (c <= 2 or t <= 2)}
    return {label for label, applies in tests.items() if applies}


def frontier(p):
    a, b, c, s, t = p
    tests = {
        'CP2:A-star-binary-leaf-eleven': a <= 11 and b == 1 and t <= 2,
        'CP2:A-star-small-three-leaf': a <= 11 and b <= 2 and c <= 4 and t <= 3,
        'CP2:A-star-three-leaf-four-states': a <= 8 and b == 1 and c <= 3 and t <= 4,
        'CP2:A-star-twelve-binary-leaves': p == (12, 1, 1, 2, 2),
        'CP2:A-star-coned-three-five-eight': p == (5, 1, 8, 1, 3) or p == (8, 1, 5, 1, 3)}
    return {label for label, applies in tests.items() if applies}


labelled = list(positive_compositions(18, 5))
canonical = sorted({min(p, swap(p)) for p in labelled})
assert len(labelled) == 2380 and sum(p == swap(p) for p in labelled) == 28
assert len(canonical) == 1204
old_path = HERE / 'star18_scope.json'
new_path = HERE / 'star18_scope_v2.json'
old = json.loads(old_path.read_text())
new = json.loads(new_path.read_text())
assert old['source_sha256'] == sha(HERE / 'star18_scope.py')
assert old['proof_sha256'] == sha(HERE / 'star18_reductions.tex')
assert old['ledger_sha256'] == sha(HERE / 'star18_residual_profiles.tsv')
assert new['source_sha256'] == sha(HERE / 'star18_scope_v2.py')
assert new['previous_scope_sha256'] == sha(old_path)
assert [tuple(row['profile']) for row in old['rows']] == canonical
assert [tuple(row['profile']) for row in new['rows']] == canonical
for p, before, after in zip(canonical, old['rows'], new['rows']):
    assert set(before['proved_reasons']) == base(p)
    assert set(after['proved_reasons']) == base(p) | frontier(p) | frontier(swap(p))
old_pending = [p for p in canonical if not base(p)]
pending = [p for p in canonical if not (base(p) | frontier(p) | frontier(swap(p)))]
assert len(old_pending) == old['residual_profiles'] == 87
assert len(pending) == new['residual_profiles'] == 61
assert new['proved_profiles'] == 1143
assert max(max(p[:3]) for p in pending) == new['maximum_residual_corner'] == 7
ledger = HERE / 'star18_residual_profiles_v2.tsv'
expected = ''.join(' '.join(map(str, (a, s, t, 0, b, 0, 0, 0, c))) + '\n' for a, b, c, s, t in pending).encode()
assert ledger.read_bytes() == expected
assert sha(ledger) == new['residual_ledger_sha256']
for name, expected_hash in new['proof_sha256'].items():
    assert sha(ROOT / name) == expected_hash
result = {'status': 'PASS_INDEPENDENT_STAR18_SCOPE_AND_PREDICATE_AUDIT',
          'labelled_profiles': 2380, 'leaf_swap_fixed_profiles': 28,
          'canonical_profiles': 1204, 'proved_profiles': 1143, 'residual_profiles': 61,
          'previous_residual_profiles': 87,
          'residual_corner_max_histogram': dict(Counter(max(p[:3]) for p in pending)),
          'scope_source_sha256': new['source_sha256'], 'scope_receipt_sha256': sha(new_path),
          'base_scope_source_sha256': old['source_sha256'],
          'residual_ledger_sha256': sha(ledger), 'proof_sha256': new['proof_sha256'],
          'independent_audit_source_sha256': sha(Path(__file__)),
          'targeted_proof_review': 'All cardinality predicates match the named base/frontier/coned-three theorem hypotheses, in both leaf orders. The center<=5 Mayer--Vietoris cut uses vanishing in degrees>=3 to pass boundedness and make H4 restriction injective; each edge theorem annihilates all rational H2 products under that boundedness. No17-specific large-corner theorem is reused.',
          'scope': 'Complete arithmetic/proof partition only. The61 listed residual composition profiles remain an explicit independent obligation.'}
(ROOT / 'acyclic/outputs/star18_scope_v2_independent_audit.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
