#!/usr/bin/env python3
"""Reconstruct and certify the 23-element monoid and 22-arrow category.

Input: the seven transformation pairs in Proposition 5.3 of
hexagon:2611.01042v1, read directly from the public source. No inherited
program, receipt, multiplication table, or precomputed matrix is imported.
Output: literal tables, all integral resolution matrices, sparse comparison
chains, and the two primitive cup pairings. Requires Python 3 and SymPy.
"""
from collections import defaultdict
from itertools import product
from pathlib import Path
import hashlib
import json
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

OUT = Path(__file__).resolve().parents[2] / "certificates" / "cp2"
OUT.mkdir(parents=True, exist_ok=True)


def clean(v):
    return {k: int(a) for k, a in v.items() if a}


names = ["1"] + [f"x{i}{j}" for i in range(3) for j in range(5)] + list("abcdefg")
pairs = [(tuple(range(3)), tuple(range(5)))]
pairs += [((i,) * 3, (j,) * 5) for i in range(3) for j in range(5)]
pairs += [(tuple(map(int, s)), tuple(map(int, t))) for s, t in zip(
    ["002", "002", "010", "202", "202", "202", "212"],
    ["02200", "41144", "04034", "03300", "12211", "40044", "00334"])]
assert len(set(pairs)) == 23
index = {p: i for i, p in enumerate(pairs)}
T = []
for (s, t) in pairs:
    T.append([index[(tuple(s[i] for i in ss), tuple(tt[j] for j in t))]
              for ss, tt in pairs])
assert all(T[0][i] == T[i][0] == i for i in range(23))
assert all(T[T[a][b]][c] == T[a][T[b][c]] for a, b, c in product(range(23), repeat=3))
assert all(T[T[a][a]][a] == T[a][a] for a in range(23))


def vec(**kw):
    return {names.index(k): v for k, v in kw.items() if v}


def mul(v, w):
    r = defaultdict(int)
    for i, a in v.items():
        for j, b in w.items():
            r[T[i][j]] += a * b
    return clean(r)


def as_col(v):
    return Matrix([v.get(i, 0) for i in range(23)])


def as_vec(v):
    return {i: int(a) for i, a in enumerate(v) if a}


eps = [vec(x00=1), vec(c=1, x00=-1), {0: 1, names.index("c"): -1}, vec(a=1, x00=-1)]
assert all(mul(e, e) == e for e in eps)
bases = [hermite_normal_form(Matrix.hstack(*[as_col(mul({i: 1}, e)) for i in range(23)])) for e in eps]
assert [b.cols for b in bases] == [3, 10, 10, 4]
# Terms P, E, P+F, G+G, P. Each entry describes the image of one
# generating idempotent as a tuple of ambient group-ring vectors.
types = [[0], [1], [0, 2], [3, 3], [0]]
images = [None,
    [(vec(x10=1, x00=-1),)],
    [(vec(x03=1, x00=-1),), (vec(c=1, d=1, g=-1, x00=-1),)],
    [(vec(x00=1, x20=-1), vec(b=1, e=1, f=-1, x01=-1)),
     ({}, vec(a=1, x00=-1))],
    [(vec(x02=1, x00=-1), vec(x00=1, x02=-1))]]


def coordinates(b, v):
    x, params = b.gauss_jordan_solve(as_col(v))
    assert params.rows == 0 and all(a.q == 1 for a in x)
    return x


D = []
for degree in range(1, 5):
    columns = []
    for source_type, image in zip(types[degree], images[degree]):
        assert len(image) == len(types[degree - 1])
        assert all(mul(eps[source_type], y) == y for y in image)
        for j in range(bases[source_type].cols):
            v = as_vec(bases[source_type][:, j])
            blocks = [coordinates(bases[target_type], mul(v, y))
                      for target_type, y in zip(types[degree - 1], image)]
            columns.append(Matrix.vstack(*blocks))
    D.append(Matrix.hstack(*columns))
