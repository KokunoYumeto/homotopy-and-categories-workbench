#!/usr/bin/env python3
"""Independent literal-data proof certificate for the five-object CP2 category.

Written from the statement-only request, without author proofs/certificates.
Uses only Python, NumPy object-integer arithmetic, and the literal matrices.
"""
from __future__ import annotations
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "certificates" / "cp2" / "acyclic32_statement_only"
ROOT.mkdir(parents=True, exist_ok=True)
HOM = {
    (0, 1): [5, 6],
    (0, 2): [7, 8, 9],
    (0, 3): [10, 11],
    (0, 4): [12],
    (1, 2): [13, 14, 15, 16],
    (1, 3): [17, 18, 19, 20],
    (1, 4): [21, 22],
    (2, 3): [23, 24, 25, 26],
    (2, 4): [27, 28, 29],
    (3, 4): [30, 31],
}
MATRICES = {
    (0, 1, 2): [[7, 7, 8, 8], [8, 9, 7, 9]],
    (0, 1, 3): [[10, 10, 11, 10], [10, 11, 10, 10]],
    (0, 2, 3): [[10, 10, 10, 11], [10, 10, 11, 10],
                [10, 11, 10, 10]],
    (1, 2, 3): [[17, 17, 18, 19], [17, 18, 20, 19],
                [20, 20, 19, 18], [17, 18, 19, 17]],
    (1, 2, 4): [[21, 21, 22], [21, 22, 22], [22, 22, 21],
                [21, 22, 21]],
    (1, 3, 4): [[21, 21], [21, 22], [22, 21], [22, 22]],
    (2, 3, 4): [[27, 27], [27, 28], [28, 29], [29, 27]],
}
ENDS = {v: (v, v) for v in range(5)}
for pair, arrows in HOM.items():
    ENDS.update({a: pair for a in arrows})
assert sorted(ENDS) == list(range(32))

def compose(a, b):
    """Return b after a."""
    i, j = ENDS[a]
    jj, k = ENDS[b]
    assert j == jj
    if i == j:
        return b
    if jj == k:
        return a
    if (i, k) == (0, 4):
        return 12
    return MATRICES[i, j, k][HOM[i, j].index(a)][HOM[j, k].index(b)]

pair_count = triple_count = nonidentity_triple_count = 0
for a in range(32):
    for b in range(32):
        if ENDS[a][1] != ENDS[b][0]:
            continue
        pair_count += 1
        assert ENDS[compose(a, b)] == (ENDS[a][0], ENDS[b][1])
        for c in range(32):
            if ENDS[b][1] != ENDS[c][0]:
                continue
            triple_count += 1
            nonidentity_triple_count += int(a >= 5 and b >= 5 and c >= 5)
            assert compose(compose(a, b), c) == compose(a, compose(b, c))

simplices = [[(v,) for v in range(5)]]
for n in range(1, 5):
    cells = []
    for vertices in combinations(range(5), n + 1):
        cells.extend(product(*(HOM[vertices[t], vertices[t + 1]]
                               for t in range(n))))
    simplices.append([tuple(x) for x in cells])
indices = [{s: i for i, s in enumerate(cells)} for cells in simplices]
dims = [len(cells) for cells in simplices]

def zero(r, c):
    return np.zeros((r, c), dtype=object)

def identity(n):
    return np.eye(n, dtype=object)

D = [zero(0, dims[0])]
for n in range(1, 5):
    dn = zero(dims[n-1], dims[n])
    for j, s in enumerate(simplices[n]):
        if n == 1:
            i, k = ENDS[s[0]]
            dn[k, j] += 1
            dn[i, j] -= 1
        else:
            faces = [s[1:]]
            for t in range(1, n):
                faces.append(s[:t-1] + (compose(s[t-1], s[t]),) + s[t+1:])
            faces.append(s[:-1])
            for t, face in enumerate(faces):
                dn[indices[n-1][face], j] += (-1)**t
    D.append(dn)
D.append(zero(dims[4], 0))
for n in range(2, 5):
    assert not np.any(D[n-1] @ D[n])

# Integral elementary cancellations, retaining all comparison maps.
reduced = [x.copy() for x in D]
inc = [identity(n) for n in dims]
proj = [identity(n) for n in dims]
homotopy = [zero(dims[n+1], dims[n]) for n in range(4)]
homotopy.append(zero(0, dims[4]))
labels = [list(range(n)) for n in dims]
pivots = []
while True:
    pivot = None
    for n in range(1, 5):
        for y in range(reduced[n].shape[0]):
            for x in range(reduced[n].shape[1]):
                a = reduced[n][y, x]
                if a == 1 or a == -1:
                    pivot = (n, y, x, int(a))
                    break
            if pivot:
                break
        if pivot:
            break
    if pivot is None:
        break
    n, y, x, a = pivot
    dn = reduced[n]
    rows = [z for z in range(dn.shape[0]) if z != y]
    cols = [b for b in range(dn.shape[1]) if b != x]
    pivots.append({
        "degree": n, "row": y, "column": x, "unit": a,
        "row_label": labels[n-1][y], "column_label": labels[n][x],
    })
    # H' = H + I h P; elementary h sends y to a^{-1} x.
    homotopy[n-1] += a * np.outer(inc[n][:, x], proj[n-1][y, :])
    inc[n] = inc[n][:, cols] - a * np.outer(inc[n][:, x], dn[y, cols])
    inc[n-1] = inc[n-1][:, rows]
    proj[n] = proj[n][cols, :]
    proj[n-1] = proj[n-1][rows, :] - a * np.outer(dn[rows, x], proj[n-1][y, :])
    reduced[n] = dn[np.ix_(rows, cols)] - a * np.outer(dn[rows, x], dn[y, cols])
    reduced[n+1] = reduced[n+1][cols, :]
    reduced[n-1] = reduced[n-1][:, rows]
    labels[n] = [labels[n][b] for b in cols]
    labels[n-1] = [labels[n-1][z] for z in rows]

