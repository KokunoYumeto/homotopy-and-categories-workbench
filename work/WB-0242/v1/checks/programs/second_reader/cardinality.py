"""Second reader's check (B): homotopy cardinality of the space of all spectra with homotopy groups M, N, P in degrees 0, 1, 2.

Direct side: choose the first k-invariant (components of Map(HM, Sigma^2 HN)), then the second (Map(Y_1, Sigma^3 HP)).  Only the
orders of cohomology groups enter, and these come from H_*(Y_1; Z) by universal coefficients:
   H_0 = M, H_1 = N/s(M), H_2 = Ker(s)/2M, H_3 = G (extension of the 2-torsion of M by N/2N, 2 l_x = s(x)).
   |H^i(Y_1;P)| for i = 0..3, and for one s the factor |Hom(M,N)|/|Ext(M,N)|.
Side of the paper: Theorem 1.1 (number of the (u,v) for given (s,t)) and Theorem 1.3 (orders of K, pi_1 and pi_2 of Fun(D,D)):
   sum over t of  #{(u,v)} |Ext(M,P)| #{(m',n') : n's = tm'} / ( |K| |Hom(M,P)| ).
Both sides are divided by |Aut M||Aut N||Aut P|.  The identity is tested for every s separately."""
import itertools, sys, time
from fractions import Fraction
from math import gcd

def two_groups_upto(n):
    out = [()]
    def rec(size, least, acc):
        o = least
        while size*o <= n:
            out.append(tuple(acc+[o])); rec(size*o, o, acc+[o]); o *= 2
    rec(1, 2, []); return out
def elems(G): return list(itertools.product(*[range(o) for o in G]))
def add(G, x, y): return tuple((a+b) % o for a, b, o in zip(x, y, G))
def mul(k, G, x): return tuple(k*a % o for a, o in zip(x, G))
def hom_order(A, B):
    r = 1
    for a in A:
        for b in B: r *= gcd(a, b)
    return r                       # = |Hom(A,B)| = |Ext(A,B)| for finite groups
def span(G, gens):
    S = {tuple(0 for _ in G)}; todo = list(S)
    while todo:
        x = todo.pop()
        for g in gens:
            y = add(G, x, g)
            if y not in S: S.add(y); todo.append(y)
    return S
def rank2(n): return n.bit_length()-1

def check(M, N, P):
    EM, EN, EP = elems(M), elems(N), elems(P)
    TM = [x for x in EM if not any(mul(2, M, x))]; TN = [x for x in EN if not any(mul(2, N, x))]; TP = [x for x in EP if not any(mul(2, P, x))]
    dN = {mul(2, N, x) for x in EN}; dP = {mul(2, P, x) for x in EP}
    p2 = len(EP)//len(dP)          # |P/2P|
    n2 = len(EN)//len(dN)
    homMN2 = 2**(len(M)*len(N))    # Hom(M/2M, N) has order 2^(rank M rank N)
    bad = 0; cases = 0
    val = lambda f, x, H: (lambda y: y)(tuple(sum((c % 2)*im[i] for c, im in zip(x, f)) % H[i] for i in range(len(H)))) if f else tuple(0 for _ in H)
    for s in itertools.product(TN, repeat=len(M)):
        sv = {x: val(s, x, N) for x in EM}
        img = set(sv.values()); ker = [x for x in EM if not any(sv[x])]
        kerdim = rank2(len(ker)*len(TM)//len(EM))          # dim Ker(s)/2M ; |2M| = |M|/|2-torsion|
        # H_1 = N/s(M): |Hom(H_1,P)| = |Ext(H_1,P)| counted directly
        homN_P = list(itertools.product(*[[p for p in EP if not any(mul(o, P, p))] for o in N]))
        vN = lambda f, y: tuple(sum(c*im[i] for c, im in zip(y, f)) % P[i] for i in range(len(P)))
        h1P = sum(1 for f in homN_P if all(not any(vN(f, y)) for y in img))
        # G = H_3(Y_1): |Hom(G,P)| = number of (t, u~) with 2 u~(x) = t(s(x))
        cntG = 0; rhs = Fraction(0)
        basisU = []
        S0 = span(M, [])
        for x in TM:
            if x not in S0: basisU.append(x); S0 = span(M, basisU)
        # t in Hom(N/2N, P)
        for t in itertools.product(TP, repeat=len(N)):
            tv = lambda y: tuple(sum((c % 2)*im[i] for c, im in zip(y, t)) % P[i] for i in range(len(P)))
            lifts = 1
            for x in basisU:
                target = tv(sv[x]); lifts *= sum(1 for p in EP if mul(2, P, p) == target)
            cntG += lifts
            if lifts == 0: continue
            tN = {tv(y) for y in EN}
            # Theorem 1.1 (d): number of the pairs (u,v)
            uv = (len(TP)//len(tN))**len(basisU) * p2**kerdim
            assert uv == lifts//len(tN)**len(basisU) * p2**kerdim
            # Theorem 1.3 (a): pairs (m',n') with n's = tm'
            homM_N = itertools.product(*[[y for y in EN if not any(mul(o, N, y))] for o in M])
            byt = {}
            for f in homM_N:
                key = tuple(tv(y) for y in f); byt[key] = byt.get(key, 0)+1
            R = 0
            for g in homN_P: R += byt.get(tuple(vN(g, y) for y in s), 0)
            # Theorem 1.3 (b), with D' = D
            # K/K_1: b in Ext(N,P) with s(x)^* b = 0: b -> (y^*b) in Hom(2-torsion of N, P/2P) is onto, kernel of order |Ext(N,P)|/p2^dim
            nT = rank2(len(TN)); K_K1 = Fraction(hom_order(N, P), p2**nT) * p2**(nT-rank2(len(img)))
            # K_1/K_2: a in Ext(M,N) with t(x^*a) = 0: Ext(M,N) -> Hom(2-torsion of M, N/2N) is onto
            kt = n2//len(tN); mU = len(basisU)
            K1_K2 = Fraction(hom_order(M, N), n2**mU) * kt**mU
            # K_2 = Hom(M/2M,P) / (t Hom(M,N) + Hom(N,P) s), computed as a set of value tables
            gens = set(byt) | {tuple(vN(g, y) for y in s) for g in homN_P}
            big = tuple(P)*len(M); flat = [tuple(z for y in key for z in y) for key in gens]
            K2 = Fraction(len(TP)**len(M), len(span(big, flat))) if big else Fraction(1)
            K = K_K1*K1_K2*K2
            assert K.denominator == 1
            rhs += Fraction(uv*hom_order(M, P)*R, 1)/(K*hom_order(M, P))
        H0 = hom_order(M, P); H1 = hom_order(M, P)*h1P; H2 = h1P*p2**0*len(TP)**kerdim; H3 = p2**kerdim*cntG
        lhs = Fraction(hom_order(M, N), hom_order(M, N)) * Fraction(H3*H1, H2*H0)
        cases += 1
        if lhs != rhs: bad += 1
    return cases, bad

if __name__ == '__main__':
    t0 = time.time(); lim = int(sys.argv[1]); tot = [0, 0, 0]
    gs = two_groups_upto(lim)
    for M in gs:
        for N in gs:
            for P in gs:
                size = 1
                for g in (M, N, P):
                    for o in g: size *= o
                if size > int(sys.argv[2]): continue
                c, b = check(M, N, P); tot[0] += 1; tot[1] += c; tot[2] += b
                if b: print('DIFFERENT', M, N, P, b, 'of', c)
    print('triples', tot[0], 'values of s', tot[1], 'different', tot[2], 'seconds', round(time.time()-t0))
