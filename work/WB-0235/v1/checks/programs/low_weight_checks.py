"""Exact checks in low weights for the paper on the divided-power de Rham algebra and the cochain algebra.

Forms on the n-simplex are written in the coordinates T, U_0, ..., U_{n-1}, U_r = X_0 + ... + X_r, with divided powers, and dU_r.
A form is a dict {(c, (a_0,...,a_{n-1}), (i_1<...<i_q)): coefficient}; the key stands for T^[c] U_0^[a_0] ... dU_{i_1}...dU_{i_q}.
A global section on an ordered simplicial complex is a family of forms on the facets that agree on the common faces.
Run: python -I -B low_weight_checks.py      (standard library only; every arithmetic step is exact)
"""
import itertools, math, random, sys


def add(f, g, p, s=1):
    h = dict(f)
    for k, v in g.items():
        h[k] = (h.get(k, 0) + s * v) % p
        if not h[k]:
            del h[k]
    return h


def mul(f, g, p):
    h = {}
    for (c, a, I), v in f.items():
        for (e, b, J), w in g.items():
            if set(I) & set(J):
                continue
            coef = v * w * math.comb(c + e, c)
            for x, y in zip(a, b):
                coef *= math.comb(x + y, x)
            sign = (-1) ** sum(1 for i in I for j in J if i > j)
            k = (c + e, tuple(x + y for x, y in zip(a, b)), tuple(sorted(I + J)))
            h[k] = (h.get(k, 0) + sign * coef) % p
            if not h[k]:
                del h[k]
    return h


def d(f, p):
    h = {}
    for (c, a, I), v in f.items():
        for r, x in enumerate(a):
            if x and r not in I:
                k = (c, a[:r] + (x - 1,) + a[r + 1:], tuple(sorted(I + (r,))))
                h[k] = (h.get(k, 0) + v * (-1) ** sum(1 for i in I if i < r)) % p
                if not h[k]:
                    del h[k]
    return h


def pull(f, theta, n, p):
    """theta: [m] -> [n] monotone, given as the tuple of its values; the pullback of the form f on the n-simplex."""
    m = len(theta) - 1
    target = []                                   # U_r goes to U'_s, to 0 (s = -1) or to T (s = m)
    for r in range(n):
        target.append(sum(1 for t in theta if t <= r) - 1)
    one = {(0, (0,) * m, ()): 1}
    h = {}
    for (c, a, I), v in f.items():
        g = {(c, (0,) * m, ()): v % p} if v % p else {}
        for r, x in enumerate(a):
            s = target[r]
            if x == 0 or not g:
                continue
            if s == -1:
                g = {}
            elif s == m:
                g = mul(g, {(x, (0,) * m, ()): 1}, p)
            else:
                g = mul(g, {(0, tuple(x if j == s else 0 for j in range(m)), ()): 1}, p)
        for r in I:
            s = target[r]
            if not g:
                break
            g = {} if s in (-1, m) else mul(g, {(0, (0,) * m, (s,)): 1}, p)
        h = add(h, g, p)
    return h if one else h


def basis(n, w, q):
    out = []
    for I in itertools.combinations(range(n), q):
        for a in itertools.product(range(w - q + 1), repeat=n):
            if sum(a) <= w - q:
                out.append((w - q - sum(a), a, I))
    return out


def phi(f, p=2):
    """The automorphism U_r^[a] -> U_r^[a] + (a mod 2) U_r^[a-1] dU_r, dU_r -> dU_r, T^[a] -> T^[a] over F_2."""
    h = {}
    for (c, a, I), v in f.items():
        n = len(a)
        g = {(c, (0,) * n, ()): v}
        for r, x in enumerate(a):
            e = {(0, tuple(x if j == r else 0 for j in range(n)), ()): 1}
            if x % 2:
                e = add(e, {(0, tuple(x - 1 if j == r else 0 for j in range(n)), (r,)): 1}, p)
            g = mul(g, e, p)
        for r in I:
            g = mul(g, {(0, (0,) * n, (r,)): 1}, p)
        h = add(h, g, p)
    return h


def rref(rows, p):
    rows = [r[:] for r in rows]
    piv, k = [], 0
    ncol = len(rows[0]) if rows else 0
    for c in range(ncol):
        i = next((i for i in range(k, len(rows)) if rows[i][c] % p), None)
        if i is None:
            continue
        rows[k], rows[i] = rows[i], rows[k]
        inv = pow(rows[k][c], -1, p)
        rows[k] = [x * inv % p for x in rows[k]]
        for i in range(len(rows)):
            if i != k and rows[i][c] % p:
                t = rows[i][c]
                rows[i] = [(x - t * y) % p for x, y in zip(rows[i], rows[k])]
        piv.append(c)
        k += 1
    return rows[:k], piv


