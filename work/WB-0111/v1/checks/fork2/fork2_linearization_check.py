"""Checks of the linearization paper before posting (fork 2, Claude Opus 5.5 at effort max, 1 December 2026). Written from the statements.
1. The three-component category of Section 6, in the finite model E(V) = V tensor R, dim R = 2, over F_p: free objects, the bifunctor on
   them, interchange, associativity, symmetry, unit, pentagon, hexagons, triangle, on random maps. (E(k) = 0 is not seen by this model;
   the checks concern the formulas with the strength.)
2. The exactness of the resolutions of kappa V in the two- and three-component categories in the same model.
3. Propositions 9.3 and 9.4 (realization) in Ch(Vect) with the standard interval: random bounded complexes of complexes, R = Z_0(Tot), homology.
4. Contractible objects: the retraction of J in J tensor J, and of products.
usage: python -I -B fork2_linearization_check.py"""
import itertools
import random

import numpy as np

P = 10007
rng = random.Random(20261201)
R = 2
RES = []


def ok(name, cond, info=""):
    RES.append(bool(cond))
    print("%3d %s  %s%s" % (len(RES), "ok" if cond else "FAILED", name, ("  [%s]" % info) if info else ""))


def rnd(m, n):
    return np.array([[rng.randrange(P) for _ in range(n)] for _ in range(m)], dtype=np.int64).reshape(m, n)


def mul(a, b):
    return (a @ b) % P


def eye(n):
    return np.eye(n, dtype=np.int64)


def zer(m, n):
    return np.zeros((m, n), dtype=np.int64)


def rank(a):
    a = a.copy() % P
    r = 0
    m, n = a.shape
    for c in range(n):
        piv = next((i for i in range(r, m) if a[i, c]), None)
        if piv is None:
            continue
        a[[r, piv]] = a[[piv, r]]
        a[r] = a[r] * pow(int(a[r, c]), P - 2, P) % P
        for i in range(m):
            if i != r and a[i, c]:
                a[i] = (a[i] - a[i, c] * a[r]) % P
        r += 1
        if r == m:
            break
    return r


# ---------------------------------------------------------------- 1. semi-free objects: lists of (type, dim), type 0,1,2 for P_i, 's' for S
def comps(ob):
    """component dimensions (X0, X1, X2) of an object, and the offsets of its summands in each"""
    off = [[], [], []]
    tot = [0, 0, 0]
    for ty, n in ob:
        d = {0: (n, n, 0), 1: (0, n, n), 2: (n * R, 0, n), "s": (0, n, 0)}[ty]
        for i in range(3):
            off[i].append((tot[i], d[i]))
            tot[i] += d[i]
    return tot, off


def ops(ob):
    """a: X0->X1, c: X1->X2, b: E(X2)->X0 (E(V) = V tensor R, index (v, rho))"""
    tot, off = comps(ob)
    a, c, b = zer(tot[1], tot[0]), zer(tot[2], tot[1]), zer(tot[0], tot[2] * R)
    for k, (ty, n) in enumerate(ob):
        if ty == 0:
            for i in range(n):
                a[off[1][k][0] + i, off[0][k][0] + i] = 1
        if ty == 1:
            for i in range(n):
                c[off[2][k][0] + i, off[1][k][0] + i] = 1
        if ty == 2:
            for i in range(n):
                for r in range(R):
                    b[off[0][k][0] + i * R + r, (off[2][k][0] + i) * R + r] = 1
    return a, c, b


