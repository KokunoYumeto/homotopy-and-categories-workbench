#!/usr/bin/env python3
"""Source-bound hostile proof review and independent small R3-action control."""
from pathlib import Path
from itertools import product
from collections import Counter
import datetime, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews/linear_small_extreme_triangle_orbits_verified.json')

def ref(p):
    data = p.read_bytes()
    return {'path': str(p), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def main():
    assert not OUT.exists()
    proof = ROOT / 'converse/scope19/linear_small_extreme_triangle_orbits.tex'
    assert ref(proof)['sha256'] == '9e5dbfc8a0f9ada86dd8f695a4cd0edde3faa251f443792bbc788f1876f84b4c'
    actions = []
    counts = {}
    equations = 0
    for s in range(1, 4):
        maps = list(product(range(s), repeat=s))
        compose = lambda a, b: tuple(a[b[i]] for i in range(s))
        row = Counter()
        for p, q in product(maps, repeat=2):
            if any(compose(a, b) != b for a, b in product((p, q), repeat=2)):
                continue
            equations += 4 * s
            U = set(p)
            assert U == set(q)
            assert all(p[u] == q[u] == u for u in U)
            if len(U) == 1:
                case = 'joint_fixed_core'
            elif len(U) == s:
                assert p == q == tuple(range(s))
                case = 'trivial_extreme_action'
            elif p == q:
                case = 'proper_common_idempotent_cut'
            else:
                assert s == 3 and len(U) == 2
                w, = set(range(s)) - U
                assert p[w] != q[w]
                # This is literally the regular left R3 set, with labels
                # w=1, p(w)=e0 and q(w)=e1.
                names = (w, p[w], q[w])
                regular_table = ((0, 1, 2), (1, 1, 2), (2, 1, 2))
                actual = (tuple(range(s)), p, q)
                for a, b in product(range(3), repeat=2):
                    assert actual[a][names[b]] == names[regular_table[a][b]]
                case = 'regular_left_R3_interval'
            row[case] += 1
            actions.append({'states': s, 'P0': p, 'P1': q, 'case': case})
        counts[str(s)] = dict(sorted(row.items()))
    assert [sum(counts[str(s)].values()) for s in range(1, 4)] == [1, 3, 16]
    assert counts['3'] == {'joint_fixed_core': 3, 'proper_common_idempotent_cut': 6,
                          'regular_left_R3_interval': 6, 'trivial_extreme_action': 1}
    dependencies = [
        'converse/high_objects/local_lemmas.tex',
        'converse/scope17/triangle_compression.tex',
        'sections/three_by_three_full_products.tex',
        'sections/three_by_four_rank_two.tex',
        'monoid/sections_lower.tex',
        'converse/R9_section.tex',
        'converse/scope18/trivial_extreme_corner_retract.tex',
        'converse/scope19/linear_small_middle_binary.tex',
        'converse/scope19/initial_reductions.tex',
    ]
    result = {
        'status': 'PASS_FULL_HOSTILE_SMALL_EXTREME_TRIANGLE_PROOF_AND_R3_CONTROL',
        'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'reviewer': 'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit',
        'program': ref(Path(__file__).resolve()), 'proof': ref(proof),
        'dependencies': [ref(ROOT / p) for p in dependencies],
        'full_mathematical_read': True,
        'findings': [
            'The exact endpoint orbit functors are actual rational ring equivalences; no finite-CW type is assigned to their quotient.',
            'Long-arrow collapse is used only for its unconditional H2 pullback surjection; the actual Karoubi compression keeps the middle monoid unchanged.',
            'Every forbidden actor preimage lies in that middle monoid because band actors are allowed. Its eventual local group remains an object of Kar(C), so integral cyclic restriction and line-bundle nilpotence apply to the original finite-CW source.',
            'All thirteen 3x3 hull cases other than the specified character case are unconditional hull-level zero-product obstructions; the nine maximal allowed targets correctly finish that case.',
            'The order-two endpoint branches use exact orbit bounds or the actual smaller extreme-corner retract, with the proper cardinality inequality.',
            'The R3 ternary residual is literally a regular left action, hence its action category is contractible. The other two inclusion-comma categories are BR3 and a category with initial identity, so Quillen A has the correct direction.',
            'The joint-fixed-arrow and proper-cut branches preserve the full category and its singleton-long composition; no isolated edge boundedness is inferred.',
        ],
        'literal_control': {'total_actions': len(actions), 'counts': counts,
                            'right_zero_action_equations': equations,
                            'actions': actions},
        'scope': 'Full mathematical peer review plus an independent complete R3 action control on at most3 states. No linear inventory or finite-stream completion is asserted.'
    }
    OUT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(ref(OUT)))

if __name__ == '__main__':
    main()
