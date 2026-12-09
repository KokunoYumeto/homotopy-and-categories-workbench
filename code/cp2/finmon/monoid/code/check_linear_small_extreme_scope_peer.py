#!/usr/bin/env python3
"""Independent no-import replay of the frozen 557-to-540 triangle scope."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
SCOPE = ROOT / 'converse/scope19'
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews/linear_small_extreme_scope_verified.json')


def ref(path):
    path = Path(path)
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def check(binding):
    assert ref(binding['path']) == binding


def predicates(matrix):
    a, x, z, _, b, y, _, _, c = matrix
    # These tests are read directly from the three theorem statements.
    stalks = sorted((x, y))
    first = max(a, c) <= 2 and (stalks[0] <= 2 or stalks[1] <= 3)
    second = a <= 2 and c == 2 and z == 1 and ((y <= 3) or (y == 4 and x <= 3))
    third = a == 1 and c <= 3 and max(x, y) <= 3 and z == 1
    return (first, second, third)


def main():
    path = SCOPE / 'linear19_small_extreme_supplement.json'
    assert ref(path)['sha256'] == 'a37134c08bb66d638ff13bdeda0f28e3ea9f3c4887cfb4f7de57e11f011160bc'
    result = json.loads(path.read_text())
    assert result['status'] == 'PASS_EXACT_SMALL_EXTREME_TRIANGLE_NINETEEN_SUPPLEMENT'
    bindings = []
    for key, value in result.items():
        if isinstance(value, dict) and set(value) == {'path', 'bytes', 'sha256'}:
            check(value)
            bindings.append(value)
    parent = json.loads(Path(result['previous_scope']['path']).read_text())
    assert parent['remaining_profiles'] == 557
    assert parent['new_ledger'] == result['previous_ledger']
    assert result['previous_scope_peer']['sha256'] == 'e6f9705cab76f405cc951955893aaa3e18ee32f09229d25bd290cad69a470238'
    assert result['mathematical_peer_review']['sha256'] == '537865a1f77433f74148ee941331b1add944fbf447c7f4a0500bc10ba94ef16d'
    assert result['proof']['sha256'] == '9e5dbfc8a0f9ada86dd8f695a4cd0edde3faa251f443792bbc788f1876f84b4c'
    old_lines = Path(result['previous_ledger']['path']).read_bytes().splitlines(keepends=True)
    ids = parent['remaining_original_indices']
    assert len(old_lines) == len(ids) == len(set(ids)) == 557
    labels = ('CP2:A-relative-small-band-endpoint-orbits',
              'CP2:A-linear19-two-endpoint-short-stalk',
              'CP2:A-linear19-three-sink-ternary-stalk')
    tests, cuts, survivors, kept_lines = [], [], [], []
    by_gate = {label: set() for label in labels}
    for position, (original, line) in enumerate(zip(ids, old_lines)):
        h = list(map(int, line.split()))
        assert len(h) == 9 and sum(h) == 19
        assert h[3] == h[6] == h[7] == 0
        assert min(h[k] for k in (0, 1, 2, 4, 5, 8)) > 0
        opposite = [h[8 - 3*j - i] for i in range(3) for j in range(3)]
        # Opposite followed by reversal of the object order restores upper triangular support.
        assert opposite == [h[8], h[5], h[2], 0, h[4], h[1], 0, 0, h[0]]
        witnesses = []
        for rev, matrix in ((False, h), (True, opposite)):
            profile = [matrix[j] for j in (0, 4, 8, 1, 5, 2)]
            for label, bit in zip(labels, predicates(matrix)):
                tests.append(dict(previous_index=position, original_index=original,
                                  opposite=rev, profile=profile, gate=label, matches=bit))
                if bit:
                    by_gate[label].add(original)
                    witnesses.append(dict(opposite=rev, profile=profile, proof=label))
        if witnesses:
            cuts.append(dict(previous_index=position, original_index=original,
                             hom_matrix=h, witnesses=witnesses))
        else:
            survivors.append(original)
            kept_lines.append(line)
    assert len(tests) == result['predicate_boolean_count'] == 3342
    assert tests == result['tested_orientation_predicates']
    assert cuts == result['proved_rows'] and len(cuts) == result['proved_profiles'] == 17
    assert {label: sorted(v) for label, v in by_gate.items()} == result['gate_original_indices']
    removed = [r['original_index'] for r in cuts]
    assert removed == [144, 158, 204, 213, 238, 243, 252, 253, 254, 255, 339, 342, 364, 366, 375, 376, 378]
    assert survivors == result['remaining_original_indices'] and len(survivors) == result['remaining_profiles'] == 540
    assert b''.join(kept_lines) == Path(result['new_ledger']['path']).read_bytes()
    assert result['canonical_full_linear_profiles'] == parent['canonical_full_linear_profiles'] == 4368
    assert result['proved_profiles_total'] == 4368 - 540
    assert result['unchanged_numerical_ledger'] == parent['unchanged_numerical_ledger']
    capacity = json.loads(Path(result['capacity_partition']['path']).read_text())
    part = [p for p in capacity['parts'] if p['support'] == 'linear']
    assert len(part) == 1
    engine_ids = part[0]['engine_original_indices']
    engine_lines = Path(result['unchanged_numerical_ledger']['path']).read_bytes().splitlines()
    assert len(engine_ids) == len(engine_lines) == 617
    actual = {i: list(map(int, line.split())) for i, line in zip(engine_ids, engine_lines)}
    for oid, line in zip(ids, old_lines):
        if oid in actual:
            assert actual[oid] == list(map(int, line.split()))
    required = [i for i in survivors if i in actual]
    large = [i for i in survivors if i not in actual]
    assert required == result['required_numerical_original_indices'] and len(required) == 538
    assert [engine_ids.index(i) for i in required] == result['required_numerical_local_indices']
    assert large == result['remaining_large_corner_original_indices'] == [79, 251]
    assert [i for i in engine_ids if i not in set(required)] == result['proof_redundant_numerical_original_indices']
    assert result['remaining_small_corner_capacity_original_indices'] == []
    assert sorted(set(removed) & set(parent['remaining_large_corner_original_indices'])) == [252, 253, 254, 255, 378]
    assert len(set(removed) & set(parent['required_numerical_original_indices'])) == 12
    payload = dict(status='PASS_INDEPENDENT_FULL_SMALL_EXTREME_TRIANGLE_SCOPE_REPLAY',
                   utc=datetime.now(timezone.utc).isoformat(), program=ref(__file__),
                   producer_receipt=ref(path), bindings=bindings,
                   old_profiles=557, orientation_predicate_bits=3342,
                   exact_test_serialization_sha256=hashlib.sha256(json.dumps(tests, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
                   removed_original_indices=removed, gate_counts={k: len(v) for k, v in by_gate.items()},
                   remaining_profiles=540, remaining_numerical=538, remaining_large=large,
                   new_ledger=ref(result['new_ledger']['path']),
                   scope='No producer imports. Every old-row/orientation/theorem bit, witness, raw retained ledger byte, and old617 numeric correspondence is reconstructed. This is an exact scope supplement only; no additional numerical completion is claimed.')
    assert not OUT.exists()
    OUT.write_text(json.dumps(payload, indent=2) + '\n')
    print(json.dumps(ref(OUT)))


if __name__ == '__main__':
    main()
