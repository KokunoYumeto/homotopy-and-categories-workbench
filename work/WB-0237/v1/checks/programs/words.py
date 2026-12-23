"""Finite checks for Section 2 of the paper, written by the second reader.

Letters are nonzero integers, the inverse of c is -c.  Words are reduced tuples.
  1. m(a,b) in the free group on x,y,a,b with m(a,1)=a, m(1,b)=b and (a.b).c=a.(b.c): only ab and ba.
  2. w(a) in the free group on x,y,a with w(ab)=w(a)w(b): only 1 and the conjugates c a c^-1 with c in <x,y>.
  3. Lemma 2.5: x,y,w generate the free group on x,y,a exactly when w = u a^{+-1} v with u,v in <x,y>  (Stallings foldings).
"""
import sys, itertools, time

def red(w):
    out = []
    for c in w:
        if out and out[-1] == -c: out.pop()
        else: out.append(c)
    return tuple(out)

def inv(w): return tuple(-c for c in reversed(w))

def subst(w, table):
    """table: letter -> reduced word; letters that are absent stay."""
    out = []
    for c in w:
        img = table.get(abs(c))
        if img is None: piece = (c,)
        else: piece = img if c > 0 else inv(img)
        for d in piece:
            if out and out[-1] == -d: out.pop()
            else: out.append(d)
    return tuple(out)

def reduced_words(letters, L):
    """all reduced words of length exactly L"""
    alph = [c for l in letters for c in (l, -l)]
    if L == 0:
        yield (); return
    stack = [(c,) for c in alph]
    while stack:
        w = stack.pop()
        if len(w) == L: yield w; continue
        for c in alph:
            if c != -w[-1]: stack.append(w + (c,))

X, Y, A, B, C = 1, 2, 3, 4, 5

def test1(maxlen_plain, maxlen_coeff):
    res = {}
    for name, letters, mx in (("letters a,b", (A, B), maxlen_plain), ("letters x,y,a,b", (X, Y, A, B), maxlen_coeff)):
        found, units, n = [], 0, 0
        for L in range(0, mx + 1):
            for m in reduced_words(letters, L):
                n += 1
                if subst(m, {B: ()}) != (A,) or subst(m, {A: ()}) != (B,): continue
                units += 1
                left = subst(m, {A: m, B: (C,)})
                right = subst(m, {B: subst(m, {A: (B,), B: (C,)})})
                if left == right: found.append(m)
        res[name] = (mx, n, units, found)
    return res

def test2(mx):
    sol, n = [], 0
    for L in range(0, mx + 1):
        for w in reduced_words((X, Y, A), L):
            n += 1
            wb = subst(w, {A: (B,)})
            if red(w + wb) == subst(w, {A: (A, B)}): sol.append(w)
    good = []
    for w in sol:
        if w == (): good.append(True); continue
        k = len(w) // 2
        c = w[:k]
        good.append(len(w) % 2 == 1 and w[k] == A and all(abs(l) != A for l in c) and w == c + (A,) + inv(c))
    expected = 1 + sum(1 for L in range(0, (mx - 1) // 2 + 1) for _ in reduced_words((X, Y), L))
    return n, len(sol), all(good), expected

def generates(words, rank):
    """Stallings: do the words generate the free group on 1..rank?"""
    parent = {}
    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]; v = parent[v]
        return v
    parent[0] = 0; nv = 1
    edges = []
    for w in words:
        cur = 0
        for i, c in enumerate(w):
            if i == len(w) - 1: nxt = 0
            else:
                nxt = nv; parent[nv] = nv; nv += 1
            edges.append((cur, c, nxt) if c > 0 else (nxt, -c, cur))
            cur = nxt
    changed = True
    while changed:
        changed = False
        outm, inm = {}, {}
        new = set()
        for (s, c, t) in edges:
            new.add((find(s), c, find(t)))
        edges = list(new)
        for (s, c, t) in edges:
            s, t = find(s), find(t)
            if (s, c) in outm and find(outm[(s, c)]) != t:
                parent[find(outm[(s, c)])] = t; changed = True
            else: outm[(s, c)] = t
            if (t, c) in inm and find(inm[(t, c)]) != find(s):
                parent[find(inm[(t, c)])] = find(s); changed = True
            else: inm[(t, c)] = s
    vs = {find(s) for s, _, _ in edges} | {find(t) for _, _, t in edges}
    es = {(find(s), c, find(t)) for s, c, t in edges}
    return len(vs) == 1 and len(es) == rank

def test3(mx):
    n = bad = yes = 0
    for L in range(1, mx + 1):
        for w in reduced_words((1, 2, 3), L):
            n += 1
            form = sum(1 for c in w if abs(c) == 3) == 1
            g = generates([(1,), (2,), w], 3)
            yes += g
            if g != form: bad += 1; print("DIFFERENT", w, g, form)
    return n, yes, bad

if __name__ == "__main__":
    t = time.time()
    p, q, r, s = (int(v) for v in sys.argv[1:5])
    print("1. multiplications:", test1(p, q), "%.1f s" % (time.time() - t), flush=True)
    print("2. w(ab)=w(a)w(b), length <= %d: words, solutions, all of the expected form, expected number:" % r, test2(r), "%.1f s" % (time.time() - t), flush=True)
    print("3. Lemma 2.5, length <= %d: words, generating, disagreements:" % s, test3(s), "%.1f s" % (time.time() - t), flush=True)