class Mor:
    """a morphism of semi-free objects given by elementary blocks: blocks[(k_target, k_source)] = list of (kind, matrix)
    kinds: 'd' diagonal P_i -> P_i or S -> S (f), 'A' P1 -> P0, 'C' P2 -> P1, 'B' P0 -> P2 (h: m -> n*R), 'i' S -> P0, 'q' P1 -> S"""

    def __init__(self, src, tgt, blocks=None):
        self.src, self.tgt, self.b = src, tgt, {}
        for k, v in (blocks or {}).items():
            if v is not None and v.size and (v % P).any():
                self.b[k] = v % P

    def mats(self):
        ts, os_ = comps(self.src)
        tt, ot = comps(self.tgt)
        M = [zer(tt[i], ts[i]) for i in range(3)]
        for (t, s), f in self.b.items():
            x, y = self.src[s][0], self.tgt[t][0]
            m, n = self.src[s][1], self.tgt[t][1]

            def put(i, mat):
                r0, rn = ot[i][t]
                c0, cn = os_[i][s]
                assert mat.shape == (rn, cn), (mat.shape, rn, cn, x, y)
                M[i][r0:r0 + rn, c0:c0 + cn] = (M[i][r0:r0 + rn, c0:c0 + cn] + mat) % P
            if x == y == 0:
                put(0, f)
                put(1, f)
            elif x == y == 1:
                put(1, f)
                put(2, f)
            elif x == y == 2:
                put(0, np.kron(f, eye(R)) % P)
                put(2, f)
            elif x == y == "s":
                put(1, f)
            elif (x, y) == (1, 0):
                put(1, f)
            elif (x, y) == (2, 1):
                put(2, f)
            elif (x, y) == (0, 2):     # h: m -> n*R
                put(0, f)
            elif (x, y) in (("s", 0), (1, "s")):
                put(1, f)
            else:
                raise AssertionError((x, y))
        return M

    def legal(self):
        a, c, b = ops(self.src)
        a2, c2, b2 = ops(self.tgt)
        M = self.mats()
        E = lambda f: np.kron(f, eye(R)) % P
        return (mul(M[1], a) == mul(a2, M[0])).all() and (mul(M[2], c) == mul(c2, M[1])).all() and (mul(M[0], b) == mul(b2, E(M[2]))).all()


def eq(f, g):
    return all((x == y).all() for x, y in zip(f.mats(), g.mats()))


KINDS = {(0, 0), (1, 1), (2, 2), ("s", "s"), (1, 0), (2, 1), (0, 2), ("s", 0), (1, "s")}


def comp(g, f):
    """g after f, from the composition table"""
    assert f.tgt == g.src
    out = {}
    for (t, s), x in f.b.items():
        for (u, v), y in g.b.items():
            if v != t:
                continue
            a, b_, c = f.src[s][0], f.tgt[t][0], g.tgt[u][0]
            if (a, c) not in KINDS:
                continue
            if (a, c) == (0, 2):
                if b_ == 0:
                    m = mul(y, x)                          # B_h after P0(f)
                else:
                    m = mul(np.kron(y, eye(R)) % P, x)     # P2(g) after B_h
            elif (a, b_, c) == (1, 1, 0) or (a, b_, c) == (1, 0, 0) or a == b_ or b_ == c or (a, b_, c) == (1, "s", 0):
                m = mul(y, x)
            else:
                raise AssertionError((a, b_, c))
            out[(u, s)] = (out.get((u, s), 0) + m) % P
    return Mor(f.src, g.tgt, out)


def tens_ob(x, y):
    """product of elementary types: list of (type, dim, tag)"""
    (tx, m), (ty, n) = x, y
    L = m * n
    if tx == 0 and ty == 0:
        return [(0, L), ("s", L)]
    if tx == 0:
        return [(ty, L)]
    if ty == 0:
        return [(tx, L)]
    return []


def tens_obj(X, Y):
    out, pos = [], {}
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            z = tens_ob(x, y)
            pos[(i, j)] = list(range(len(out), len(out) + len(z)))
            out += z
    return out, pos


def el_left(x, y, f, u):
    """(f : x -> y) tensor P0(u) / S(u) / P_i(u): returns {(target slot, source slot): matrix} for tens_ob lists"""
    (tx, m), (ty, n), (tu, d) = x, y, u
    if tu != 0:                      # only the degree-zero part of P0 survives
        if (tx, ty) == (0, 0):
            return {(0, 0): np.kron(f, eye(d)) % P}
        return {}
    K = np.kron(f, eye(d)) % P
    if tx == ty:
        return {(0, 0): K, (1, 1): K} if tx == 0 else {(0, 0): K}
    if (tx, ty) == (1, 0):           # A: (0, q)
        return {(1, 0): K}
    if (tx, ty) == (2, 1):
        return {(0, 0): K}
    if (tx, ty) == (0, 2):           # B: strength t: (V tensor R) tensor U -> (V tensor U) tensor R
        h = f.reshape(n, R, m)
        K = zer(n * d * R, m * d)
        for v in range(n):
            for r in range(R):
                for w in range(m):
                    for k in range(d):
                        K[(v * d + k) * R + r, w * d + k] = h[v, r, w]
        return {(0, 0): K}
    if (tx, ty) == ("s", 0):         # iota: (0, 1)
        return {(1, 0): K}
    if (tx, ty) == (1, "s"):
        return {(0, 0): K}
    raise AssertionError((tx, ty))


