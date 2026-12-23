# Third reader's check (Claude Opus 5.6 (Anthropic) at effort high), 23 December 2026.
# 1. Cohomology of the forms of weight w on the 6-vertex real projective plane and on the
#    boundary of the tetrahedron, over the integers, by Smith normal forms.
# 2. The two binomial identities and the unit statement in the proof of Proposition 3.1.
# 3. The example of Remark 3.5 and the products of Example 6.2.
from itertools import combinations
from math import comb, gcd, factorial

def snf_diag(M):
    A = [r[:] for r in M]
    m = len(A); n = len(A[0]) if m else 0
    out = []; t = 0
    while t < min(m, n):
        piv = None
        for i in range(t, m):
            for j in range(t, n):
                if A[i][j] and (piv is None or abs(A[i][j]) < abs(A[piv[0]][piv[1]])):
                    piv = (i, j)
        if piv is None:
            break
        A[t], A[piv[0]] = A[piv[0]], A[t]
        for r in A:
            r[t], r[piv[1]] = r[piv[1]], r[t]
        done = False
        while not done:
            done = True
            for i in range(t + 1, m):
                if A[i][t]:
                    q = A[i][t] // A[t][t]
                    A[i] = [a - q * b for a, b in zip(A[i], A[t])]
                    if A[i][t]:
                        A[t], A[i] = A[i], A[t]; done = False
            for j in range(t + 1, n):
                if A[t][j]:
                    q = A[t][j] // A[t][t]
                    for r in A:
                        r[j] -= q * r[t]
                    if A[t][j]:
                        for r in A:
                            r[t], r[j] = r[j], r[t]
                        done = False
        out.append(abs(A[t][t])); t += 1
    # elementary divisors up to regrouping: make them a divisor chain
    ch = True
    while ch:
        ch = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                g = gcd(out[i], out[j]); l = out[i] * out[j] // g
                if (g, l) != (out[i], out[j]):
                    out[i], out[j] = g, l; ch = True
    return out

def kernel_basis(M, n):
    # lattice basis of the integral kernel of M acting on Z^n (columns), by column operations
    A = [r[:] for r in M]
    U = [[int(i == j) for j in range(n)] for i in range(n)]
    c = 0
    for i in range(len(A)):
        while True:
            nz = [j for j in range(c, n) if A[i][j]]
            if len(nz) <= 1:
                break
            j0 = min(nz, key=lambda j: abs(A[i][j]))
            for j in nz:
                if j != j0:
                    q = A[i][j] // A[i][j0]
                    for r in A: r[j] -= q * r[j0]
                    for r in U: r[j] -= q * r[j0]
        if nz:
            j0 = nz[0]
            for r in A: r[c], r[j0] = r[j0], r[c]
            for r in U: r[c], r[j0] = r[j0], r[c]
            c += 1
    return [[U[i][j] for i in range(n)] for j in range(c, n)]

def exps(nv, deg):
    if nv == 1:
        yield (deg,); return
    for a in range(deg + 1):
        for r in exps(nv - 1, deg - a):
            yield (a,) + r

def basis(nv, w, q):
    # forms on a simplex with nv vertices: X^[a] dX_I, I inside the vertices 1..nv-1
    if w < q: return []
    return [(e, I) for e in exps(nv, w - q) for I in combinations(range(1, nv), q)]

def wedge(i, I, nv):
    # dX_i ^ dX_I, with dX_0 = - sum of the others
    res = {}
    for j, s in ([(i, 1)] if i else [(j, -1) for j in range(1, nv)]):
        if j in I: continue
        pos = sum(1 for x in I if x < j)
        K = tuple(sorted(I + (j,)))
        res[K] = res.get(K, 0) + s * (-1) ** pos
    return res

def d(e, I, nv):
    res = {}
    for i in range(nv):
        if e[i]:
            f = e[:i] + (e[i] - 1,) + e[i + 1:]
            for K, s in wedge(i, I, nv).items():
                res[(f, K)] = res.get((f, K), 0) + s
    return {k: v for k, v in res.items() if v}

