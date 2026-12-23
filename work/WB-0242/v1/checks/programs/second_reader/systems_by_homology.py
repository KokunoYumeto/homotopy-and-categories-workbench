"""Second reader's own count of systems S = (M,N,P,s,t,u,v) up to isomorphism, sorted by the homology of the spectrum Y_S
and by d(S).  Only the statements of Theorems 1.1 and 1.4 are used:
   H_0 = M,  H_1 = N/s(M),  H_2 = extension of V = Ker(s)/2M by C = P/im(k_*) with 2z = v(z) mod im(k_*),
   H_3 = Ker(k_*: G -> P),  G = extension of 2-torsion U of M by W = N/2N with 2 l_x = s(x) mod 2N,  k_* = (t, u).
A system is written as (Kr = Ker(k_*) in G,  iota_i in I = G/Kr with o_i c_i = iota_i,  v_j in P/2P),  P = (G + sum Z c_i)/...
Result: for each triple (H0,H1,H2) the number of systems with d(S) <= k, k = 0,1,2,...
To be compared with orbits.c, which counts polyhedra as orbits of attaching maps."""
import itertools, random, sys, time
random.seed(20261223)

GR = {'0': (), '2': (2,), '4': (4,), '2+2': (2, 2)}

def elems(G): return list(itertools.product(*[range(o) for o in G]))
def add(G, x, y): return tuple((a+b) % o for a, b, o in zip(x, y, G))
def mul(k, G, x): return tuple(k*a % o for a, o in zip(x, G))
def zero(G): return tuple(0 for _ in G)
def order(G, x):
    k, y = 1, x
    while any(y): y = add(G, y, x); k += 1
    return k