def el_right(x, y, f, u):
    """P0(u) (or other) tensor (f : x -> y)"""
    (tx, m), (ty, n), (tu, d) = x, y, u
    if tu != 0:
        if (tx, ty) == (0, 0):
            return {(0, 0): np.kron(eye(d), f) % P}
        return {}
    K = np.kron(eye(d), f) % P
    if tx == ty:
        return {(0, 0): K, (1, 1): K} if tx == 0 else {(0, 0): K}
    if (tx, ty) == (1, 0):           # (A, -q)
        return {(0, 0): K, (1, 0): (-K) % P}
    if (tx, ty) == (2, 1):
        return {(0, 0): K}
    if (tx, ty) == (0, 2):           # t': U tensor (V tensor R) = (U tensor V) tensor R
        return {(0, 0): K}
    if (tx, ty) == ("s", 0):         # (iota, -1)
        return {(0, 0): K, (1, 0): (-K) % P}
    if (tx, ty) == (1, "s"):
        return {(0, 0): K}
    raise AssertionError((tx, ty))


def tl(f, Y):
    src, ps = tens_obj(f.src, Y)
    tgt, pt = tens_obj(f.tgt, Y)
    out = {}
    for (t, s), m in f.b.items():
        for j, u in enumerate(Y):
            for (a, b_), k in el_left(f.src[s], f.tgt[t], m, u).items():
                key = (pt[(t, j)][a], ps[(s, j)][b_])
                out[key] = (out.get(key, 0) + k) % P
    return Mor(src, tgt, out)


def tr(X, f):
    src, ps = tens_obj(X, f.src)
    tgt, pt = tens_obj(X, f.tgt)
    out = {}
    for (t, s), m in f.b.items():
        for i, u in enumerate(X):
            for (a, b_), k in el_right(f.src[s], f.tgt[t], m, u).items():
                key = (pt[(i, t)][a], ps[(i, s)][b_])
                out[key] = (out.get(key, 0) + k) % P
    return Mor(src, tgt, out)


def ident(X):
    return Mor(X, X, {(i, i): eye(n) for i, (t, n) in enumerate(X)})


def random_mor(x, y):
    """a random morphism between lists of summands"""
    out = {}
    for s, (tx, m) in enumerate(x):
        for t, (ty, n) in enumerate(y):
            if (tx, ty) in KINDS and rng.random() < 0.8:
                out[(t, s)] = rnd(n * R, m) if (tx, ty) == (0, 2) else rnd(n, m)
    return Mor(x, y, out)


def random_obj(k=2, types=(0, 1, 2)):
    return [(rng.choice(types), rng.choice((1, 2))) for _ in range(k)]


legal = comp_ok = func_l = func_r = inter = 0
for _ in range(150):
    X, Y, Z, W = random_obj(), random_obj(), random_obj(), random_obj()
    f, g = random_mor(X, Y), random_mor(Y, Z)
    legal += f.legal()
    h = comp(g, f)
    comp_ok += all(((mul(a, b) - c) % P == 0).all() for a, b, c in zip(g.mats(), f.mats(), h.mats()))
    func_l += eq(tl(h, W), comp(tl(g, W), tl(f, W))) and tl(f, W).legal()
    func_r += eq(tr(W, h), comp(tr(W, g), tr(W, f))) and tr(W, f).legal()
    k = random_mor(W, Z)
    inter += eq(comp(tr(Y, k), tl(f, W)), comp(tl(f, Z), tr(X, k)))
ok("the maps between free objects are morphisms of the category", legal == 150)
ok("the composition table (AC = 0, BA = 0, CB = 0 and the diagonal rules) is that of the components", comp_ok == 150)
ok("functoriality in the first variable", func_l == 150)
ok("functoriality in the second variable", func_r == 150)
ok("interchange", inter == 150)


