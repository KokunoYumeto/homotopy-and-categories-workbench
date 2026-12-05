r"""Checks of the embedding functor of Corollary 1.5 (case (a)) and of the functor of case (c), on small categories given by tables
(Claude Opus 5.5 at effort max, fork 2 = session 78d702d1, 1 December 2026). Everything is enumerated or done with exact integers.

For a small category A and an object b the functor I of the paper is (IX)(b) = sum over (S, G) of X(G(1_b)), S a nonempty cosieve of A/b and
G : S -> A a functor. Checked:
 1  the functors A/b -> D_a (D_a = A/a with a new initial object *), enumerated without using cosieves, are * and the triples (S, G, p) with p
    in A(G(1_b), a), each exactly once, and restriction along g : b' -> b is the rule of the paper;
 2  I is a functor of b: (g g')^* = g'^* g^* on the summands, identities go to identities, for every composable pair;
 3  alpha_X : X -> IX is natural (the summand S = A/b, G forgetful, goes to the same summand by the restriction of X);
 4  I(k[h_a]) = k[i_A^*(D_a)]/k[*] with the same restriction maps;
 5  the restriction rule fails to be a functor when cosieves are replaced by sieves (mutation test);
 6  case (c): alpha_X(x)_a(f) = x f is natural and injective, on presheaves k[h_c] and on random presheaves k[Y].
usage: python -I -B fork2_embedding_check.py"""
import itertools
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261201)
N = [0]


def ok(name, cond, extra=""):
    N[0] += 1
    print("%3d %s  %s%s" % (N[0], "ok" if cond else "FAILED", name, ("  [" + extra + "]") if extra else ""))
    if not cond:
        raise SystemExit("FAILED: " + name)


class Cat:
    """objects obs; arrows are hashable; src, tgt, identity, comp(g, f) = g after f"""

    def __init__(self, obs, arrows, src, tgt, idt, comp):
        self.obs, self.arrows, self.src, self.tgt, self.id, self.comp = obs, arrows, src, tgt, idt, comp
        self.hom = {(a, b): [f for f in arrows if src[f] == a and tgt[f] == b] for a in obs for b in obs}
        for f in arrows:
            assert comp(f, idt[src[f]]) == f and comp(idt[tgt[f]], f) == f
        for f in arrows:
            for g in arrows:
                if tgt[f] == src[g]:
                    for h in arrows:
                        if tgt[g] == src[h]:
                            assert comp(h, comp(g, f)) == comp(comp(h, g), f)


def delta(nmax):
    obs = list(range(nmax + 1))
    arrows, src, tgt = [], {}, {}
    for m in obs:
        for n in obs:
            for v in itertools.combinations_with_replacement(range(n + 1), m + 1):
                f = (m, n, v)
                arrows.append(f)
                src[f], tgt[f] = m, n
    return Cat(obs, arrows, src, tgt, {m: (m, m, tuple(range(m + 1))) for m in obs}, lambda g, f: (f[0], g[1], tuple(g[2][x] for x in f[2])))


def semidelta(nmax):
    C = delta(nmax)
    arr = [f for f in C.arrows if len(set(f[2])) == len(f[2])]
    return Cat(C.obs, arr, {f: f[0] for f in arr}, {f: f[1] for f in arr}, C.id, C.comp)


def poset(n, le):
    arr = [(i, j) for i in range(n) for j in range(n) if le(i, j)]
    return Cat(list(range(n)), arr, {f: f[0] for f in arr}, {f: f[1] for f in arr}, {i: (i, i) for i in range(n)}, lambda g, f: (f[0], g[1]))


def monoid(elts, mul, one):
    return Cat(["*"], list(elts), {f: "*" for f in elts}, {f: "*" for f in elts}, {"*": one}, mul)


def parallel():
    arr = ["1a", "1b", "u", "v"]
    s = {"1a": "a", "1b": "b", "u": "a", "v": "a"}
    t = {"1a": "a", "1b": "b", "u": "b", "v": "b"}
    return Cat(["a", "b"], arr, s, t, {"a": "1a", "b": "1b"}, lambda g, f: g if f in ("1a", "1b") else f)


def reflexive_globes_1():
    # objects D0, D1; sigma, tau : D0 -> D1; iota : D1 -> D0; iota sigma = iota tau = 1
    return delta(1)


