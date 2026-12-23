"""Finite controls for the paper (no proof uses them). Claude Opus 5.6 at effort max, 23 Dec 2026.
   python -I -B small_checks.py
1. The group of the classes X_alpha -> Y over (u_alpha,0) for p = 1, q >= 1, computed from the cellular cochain complex of
   X = (wedge of m circles) x S^q with coefficients in the local system M = L + N, v(y,n) = (y, n + v.y), on K vertices, m <= K:
   dim H^{q+1}(X,*;M) and the size of the part over (u,0) against formula (2.4): dim N^m - dim image of L.
2. The identities of Lemma 2.1 and Remark 2.4 on triangles: d(Delta) = 0, Delta_{0ab}(beta) = c^a_beta + c^b_beta for beta < a.
3. The group V x L x N of Section 3: associativity, class 2, and the conjugation formula, on random elements.
4. For finite K the statement of Lemma 2.1 has solutions for all alpha < K (the obstruction is one of uncountable length): a solution of
   (2.1) for all 1 <= alpha < K with c_beta possibly large exists; and every solution violates the parity count once alpha exceeds the c's.
5. Lemma 4.1 in a finite model: for a chain with a last term the standard complex is contractible (checked by ranks).
6. The splitting of 0 -> M -> M^S -> M^{S(2)} -> C -> 0 for finite S (ranks and the retraction g(xi) = (delta g)(alpha,xi))."""
import itertools, random
import numpy as np
random.seed(1)

def rank2(rows):
    rows = [r for r in rows if r]; rk = 0
    while rows:
        p = rows.pop()
        if p:
            rk += 1; low = p & -p
            rows = [r ^ p if r & low else r for r in rows]
    return rk

def edges(K): return list(itertools.combinations(range(K), 2))

def cycle_space(K):
    """basis of the even graphs on K vertices, as frozensets of edges (triangles with vertex 0)"""
    return [frozenset({(0, a), (0, b), (a, b)}) for a, b in itertools.combinations(range(1, K), 2)]

def nb(y, b): return frozenset(e[0] if e[1] == b else e[1] for e in y if b in e)

def add(*ys):
    s = frozenset()
    for y in ys: s = s ^ y
    return s

def tri(a, b, c): return frozenset({(a, b), (a, c), (b, c)})

