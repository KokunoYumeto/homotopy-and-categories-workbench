"""Finite check for Section 8, written by the second reader.

All categories with two non-isomorphic objects a, b and small hom sets are listed up to isomorphism of the data
(not reduced further), and for each the set [C,C] of functors up to natural isomorphism is computed.
Questions: which of them have exactly three classes of endofunctors (class P of the paper)?  Is it true for them that
C is isomorphic to the arrow I, or has arrows in both directions, so that every functor C -> I is constant?
Does every one of them receive a non-constant functor from I?
"""
import itertools, sys, time

def categories(naa, nbb, nab, nba):
    """objects 0,1; morphisms are numbered; yields (dom, cod, comp) with comp[g][f] = g f"""
    mors = [(0, 0)] * naa + [(1, 1)] * nbb + [(0, 1)] * nab + [(1, 0)] * nba
    ida, idb = 0, naa
    n = len(mors)
    hom = {}
    for i, (s, t) in enumerate(mors): hom.setdefault((s, t), []).append(i)
    for k in ((0, 0), (1, 1), (0, 1), (1, 0)): hom.setdefault(k, [])
    ident = {0: ida, 1: idb}
    comp = {}
    free = []
    for g in range(n):
        for f in range(n):
            if mors[f][1] != mors[g][0]: continue
            if g == ident[mors[f][1]]: comp[(g, f)] = f
            elif f == ident[mors[f][0]]: comp[(g, f)] = g
            else: free.append((g, f))
    if any(not hom[(mors[f][0], mors[g][1])] for g, f in free): return
    triples = [(h, g, f) for h in range(n) for g in range(n) for f in range(n)
               if mors[f][1] == mors[g][0] and mors[g][1] == mors[h][0]
               and h not in (ida, idb) and g not in (ida, idb) and f not in (ida, idb)]
    def ok():
        for h, g, f in triples:
            a = comp.get((g, f)); b = comp.get((h, g))
            if a is None or b is None: continue
            u = comp.get((h, a)); v = comp.get((b, f))
            if u is None or v is None: continue
            if u != v: return False
        return True
    def rec(i):
        if i == len(free):
            yield dict(comp); return
        g, f = free[i]
        for c in hom[(mors[f][0], mors[g][1])]:
            comp[(g, f)] = c
            if ok(): yield from rec(i + 1)
        del comp[(g, f)]
    for c in rec(0): yield mors, hom, ident, c

def functors(C, D):
    mc, hc, ic, cc = C; md, hd, idd, cd = D
    n = len(mc); out = []
    for ob in itertools.product((0, 1), repeat=2):
        choices = []
        for i, (s, t) in enumerate(mc):
            if i == ic[s] and s == t: choices.append([idd[ob[s]]])
            else: choices.append(hd[(ob[s], ob[t])])
        if any(not c for c in choices): continue
        img = [None] * n
        def rec(i):
            if i == n:
                if all(cd[(img[g], img[f])] == img[r] for (g, f), r in cc.items()): out.append((ob, tuple(img)))
                return
            for c in choices[i]:
                img[i] = c; good = True
                for j in range(i + 1):
                    for g, f in ((i, j), (j, i)):
                        r = cc.get((g, f))
                        if r is not None and r <= i and cd[(img[g], img[f])] != img[r]: good = False; break
                    if not good: break
                if good: rec(i + 1)
            img[i] = None
        rec(0)
    return out

def is_functor(C, D, F):
    ob, img = F
    return all(D[3][(img[g], img[f])] == img[r] for (g, f), r in C[3].items())

def classes(C, D, Fs):
    """natural isomorphism classes"""
    md, hd, idd, cd = D
    isos = {}
    for s in (0, 1):
        for t in (0, 1):
            isos[(s, t)] = [u for u in hd[(s, t)] if any(cd[(v, u)] == idd[s] and cd[(u, v)] == idd[t] for v in hd[(t, s)])]
    reps = []
    for F in Fs:
        new = True
        for G in reps:
            for a0 in isos[(F[0][0], G[0][0])]:
                for a1 in isos[(F[0][1], G[0][1])]:
                    al = (a0, a1)
                    if all(cd[(al[C[0][i][1]], F[1][i])] == cd[(G[1][i], al[C[0][i][0]])] for i in range(len(C[0]))): new = False; break
                if not new: break
            if not new: break
        if new: reps.append(F)
    return reps

I = next(categories(1, 1, 1, 0))
def nonconst(C, D):
    """is there a functor C -> D that is not isomorphic to a constant one?  D has non-isomorphic objects"""
    for F in functors(C, D):
        ident = D[2]
        ob, img = F
        if ob[0] != ob[1]: return True
        # same object: constant up to isomorphism iff conjugate to the constant functor
        const = (ob, tuple(ident[ob[0]] for _ in img))
        if len(classes(C, D, [const, F])) == 2: return True
    return False

if __name__ == "__main__":
    mx = tuple(int(v) for v in sys.argv[1:5]); t = time.time()
    total = inP = 0; kinds = {}; bad = []
    for naa in range(1, mx[0] + 1):
        for nbb in range(1, mx[1] + 1):
            for nab in range(0, mx[2] + 1):
                for nba in range(0, mx[3] + 1):
                    for C in categories(naa, nbb, nab, nba):
                        mc, hc, ic, cc = C
                        if any(cc[(v, u)] == ic[0] and cc[(u, v)] == ic[1] for u in hc[(0, 1)] for v in hc[(1, 0)]): continue
                        total += 1
                        Fs = functors(C, C)
                        assert all(is_functor(C, C, F) for F in Fs)
                        k = len(classes(C, C, Fs))
                        if k != 3: continue
                        inP += 1
                        arrow = (naa, nbb, nab + nba) == (1, 1, 1)
                        both = nab > 0 and nba > 0
                        toI = nonconst(C, I); fromI = nonconst(I, C)
                        kinds[(naa, nbb, nab, nba)] = kinds.get((naa, nbb, nab, nba), 0) + 1
                        if not (arrow or both) or (toI != arrow) or not fromI: bad.append((naa, nbb, nab, nba, cc))
    print("categories with two non-isomorphic objects, hom sets up to", mx, ":", total)
    print("with exactly three classes of endofunctors:", inP, "by the sizes of (aa,bb,ab,ba):", kinds)
    print("exceptions to the paper's argument:", bad, "%.1f s" % (time.time() - t))