CATS = [("Delta on [0], [1]", delta(1)), ("injections between [0], [1]", semidelta(1)), ("injections between [0], [1], [2]", semidelta(2)),
        ("chain 0<1<2", poset(3, lambda i, j: i <= j)), ("two arrows into one object", poset(3, lambda i, j: i == j or j == 2)),
        ("one object below two", poset(3, lambda i, j: i == j or i == 0)), ("parallel pair", parallel()),
        ("monoid {1, e0, e1}, left zeros", monoid(["1", "e0", "e1"], lambda g, f: f if g == "1" else g, "1")),
        ("monoid {1, r0, r1}, right zeros", monoid(["1", "r0", "r1"], lambda g, f: g if f == "1" else f, "1")),
        ("group of order two", monoid([0, 1], lambda g, f: (g + f) % 2, 0)), ("group of order three", monoid([0, 1, 2], lambda g, f: (g + f) % 3, 0)),
        ("monoid {1, 0}", monoid([1, 0], lambda g, f: g * f, 1))]


def slice_objects(A, b):
    return [x for x in A.arrows if A.tgt[x] == b]


def slice_arrows(A, objs):
    """arrows (x, u, y) of A/b with y u = x, between the given objects"""
    out = []
    for y in objs:
        for u in A.arrows:
            if A.tgt[u] == A.src[y]:
                x = A.comp(y, u)
                if x in objs:
                    out.append((x, u, y))
    return out


def functors(objs, arrs, A, targets, tarrows, ident):
    """all functors from the finite category (objs, arrs = triples (x, u, y), composition by composing the u) to a finite category with objects
    `targets`, hom lists tarrows[(p, q)], identities ident[p], composition tcomp; arrows of the target are triples (p, w, q) composed by w"""
    tcomp = ident["comp"]
    nonid = [t for t in arrs if not (t[0] == t[2] and t[1] == A.id[A.src[t[0]]])]
    res = []
    order = list(objs)

    def rec(i, o):
        if i < len(order):
            for p in targets:
                o[order[i]] = p
                good = True
                for (x, u, y) in nonid:
                    if x in o and y in o and not tarrows.get((o[x], o[y])):
                        good = False
                        break
                if good:
                    rec(i + 1, o)
                del o[order[i]]
            return
        # arrows
        val = {}
        for x in objs:
            val[(x, A.id[A.src[x]], x)] = ident[o[x]]

        def rec2(j):
            if j == len(nonid):
                res.append((dict(o), dict(val)))
                return
            x, u, y = nonid[j]
            for w in tarrows[(o[x], o[y])]:
                val[(x, u, y)] = w
                good = True
                # all composites of assigned arrows through this one
                for (x2, u2, y2) in list(val):
                    if y2 == x:
                        c = (x2, A.comp(u, u2), y)
                        if c in val and val[c] != tcomp(val[(x, u, y)], val[(x2, u2, y2)]):
                            good = False
                            break
                    if y == x2:
                        c = (x, A.comp(u2, u), y2)
                        if c in val and val[c] != tcomp(val[(x2, u2, y2)], val[(x, u, y)]):
                            good = False
                            break
                if good:
                    rec2(j + 1)
                del val[(x, u, y)]

        rec2(0)

    rec(0, {})
    # final check of functoriality
    out = []
    for o, v in res:
        good = True
        for (x, u, y) in arrs:
            for (y2, u2, z) in arrs:
                if y2 == y and v[(x, A.comp(u2, u), z)] != tcomp(v[(y, u2, z)], v[(x, u, y)]):
                    good = False
        if good:
            out.append((o, v))
    return out


def key(o, v):
    return (tuple(sorted((repr(x), repr(p)) for x, p in o.items())), tuple(sorted((repr(t), repr(w)) for t, w in v.items())))


def cosieves(A, b, up=True):
    objs = slice_objects(A, b)
    arrs = slice_arrows(A, objs)
    out = []
    for r in range(1, len(objs) + 1):
        for S in itertools.combinations(objs, r):
            T = set(S)
            if up and all(y in T for (x, u, y) in arrs if x in T):
                out.append(S)
            if not up and all(x in T for (x, u, y) in arrs if y in T) and A.id[b] in T:
                out.append(S)
    return out


def pairs(A, b, up=True):
    """the pairs (S, G): G = (object map, arrow map)"""
    res = []
    ident = {a: A.id[a] for a in A.obs}
    ident["comp"] = A.comp
    for S in cosieves(A, b, up):
        arrs = slice_arrows(A, list(S))
        for o, v in functors(list(S), arrs, A, A.obs, A.hom, ident):
            res.append((S, o, v))
    return res