def two_groups(n):
    """all abelian 2-groups of order n"""
    out = []
    def rec(rest, least, acc):
        if rest == 1: out.append(tuple(acc)); return
        o = least
        while o <= rest:
            rec(rest//o, o, acc+[o]); o *= 2
    rec(n, 2, []); return out
def homs(A, B):
    """homomorphisms A -> B as tuples of images of the generators"""
    return list(itertools.product(*[[y for y in elems(B) if not any(mul(o, B, y))] for o in A]))
def app(A, B, f, x):
    y = zero(B)
    for c, im in zip(x, f): y = add(B, y, mul(c, B, im))
    return y
def auts(A):
    n = len(elems(A))
    return [f for f in homs(A, A) if len({app(A, A, f, x) for x in elems(A)}) == n]
def span(G, gens):
    S = {zero(G)}; todo = list(S)
    while todo:
        x = todo.pop()
        for g in gens:
            y = add(G, x, g)
            if y not in S: S.add(y); todo.append(y)
    return frozenset(S)
def iso_type(orders_and_elements_count):
    pass
def type_of_quotient(G, sub):
    """invariants of G/sub (2-group) from the numbers of elements killed by 2^i"""
    E = elems(G); n = len(sub); res = []; prev = 1; i = 1
    while True:
        c = sum(1 for x in E if mul(2**i, G, x) in sub)//n
        res.append(c)
        if c == prev: break
        prev = c; i += 1
    ranks = []; p = 1
    for c in res:
        q = c//p; ranks.append(q.bit_length()-1); p = c
    out = []
    for i in range(len(ranks)-1):
        out += [2**(i+1)]*(ranks[i]-ranks[i+1])
    return tuple(sorted(out))

class F2Space:
    """quotient A/B of finite groups that is an F_2-vector space: coordinates"""
    def __init__(self, G, big, sub):
        self.G = G; self.sub = sub; self.basis = []; self.co = {}
        for x in sub: self.co[x] = ()
        cur = {x: 0 for x in sub}
        for b in sorted(big):
            if b in cur: continue
            bit = 1 << len(self.basis); self.basis.append(b)
            new = dict(cur)
            for x, c in cur.items(): new[add(G, x, b)] = c | bit
            cur = new
        self.cur = cur; self.dim = len(self.basis)
        assert len(cur) == len(big)
    def __call__(self, x): return self.cur[x]
    def lift(self, c):
        x = zero(self.G)
        for i, b in enumerate(self.basis):
            if c >> i & 1: x = add(self.G, x, b)
        return x

class UF:
    def __init__(self): self.p = {}
    def find(self, x):
        r = x
        while self.p[r] != r: r = self.p[r]
        while self.p[x] != r: self.p[x], x = r, self.p[x]
        return r
    def join(self, x, y):
        a, b = self.find(x), self.find(y)
        if a != b: self.p[a] = b

def subgroups_mask(n, addt):
    """all subgroups of a group of order n (elements 0..n-1, addition table) as bit masks"""
    cyc = set()
    for g in range(n):
        m, x = 1, g
        while x: m |= 1 << x; x = addt[x][g]
        cyc.add(m)
    def join(a, b):
        A = [i for i in range(n) if a >> i & 1]; B = [i for i in range(n) if b >> i & 1]
        m = 0
        for i in A:
            r = addt[i]
            for j in B: m |= 1 << r[j]
        return m
    subs = {1}; todo = [1]
    while todo:
        s = todo.pop()
        for c in cyc:
            if c & ~s:
                j = join(s, c)
                if j not in subs: subs.add(j); todo.append(j)
    return subs

def count(M, H1, H2, report=None):
    """dict d -> number of isomorphism classes of systems with this homology and d(S) = d"""
    res = {}
    EM = elems(M); U = [x for x in EM if not any(mul(2, M, x))]; dM = frozenset(mul(2, M, x) for x in EM)
    Us = F2Space(M, U, frozenset([zero(M)])); Mbar = F2Space(M, EM, dM)
    autM = auts(M); h1 = 1
    for o in H1: h1 *= o
    h2 = 1
    for o in H2: h2 *= o
    for r in range(Mbar.dim+1):
        for N in two_groups(h1*2**r):
            EN = elems(N); TN = [y for y in EN if not any(mul(2, N, y))]
            autN = auts(N)
            # s: images of the basis of M/2M
            S = [im for im in itertools.product(TN, repeat=Mbar.dim)]
            def sval(im, x):
                c = Mbar(x); y = zero(N)
                for i in range(Mbar.dim):
                    if c >> i & 1: y = add(N, y, im[i])
                return y
            good = []
            for im in S:
                img = span(N, im)
                if len(img) == 2**r and type_of_quotient(N, img) == H1: good.append(im)
            seen = set()
            for s in good:
                if s in seen: continue
                stab = []
                for m in autM:
                    minv_b = [app(M, M, m, Mbar.basis[i]) for i in range(Mbar.dim)]
                    for n in autN:
                        # new s' with s'(m b_i) = n s(b_i)
                        tab = {}
                        for c in range(2**Mbar.dim):
                            x = Mbar.lift(c); tab[Mbar(app(M, M, m, x))] = app(N, N, n, sval(s, x))
                        s2 = tuple(tab[1 << i] for i in range(Mbar.dim))
                        seen.add(s2)
                        if s2 == s: stab.append((m, n))
                for d, c in classes(M, N, s, sval, Us, Mbar, stab, H2, h2).items(): res[d] = res.get(d, 0)+c
    return res

def classes(M, N, s, sval, Us, Mbar, stab, H2, h2):
    EM = elems(M); EN = elems(N); dN = frozenset(mul(2, N, y) for y in EN); Wn = F2Space(N, EN, dN)
    w, m_ = Wn.dim, Us.dim
    ker = [x for x in EM if not any(sval(s, x))]; dM = frozenset(mul(2, M, x) for x in EM)
    V = F2Space(M, ker, dM)
    # in the cases treated here v(2y) = t(s(y)) needs no reference point: V = 0, or s = 0, or 2M = 0
    assert V.dim == 0 or len(dM) == 1 or all(not any(sval(s, x)) for x in EM)
    delta = [Wn(sval(s, Us.basis[j])) for j in range(m_)]
    def dl(c):
        z = 0
        for j in range(m_):
            if c >> j & 1: z ^= delta[j]
        return z
    # G: elements (a in W, b in U) as numbers a + 2^w b, l_b = sum of l_j in a fixed order; carry from 2 l_j = delta_j
    nW, nU = 1 << w, 1 << m_; nG = nW*nU
    def gadd(x, y):
        a, b, a2, b2 = x % nW, x >> w, y % nW, y >> w
        return (a ^ a2 ^ dl(b & b2)) | ((b ^ b2) << w)
    addt = [[gadd(x, y) for y in range(nG)] for x in range(nG)]
    def times2(x): return addt[x][x]
    neg = [next(y for y in range(nG) if addt[x][y] == 0) for x in range(nG)]
    twoG = 0
    for x in range(nG): twoG |= 1 << times2(x)
    def members(mask): return [i for i in range(nG) if mask >> i & 1]
    def joinm(a, b):
        A, B = members(a), members(b); m = 0
        for i in A:
            for j in B: m |= 1 << addt[i][j]
        return m
    def cyc(g):
        m, x = 1, g
        while x: m |= 1 << x; x = addt[x][g]
        return m
    subs = subgroups_mask(nG, addt)
    cache = {}
    def cosetmin(mask):
        if mask not in cache:
            mm = members(mask); rep = [None]*nG
            for x in range(nG):
                if rep[x] is None:
                    for k in mm: rep[addt[x][k]] = x
            cache[mask] = rep
        return cache[mask]
    # automorphisms of G and V from the stabilizer of s, and the shifts l_j -> l_j + w_i
    ops = []
    st = stab if len(stab) <= 40 else random.sample(stab, 40)
    done = set()
    for m, n in st:
        aw = [Wn(app(N, N, n, Wn.basis[i])) for i in range(w)]
        au = [Us(app(M, M, m, Us.basis[j])) for j in range(m_)]
        img = [None]*nG
        for x in range(nG):
            z = 0
            for i in range(w):
                if x >> i & 1: z = addt[z][aw[i]]
            for j in range(m_):
                if x >> (w+j) & 1: z = addt[z][au[j] << w]
            img[x] = z
        # is it a homomorphism?  (l_b is a sum of l_j, so l_{b} -> l_{m b} up to W; both are lifts of the same element)
        assert all(img[addt[x][y]] == addt[img[x]][img[y]] for x in range(nG) for y in range(nG))
        av = [V(app(M, M, m, V.basis[j])) for j in range(V.dim)]
        key = (tuple(img), tuple(av))
        if key not in done: done.add(key); ops.append(key)
    idV = tuple(1 << j for j in range(V.dim))
    for j in range(m_):
        for i in range(w):
            img = [None]*nG
            for x in range(nG): img[x] = addt[x][1 << i] if x >> (w+j) & 1 else x
            assert all(img[addt[x][y]] == addt[img[x]][img[y]] for x in range(nG) for y in range(nG))
            ops.append((tuple(img), idV))
    total = {}
    vd = V.dim
    if h2 % (1 << vd): return total
    for C in two_groups(h2 >> vd):
        r = len(C)
        uf = UF()
        def canon(Kr, iota, v):
            iota = tuple(cosetmin(Kr)[x] for x in iota)      # exact element of I = G/Kr: c_i is pinned by v, so not modulo o_i I
            q = joinm(Kr, twoG)
            for x in iota: q = joinm(q, cyc(x))
            rep = cosetmin(q)
            return (Kr, iota, tuple((rep[g], e) for g, e in v))
        okG = {}
        for o in set(C):
            m = 0
            for x in range(nG):
                y = 0
                for _ in range(o): y = addt[y][x]
                m |= 1 << y
            okG[o] = m
        def typeE(v):
            # E = <c_i, z_j | o_i c_i = 0, 2 z_j = sum e_ji c_i>
            big = tuple(C)+tuple(2*max(C, default=1) for _ in range(vd))
            sub = []
            rel = []
            for j in range(vd):
                e = v[j][1]; x = [0]*(r+vd); x[r+j] = 2 % big[r+j]
                for i in range(r):
                    if e >> i & 1: x[i] = (-1) % C[i]
                rel.append(tuple(x))
            return type_of_quotient(big, span(big, rel)) if big else ()
        states = {}
        etypes = {}
        for ev in itertools.product(range(1 << r), repeat=vd):
            etypes[ev] = typeE([(0, e) for e in ev])
        for Kr in subs:
            Is = [sorted(set(cosetmin(Kr))) for o in C]
            for iota in itertools.product(*Is):
                q = joinm(Kr, twoG)
                for x in iota: q = joinm(q, cyc(x))
                reps = sorted(set(cosetmin(q)))
                for ev in etypes:
                    if etypes[ev] != H2: continue
                    for gs in itertools.product(reps, repeat=vd):
                        st_ = (Kr, iota, tuple(zip(gs, ev))); uf.p[st_] = st_
        cops = []
        for st_ in list(uf.p):
            Kr, iota, v = st_
            for img, av in ops:
                K2 = 0
                for x in members(Kr): K2 |= 1 << img[x]
                i2 = tuple(img[x] for x in iota)
                # v'(m z) = p v(z): solve for the values on the basis
                if vd:
                    tab = {}
                    for c in range(1, 1 << vd):
                        cc = 0; gg = 0; ee = 0
                        for j in range(vd):
                            if c >> j & 1: cc ^= av[j]; gg = addt[gg][img[v[j][0]]]; ee ^= v[j][1]
                        tab[cc] = (gg, ee)
                    v2 = tuple(tab[1 << j] for j in range(vd))
                else: v2 = ()
                uf.join(st_, canon(K2, i2, v2))
            for i in range(r):
                for y in [1 << b for b in range(w+m_)]:
                    oy = 0
                    for _ in range(C[i]): oy = addt[oy][y]
                    i2 = list(iota); i2[i] = addt[iota[i]][oy]
                    v2 = tuple((addt[g][neg[y]] if e >> i & 1 else g, e) for g, e in v)
                    uf.join(st_, canon(Kr, i2, v2))
                i2 = list(iota); i2[i] = neg[iota[i]]
                uf.join(st_, canon(Kr, i2, v))
            if r == 2:
                assert C == (2, 2)
                for (p, q) in ((0, 1), (1, 0)):       # c_p' = c_p + c_q
                    i2 = list(iota); i2[p] = addt[iota[p]][iota[q]]
                    v2 = tuple((g, e ^ ((e >> p & 1) << q)) for g, e in v)
                    uf.join(st_, canon(Kr, i2, v2))
        for st_ in uf.p:
            if uf.find(st_) == st_:
                Kr = st_[0]; mem = members(Kr); t2 = {times2(x) for x in mem}
                d = (len(mem)//len(t2)).bit_length()-1
                # the same number from formula (1.3): Ker(t), Ker(u), sbar(Ker(u))
                kt = [x for x in mem if x < nW]; ku = {x >> w for x in mem}; sb = {dl(b) for b in ku}
                d2 = (len(kt).bit_length()-1)+(len(ku).bit_length()-1)-(len(sb).bit_length()-1)
                assert d == d2
                total[d] = total.get(d, 0)+1
    return total

if __name__ == '__main__':
    t0 = time.time()
    names = list(GR)
    only = sys.argv[1:] or names
    for A in only:
        for B in names:
            for C in names:
                r = count(GR[A], GR[B], GR[C]); top = max(r, default=0)
                acc, line = 0, []
                for k in range(0, 9):
                    acc += r.get(k, 0); line.append(str(acc))
                print(A, B, C, ' '.join(line), flush=True)
    print('seconds', round(time.time()-t0))
