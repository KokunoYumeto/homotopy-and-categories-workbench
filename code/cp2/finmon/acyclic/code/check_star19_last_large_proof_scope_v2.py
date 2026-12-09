#!/usr/bin/env python3
"""Independent last-star predicate/ledger check and source-bound proof review."""
from pathlib import Path
import datetime
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
B = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
C = R / 'converse/scope19'
OUT = B / 'star19_last_large_independent_review_001.json'


def info(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def checked(record):
    path = Path(record['path'])
    assert info(path) == record
    return path


scope_path = C / 'star19_last_large_supplement.json'
scope = json.loads(scope_path.read_text())
assert info(scope_path)['sha256'] == 'e7ec4409c7530f0b38a58aaaae83bdb1ef633ae6d10ce81218bb8e3b7c55d15c'
assert scope['status'] == 'PASS_EXACT_LAST_LARGE_STAR19_SUPPLEMENT'
for name in ['program', 'proof', 'literal_data', 'literal_count_metadata_derivation',
             'previous_scope', 'previous_ledger', 'new_ledger', 'unchanged_numerical_ledger']:
    checked(scope[name])
assert scope['proof']['sha256'] == '0c51e772dd2826081962e40e8ab1c8ab34cd131b425c53d2d7cb298df93030ed'
prior = json.loads(checked(scope['previous_scope']).read_text())
assert prior['new_ledger'] == scope['previous_ledger']
prior_peer = B / 'star19_four_leaf_supplement_independent_review_001.json'
assert info(prior_peer)['sha256'] == '68df1cfce8795e5bfa0ebd1e6b3e9cf98063d6349acbab109ef434320c47600f'
raw = checked(scope['previous_ledger']).read_bytes().splitlines(keepends=True)
assert len(raw) == len(prior['remaining_original_indices']) == 61
bits = []
proved = []
kept_lines = []
kept_ids = []
for local, (original, line) in enumerate(zip(prior['remaining_original_indices'], raw)):
    values = list(map(int, line.split()))
    assert len(values) == 9 and sum(values) == 19
    matrix = [values[start:start + 3] for start in (0, 3, 6)]
    assert all(matrix[i][j] == 0 for i, j in [(1, 0), (1, 2), (2, 0), (2, 1)])
    witnesses = []
    for leaf in (1, 2):
        other = 3 - leaf
        profile = [matrix[0][0], matrix[leaf][leaf], matrix[other][other], matrix[0][leaf], matrix[0][other]]
        hit = (matrix[0][0] == 8 and matrix[leaf][leaf] == 1 and matrix[other][other] == 5
               and matrix[0][leaf] == 2 and matrix[0][other] == 3)
        bits.append(dict(previous_index=local, original_index=original, leaf_swap=leaf == 2, profile=profile, matches=hit))
        if hit:
            witnesses.append(dict(leaf_swap=leaf == 2, profile=profile, proof='CP2:A-star-eight-five-binary-ternary-nineteen'))
    if witnesses:
        proved.append(dict(previous_index=local, original_index=original, hom_matrix=values, witnesses=witnesses))
    else:
        kept_lines.append(line)
        kept_ids.append(original)
        assert max(matrix[i][i] for i in range(3)) <= 7
assert bits == scope['tested_leaf_predicates'] and len(bits) == scope['predicate_boolean_count'] == 122
assert proved == scope['proved_rows'] and [x['original_index'] for x in proved] == [86]
assert scope['proved_profiles'] == 1 and scope['remaining_profiles'] == len(kept_lines) == 60
assert checked(scope['new_ledger']).read_bytes() == b''.join(kept_lines)
assert kept_ids == scope['remaining_original_indices'] == scope['required_numerical_original_indices']
numerical = checked(scope['unchanged_numerical_ledger']).read_bytes().splitlines(keepends=True)
assert len(numerical) == len(set(numerical)) == 71
indices = [numerical.index(line) for line in kept_lines]
assert indices == scope['required_numerical_local_indices']
assert scope['remaining_large_corner_original_indices'] == []
assert scope['canonical_full_star_profiles'] == 1548 and scope['proved_profiles_total'] == 1488
literal = json.loads(checked(scope['literal_data']).read_text())
assert literal['proof'] == scope['proof']
dependencies = [R / 'monoid/sections_mixed5.tex', C / 'six_center_binary_trivial_leaf.tex',
                R / 'converse/scope18/star18_frontier.tex', R / 'converse/scope18/affine_act_gates.tex',
                R / 'converse/scope18/global_eighteen_complete.tex']
record = dict(status='PASS_FULL_HOSTILE_PROOF_AND_EXACT_LAST_STAR19_SCOPE',
              utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), source=info(Path(__file__)),
              proof=scope['proof'], supplement=info(scope_path), previous_scope=scope['previous_scope'],
              previous_peer=info(prior_peer), literal_data=scope['literal_data'],
              literal_count_metadata_derivation=scope['literal_count_metadata_derivation'],
              dependencies=[info(path) for path in dependencies],
              reviewed_labels=['CP2:A-ternary-P5-fixed-core-bridge-surjection', 'CP2:A-star-eight-five-binary-ternary-nineteen'],
              full_mathematical_read=True,
              proof_checks=[
                  'The dual P5 resolution gives QU^2 -> QT -> QU with the stated differentials. The first QU copy and its degree-one image form an invariant acyclic subcomplex; quotienting leaves QU[2] plus the exact augmented interval complex, without an equivariant splitting assumption.',
                  'The actual cycle lift (v,-v) is natural and has zero BM projection; its BP projection is augmentation onto the P5 degree-two generator. The interval summand supplies the BM projection, so the joint corner map is onto.',
                  'The binary no-fixed-point stalk is transitive. When a minimal right ideal has size at most two it is the actual represented ideal, and its contractible action space permits the actual three-arrow arm deletion.',
                  'The remaining budget forces a 2x3 band: the c=1,g=3 alternative has only singleton or three-point core orbits, and each singleton core orbit is globally M-fixed.',
                  'The ternary core has size two or three. In the three-point case every commuting left actor is identity. In the two-point case left actors are exactly identity/P0/P1; a sole nontrivial Pi yields a proper cut retract.',
                  'When both Pi occur the left action space is connected and every minimal M actor is constant. An acyclic leaf therefore makes edge H2 zero; the P5 leaf is handled by the joint bridge surjection. Both cases force all corner restrictions to vanish and the relative square to be zero.',
                  'All actual-retract recognitions retain integral split summands, the primitive square, trivial fundamental group, and a strict arrow decrease to the adopted <=18 obstruction.'
              ],
              predicate_boolean_count=122, proved_rows=proved, new_ledger=scope['new_ledger'],
              remaining_original_indices=kept_ids, remaining_profiles=60,
              required_numerical_local_indices=indices, unchanged_numerical_ledger=scope['unchanged_numerical_ledger'],
              scope='Full proof review and independent arithmetic only. The already closed literal receipt is bound, not described as a fresh rerun. Sixty finite star profiles still require their independently closed receipts; no numerical completion is inferred.')
with OUT.open('x') as stream:
    json.dump(record, stream, indent=2)
    stream.write('\n')
print(json.dumps(dict(status=record['status'], receipt=info(OUT), bits=122, removed=[86], finite=60, large=0)))