def pkey(S, o, v):
    return (tuple(sorted(map(repr, S))),) + key(o, v)


def restrict_pair(A, P, g):
    """the pair (S', G') for g : b' -> b, and the arrow G(g) -> G(1_b); None if g is not in S"""
    S, o, v = P
    b = A.tgt[g]
    b1 = A.src[g]
    if g not in S:
        return None
    S1 = [x for x in slice_objects(A, b1) if A.comp(g, x) in S]
    o1 = {x: o[A.comp(g, x)] for x in S1}
    v1 = {(x, u, y): v[(A.comp(g, x), u, A.comp(g, y))] for (x, u, y) in slice_arrows(A, S1)}
    return (tuple(S1), o1, v1), v[(g, g, A.id[b])]


def run(name, A):
    P = {b: pairs(A, b) for b in A.obs}
    IDX = {b: {pkey(*p): i for i, p in enumerate(P[b])} for b in A.obs}
    assert all(len(IDX[b]) == len(P[b]) for b in A.obs)
    # 1: functors A/b -> D_a
    total = 0
    for a in A.obs:
        aobs = slice_objects(A, a)
        targets = ["*"] + aobs
        tarr = {}
        for p in aobs:
            for q in aobs:
                tarr[(p, q)] = [w for w in A.hom[(A.src[p], A.src[q])] if A.comp(q, w) == p]
            tarr[("*", p)] = ["init"]
            tarr[(p, "*")] = []
        tarr[("*", "*")] = ["init"]
        ident = {p: A.id[A.src[p]] for p in aobs}
        ident["*"] = "init"
        ident["comp"] = lambda w2, w1: "init" if w1 == "init" else A.comp(w2, w1)
        FUN = {}
        for b in A.obs:
            objs = slice_objects(A, b)
            arrs = slice_arrows(A, objs)
            L = functors(objs, arrs, A, targets, tarr, ident)
            total += len(L)
            FUN[b] = L
            want = 1 + sum(len(A.hom[(o[A.id[b]], a)]) for (S, o, v) in P[b])
            assert len(L) == want, (name, a, b, len(L), want)
            # the bijection
            seen = set()
            for o, v in L:
                S = tuple(x for x in objs if o[x] != "*")
                if not S:
                    seen.add("*")
                    continue
                G = {x: A.src[o[x]] for x in S}
                Gv = {t: v[t] for t in slice_arrows(A, list(S))}
                p = o[A.id[b]]
                # the cocone is determined by p
                for x in S:
                    assert o[x] == A.comp(p, Gv[(x, x, A.id[b])])
                seen.add((IDX[b][pkey(S, G, Gv)], p))
            assert len(seen) == len(L)
        # restriction along g, compared with the rule, = item 4 as well
        for g in A.arrows:
            b, b1 = A.tgt[g], A.src[g]
            for o, v in FUN[b]:
                objs1 = slice_objects(A, b1)
                o1 = {x: o[A.comp(g, x)] for x in objs1}
                S1 = tuple(x for x in objs1 if o1[x] != "*")
                S = tuple(x for x in slice_objects(A, b) if o[x] != "*")
                if not S:
                    assert not S1
                    continue
                G = {x: A.src[o[x]] for x in S}
                Gv = {t: v[t] for t in slice_arrows(A, list(S))}
                r = restrict_pair(A, (S, G, Gv), g)
                if r is None:
                    assert not S1
                    continue
                (T, Go, Gvv), arrow = r
                assert set(T) == set(S1)
                assert pkey(*r[0]) in IDX[b1]
                # p' = p after the arrow G(g) -> G(1_b)
                assert o1[A.id[b1]] == A.comp(o[A.id[b]], arrow)
                for x in T:
                    assert A.src[o1[x]] == Go[x]
    # 2: functoriality on summands
    comps = 0
    for g in A.arrows:
        for g1 in A.arrows:
            if A.tgt[g1] != A.src[g]:
                continue
            gg = A.comp(g, g1)
            for p in P[A.tgt[g]]:
                r = restrict_pair(A, p, g)
                d = restrict_pair(A, p, gg)
                if r is None:
                    assert d is None
                else:
                    r2 = restrict_pair(A, r[0], g1)
                    assert (r2 is None) == (d is None)
                    if d is not None:
                        assert pkey(*r2[0]) == pkey(*d[0])
                        assert A.comp(r[1], r2[1]) == d[1]
                comps += 1
    for b in A.obs:
        for p in P[b]:
            r = restrict_pair(A, p, A.id[b])
            assert pkey(*r[0]) == pkey(*p) and r[1] == A.id[p[1][A.id[b]]]
    # 3: naturality of alpha
    for g in A.arrows:
        b, b1 = A.tgt[g], A.src[g]

        def forget(c):
            ob = slice_objects(A, c)
            return tuple(ob), {x: A.src[x] for x in ob}, {t: t[1] for t in slice_arrows(A, ob)}

        assert pkey(*forget(b)) in IDX[b]
        r = restrict_pair(A, forget(b), g)
        assert pkey(*r[0]) == pkey(*forget(b1)) and r[1] == g
    return {b: len(P[b]) for b in A.obs}, total, comps