def restrict(e, I, nv, omit):
    # set X_omit = 0 and renumber the vertices
    if e[omit]: return {}
    f = e[:omit] + e[omit + 1:]
    res = {(): 1}
    for i in reversed(I):
        if i == omit: return {}
        j = i - 1 if i > omit else i
        new = {}
        for K, c in res.items():
            for L, s in wedge(j, K, nv - 1).items():
                new[L] = new.get(L, 0) + c * s
        res = new
    return {(f, K): c for K, c in res.items() if c}

def cohomology(tris, w):
    edges = {}
    for t, T in enumerate(tris):
        for o in range(3):
            edges.setdefault(T[:o] + T[o + 1:], []).append((t, o))
    assert all(len(v) == 2 for v in edges.values())
    sec, idx = {}, {}
    for q in range(0, 3):
        B = basis(3, w, q); E = basis(2, w, q)
        ix = {(t, b): k for k, (t, b) in enumerate((t, b) for t in range(len(tris)) for b in B)}
        idx[q] = ix; n = len(ix); rows = []
        for tt in edges.values():
            block = {b: [0] * n for b in E}
            for sign, (t, o) in zip((1, -1), tt):
                for b in B:
                    for r, c in restrict(b[0], b[1], 3, o).items():
                        block[r][ix[(t, b)]] += sign * c
            rows += block.values()
        sec[q] = kernel_basis(rows, n) if n else []
    out = []; prev = None
    dims = [len(sec[q]) for q in range(3)]
    imgs = []
    for q in range(2):
        img = []
        for v in sec[q]:
            r = [0] * len(idx[q + 1])
            for (t, b), k in idx[q].items():
                if v[k]:
                    for b2, c in d(b[0], b[1], 3).items():
                        r[idx[q + 1][(t, b2)]] += v[k] * c
            img.append(r)
        imgs.append(img)
    # kernels are saturated, so torsion of coker(d) in the lattice of sections is the torsion of the
    # elementary divisors of d with respect to a lattice that is itself saturated in the free module
    div = [snf_diag(m) if m and m[0] else [] for m in imgs]
    for q in range(3):
        rk_out = len(div[q]) if q < 2 else 0
        rk_in = len(div[q - 1]) if q else 0
        tors = [x for x in (div[q - 1] if q else []) if x > 1]
        out.append((dims[q] - rk_out - rk_in, tors))
    return out

RP2 = [(0,1,2),(0,2,3),(0,3,4),(0,4,5),(0,1,5),(1,2,4),(2,3,5),(1,3,4),(2,4,5),(1,3,5)]
S2 = list(combinations(range(4), 3))
exp_rp2 = [(1, []), (0, []), (0, [2])]
exp_s2 = [(1, []), (0, []), (1, [])]
ok = True
for name, X, exp in (("RP2", RP2, exp_rp2), ("S2", S2, exp_s2)):
    for w in range(0, 5):
        got = cohomology(X, w)
        want = [exp[i] if i <= w else (0, []) for i in range(3)]
        print(name, "weight", w, "H^0,H^1,H^2 as (rank, torsion):", got, "ok" if got == want else "DIFFERS")
        ok &= got == want

for p in (2, 3, 5):
    for r in range(1, 4):
        N, R = p**r - 1, p**(r + 1) - 1
        for n in range(N + 1):
            ok &= (comb(N, n) - (-1)**n) % p == 0
            ok &= comb(R, N) * comb(N, n) == comb(R, n) * comb(R - n, N - n)
            for m in range(N - n + 1):
                ok &= comb(N, n) * comb(N - n, m) == comb(N, n + m) * comb(n + m, n)
print("identities of Proposition 3.1:", ok)
for p in (2, 3, 5, 7):
    for i in range(1, 5):
        g = 0
        for a in range(1, p**i): g = gcd(g, comb(p**i, a))
        ok &= g == p
print("Remark 3.5, gcd of C(p^i, a), 0 < a < p^i, is p:", ok)
for a in range(1, 30):
    for b in range(1, 30):
        lhs = (a + b) * comb(a + b, a) - a * comb(a + b - 1, b) - b * comb(a + b - 1, a)
        ok &= lhs == 2 * factorial(a + b - 1) // (factorial(a - 1) * factorial(b - 1))
print("Example 6.2, the identity for products:", ok)
print("ALL OK" if ok else "FAILURE")