rdims = [m.shape[1] for m in inc]
assert rdims == [1, 0, 1, 0, 1], rdims
assert all(not np.any(m) for m in reduced)
for n in range(5):
    assert np.array_equal(proj[n] @ inc[n], identity(rdims[n]))
    if n >= 1:
        assert np.array_equal(D[n] @ inc[n], inc[n-1] @ reduced[n])
        assert np.array_equal(proj[n-1] @ D[n], reduced[n] @ proj[n])
    rhs = zero(dims[n], dims[n])
    if n < 4:
        rhs += D[n+1] @ homotopy[n]
    if n > 0:
        rhs += homotopy[n-1] @ D[n]
    assert np.array_equal(identity(dims[n]) - inc[n] @ proj[n], rhs)

z2 = inc[2][:, 0]
c2 = proj[2][0, :]
z4 = inc[4][:, 0]
assert not np.any(D[2] @ z2)
assert not np.any(c2 @ D[3])
assert sum(c2 * z2) == 1
cup = np.array([
    c2[indices[2][s[:2]]] * c2[indices[2][s[2:]]]
    for s in simplices[4]
], dtype=object)
cup_value = int(sum(cup * z4))
assert abs(cup_value) == 1, cup_value
# Orient the fundamental generator so that its square pairing is +1.
z4 = cup_value * z4
assert not np.any(D[4] @ z4)
assert int(sum(cup * z4)) == 1
factor_coefficients = [
    {5: 1, 6: -1}, {13: 1, 14: -2, 15: -1, 16: 2},
    {23: 3, 24: -1, 25: -1, 26: -1}, {30: 1, 31: -1},
]
for j, s in enumerate(simplices[4]):
    expected = 1
    for factor, arrow in zip(factor_coefficients, s):
        expected *= factor[arrow]
    assert z4[j] == expected

def sparse(v, n):
    return [{"simplex": list(simplices[n][j]), "coefficient": int(a)}
            for j, a in enumerate(v) if a]

def ints(m):
    return [[int(a) for a in row] for row in m.tolist()]

certificate = {
    "provenance": "Independent literal-data computation; no author certificate read.",
    "hom_sets": {f"{i}{j}": v for (i, j), v in HOM.items()},
    "product_matrices": {f"{i}{j}{k}": v for (i, j, k), v in MATRICES.items()},
    "composable_pairs_including_identities": pair_count,
    "associativity_triples_including_identities": triple_count,
    "associativity_triples_without_identities": nonidentity_triple_count,
    "simplex_counts": dims,
    "simplices": [[list(s) for s in ss] for ss in simplices],
    "boundaries": {str(n): ints(D[n]) for n in range(1, 5)},
    "cancellation_pivots": pivots,
    "reduced_ranks": rdims,
    "reduced_boundaries": {str(n): ints(reduced[n]) for n in range(1, 5)},
    "chain_inclusions": {str(n): ints(inc[n]) for n in range(5)},
    "chain_projections": {str(n): ints(proj[n]) for n in range(5)},
    "chain_homotopy": {str(n): ints(homotopy[n]) for n in range(4)},
    "integral_H2_generator": sparse(z2, 2),
    "integral_H2_dual_cocycle": sparse(c2, 2),
    "oriented_integral_H4_generator": sparse(z4, 4),
    "cup_square": sparse(cup, 4),
    "cup_square_on_H4_generator": int(sum(cup * z4)),
    "all_exact_identities_verified": True,
}
path = ROOT / "certificate.json"
path.write_text(json.dumps(certificate, indent=2) + "\n")
summary = {
    k: certificate[k] for k in (
        "composable_pairs_including_identities",
        "associativity_triples_including_identities",
        "associativity_triples_without_identities",
        "simplex_counts", "reduced_ranks", "cup_square_on_H4_generator",
    )
}
summary.update({
    "number_of_unit_cancellations": len(pivots),
    "cocycle_support_size": len(certificate["integral_H2_dual_cocycle"]),
    "H2_cycle_support_size": len(certificate["integral_H2_generator"]),
    "H4_cycle_support_size": len(certificate["oriented_integral_H4_generator"]),
    "certificate_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    "cocycle": certificate["integral_H2_dual_cocycle"],
    "H2_cycle": certificate["integral_H2_generator"],
    "H4_cycle": certificate["oriented_integral_H4_generator"],
    "cup_square": certificate["cup_square"],
})
(ROOT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))