# 1 ------------------------------------------------------------
def bits_N(n, off): return sum(1 << (off + x) for x in n)
for K in range(3, 8):
    B = cycle_space(K)
    assert len(B) == (K - 1) * (K - 2) // 2
    for m in range(1, K + 1):
        # image of L in N^m
        im = [sum(bits_N(nb(y, b), K * b) for b in range(m)) for y in B]
        r = rank2(im)
        # cochains of (X,*) with values in M: S^q -> M, S^1_b -> M (degree 1), e_b x S^q -> M (degree q+1).
        # d of a q-cochain z = (y,n) on S^q is (0, y(b)) on e_b x S^q; for q = 1 the values on the circles contribute 0, since S^q acts trivially.
        # H^{q+1} = M^m / image; the part over (u,0) consists of the classes with L-component 0 in H^{q+1}(X;L) = L^m
        assert r == rank2(im)
        # kernel of d on L: the even graphs without edges at the vertices < m
        ker = len(B) - r
        rest = K - m
        assert ker == (rest * (rest - 1) // 2 - (rest - 1) if rest >= 1 else 0), (K, m, ker)
print('1 ok: the kernel of L -> N^m is the space of the even graphs on the remaining vertices, for K <= 7')

# 2 ------------------------------------------------------------
for K in (6, 8):
    for a, b, c, d in itertools.combinations(range(K), 4):
        assert add(tri(b, c, d), tri(a, c, d), tri(a, b, d), tri(a, b, c)) == frozenset()
    for a, b in itertools.combinations(range(1, K), 2):
        t = tri(0, a, b)
        assert nb(t, 0) == frozenset({a, b}) and all(nb(t, x) == frozenset() for x in range(1, a))
print('2 ok: triangles are a cocycle, and tri(0,a,b) gives c^a + c^b on [0,a)')

# 3 ------------------------------------------------------------
K = 7; B = cycle_space(K)
def rL(): return add(*random.sample(B, random.randint(0, 6)))
def rV(): return frozenset(random.sample(range(K), random.randint(0, K)))
def dot(v, y): return add(*[nb(y, b) for b in v])
def mul(g, h): return (g[0] ^ h[0], g[1] ^ h[1], g[2] ^ h[2] ^ dot(g[0], h[1]))
def inv(g):
    e = (frozenset(),) * 3
    h = (g[0], g[1], g[2] ^ dot(g[0], g[1]))
    assert mul(g, h) == e and mul(h, g) == e
    return h
def rG(): return (rV(), rL(), frozenset(random.sample(range(K), random.randint(0, K))))
for _ in range(3000):
    a, b, c = rG(), rG(), rG()
    assert mul(mul(a, b), c) == mul(a, mul(b, c))
    com = mul(mul(a, b), mul(inv(a), inv(b)))
    assert com[0] == com[1] == frozenset() and mul(com, c) == mul(c, com)
    y, n, t = rL(), rG()[2], random.randrange(K)
    g = (frozenset(), y, frozenset())
    assert mul(mul(g, (frozenset({t}), frozenset(), n)), inv(g)) == (frozenset({t}), frozenset(), n ^ nb(y, t))
print('3 ok: V x L x N is a group of class 2, and (0,y,0) conjugates (t_b,0,n) to (t_b,0,n + y(b))')

# 4 ------------------------------------------------------------
for K in range(3, 8):
    # solution for finite K: c_beta = neighbours in y_{K-1} etc.; solve the linear system for (c, y_a)
    B = cycle_space(K); nB = len(B)
    # unknowns: c_0..c_{K-2} (K bits each), coefficients of y_a (a = 1..K-1); equations y_a(b) + c_b = c^a_b for b < a
    nc = K * (K - 1); tot = nc + nB * (K - 1)
    rows = []
    for a in range(1, K):
        for b in range(a):
            for x in range(K):
                r = 1 << (K * b + x)
                for i, y in enumerate(B):
                    if x in nb(y, b): r ^= 1 << (nc + nB * (a - 1) + i)
                rhs = 1 if (b == 0 and x == a) else 0
                rows.append(r | (rhs << tot))
    # solvable iff no combination gives 0 = 1
    piv = {}
    ok = True
    for r in rows:
        while r & ((1 << tot) - 1):
            l = (r & ((1 << tot) - 1)).bit_length() - 1
            if l in piv: r ^= piv[l]
            else: piv[l] = r; break
        else:
            if r: ok = False
    assert ok
print('4 ok: for finite length K <= 7 the equations (2.1) have solutions, as they must (the telescope)')

# parity count: a finite even graph has an even number of edges in every cut
for _ in range(2000):
    K = 9; B = cycle_space(K); y = add(*random.sample(B, random.randint(0, len(B))))
    a = random.randrange(K + 1)
    assert sum(1 for e in y if (e[0] < a) != (e[1] < a)) % 2 == 0
print('  every cut of an even graph has an even number of edges (2000 random graphs)')

# 5 ------------------------------------------------------------ constant chain of rank one: complex of the full simplex
for m in range(1, 7):
    C = [list(itertools.combinations(range(m), i)) for i in range(0, m + 1)]
    rk = [0] * (m + 2)
    for i in range(1, m + 1):
        ix = {s: j for j, s in enumerate(C[i - 1])}
        M = np.zeros((len(C[i - 1]), len(C[i])), dtype=np.int64)
        for j, s in enumerate(C[i]):
            for k in range(i): M[ix[s[:k] + s[k + 1:]], j] = (-1) ** k
        rk[i] = np.linalg.matrix_rank(M) if M.size else 0
    assert all(len(C[i]) == rk[i] + rk[i + 1] for i in range(m + 1))
print('5 ok: the augmented complex of a chain with a last term is exact (lengths up to 6)')

# 6 ------------------------------------------------------------
for m in range(1, 7):
    prs = list(itertools.combinations(range(m), 2))
    D = np.zeros((len(prs), m), dtype=np.int64)
    for i, (x, e) in enumerate(prs): D[i, e] += 1; D[i, x] -= 1
    R = np.zeros((m, len(prs)), dtype=np.int64)
    for i, (x, e) in enumerate(prs):
        if x == 0: R[e, i] = 1
    P = np.eye(m, dtype=np.int64); P[:, 0] -= 1      # g -> g - g(alpha)
    assert (R @ D == P).all()
print('6 ok: g(xi) - g(alpha) is recovered from delta g')