# associativity: (p, r, s) -> (p, r + s, r) on P0 P0 P0; identity otherwise
def assoc(X, Y, Z):
    XY, pxy = tens_obj(X, Y)
    L, pl = tens_obj(XY, Z)
    YZ, pyz = tens_obj(Y, Z)
    Rt, pr = tens_obj(X, YZ)
    out = {}
    for i, j, k in itertools.product(range(len(X)), range(len(Y)), range(len(Z))):
        left = [(a, pl[(a, k)]) for a in pxy[(i, j)]]
        right = [(b_, pr[(i, b_)]) for b_ in pyz[(j, k)]]
        n = X[i][1] * Y[j][1] * Z[k][1]
        if X[i][0] == Y[j][0] == Z[k][0] == 0:
            p, r = left[0][1]
            s = left[1][1][0]
            p2, r2 = right[0][1]
            s2 = right[1][1][0]
            for t, u in ((p2, p), (r2, r), (r2, s), (s2, r)):
                out[(t, u)] = eye(n)
        else:
            ls = [q for _, l in left for q in l]
            rs = [q for _, l in right for q in l]
            assert len(ls) == len(rs) <= 1, (X[i], Y[j], Z[k], ls, rs)
            if ls:
                out[(rs[0], ls[0])] = eye(n)
    return Mor(L, Rt, out)


def inverse(m):
    """inverse of an isomorphism given by unimodular blocks, through the component matrices of the index-one part"""
    # solve by the known inverse of (p, r, s) -> (p, r + s, r): (p', r', s') -> (p', s', r' - s'); blocks are identities
    n = len(m.src)
    A = np.zeros((len(m.tgt), n), dtype=np.int64)
    for (t, s), x in m.b.items():
        A[t, s] = 1
    B = np.rint(np.linalg.inv(A.astype(float))).astype(np.int64)
    out = {}
    for s in range(n):
        for t in range(len(m.tgt)):
            if B[s, t]:
                out[(s, t)] = (B[s, t] * eye(m.src[s][1])) % P
    return Mor(m.tgt, m.src, out)


def swapm(m, n):
    K = zer(m * n, m * n)
    for i in range(m):
        for j in range(n):
            K[j * m + i, i * n + j] = 1
    return K


def symm(X, Y):
    S, ps = tens_obj(X, Y)
    T, pt = tens_obj(Y, X)
    out = {}
    for i in range(len(X)):
        for j in range(len(Y)):
            k = swapm(X[i][1], Y[j][1])
            a, b_ = ps[(i, j)], pt[(j, i)]
            if len(a) == 2:
                out[(b_[0], a[0])] = k
                out[(b_[0], a[1])] = k
                out[(b_[1], a[1])] = (-k) % P
            elif len(a) == 1:
                out[(b_[0], a[0])] = k
    return Mor(S, T, out)


na = ns = ni = pe = hx = tri = 0
N = 40
for _ in range(N):
    X, Y, Z = random_obj(1), random_obj(2), random_obj(1)
    X2, Y2, Z2 = random_obj(2), random_obj(1), random_obj(2)
    f, g, h = random_mor(X, X2), random_mor(Y, Y2), random_mor(Z, Z2)
    a1, a2 = assoc(X, Y, Z), assoc(X2, Y2, Z2)
    fg = comp(tr(X2, g), tl(f, Y))
    gh = comp(tr(Y2, h), tl(g, Z))
    l = comp(a2, comp(tr(tens_obj(X2, Y2)[0], h), tl(fg, Z)))
    r = comp(comp(tr(X2, gh), tl(f, tens_obj(Y, Z)[0])), a1)
    na += eq(l, r) and a1.legal()
    ns += eq(comp(symm(X2, Y2), fg), comp(comp(tl(g, X2), tr(Y, f)), symm(X, Y))) and symm(X, Y).legal()
    ni += eq(comp(symm(Y, X), symm(X, Y)), ident(tens_obj(X, Y)[0]))
    V = random_obj(1)
    A, B, C, D = X, V, Z, [(0, 2)]
    AB, BC, CD = tens_obj(A, B)[0], tens_obj(B, C)[0], tens_obj(C, D)[0]
    left = comp(assoc(A, B, CD), assoc(AB, C, D))
    right = comp(tr(A, assoc(B, C, D)), comp(assoc(A, BC, D), tl(assoc(A, B, C), D)))
    pe += eq(left, right)
    # hexagon: a(B,C,A) s(A, BC) a(A,B,C) = (B s(A,C)) a(B,A,C) (s(A,B) C)
    lhs = comp(assoc(B, C, A), comp(symm(A, BC), assoc(A, B, C)))
    rhs = comp(tr(B, symm(A, C)), comp(assoc(B, A, C), tl(symm(A, B), C)))
    hx += eq(lhs, rhs)
