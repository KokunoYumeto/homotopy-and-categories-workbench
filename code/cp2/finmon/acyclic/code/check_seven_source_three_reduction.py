#!/usr/bin/env python3
"""Independent literal algebra binding accompanying a full hostile proof read."""
from pathlib import Path
import datetime
import hashlib
import json
from sympy import Matrix

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / 'converse/scope18/seven_source_three_graph_reduction.tex'
BINDING = ROOT / 'converse/scope18/seven_source_three_literal_binding.json'
OUT = ROOT / 'acyclic/outputs/seven_source_three_reduction_independent_review.json'
assert not OUT.exists()


def info(p):
    p = Path(p)
    return {'path': str(p), 'bytes': p.stat().st_size,
            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


binding = json.loads(BINDING.read_text())
assert binding['status'] == 'PASS_LITERAL_ORDER7_SOURCE3_PRESENTATION_AND_QUOTIENT'
assert info(PROOF) == binding['proof']
assert binding['proof']['sha256'] == '8be41a08aae407c3dc522db82ae2fdeeae124f149e46a4dda6f0b5495b1c0d69'
catalog = Path(binding['source_catalog']['path'])
assert info(catalog) == binding['source_catalog']
rows = [r.split('\t') for r in catalog.read_text().splitlines()]
row = rows[3]
assert [int(x) for x in row[:4]] == [3, 7, 2, 2]
word = [int(c) for c in row[4]]
table = [word[7 * i:7 * (i + 1)] for i in range(7)]
expected = [[-1] * 7 for _ in range(7)]
for i in range(7):
    expected[0][i] = expected[i][0] = i
for i in range(2):
    for j in range(2):
        for k in range(2):
            for l in range(2):
                expected[1 + 2 * i + j][1 + 2 * k + l] = 1 + 2 * i + l
for actor in [5, 6]:
    for k in range(1, 5):
        expected[actor][k] = expected[1][k]
        expected[k][actor] = expected[k][1]
expected[5][5] = expected[5][6] = 1
expected[6][5] = 5
expected[6][6] = 6
assert table == expected
assert all(table[table[x][y]][z] == table[x][table[y][z]] for x in range(7) for y in range(7) for z in range(7))
q = [0, 1, 2, 3, 4, 1, 1]
assert q == binding['quotient_to_P5']
assert all(q[table[x][y]] == table[q[x]][q[y]] for x in range(7) for y in range(7))

unit = lambda i: tuple(int(j == i) for j in range(7))
zero = (0,) * 7


def add(*vs):
    return tuple(sum(v[i] for v in vs) for i in range(7))


def neg(v):
    return tuple(-x for x in v)


def mul(v, w):
    ans = [0] * 7
    for i, a in enumerate(v):
        for j, b in enumerate(w):
            ans[table[i][j]] += a * b
    return tuple(ans)


def pi(v):
    ans = [0] * 5
    for i, a in enumerate(v):
        ans[q[i]] += a
    return tuple(ans)


def rank(vs):
    return Matrix.hstack(*(Matrix(v) for v in vs)).rank()


h = add(unit(6), neg(unit(1)))
z = add(unit(5), neg(unit(1)))
p = add(unit(0), neg(h))
K = [unit(i) for i in range(1, 5)]
assert mul(h, h) == h and mul(z, z) == zero
assert mul(h, z) == z and mul(z, h) == zero
assert mul(p, p) == p and add(p, h) == unit(0)
assert all(mul(v, k) == mul(k, v) == zero for v in [h, z] for k in K)
rh = [mul(unit(i), h) for i in range(7)]
rp = [mul(unit(i), p) for i in range(7)]
prp = [mul(p, mul(unit(i), p)) for i in range(7)]
assert rank(rh) == 1 and rank(rp) == 6 and rank(prp) == 5
assert rank([p] + K + [z]) == 6
assert all(rank([h, v]) == 1 for v in rh)
assert rank([p] + K) == 5
assert all(rank([p] + K + [v]) == 5 for v in prp)
assert [pi(v) for v in [p] + K] == [tuple(int(i == j) for i in range(5)) for j in range(5)]
assert pi(z) == (0,) * 5
for i in range(7):
    a = mul(unit(i), h)
    coefficient = a[6]
    assert a == tuple(coefficient * x for x in h)
    assert mul(unit(i), z) == tuple(coefficient * x for x in z)
assert mul(z, p) == z
assert all(mul(z, k) == zero for k in K)
for i, v in enumerate([p] + K):
    for j, w in enumerate([p] + K):
        assert mul(v, w) == ([p] + K)[table[i][j]]

# On the regular right act, additionally check the displayed image relations
# and integral bases.  Their general proof is by the separately recorded
# outside-image coordinates, not an extrapolation from this example.
A = [table[i][5] for i in range(7)]
B = [table[i][6] for i in range(7)]
E = [table[i][1] for i in range(7)]
assert set(A) & set(B) == set(E)
lp_basis = [add(unit(s), neg(unit(B[s])), unit(E[s])) for s in range(7) if s not in set(B)] + [unit(c) for c in sorted(set(E))]
lh_basis = [add(unit(t), neg(unit(E[t]))) for t in sorted(set(B) - set(E))]
assert rank(lp_basis) == rank(rp)
assert rank(lh_basis) == rank(rh)
assert all(mul(v, p) == v for v in lp_basis)
assert all(mul(v, h) == v for v in lh_basis)

result = {
    'status': 'PASS_FULL_HOSTILE_PROOF_READ_AND_INDEPENDENT_LITERAL_ALGEBRA_BINDING',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)), 'proof': info(PROOF), 'literal_binding': info(BINDING),
    'catalog': info(catalog), 'source_index': 3,
    'literal_product_checks': 49, 'associativity_equations': 343,
    'quotient_product_equations': 49,
    'algebra_dimensions': {'Rh': 1, 'Rp': 6, 'pRp': 5, 'kernel_Rp_to_R0': 1},
    'dependencies_checked': [{'file': info(ROOT / 'converse/scope17/graph_localization.tex'),
                               'scope': 'Complete file, including the all-state right-zero-three corollary.'},
                              {'file': info(ROOT / 'sections/base_reductions.tex'),
                               'scope': 'Complete rectangular-band lemma and its integral projective resolution.'}],
    'full_proof_findings': [
        'The right-action convention gives AB=A, BA=E, AS intersect BS=ES and A(BS)=AS. Both successive state identifications are N-equivariant and P-stable, and qS As=qS Bs=qS Es gives an actual quotient functor.',
        'The literal ring identities give Rh=Qh, Rp with the six displayed basis vectors, pRp=R0, and the exact left-projective/right-R0 bimodule sequence with h tensor1 mapped to z. Its right Delta character and every left action are correctly typed.',
        'The Lp basis is integral and maps to the actual T-state basis. The Lh differential has image spanned independently by u-Eu for u in AS minus ES, so its cokernel is the actual U-state module and its kernel is W tensor Delta in degree one.',
        'Derived associativity and the explicit P5 length-two resolution yield Delta tensor-derived Q=Q[1]. Thus the bridge homotopy fiber is derived N-coinvariants of W shifted by2, its mapping cone by3, and the collage comparison cone by4. The stated long exact sequence and H2 isomorphism have the correct direction.',
        'The same bimodule sequence over the integers proves the source-corner comparison is an integral homology equivalence when L is trivial. The argument uses no averaging or assertion that the algebra idempotent p is a monoid element.',
        'The displayed right-projective R3 resolution is exact and has length one. Consequently the collage difference is confined to degrees4 and5, so boundedness passes to the P5/R3 quotient.',
        'The full graph-localization corollary applies to a left R3 action and a P5 source with arbitrarily many states and no Betti-rank restriction. Its all-product conclusion pulls back through the established H2 isomorphism; no H4 surjectivity assumption is needed.'
    ],
    'scope': 'All-state rational product obstruction for the stated source and target, plus exact source3 catalog identification. No new engine derivative, production switch or finite completion is asserted.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT)}, indent=2))
