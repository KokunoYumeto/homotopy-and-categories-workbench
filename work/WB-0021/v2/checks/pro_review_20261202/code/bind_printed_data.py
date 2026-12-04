#!/usr/bin/env python3
"""Current-review exact binder, written 2026-12-02 by GPT-6 Astra Pro.

This is new code, not a recovered historical checker. It binds the manuscript's
printed bases/maps and exceptional cup word to the replayed upper certificate,
and a minimal portable input table to the separately replayed literal verifier.
Usage: bind_printed_data.py UPPER_JSON LITERAL_JSON TABLE_JSON OUTPUT_JSON
"""
import hashlib
import json
import sys
from pathlib import Path
from sympy import Matrix, diag, zeros
from sympy.matrices.normalforms import hermite_normal_form

upper_path, literal_path, table_path, output_path = map(Path, sys.argv[1:])
u = json.loads(upper_path.read_text())
literal = json.loads(literal_path.read_text())
table = json.loads(table_path.read_text())
names = ["1"] + [f"x{i}{j}" for i in range(3) for j in range(5)] + list("abcdefg")
assert u["names"] == names


def column(terms):
    return Matrix([terms.get(name, 0) for name in names])


def difference(a, b):
    return column({a: 1, b: -1})


p = Matrix.hstack(*(column({f"x{i}0": 1}) for i in range(3)))
e = Matrix.hstack(*(difference(f"x{i}{j}", f"x{i}0")
                   for i in range(3) for j in [3, 4]),
                  difference("c", "x00"), difference("d", "x20"),
                  difference("f", "x20"), difference("g", "x20"))
f = Matrix.hstack(*(difference(f"x{i}{j}", f"x{i}{k}")
                   for i in range(3) for j, k in [(2, 0), (4, 1)]),
                  difference("a", "x00"), difference("b", "x01"),
                  difference("c", "1"), difference("f", "e"))
g = Matrix.hstack(*(difference(f"x{i}2", f"x{i}0") for i in range(3)),
                  difference("a", "x00"))
changes = []
for old, printed in zip(u["ideal_bases"], [p, e, f, g]):
    old = Matrix(old)
    change, parameters = old.gauss_jordan_solve(printed)
    assert parameters.rows == 0
    assert all(entry.q == 1 for entry in change)
    assert abs(change.det()) == 1 and old * change == printed
    changes.append(change)
term_changes = [changes[0], changes[1], diag(changes[0], changes[2]),
                diag(changes[3], changes[3]), changes[0]]


def matrix(rows, cols, images):
    result = zeros(rows, cols)
    for source, target in images.items():
        for row, value in target.items():
            result[row-1, source-1] = value
    return result


d1 = matrix(3, 10, {7: {1: -1, 2: 1}, 8: {1: 1, 3: -1},
                     9: {1: 1, 3: -1}, 10: {2: 1, 3: -1}})
d2 = matrix(10, 13, {1: {1: 1}, 2: {3: 1}, 3: {5: 1},
                      5: {1: -1, 2: -1}, 7: {3: -1, 4: -1},
                      9: {5: -1, 6: -1}, 11: {1: -1, 8: 1, 9: -1},
                      12: {7: -1, 8: -1, 10: 1},
                      13: {5: -1, 8: 1, 9: -1}})
d3 = matrix(13, 8, {1: {4: 1}, 5: {4: 1}, 2: {6: 1}, 6: {6: 1},
                     3: {8: 1}, 7: {8: 1}, 8: {10: 1},
                     4: {1: 1, 3: -1, 11: 1, 13: -1}})
d4 = matrix(8, 3, {1: {1: 1, 5: -1}, 2: {2: 1, 6: -1},
                    3: {3: 1, 7: -1}})
for degree, printed in enumerate([d1, d2, d3, d4], 1):
    assert Matrix(u["differentials"][degree-1]) * term_changes[degree] == (
        term_changes[degree-1] * printed)
assert Matrix(u["augmentation"]) * term_changes[0] == Matrix([[1, 1, 1]])
k1 = matrix(10, 8, {**{i: {i: 1} for i in range(1, 7)},
                    7: {8: 1, 9: -1}, 8: {7: 1, 8: 1, 10: -1}})
k2 = matrix(13, 5, {1: {4: 1}, 2: {6: 1}, 3: {8: 1}, 4: {10: 1},
                    5: {1: 1, 3: -1, 11: 1, 13: -1}})
k3 = d4
for previous, kernel, following in [(d1, k1, d2), (d2, k2, d3), (d3, k3, d4)]:
    assert previous * kernel == zeros(previous.rows, kernel.cols)
    assert kernel.rank() == kernel.cols
    assert previous.rank() + kernel.cols == previous.cols
    assert hermite_normal_form(kernel) == hermite_normal_form(following)

z2 = {tuple(names[i] for i in word): coefficient for word, coefficient in u["two_cycle"]}
assert z2 == {("x00", "x00"): 1, ("x00", "x10"): -1,
              ("x03", "x00"): -1, ("x03", "x10"): 1}
assert len(u["four_cycle"]) == 108
contributors = []
for word, coefficient in u["four_cycle"]:
    value = u["cocycle"][word[0]][word[1]] * u["cocycle"][word[2]][word[3]]
    if coefficient * value:
        contributors.append([[names[i] for i in word], coefficient, value])
assert contributors == [[["x02", "x20", "x03", "x10"], -1, -1]]

hom = {tuple(map(int, pair)): arrows for pair, arrows in literal["hom_sets"].items()}
ends = [[i, i] for i in range(5)] + [None] * 27
for pair, arrows in hom.items():
    for arrow in arrows:
        ends[arrow] = list(pair)
assert ends == table["ends"]
products = []
for a, (i, j) in enumerate(ends):
    for b, (jj, k) in enumerate(ends):
        if j != jj:
            continue
        if i == j:
            result = b
        elif jj == k:
            result = a
        elif (i, k) == (0, 4):
            result = 12
        else:
            m = literal["product_matrices"][f"{i}{j}{k}"]
            result = m[hom[i, j].index(a)][hom[j, k].index(b)]
        products.append([a, b, result])
assert products == table["composition"] and len(products) == 148
result = {
    "scope": "New current-review binding of printed data to separately replayed certificates.",
    "printed_ideal_ranks": [b.cols for b in [p, e, f, g]],
    "basis_change_determinants": [int(c.det()) for c in changes],
    "printed_differential_ranks": [d.rank() for d in [d1, d2, d3, d4]],
    "printed_kernel_ranks": [k.cols for k in [k1, k2, k3]],
    "printed_differentials": [[[int(v) for v in row] for row in d.tolist()]
                              for d in [d1, d2, d3, d4]],
    "two_cycle_support": len(z2), "four_cycle_support": 108,
    "unique_cup_contributor": contributors[0],
    "acyclic_portable_table_products": len(products),
    "acyclic_portable_table_sha256": hashlib.sha256(table_path.read_bytes()).hexdigest(),
    "passed": True,
}
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: value for key, value in result.items() if key != "printed_differentials"}, indent=2))