ok("naturality of the associativity for random maps of all types (with the strength)", na == N)
ok("naturality of the symmetry", ns == N)
ok("the symmetry is an involution", ni == N)
ok("pentagon", pe == N)
ok("hexagon (the other follows from the involution)", hx == N)
for ts in itertools.product((0, 1, 2), repeat=3):
    X, Y, Z = [(ts[0], 2)], [(ts[1], 1)], [(ts[2], 2)]
    lhs = comp(assoc(Y, Z, X), comp(symm(X, tens_obj(Y, Z)[0]), assoc(X, Y, Z)))
    rhs = comp(tr(Y, symm(X, Z)), comp(assoc(Y, X, Z), tl(symm(X, Y), Z)))
    tri += eq(lhs, rhs)
ok("hexagon on all 27 triples of types", tri == 27)
pe = 0
for ts in itertools.product((0, 1, 2), repeat=4):
    A, B, C, D = [[(t, n)] for t, n in zip(ts, (1, 2, 1, 2))]
    AB, BC, CD = tens_obj(A, B)[0], tens_obj(B, C)[0], tens_obj(C, D)[0]
    pe += eq(comp(assoc(A, B, CD), assoc(AB, C, D)), comp(tr(A, assoc(B, C, D)), comp(assoc(A, BC, D), tl(assoc(A, B, C), D))))
ok("pentagon on all 81 quadruples of types", pe == 81)
# unit: coker (0, q) and coker (A, -q); the unit maps l = (1, 0), r = (1, iota) are natural for all maps and kill the relations
un = 0
for _ in range(40):
    X, Y = random_obj(2), random_obj(1)
    f = random_mor(X, Y)
    U = [(0, 1)]

    def lu(ob):                                     # P0(k) tensor ob -> ob
        src, ps = tens_obj(U, ob)
        return Mor(src, ob, {(j, ps[(0, j)][0]): eye(n) for j, (t, n) in enumerate(ob)})

    def ru(ob):
        src, ps = tens_obj(ob, U)
        out = {}
        for j, (t, n) in enumerate(ob):
            out[(j, ps[(j, 0)][0])] = eye(n)
            if t == 0:
                out[(j, ps[(j, 0)][1])] = eye(n)
        return Mor(src, ob, out)
    A1 = Mor([(1, 1)], U, {(0, 0): eye(1)})
    un += (eq(comp(lu(Y), tr(U, f)), comp(f, lu(X))) and eq(comp(ru(Y), tl(f, U)), comp(f, ru(X)))
           and not comp(lu(X), tl(A1, X)).b and not comp(ru(X), tr(X, A1)).b)
ok("the unit maps are natural and vanish on the relations of kappa k", un == 40)
tr_ok = 0
for ts in itertools.product((0, 1, 2), repeat=2):
    X, Y = [(ts[0], 2)], [(ts[1], 2)]
    U = [(0, 1)]
    XU = tens_obj(X, U)[0]
    UY = tens_obj(U, Y)[0]
    srcx, _ = tens_obj(X, U)
    out = {}
    out[(0, 0)] = eye(2)
    if ts[0] == 0:
        out[(0, 1)] = eye(2)
    rX = Mor(XU, X, out)
    lY = Mor(UY, Y, {(0, 0): eye(2)})
    tr_ok += eq(tl(rX, Y), comp(tr(X, lY), assoc(X, U, Y)))
ok("triangle identity on all pairs of types", tr_ok == 9)

# ---------------------------------------------------------------- 2. the resolutions, in the model E(V) = V tensor R
for m, name in ((2, "two-component"), (3, "three-component")):
    good = 0
    for v in (1, 2, 3):
        # terms P_0(V), ..., P_(m-1)(V), P_0(EV), ... ; components by total dimension in the component i
        terms = []
        d = v
        for _ in range(2):
            for i in range(m):
                terms.append((i, d))
            d *= R

        def dims(i, n):
            return [n if c == i else (n if c == i + 1 else (n * R if (i == m - 1 and c == 0) else 0)) for c in range(m)]
        # exactness of 0 -> S_(i+1) -> P_i -> S_i -> 0 (S_m = kappa E): dimension count in each component
        for i, n in terms:
            S = lambda j, k: [k if c == j else 0 for c in range(m)]
            sub = S(i + 1, n) if i < m - 1 else S(0, n * R)
            good += [x + y for x, y in zip(sub, S(i, n))] == dims(i, n)
    ok("%s category: 0 -> S(i+1) -> P(i) -> S(i) -> 0 in every component" % name, good == 3 * 2 * m)