def nullspace(rows, ncol, p):
    if not rows:
        return [[int(i == j) for j in range(ncol)] for i in range(ncol)]
    R, piv = rref(rows, p)
    free = [c for c in range(ncol) if c not in piv]
    out = []
    for f in free:
        v = [0] * ncol
        v[f] = 1
        for r, c in zip(R, piv):
            v[c] = -r[f] % p
        out.append(v)
    return out


def rank(rows, p):
    return len(rref(rows, p)[0]) if rows else 0


class Sections:
    """Hom(X, A^q_w) for the simplicial set of an ordered simplicial complex, over F_p."""

    def __init__(self, facets, w, p):
        self.F, self.w, self.p = [tuple(sorted(s)) for s in facets], w, p
        self.B = {}

    def coords(self, q):
        if q not in self.B:
            self.B[q] = [(k, b) for k, s in enumerate(self.F) for b in basis(len(s) - 1, self.w, q)]
        return self.B[q]

    def vec(self, fam, q):
        return [fam[k].get(b, 0) for k, b in self.coords(q)]

    def fam(self, v, q):
        out = [{} for _ in self.F]
        for x, (k, b) in zip(v, self.coords(q)):
            if x % self.p:
                out[k][b] = x % self.p
        return out

    def space(self, q):
        co = self.coords(q)
        rows = []
        for i, j in itertools.combinations(range(len(self.F)), 2):
            t = tuple(sorted(set(self.F[i]) & set(self.F[j])))
            if not t:
                continue
            col = []
            for k, b in co:
                if k in (i, j):
                    s = self.F[k]
                    g = pull({b: 1}, tuple(s.index(x) for x in t), len(s) - 1, self.p)
                    col.append(g if k == i else {x: -y % self.p for x, y in g.items()})
                else:
                    col.append({})
            for key in {x for g in col for x in g}:
                rows.append([g.get(key, 0) for g in col])
        return nullspace(rows, len(co), self.p)

    def dmap(self, v, q):
        return self.vec([d(f, self.p) for f in self.fam(v, q)], q + 1)

    def cohomology(self, q):
        """(basis of cocycles, basis of coboundaries)"""
        V = self.space(q)
        if V:
            rel = nullspace(list(map(list, zip(*[self.dmap(v, q) for v in V]))) if self.coords(q + 1) else [], len(V), self.p)
            Z = [[sum(c * v[i] for c, v in zip(r, V)) % self.p for i in range(len(V[0]))] for r in rel]
        else:
            Z = []
        B = [self.dmap(v, q - 1) for v in self.space(q - 1)] if q > 0 else []
        return Z, [b for b in B if any(b)]


def check(name, ok):
    print(('ok    ' if ok else 'FAIL  ') + name)
    if not ok:
        sys.exit(1)


RP2 = [(1, 2, 3), (1, 2, 4), (1, 3, 5), (1, 4, 6), (1, 5, 6), (2, 3, 6), (2, 4, 5), (2, 5, 6), (3, 4, 5), (3, 4, 6)]
S2 = [(1, 2, 3), (1, 2, 4), (1, 3, 4), (2, 3, 4)]
S1 = [(1, 2), (1, 3), (2, 3)]

# 1. The binomial facts behind the functor L.
for p in (2, 3, 5, 7):
    for r in range(1, 5):
        if p ** r > 700:
            break
        N = p ** r - 1
        check('C(%d-1, n) = (-1)^n mod %d for all n' % (p ** r, p), all((math.comb(N, n) - (-1) ** n) % p == 0 for n in range(N + 1)))
check('gcd of C(j+m, j), m = 1..200, is 1 for j = 0..60', all(math.gcd(*[math.comb(j + m, j) for m in range(1, 201)]) == 1 for j in range(61)))
check('C(R,s)C(s,n) = C(R,n)C(R-n,s-n) for n <= s <= R <= 40', all(math.comb(R, s) * math.comb(s, n) == math.comb(R, n) * math.comb(R - n, s - n) for R in range(41) for s in range(R + 1) for n in range(s + 1)))