augmentation = Matrix([[sum(bases[0][:, j]) for j in range(3)]])
all_maps = [augmentation] + D
assert all(a * b == Matrix.zeros(a.rows, b.cols) for a, b in zip(all_maps, all_maps[1:]))
snf = []
for d in all_maps:
    s = smith_normal_form(d, domain=ZZ)
    diagonal = [abs(int(s[i, i])) for i in range(min(s.shape)) if s[i, i]]
    assert all(a == 1 for a in diagonal)
    snf.append(diagonal)
assert list(map(len, snf)) == [1, 2, 8, 5, 3]
assert [sum(bases[t].cols for t in ts) for ts in types] == [3, 10, 13, 8, 3]


def scale_chain(v, chain):
    out = defaultdict(int)
    for a, x in v.items():
        for (b, word), y in chain.items():
            out[T[a][b], word] += x * y
    return clean(out)


def add_chains(chains):
    out = defaultdict(int)
    for chain in chains:
        for key, value in chain.items():
            out[key] += value
    return clean(out)


def contraction(chain):
    out = defaultdict(int)
    for (a, word), coefficient in chain.items():
        if a != 0:
            out[0, (a,) + word] += coefficient
    return clean(out)


def boundary(chain):
    out = defaultdict(int)
    for (a, word), coefficient in chain.items():
        if not word:
            continue
        out[T[a][word[0]], word[1:]] += coefficient
        for i in range(len(word) - 1):
            b = T[word[i]][word[i + 1]]
            if b != 0:
                out[a, word[:i] + (b,) + word[i + 2:]] += coefficient * (-1) ** (i + 1)
        out[a, word[:-1]] += coefficient * (-1) ** len(word)
    return clean(out)


F = [[{(names.index("x00"), ()): 1}]]
for degree in range(1, 5):
    this_degree = []
    for source_type, image in zip(types[degree], images[degree]):
        target = add_chains(scale_chain(y, f) for y, f in zip(image, F[-1]))
        lift = scale_chain(eps[source_type], contraction(target))
        assert boundary(lift) == target
        assert scale_chain(eps[source_type], lift) == lift
        this_degree.append(lift)
    F.append(this_degree)


def tensor(chain):
    out = defaultdict(int)
    for (_, word), coefficient in chain.items():
        out[word] += coefficient
    return clean(out)


lam = {(1, 1): 1, (1, 2): 1, (2, 2): 1, (4, 1): 1, (3, 1): -1}
U = [[lam.get((t[0], s[0]), 0) for s, _ in pairs] for _, t in pairs]
assert all(U[0][a] == U[a][0] == 0 for a in range(23))
assert all(U[b][c] - U[T[a][b]][c] + U[a][T[b][c]] - U[a][b] == 0
           for a, b, c in product(range(23), repeat=3))
z2, z4 = tensor(F[2][0]), tensor(F[4][0])
assert tensor(boundary(F[2][0])) == tensor(boundary(F[4][0])) == {}
pairing2 = sum(v * U[w[0]][w[1]] for w, v in z2.items())
pairing4 = sum(v * U[w[0]][w[1]] * U[w[2]][w[3]] for w, v in z4.items())
assert (pairing2, pairing4) == (-1, 1)

# The 18-element submonoid of M^op: all outside actors and constants
# whose I-coordinate belongs to {0,2}. Its three-state right action
# is sigma. Compression replaces the 5x2 band by the full 5x3 band.
old = [0] + [i for i in range(1, 16) if pairs[i][0][0] in (0, 2)] + list(range(16, 23))
old_index = {a: i for i, a in enumerate(old)}
P = [[old_index[T[b][a]] for b in old] for a in old]
action = [[pairs[a][0][s] for a in old] for s in range(3)]
assert len(old) == 18
assert all(action[action[s][i]][j] == action[s][P[i][j]] for s, i, j in product(range(3), range(18), range(18)))
band_old = [old_index[a] for a in old if 1 <= a < 16]
assert len(band_old) == 10
assert all(len({action[s][a] for s in range(3)}) == 1 for a in band_old)
# Verify the compressed multiplication directly, in coordinates (J,I).
outside = [0] + list(range(16, 23))
compressed_names = [("old", a) for a in outside] + [(j, s) for j in range(5) for s in range(3)]
to_op = {(j, s): index[((s,) * 3, (j,) * 5)] for j in range(5) for s in range(3)}
to_op.update({("old", a): a for a in outside})