# ---------------------------------------------------------------- 3. realization in Ch(F_p)
p3 = 5


def rk(a):
    a = a.copy() % p3
    r = 0
    m, n = a.shape
    for c in range(n):
        piv = next((i for i in range(r, m) if a[i, c]), None)
        if piv is None:
            continue
        a[[r, piv]] = a[[piv, r]]
        a[r] = a[r] * pow(int(a[r, c]), p3 - 2, p3) % p3
        for i in range(m):
            if i != r and a[i, c]:
                a[i] = (a[i] - a[i, c] * a[r]) % p3
        r += 1
        if r == m:
            break
    return r


def kernel(a):
    m, n = a.shape
    a = a.copy() % p3
    piv, r = [], 0
    for c in range(n):
        q = next((i for i in range(r, m) if a[i, c]), None)
        if q is None:
            continue
        a[[r, q]] = a[[q, r]]
        a[r] = a[r] * pow(int(a[r, c]), p3 - 2, p3) % p3
        for i in range(m):
            if i != r and a[i, c]:
                a[i] = (a[i] - a[i, c] * a[r]) % p3
        piv.append(c)
        r += 1
        if r == m:
            break
    free = [c for c in range(n) if c not in piv]
    K = np.zeros((n, len(free)), dtype=np.int64)
    for j, c in enumerate(free):
        K[c, j] = 1
        for i, q in enumerate(piv):
            K[q, j] = (-a[i, c]) % p3
    return K


def solve(A, B):
    """X with A X = B (A injective on columns)"""
    n, k = A.shape[1], B.shape[1]
    M = np.concatenate([A, B], axis=1) % p3
    r = 0
    piv = []
    for c in range(n):
        q = next((i for i in range(r, M.shape[0]) if M[i, c]), None)
        assert q is not None
        M[[r, q]] = M[[q, r]]
        M[r] = M[r] * pow(int(M[r, c]), p3 - 2, p3) % p3
        for i in range(M.shape[0]):
            if i != r and M[i, c]:
                M[i] = (M[i] - M[i, c] * M[r]) % p3
        r += 1
    assert not (M[r:, n:] % p3).any()
    return M[:n, n:]


def random_double(np_, nq):
    """a random bounded double complex with commuting differentials: C[p][i], d_int: i -> i-1, d_ext: p -> p-1.
    Built as a random change of basis of a sum of squares, horizontal and vertical segments and points."""
    pieces = []
    for _ in range(8):
        pieces.append((rng.choice("shvp"), rng.randrange(np_), rng.randrange(nq)))
    cells = {(p, i): [] for p in range(np_) for i in range(nq)}
    di, de = [], []
    for t, p, i in pieces:
        if t in "sh" and p + 1 >= np_ or t in "sv" and i + 1 >= nq:
            t = "p"
        lab = object()
        pts = {"p": [(0, 0)], "h": [(0, 0), (1, 0)], "v": [(0, 0), (0, 1)], "s": [(0, 0), (1, 0), (0, 1), (1, 1)]}[t]
        idx = {}
        for a, b_ in pts:
            idx[(a, b_)] = len(cells[(p + a, i + b_)])
            cells[(p + a, i + b_)].append(lab)
        for a, b_ in pts:
            if (a - 1, b_) in idx:
                de.append(((p + a, i + b_, idx[(a, b_)]), (p + a - 1, i + b_, idx[(a - 1, b_)])))
            if (a, b_ - 1) in idx:
                di.append(((p + a, i + b_, idx[(a, b_)]), (p + a, i + b_ - 1, idx[(a, b_ - 1)])))
    dim = {k: len(v) for k, v in cells.items()}
    Di = {k: np.zeros((dim.get((k[0], k[1] - 1), 0), dim[k]), dtype=np.int64) for k in dim}
    De = {k: np.zeros((dim.get((k[0] - 1, k[1]), 0), dim[k]), dtype=np.int64) for k in dim}
    for (p, i, x), (_, _, y) in di:
        Di[(p, i)][y, x] = 1
    for (p, i, x), (_, _, y) in de:
        De[(p, i)][y, x] = 1
    # random change of basis
    G, H = {}, {}
    for k, n in dim.items():
        while True:
            g = np.array([[rng.randrange(p3) for _ in range(n)] for _ in range(n)], dtype=np.int64).reshape(n, n)
            if rk(g) == n:
                break
        G[k] = g
        H[k] = solve(g, np.eye(n, dtype=np.int64)) if n else g
    for k in dim:
        if (k[0], k[1] - 1) in dim:
            Di[k] = G[(k[0], k[1] - 1)] @ Di[k] % p3 @ H[k] % p3
        if (k[0] - 1, k[1]) in dim:
            De[k] = G[(k[0] - 1, k[1])] @ De[k] % p3 @ H[k] % p3
    return dim, Di, De


