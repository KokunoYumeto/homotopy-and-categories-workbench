#!/usr/bin/env python3
"""Full proof/source review plus independent two-profile cardinality replay."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
W = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
S = R / 'converse/scope19/linear19_three_initial_supplement.json'
OUT = W / 'linear19_three_initial_independent_review_001.json'


def ref(p):
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=sha256(b).hexdigest())


def checked(d):
    p = Path(d['path'])
    assert ref(p) == d
    return p


assert not OUT.exists()
assert ref(S)['sha256'] == '2a594031d3bcccb91aeb7158e5b6d38ab337e7bc3803d8037dcd1f4f71a32cb6'
s = json.loads(S.read_text())
assert s['status'] == 'PASS_EXACT_THREE_INITIAL_NINETEEN_SUPPLEMENT'
for key in ['program', 'proof', 'proof_derivation', 'literal_data', 'previous_scope', 'previous_ledger', 'new_ledger', 'unchanged_numerical_ledger']:
    checked(s[key])
assert s['proof']['sha256'] == 'f9243a539cdb5f494d01dcac16798a98c4c539a24a930f60722bb37bc89154ad'
derivation = json.loads(checked(s['proof_derivation']).read_text())
for key in ['program', 'parent', 'successor']:
    checked(derivation[key])
text = checked(derivation['parent']).read_text()
for edit in derivation['replacements']:
    assert text.count(edit['old']) == 1
    text = text.replace(edit['old'], edit['new'])
assert text == checked(s['proof']).read_text()
for edit in reversed(derivation['replacements']):
    assert text.count(edit['new']) == 1
    text = text.replace(edit['new'], edit['old'])
assert text == checked(derivation['parent']).read_text()
literal = json.loads(checked(s['literal_data']).read_text())
checked(literal['program'])
assert literal['proof'] == s['proof'] and literal['proof_derivation'] == s['proof_derivation']
assert literal['status'] == 'PASS_ALL_SMALL_INITIAL_ACTS_CUTS_AND_ACTUAL_CONNECTING_GRAPHS'
assert literal['all_composition_cases'] == len(literal['literal_cases']) == 894
assert literal['graph_cases'] == 96
previous = json.loads(checked(s['previous_scope']).read_text())
previous_peer_path = W / 'linear19_binary_middle_scope_independent_review_001.json'
assert ref(previous_peer_path)['sha256'] == '03920a2f5860e53a28c80d13524fe03af30590af549d436052ab88c7bc960ceb'
previous_peer = json.loads(previous_peer_path.read_text())
assert previous_peer['supplement'] == s['previous_scope']
assert previous['new_ledger'] == s['previous_ledger']
lines = checked(s['previous_ledger']).read_bytes().splitlines(keepends=True)
assert len(lines) == len(previous['remaining_original_indices']) == 559
bits, proved, kept, remaining, large = [], [], [], [], []
for local, (original, line) in enumerate(zip(previous['remaining_original_indices'], lines)):
    h = list(map(int, line.split()))
    assert len(h) == 9 and sum(h) == 19 and h[3] == h[6] == h[7] == 0
    matrix = [h[3 * i:3 * i + 3] for i in range(3)]
    witnesses = []
    for opposite in (False, True):
        m = [[matrix[2 - j][2 - i] for j in range(3)] for i in range(3)] if opposite else matrix
        a, b, c = (m[i][i] for i in range(3))
        x, y, z = m[0][1], m[1][2], m[0][2]
        profile = [a, b, c, x, y, z]
        hit = a <= 3 and b == 1 and c <= 8 and y == 2 and (x, z) in ((2, 3), (3, 2))
        bits.append(dict(previous_index=local, original_index=original, opposite=opposite, profile=profile, matches=hit))
        if hit:
            witnesses.append(dict(opposite=opposite, profile=profile, proof='CP2:A-linear-three-initial-two-small-stalks-nineteen'))
    if witnesses:
        proved.append(dict(previous_index=local, original_index=original, hom_matrix=h, witnesses=witnesses))
    else:
        kept.append(line)
        remaining.append(original)
        if max(h[0], h[4], h[8]) > 7:
            large.append(original)
assert bits == s['tested_orientation_predicates'] and len(bits) == s['predicate_boolean_count'] == 1118
assert proved == s['proved_rows'] and [p['original_index'] for p in proved] == [441, 442]
assert s['proved_profiles'] == 2
assert checked(s['new_ledger']).read_bytes() == b''.join(kept)
assert remaining == s['remaining_original_indices'] and len(remaining) == s['remaining_profiles'] == 557
assert s['canonical_full_linear_profiles'] == 4368 and s['proved_profiles_total'] == 4368 - 557
assert large == s['remaining_large_corner_original_indices'] and len(large) == 7
for key in ['unchanged_numerical_ledger', 'required_numerical_original_indices', 'required_numerical_local_indices', 'proof_redundant_numerical_original_indices']:
    assert s[key] == previous[key]
assert len(s['required_numerical_original_indices']) == 550
assert set(s['required_numerical_original_indices']).isdisjoint(large)
assert set(s['required_numerical_original_indices']) | set(large) == set(remaining)
record = dict(status='PASS_FULL_THREE_INITIAL_PROOF_AND_EXACT_TWO_PROFILE_SCOPE',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              proof=s['proof'], proof_derivation=s['proof_derivation'], supplement=ref(S),
              literal_data=s['literal_data'], literal_checker=literal['program'],
              previous_scope=s['previous_scope'], previous_peer=ref(previous_peer_path),
              dependencies=[ref(R / p) for p in ['converse/scope18/linear18_large_corners.tex',
                  'acyclic/notes/nineteen_graph_block_reductions.tex',
                  'converse/scope19/three_object_engine_reductions.tex',
                  'converse/scope18/global_eighteen_complete.tex']],
              full_mathematical_read=True, full_literal_checker_source_read=True,
              findings=[
                  'The only nonprojective left augmentation at order at most three is the identity-adjoined left-zero two-band. Its right actors are retractions onto a common image, with the stated opposite composition convention.',
                  'Every displayed cut endomorphism is idempotent, commutes with the right initial action, is equivariant under the last corner, and satisfies gamma_Z mu = mu gamma_X. It is strictly smaller in each branch where a cut is invoked.',
                  'When both initial actions are trivial, the actual extreme-corner quotient has a strict identity section and H2 isomorphism. The accepted actual CP2-retract recognition is applicable; this is not merely a rational cohomology argument for a smaller category.',
                  'In the exceptional graph case, the category of elements has exactly two A corners at the common-image states, a trivial corner at w, and trivial Y corners. Its strict arrows are the two e_i legs and the four labelled composition arrows. No two strict arrows compose.',
                  'All outgoing actions of those A corners are trivial. Collapsing the A corners while keeping the strict arrows is an actual rational equivalence by the height-one bar pushout, since BA is contractible.',
                  'For a commuting N actor, a leg can become an e_i endomorphism at a core state. The graph quotient sends that endomorphism to its identity, so the induced collapsed-edge action is strictly natural. The composition arrows retain their X labels.',
                  'BD is rationally a graph. Its actual collapse therefore surjects onto H2 cohomology, is an H4 isomorphism and passes boundedness. The N-natural graph comparison remains a rational equivalence after the nonnegative N bar and in the actual cofibers.',
                  'The directed-graph-collapse theorem has exactly the required order-eight and boundedness hypotheses. The two X/Z size cases and all projective/nonprojective initial-corner branches are exhausted.',
                  'The independently authored literal checker source was read in full: its action-law tests, chronological composition, normalized boundaries, graph quotient and commuting-actor equations agree with the typed proof. Its already closed 894-case receipt is rehashed; this review does not claim a fresh execution of that checker.'
              ],
              predicate_boolean_count=1118, tested_orientation_predicates=bits, proved_rows=proved,
              new_ledger=s['new_ledger'], remaining_profiles=557, remaining_original_indices=remaining,
              required_numerical_original_indices=s['required_numerical_original_indices'],
              required_numerical_local_indices=s['required_numerical_local_indices'],
              unchanged_numerical_ledger=s['unchanged_numerical_ledger'],
              remaining_large_corner_original_indices=large,
              scope='Full proof/source review and independent arithmetic. The 550 required finite originals and local indices are unchanged; seven large-corner obligations remain. No finite completion or live input change is inferred.')
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), predicates=1118, proved=[441, 442], remaining=557, finite=550, large=7)))
