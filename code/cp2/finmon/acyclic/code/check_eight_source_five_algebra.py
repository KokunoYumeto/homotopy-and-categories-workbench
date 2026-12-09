#!/usr/bin/env python3
"""Rebuild the order-eight source and exact periodic projective resolution.

No finite action census or producer is imported.  The general two-term
amplitude argument is proved in the bound TeX source, not inferred from a
finite homology prefix.
"""
from pathlib import Path
import datetime
import hashlib
import json
from sympy import Matrix

ROOT = Path(__file__).resolve().parents[2]
CATALOG = Path('/tmp/FINMON_CP2_triangular_inputs/sources_8.tsv')
PROOF = ROOT / 'acyclic/notes/eight_source_five_graph_reduction.tex'
OUT = ROOT / 'acyclic/outputs/eight_source_five_literal_binding.json'
assert not OUT.exists()


def info(p):
    return {'path': str(p), 'bytes': p.stat().st_size,
            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


row = CATALOG.read_text().splitlines()[5].split('\t')
assert list(map(int, row[:4])) == [5, 8, 2, 2]
word = list(map(int, row[4]))
table = [word[8 * i:8 * (i + 1)] for i in range(8)]
model = [[-1] * 8 for _ in range(8)]
for i in range(8):
    model[0][i] = model[i][0] = i
for i in range(2):
    for j in range(2):
        for k in range(2):
            for l in range(2):
                model[1 + 2 * i + j][1 + 2 * k + l] = 1 + 2 * i + l
for a in [5, 6, 7]:
    for k in range(1, 5):
        model[a][k] = model[1][k]
        model[k][a] = model[k][1]
    for b in [5, 6, 7]:
        model[a][b] = 1
model[7][7] = 7
model[7][6] = 6
assert table == model
assert all(table[table[x][y]][z] == table[x][table[y][z]] for x in range(8) for y in range(8) for z in range(8))
ideals = [{table[table[a][x]][b] for a in range(8) for b in range(8)} for x in range(8)]
assert set.intersection(*ideals) == {1, 2, 3, 4}
row_actors = [[(table[m][1 + 2 * i] - 1) // 2 for i in range(2)] for m in range(8)]
assert all(row_actors[m] == [0, 0] for m in [5, 6, 7])

# Contracted basis order [1,h,x,z] corresponds to original [0,7,5,6].
outside = [0, 7, 5, 6]
reverse = {m: i for i, m in enumerate(outside)}
contracted = [[reverse.get(table[a][b], -1) for b in outside] for a in outside]
assert contracted == [[0, 1, 2, 3], [1, 1, -1, 3], [2, -1, -1, -1], [3, -1, -1, -1]]
unit = lambda i: tuple(int(i == j) for j in range(4))
zero = (0, 0, 0, 0)


def mul(v, w):
    answer = [0] * 4
    for i, a in enumerate(v):
        for j, b in enumerate(w):
            t = contracted[i][j]
            if t >= 0:
                answer[t] += a * b
    return tuple(answer)


def coords(basis, v):
    mat = Matrix.hstack(*(Matrix(b) for b in basis))
    ans, params = mat.gauss_jordan_solve(Matrix(v))
    assert params.rows == 0
    return tuple(ans)


def matrix_columns(columns):
    return Matrix.hstack(*(Matrix(c) for c in columns))


h, x, z = unit(1), unit(2), unit(3)
p = (1, -1, 0, 0)
assert mul(p, p) == p and mul(h, h) == h
assert mul(p, h) == mul(h, p) == zero
ap = [p, x, z]
ah = [h]
assert matrix_columns([mul(unit(i), p) for i in range(4)]).rank() == 3
assert matrix_columns([mul(unit(i), h) for i in range(4)]).rank() == 1
assert matrix_columns(ap).rank() == 3
assert all(mul(v, p) == v for v in ap)
assert mul(h, h) == h

# P1=Ap direct-sum Ah.  Display d1 and the repeated differential exactly.
d1 = matrix_columns([coords(ap, mul(v, x)) for v in ap] + [coords(ap, mul(h, z))])
dperiod = d1.col_join(Matrix.zeros(1, 4))
augmentation = Matrix([[1, 0, 0]])
assert augmentation * d1 == Matrix.zeros(1, 4)
assert d1.rank() == 2
assert d1 * dperiod == Matrix.zeros(3, 4)
assert dperiod * dperiod == Matrix.zeros(4, 4)
assert dperiod.rank() == 2
assert d1.nullspace() == dperiod.nullspace()
assert matrix_columns(dperiod.columnspace() + d1.nullspace()).rank() == 2
assert matrix_columns(dperiod.columnspace() + dperiod.nullspace()).rank() == 2
for i in range(4):
    actor = unit(i)
    left_ap = matrix_columns([coords(ap, mul(actor, v)) for v in ap])
    left_ah = Matrix([[coords(ah, mul(actor, h))[0]]])
    left_p1 = Matrix.diag(left_ap, left_ah)
    assert left_ap * d1 == d1 * left_p1
    assert left_p1 * dperiod == dperiod * left_p1
    character = int(i == 0)
    assert augmentation * left_ap == character * augmentation

result = {
    'status': 'PASS_LITERAL_SOURCE8_INDEX5_AND_ALL_DEGREE_PERIODIC_PROJECTIVE_RESOLUTION',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)), 'source_catalog': info(CATALOG), 'proof': info(PROOF),
    'source_index': 5, 'identity': 0, 'band': [1, 2, 3, 4], 'a_b_c': [5, 6, 7],
    'literal_table': table, 'literal_products_checked': 64, 'associativity_equations': 512,
    'minimal_ideal': [1, 2, 3, 4], 'row_actors': row_actors,
    'contracted_basis_original_labels': outside,
    'contracted_table_zero_encoded_minus_one': contracted,
    'Ap_basis': ap, 'Ah_basis': ah,
    'd1_matrix': [list(map(int, d1.row(i))) for i in range(d1.rows)],
    'periodic_differential_matrix': [list(map(int, dperiod.row(i))) for i in range(dperiod.rows)],
    'left_linearity_actor_checks': 4,
    'exactness': 'The displayed repeated differential squares to zero, has rank2 and its image equals its kernel; its image also equals ker(d1), and im(d1)=ker(augmentation). Thus exactness holds in every degree, not only a tested prefix.',
    'scope': 'Literal source and algebra/resolution verification only. The general two-term total-complex transition and graph/cup transfer are supplied by the bound mathematical proof and require independent hostile review before any finite source omission.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT), 'proof': info(PROOF)}, indent=2))