def compressed_product(x, y):
    if x[0] == "old" and y[0] == "old":
        z = T[y[1]][x[1]]
        return ("old", z) if z in outside else (pairs[z][1][0], pairs[z][0][0])
    if x[0] == "old":
        return pairs[x[1]][1][y[0]], y[1]
    if y[0] == "old":
        return x[0], pairs[y[1]][0][x[1]]
    return x[0], y[1]


assert all(to_op[compressed_product(x, y)] == T[to_op[y]][to_op[x]]
           for x, y in product(compressed_names, repeat=2))
# Full typed table of the 22-arrow category, including both identities.
ends = [(0, 0)] * 18 + [(1, 1)] + [(0, 1)] * 3
composition = []
ct = {}
for a, b in product(range(22), repeat=2):
    if ends[a][1] != ends[b][0]:
        continue
    if a < 18 and b < 18:
        # Entries are chronological (a then b), whereas monoid
        # multiplication is the categorical product b o a.
        c = P[b][a]
    elif a < 18 and b >= 19:
        c = 19 + action[b - 19][a]
    elif a == 18:
        c = b
    else:
        assert b == 18
        c = a
    ct[a, b] = c
    composition.append([a, b, c])
triples = [(a, b, c) for a, b, c in product(range(22), repeat=3)
           if (a, b) in ct and (b, c) in ct]
assert all(ct[ct[a, b], c] == ct[a, ct[b, c]] for a, b, c in triples)


def chain_json(chain):
    return [[a, list(w), v] for (a, w), v in sorted(chain.items())]


certificate = {
    "format": "CP2-upper-certificate-1",
    "source": "hexagon:2611.01042v1, Proposition 5.3; independently reconstructed here",
    "names": names, "transformations": pairs, "monoid_table": T,
    "monoid_associativity_equations": 23 ** 3,
    "idempotents": [list(as_col(e)) for e in eps],
    "ideal_bases": [b.tolist() for b in bases],
    "term_ideal_types": types,
    "differentials": [d.tolist() for d in D],
    "augmentation": augmentation.tolist(),
    "nonzero_smith_diagonals": snf,
    "bar_comparison": [[chain_json(f) for f in fs] for fs in F],
    "cocycle": U,
    "two_cycle": [[list(w), v] for w, v in sorted(z2.items())],
    "four_cycle": [[list(w), v] for w, v in sorted(z4.items())],
    "cup_pairings": [pairing2, pairing4],
    "category_source_elements": old,
    "category_corners": [18, 1], "category_cross_size": 3,
    "right_action": action, "source_monoid_table": P,
    "category_arrow_ends": ends, "category_composition": composition,
    "category_associativity_equations": len(triples),
    "compression_verified_products": 23 ** 2,
    "scope": "One explicit upper witness only. No monoid or category lower bound; no minimizer classification."
}
serialized = json.dumps(certificate, indent=2, default=int) + "\n"
(OUT / "upper22_certificate.json").write_text(serialized)
print(json.dumps({"certificate_sha256": hashlib.sha256(serialized.encode()).hexdigest(),
                  "monoid_order": 23, "category_arrows": 22,
                  "resolution_ranks": [3, 10, 13, 8, 3],
                  "differential_ranks": [1, 2, 8, 5, 3],
                  "cup_pairings": [pairing2, pairing4],
                  "category_associativity_equations": len(triples),
                  "sparse_cycle_sizes": [len(z2), len(z4)]}, indent=2))
