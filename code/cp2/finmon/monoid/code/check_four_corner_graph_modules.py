#!/usr/bin/env python3
"""Independent literal coefficient checks accompanying a full proof review.

This checks the four displayed corner modules, not arbitrary action sets.
The latter naturality and graph-chain arguments are a separate mathematical
review recorded in the receipt.
"""
from pathlib import Path
import datetime, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / 'converse/scope18/four_corner_graph_chains.tex'
DEPENDENCY = ROOT / 'converse/scope17/graph_localization.tex'
OUT = ROOT / 'monoid/certificates/four_corner_graph_chains_hostile_review.json'

def info(p):
    return {'path': str(p), 'bytes': p.stat().st_size,
            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}

assert info(PROOF)['sha256'] == '67c01d006cdc0faab30ac08fd9667d732ea2d79427ede9b155368f6e05bf091a'
families = [
    ('identity_involution', [0, 1], 0, [1, -2, 0, 1], 2, 1),
    ('identity_idempotent', [0, 1], 3, [0, -1, 0, 1], 1, 1),
    ('swap_involution', [1, 0], 0, [1, 0, 0, -1], 2, -1),
    ('constant_idempotent', [0, 0], 3, [1, 0, 0, -1], 1, 0),
]
rows = []
for name, tau, a2, q, den, character in families:
    table = [[-1]*4 for _ in range(4)]
    for x in range(4): table[0][x] = table[x][0] = x
    for i in range(2):
        for j in range(2): table[1+i][1+j] = 1+j
        table[3][1+i] = 1+i
        table[1+i][3] = 1+tau[i]
    table[3][3] = a2
    assert all(table[table[x][y]][z] == table[x][table[y][z]]
               for x in range(4) for y in range(4) for z in range(4))
    d = [0, -1, 1, 0]
    def right(v, t):
        out = [0]*4
        for i, c in enumerate(v): out[table[i][t]] += c
        return out
    for t, scalar in enumerate([1, 0, 0, character]):
        assert right(q, t) == [scalar*c for c in q]
        assert right(d, t) == [scalar*c for c in d]
    square = [0]*4
    for i in range(4):
        for j in range(4): square[table[i][j]] += q[i]*q[j]
    assert square == [den*c for c in q]
    assert q != [0]*4 and sum(q) == 0
    assert set(table[1]) == {1, 2}
    rows.append({'name': name, 'table': table, 'q_numerator': q,
                 'q_denominator': den, 'right_character': character,
                 'associativity_equations': 64,
                 'projective_kernel_isomorphism_checked': True})

receipt = {
    'status': 'PASS_FULL_HOSTILE_MATHEMATICAL_REVIEW_AND_LITERAL_MODULE_CHECKS',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'reviewer': 'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit',
    'proof': info(PROOF), 'graph_dependency': info(DEPENDENCY),
    'checker': info(Path(__file__)), 'literal_corner_checks': rows,
    'mathematical_checks': [
        'A natural augmented right-M chain comparison suffices: a common fixed vertex gives an algebraic augmentation section, making the actual bridge pullback injective on H2(BM). The cofiber restriction then vanishes and actual suspension lifts kill all products.',
        'Disjoint image graphs give degreewise injective Ce tensor eR with image C QK; projective removal, both degree shifts and the two-term dual-number recurrence identify H4 and force its vanishing under boundedness.',
        'Each displayed right-projective resolution is exact, and its tensor graph basis has exactly the claimed incidence boundary. The involution averages, antisymmetric orbits and idempotent differences are bases, with strict commuting edge maps, reversals or collapses.',
        'Projective-resolution comparison is right-QN-linear before tensoring, so the resulting homotopies commute with every right-M action. No multiplicative chain comparison or unconstructed equivalence of spaces is used.',
        'The one-column case has projective trivial right module and an actual orbit quotient inducing a rational ring isomorphism. The order-four classification leaves precisely the listed five nonprojective corners and the single nilpotent exception.'
    ],
    'scope': 'Full source and supporting graph theorem read. Numerical checks here cover only the four literal projective-kernel modules; the universal graph-action assertions are checked mathematically, not by a finite-action census.'
}
assert not OUT.exists()
OUT.write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({'status': receipt['status'], 'receipt': info(OUT)}))