for name, A in CATS:
    n, total, comps = run(name, A)
    ok(name + ": functors A/b -> D_a, restriction, functoriality of I, alpha", True, "summands %s; %d functors into the D_a; %d composable cases" % (list(n.values()), total, comps))

# 5: mutation: sieves containing 1_b (that is, all of A/b only) or arbitrary subsets do not work; here: replace cosieves by the subsets that are not upward closed
bad = 0
for name, A in CATS[:4]:
    for b in A.obs:
        objs = slice_objects(A, b)
        arrs = slice_arrows(A, objs)
        for r in range(1, len(objs) + 1):
            for S in itertools.combinations(objs, r):
                T = set(S)
                if A.id[b] in T and not all(y in T for (x, u, y) in arrs if x in T):
                    for g in A.arrows:
                        if A.tgt[g] != b:
                            continue
                        for g1 in A.arrows:
                            if A.tgt[g1] == A.src[g] and A.comp(g, g1) in T and g not in T:
                                bad += 1
ok("mutation: for subsets that are not cosieves the restriction rule is not a functor", bad > 0, "%d failing pairs" % bad)

# 6: case (c)
for name, A in CATS:
    # a presheaf of sets Y: disjoint union of representables modulo a random identification closed under restriction
    for trial in range(6):
        gens = [random.choice(A.obs) for _ in range(random.randint(1, 3))]
        el = {b: [(i, f) for i, c in enumerate(gens) for f in A.hom[(b, c)]] for b in A.obs}
        parent = {(b, e): (b, e) for b in A.obs for e in el[b]}

        def find(z):
            while parent[z] != z:
                z = parent[z]
            return z

        def union(z, w):
            z, w = find(z), find(w)
            if z != w:
                parent[z] = w
                # close under restriction
                b = z[0]
                for g in A.arrows:
                    if A.tgt[g] == b:
                        b1 = A.src[g]
                        union((b1, (z[1][0], A.comp(z[1][1], g))), (b1, (w[1][0], A.comp(w[1][1], g))))

        for _ in range(trial):
            b = random.choice(A.obs)
            if len(el[b]) >= 2:
                e1, e2 = random.sample(el[b], 2)
                union((b, e1), (b, e2))
        cls = {b: sorted({find((b, e)) for e in el[b]}, key=repr) for b in A.obs}

        def res(z, g):
            return find((A.src[g], (z[1][0], A.comp(z[1][1], g))))

        # restriction is well defined
        for b in A.obs:
            for e in el[b]:
                for g in A.arrows:
                    if A.tgt[g] == b:
                        assert find((A.src[g], (e[0], A.comp(e[1], g)))) == res(find((b, e)), g)

        def alpha(z):
            b = z[0]
            return tuple((a, f, res(z, f)) for a in A.obs for f in A.hom[(a, b)])

        for b in A.obs:
            assert len({alpha(z) for z in cls[b]}) == len(cls[b])
            for z in cls[b]:
                for g in A.arrows:
                    if A.tgt[g] == b:
                        b1 = A.src[g]
                        lhs = {(a, f): y for a, f, y in alpha(res(z, g))}
                        rhs = {(a, f): dict(((aa, ff), y) for aa, ff, y in alpha(z))[(a, A.comp(g, f))] for a in A.obs for f in A.hom[(a, b1)]}
                        assert lhs == rhs
ok("case (c): alpha_X(x)_a(f) = x f is natural and injective on bases", True, "%d categories, 6 presheaves each" % len(CATS))
print("\n%d checks, all pass" % N[0])