# 2. The weights: H^i(C_w(X)) = H^i(X) for i <= w and 0 for i > w.
betti = {('RP2', 2): (1, 1, 1), ('RP2', 3): (1, 0, 0), ('S2', 2): (1, 0, 1), ('S2', 3): (1, 0, 1), ('S1', 2): (1, 1, 0), ('S1', 3): (1, 1, 0)}
data = {}
for name, X in (('RP2', RP2), ('S2', S2), ('S1', S1)):
    for p in (2, 3):
        for w in range(4):
            s = Sections(X, w, p)
            h = []
            for q in range(3):
                Z, B = s.cohomology(q)
                data[name, p, w, q] = (s, Z, B)
                h.append(rank(Z, p) - rank(B, p))
            want = [betti[name, p][q] if q <= w else 0 for q in range(3)]
            check('H^0, H^1, H^2 of C_%d(%s; F_%d) = %s' % (w, name, p, h), h == want)

# 3. The products on RP2 over F_2: [x]_1 [x]_1 = 2 [x^2]_2 = 0, [x]_1 [x]_2 = 3 [x^2]_3 is not 0, T [x]_1 = 2 [x]_2 = 0, T^[2] [x]_1 = 3 [x]_3.


def outside(v, B, p):
    return rank(B + [v], p) > rank(B, p)


def rep(w):
    s, Z, B = data['RP2', 2, w, 1]
    return s, next(v for v in Z if outside(v, B, 2))


s1, x1 = rep(1)
s2, x2 = rep(2)
s3, Z3, B3 = data['RP2', 2, 3, 2]
_, _, B2 = data['RP2', 2, 2, 2]


def prod(sa, a, qa, sb, b, qb, sc):
    return sc.vec([mul(f, g, sc.p) for f, g in zip(sa.fam(a, qa), sb.fam(b, qb))], qa + qb)


check('[x]_1 [x]_1 is a coboundary in weight 2', not outside(prod(s1, x1, 1, s1, x1, 1, s2), B2, 2))
check('[x]_1 [x]_2 is not a coboundary in weight 3', outside(prod(s1, x1, 1, s2, x2, 1, s3), B3, 2))
Tm = lambda c: [{(c, (0, 0), ()): 1} for _ in RP2]
tx = data['RP2', 2, 2, 1][0].vec([mul(t, f, 2) for t, f in zip(Tm(1), s1.fam(x1, 1))], 1)
t2x = data['RP2', 2, 3, 1][0].vec([mul(t, f, 2) for t, f in zip(Tm(2), s1.fam(x1, 1))], 1)
check('T [x]_1 is a coboundary in weight 2', not outside(tx, data['RP2', 2, 2, 1][2], 2))
check('T^[2] [x]_1 is not a coboundary in weight 3', outside(t2x, data['RP2', 2, 3, 1][2], 2))

# 4. The automorphism phi over F_2: a ring homomorphism, compatible with d and with all monotone maps, not the identity on cocycles,
#    but the identity on cohomology.
random.seed(1)


def rnd(n, w):
    return {b: 1 for q in range(min(n, w) + 1) for b in basis(n, w, q) if random.random() < 0.4}


good = True
for _ in range(60):
    n = random.choice((1, 2, 3))
    f, g = rnd(n, random.choice((1, 2, 3))), rnd(n, random.choice((1, 2, 3)))
    good &= phi(mul(f, g, 2)) == mul(phi(f), phi(g), 2) and phi(d(f, 2)) == d(phi(f), 2) and phi(phi(f)) == f
    m = random.choice((0, 1, 2, 3))
    th = tuple(sorted(random.randrange(n + 1) for _ in range(m + 1)))
    good &= pull(phi(f), th, n, 2) == phi(pull(f, th, n, 2))
check('phi is multiplicative, commutes with d and with monotone maps, and phi^2 = 1 (60 random cases)', good)
moved = False
for name in ('RP2', 'S2', 'S1'):
    for w in range(1, 4):
        for q in range(0, 3):
            s, Z, B = data[name, 2, w, q]
            B1 = data[name, 2, w, q + 1][2] if q < 2 else []
            for v in Z:
                im = [phi(f) for f in s.fam(v, q)]
                low = [{k: c for k, c in f.items() if len(k[2]) == q} for f in im]
                up = [{k: c for k, c in f.items() if len(k[2]) == q + 1} for f in im]
                top = [{k: c for k, c in f.items() if len(k[2]) == q + 2} for f in im]
                assert s.vec(low, q) == v
                u = s.vec(up, q + 1)
                if any(u):
                    moved = True
                    if q < 2:
                        assert not outside(u, B1, 2)
                assert not any(top)
check('phi moves cocycles, and only by coboundaries, on RP2, S2, S1 in weights 1 to 3', moved)
print('all checks passed')