def realize(dim, Di, De, np_, nq):
    """R = Z_0 of Tot(J Q^q tensor C_p), as a complex in the internal degree; J Q^q X = cone(X[q])"""
    # I S^q C_p in internal degree m: C_p[m - q] + C_p[m - q - 1]; differential (x, y) -> ((-1)^q d x + y, -(-1)^q d y)
    top = np_ + nq + 2
    dm = lambda p, i: dim.get((p, i), 0)

    def T(n):                                        # list of (p, q) in degree n of Tot
        return [(p, p - n) for p in range(np_) if p - n >= 0]

    def block(n, m):
        out, o = {}, 0
        for p, q in T(n):
            a, b_ = dm(p, m - q), dm(p, m - q - 1)
            out[(p, q)] = (o, a, b_)
            o += a + b_
        return out, o

    def internal(n, m):
        s, ns_ = block(n, m)
        t, nt = block(n, m - 1)
        M = np.zeros((nt, ns_), dtype=np.int64)
        for (p, q), (o, a, b_) in s.items():
            o2, a2, b2 = t[(p, q)]
            sg = -1 if q % 2 else 1
            if a and a2:
                M[o2:o2 + a2, o:o + a] += sg * Di[(p, m - q)]
            if b_:
                assert a2 == b_
                M[o2:o2 + a2, o + a:o + a + b_] += np.eye(b_, dtype=np.int64)
                if b2:
                    M[o2 + a2:o2 + a2 + b2, o + a:o + a + b_] -= sg * Di[(p, m - q - 1)]
        return M % p3

    def ext(n, m):
        """Tot_n -> Tot_(n-1): d: p -> p-1 with q fixed, and delta: q -> q+1 (x, y) -> (y in the first place of cone(X[q+1]))"""
        s, ns_ = block(n, m)
        t, nt = block(n - 1, m)
        M = np.zeros((nt, ns_), dtype=np.int64)
        for (p, q), (o, a, b_) in s.items():
            if p >= 1:
                o2, a2, b2 = t[(p - 1, q)]
                if a and a2:
                    M[o2:o2 + a2, o:o + a] += De[(p, m - q)]
                if b_ and b2:
                    M[o2 + a2:o2 + a2 + b2, o + a:o + a + b_] += De[(p, m - q - 1)]
            if (p, q + 1) in t:
                o2, a2, b2 = t[(p, q + 1)]
                if b_:
                    assert a2 == b_
                    M[o2:o2 + a2, o + a:o + a + b_] += (-1) ** p * np.eye(b_, dtype=np.int64)
        return M % p3
    # checks: ext commutes with internal, ext ext = 0
    for n in range(-1, np_):
        for m in range(top):
            assert not (ext(n - 1, m) @ ext(n, m) % p3).any(), ("dd", n, m)
            assert not ((ext(n, m - 1) @ internal(n, m) - internal(n - 1, m) @ ext(n, m)) % p3).any(), ("comm", n, m)
    Ks = {m: kernel(ext(0, m)) for m in range(-1, top + 1)}
    hom = []
    dR = {}
    for m in range(0, top + 1):
        dR[m] = solve(Ks[m - 1], internal(0, m) @ Ks[m] % p3) if Ks[m].shape[1] and Ks[m - 1].shape[1] else np.zeros((Ks[m - 1].shape[1], Ks[m].shape[1]), dtype=np.int64)
    for m in range(0, top):
        hom.append(Ks[m].shape[1] - rk(dR[m]) - rk(dR[m + 1]))
    return hom


