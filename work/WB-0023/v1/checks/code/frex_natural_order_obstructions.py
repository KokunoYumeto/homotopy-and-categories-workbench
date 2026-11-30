#!/usr/bin/env python3
"""Exact finite tests for natural-order affine obstructions on ordered F_2 spaces.

The certificate concerns the indicated finite family of functionals only.
A failed test is not evidence for exactness of the embedding category.
"""
import itertools
import json
from pathlib import Path


def linear_map(basis, x):
    y = 0
    for i, b in enumerate(basis):
        if x & (1 << i):
            y ^= b
    return y


def gl(n):
    for bs in itertools.permutations(range(1, 1 << n), n):
        values = tuple(linear_map(bs, x) for x in range(1, 1 << n))
        if len(set(values)) == (1 << n) - 1:
            yield values


def rank_mod(matrix, p):
    a = [[x % p for x in row] for row in matrix]
    m, n = len(a), len(a[0])
    r = 0
    for j in range(n):
        k = next((k for k in range(r, m) if a[k][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        v = pow(a[r][j], -1, p)
        a[r] = [(x * v) % p for x in a[r]]
        for k in range(r + 1, m):
            if a[k][j]:
                v = a[k][j]
                a[k] = [(x - v * y) % p for x, y in zip(a[k], a[r])]
        r += 1
        if r == m:
            break
    return r


def solve_mod(matrix, rhs, p):
    a = [[x % p for x in row] + [rhs[i] % p] for i, row in enumerate(matrix)]
    m, n = len(a), len(a[0]) - 1
    r, pivots = 0, []
    for j in range(n):
        k = next((k for k in range(r, m) if a[k][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        v = pow(a[r][j], -1, p)
        a[r] = [(x * v) % p for x in a[r]]
        for k in range(m):
            if k != r and a[k][j]:
                v = a[k][j]
                a[k] = [(x - v * y) % p for x, y in zip(a[k], a[r])]
        pivots.append(j)
        r += 1
    if any(not any(row[:n]) and row[n] for row in a):
        return None
    x = [0] * n
    for i, j in enumerate(pivots):
        x[j] = a[i][n]
    return x


def integral_measure(matrix, mass):
    from sympy import Matrix, ZZ, ones
    from sympy.polys.matrices import DomainMatrix
    from sympy.polys.matrices.normalforms import smith_normal_decomp
    a = Matrix(matrix).T.col_join(ones(1, len(matrix)))
    d, s, t = smith_normal_decomp(DomainMatrix.from_Matrix(a).convert_to(ZZ))
    d, s, t = d.to_Matrix(), s.to_Matrix(), t.to_Matrix()
    b = Matrix([0] * (a.rows - 1) + [mass])
    c = s * b
    y = Matrix.zeros(a.cols, 1)
    for i in range(a.rows):
        if d[i, i]:
            assert c[i] % d[i, i] == 0
            y[i] = c[i] // d[i, i]
        else:
            assert c[i] == 0
    x = t * y
    assert a * x == b
    return list(map(int, x))


def build_matrix(order, automorphisms):
    pos = {x: i for i, x in enumerate(order)}
    planes = sorted({tuple(sorted((x, y, x ^ y), key=pos.__getitem__))
                     for x in range(1, 8) for y in range(x + 1, 8)})
    perms = list(itertools.permutations(range(3)))
    matrix = []
    for natural in automorphisms:
        rank = {natural[i]: i for i in range(7)}
        types = [perms.index(tuple(sorted(range(3), key=lambda j: rank[plane[j]])))
                 for plane in planes]
        row = [0] * (6 * (len(planes) - 1))
        for i in range(1, len(planes)):
            row[(i - 1) * 6 + types[i]] += 1
            row[(i - 1) * 6 + types[0]] -= 1
        matrix.append(row)
    return planes, matrix


def main():
    automorphisms = list(gl(3))
    seen, records = set(), []
    for order in itertools.permutations(range(1, 8)):
        if order in seen:
            continue
        orbit = {tuple(g[x - 1] for x in order) for g in automorphisms}
        seen.update(orbit)
        planes, matrix = build_matrix(order, automorphisms)
        data = {}
        for p in [2, 3, 5, 7, 11, 13]:
            r = rank_mod(matrix, p)
            ra = rank_mod([row + [1] for row in matrix], p)
            data[str(p)] = {"rank": r, "augmented_rank": ra,
                            "constant_function_obstruction": r == ra}
        parity_dual = solve_mod(matrix, [1] * len(matrix), 2)
        mass = 2 if parity_dual is not None else 1
        measure = integral_measure(matrix, mass)
        records.append({"reference_order": order, "plane_maps": planes,
                        "fields": data, "minimum_integral_mass": mass,
                        "integer_measure": measure, "parity_dual": parity_dual})
    result = {"dimension_P": 2, "dimension_Q": 3, "gl3_size": len(automorphisms),
              "isomorphism_classes_of_reference_orders": len(records),
              "scope": "Only functionals depending on the induced natural order on a plane.",
              "records": records}
    out = Path(__file__).resolve().parents[1] / "certificates" / "frex_natural_order_obstructions.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"classes": len(records), "obstructed_classes": {
        str(p): sum(r["fields"][str(p)]["constant_function_obstruction"] for r in records)
        for p in [2, 3, 5, 7, 11, 13]}}))


if __name__ == "__main__":
    main()