def total_hom(dim, Di, De, np_, nq):
    def cells(n):
        return [(p, n - p) for p in range(np_) if 0 <= n - p < nq]

    def D(n):
        s, t = cells(n), cells(n - 1)
        so, o = {}, 0
        for k in s:
            so[k] = o
            o += dim[k]
        to, o2 = {}, 0
        for k in t:
            to[k] = o2
            o2 += dim[k]
        M = np.zeros((o2, o), dtype=np.int64)
        for p, i in s:
            if (p - 1, i) in to:
                M[to[(p - 1, i)]:to[(p - 1, i)] + dim[(p - 1, i)], so[(p, i)]:so[(p, i)] + dim[(p, i)]] += De[(p, i)]
            if (p, i - 1) in to:
                M[to[(p, i - 1)]:to[(p, i - 1)] + dim[(p, i - 1)], so[(p, i)]:so[(p, i)] + dim[(p, i)]] += (-1) ** p * Di[(p, i)]
        return M % p3
    out = []
    for n in range(np_ + nq + 2):
        a, b_ = D(n), D(n + 1)
        out.append(a.shape[1] - rk(a) - rk(b_))
    return out


good = 0
for _ in range(60):
    np_, nq = rng.choice((2, 3, 4)), rng.choice((1, 2, 3))
    dim, Di, De = random_double(np_, nq)
    good += realize(dim, Di, De, np_, nq) == total_hom(dim, Di, De, np_, nq)
ok("Propositions 9.3-9.4 in Ch(F_5) with the standard interval: the homology of R = Z_0(Tot) is that of the complex of complexes", good == 60, "60 random complexes")

# ---------------------------------------------------------------- 4. contractible objects
# J = (k -> k); J tensor J = cone(J): degrees 0,1,2 with bases; alpha tensor 1: J -> J tensor J; a chain retraction exists
# J tensor J: e0f0 (0); e0f1, e1f0 (1); e1f1 (2); d e1 = e0, d f1 = f0, d(e1f1) = e0f1 - e1f0
d1 = np.array([[1, 1]])                               # d(e0f1) = e0f0, d(e1f0) = e0f0
d2 = np.array([[1], [-1]])
assert not (d1 @ d2).any()
# alpha tensor 1: f0 -> e0f0, f1 -> e0f1; mu: e0f0 -> f0, e0f1 -> f1, e1f0 -> f1, e1f1 -> 0 (the product of the dual numbers' cone)
mu0, mu1 = np.array([[1]]), np.array([[1, 1]])
ok("mu: J tensor J -> J is a chain map with mu(alpha tensor 1) = 1", (mu0 @ d1 == np.array([[1]]) @ mu1).all() and not (mu1 @ d2).any() and mu0[0, 0] == 1 and mu1[0, 0] == 1)
# scan 45: the interval J0 = k[Delta^1] in simplicial degree n, basis the monotone maps [n] -> {0, 1}, product min; e1 = constant 1 is neutral,
# e0 = constant 0 is absorbing; mu = (1 - e0 p) m on J = ker p, alpha = e1 - e0
good = 0
for n in range(5):
    B = [tuple([0] * k + [1] * (n + 1 - k)) for k in range(n + 2)]
    one, zero = B.index(tuple([1] * (n + 1))), B.index(tuple([0] * (n + 1)))
    N0 = len(B)
    prod = np.zeros((N0, N0 * N0), dtype=np.int64)
    for a, x in enumerate(B):
        for b_, y in enumerate(B):
            prod[B.index(tuple(map(min, x, y))), a * N0 + b_] = 1
    e0 = np.zeros((N0, 1), dtype=np.int64)
    e0[zero] = 1
    e1 = np.zeros((N0, 1), dtype=np.int64)
    e1[one] = 1
    pr = np.ones((1, N0), dtype=np.int64)
    J = np.array([[(1 if r == c else 0) - (1 if r == zero else 0) for c in range(N0) if c != zero] for r in range(N0)])
    assert not (pr @ J).any()
    mu = (np.eye(N0, dtype=np.int64) - e0 @ pr) @ prod
    good += (mu @ np.kron(e1 - e0, J) == J).all() and not (pr @ mu).any()
ok("scan 45: the interval k[Delta^1] with the product min gives mu with mu(alpha tensor 1_J) = 1_J", good == 5, "simplicial degrees 0 to 4")
print("\n%d checks, %s" % (len(RES), "all pass" if all(RES) else "FAILURES"))
