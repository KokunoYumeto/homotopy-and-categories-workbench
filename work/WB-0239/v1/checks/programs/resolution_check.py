# -*- coding: utf-8 -*-
"""Chain level check of Section 4 and Corollary 12.1 of the coherators paper, written by the second reader
from the statements alone.

A small cellular theory over the globular sums is given by generators g = (name, j, S_g, f^-, f^+), where f^-, f^+
are terms over the cells of S_g.  The chain xi_g is computed (not typed in): with the contraction
    H(basis cell) = 0,  H(gamma_g(y)) = (g,y) + y_* H(xi_g),  H((g,y)) = 0
one has  dH + Hd = id - iota rho,  so xi_g = H(f^+) - H(f^-) + iota(w) with dw = rho(f^+ - f^-) in Ch_*(S_g).

Checked:
 1. d d = 0 on L(X) for free models, for models that are not cellular, and after attaching cells to those;
 2. the relative complex L(Y') / (L(Y) + [beta]) is acyclic on finite closed pieces (Proposition 4.2);
 3. L(1) for the final model, and H_1 of L of a group (Corollary 12.1: H_1 is the abelianised group);
 4. for an elementary expansion Y -> Y+ the relative complex is acyclic (Theorem 4.3(c)).
"""
import itertools, random, sys
from collections import defaultdict
from fractions import Fraction

# ---------------------------------------------------------------- globular sets
class Glob:
    def __init__(self, cells):            # cells: list of (name, dim, source, target)
        self.dim = {}; self.s = {}; self.t = {}; self.order = []
        for n, d, s, t in cells:
            self.dim[n] = d; self.s[n] = s; self.t[n] = t; self.order.append(n)

def globe(j, pre='x'):
    c = []
    for i in range(j):
        c.append((pre+'-%d' % i, i, pre+'-%d' % (i-1) if i else None, pre+'+%d' % (i-1) if i else None))
        c.append((pre+'+%d' % i, i, pre+'-%d' % (i-1) if i else None, pre+'+%d' % (i-1) if i else None))
    c.append((pre, j, pre+'-%d' % (j-1) if j else None, pre+'+%d' % (j-1) if j else None))
    return c

D0 = Glob([('x', 0, None, None)])
D1 = Glob(globe(1)); D2 = Glob(globe(2))
P1 = Glob([('p0',0,None,None),('p1',0,None,None),('p2',0,None,None),('u',1,'p0','p1'),('v',1,'p1','p2')])
P1_3 = Glob([('p0',0,None,None),('p1',0,None,None),('p2',0,None,None),('p3',0,None,None),
             ('u',1,'p0','p1'),('v',1,'p1','p2'),('w',1,'p2','p3')])
Q = Glob([('p0',0,None,None),('p1',0,None,None),('p2',0,None,None),
          ('u-',1,'p0','p1'),('u+',1,'p0','p1'),('v-',1,'p1','p2'),('v+',1,'p1','p2'),('a',2,'u-','u+'),('b',2,'v-','v+')])
V2 = Glob([('p0',0,None,None),('p1',0,None,None),('k',1,'p0','p1'),('l',1,'p0','p1'),('m',1,'p0','p1'),
           ('a',2,'k','l'),('b',2,'l','m')])

def v(c): return ('b', c)
def op(g, *maximal):                      # the arguments are given for the cells listed in MAX[g]
    return ('op', g, maximal)

# ---------------------------------------------------------------- the theory
GEN = {}          # name -> (j, S, fminus, fplus)
ORDER = []
MAX = {}
def add(name, j, S, fm, fp, maximal):
    GEN[name] = (j, S, fm, fp); ORDER.append(name); MAX[name] = maximal

add('e1', 1, D0, v('x'), v('x'), ['x'])                                        # unit of a vertex
add('c', 1, P1, v('p0'), v('p2'), ['u', 'v'])                                  # composition v o u, written c(u,v)
add('i', 1, D1, v('x+0'), v('x-0'), ['x'])                                     # inverse
add('ass', 2, P1_3, op('c', op('c', v('u'), v('v')), v('w')), op('c', v('u'), op('c', v('v'), v('w'))), ['u','v','w'])
add('lu', 2, D1, op('c', op('e1', v('x-0')), v('x')), v('x'), ['x'])
add('ru', 2, D1, op('c', v('x'), op('e1', v('x+0'))), v('x'), ['x'])
add('inv', 2, D1, op('c', v('x'), op('i', v('x'))), op('e1', v('x-0')), ['x'])
add('hc', 2, Q, op('c', v('u-'), v('v-')), op('c', v('u+'), v('v+')), ['a', 'b'])
add('e2', 2, D1, v('x'), v('x'), ['x'])
add('vc', 2, V2, v('k'), v('m'), ['a', 'b'])
add('vi', 2, D2, v('x+1'), v('x-1'), ['x'])
add('e3', 3, D2, v('x'), v('x'), ['x'])
# comparison of e2(c(u,v)) with hc(e2 u, e2 v), a 3-dimensional operation of a later stage
add('int', 3, P1, op('e2', op('c', v('u'), v('v'))), op('hc', op('e2', v('u')), op('e2', v('v'))), ['u', 'v'])
# triangle: (u 1) v -> u (1 v) -> u v   against   ru * 1
add('tri', 3, P1, op('vc', op('ass', v('u'), op('e1', v('p1')), v('v')), op('hc', op('e2', v('u')), op('lu', v('v')))),
    op('hc', op('ru', v('u')), op('e2', v('v'))), ['u', 'v'])
add('vlu', 3, D2, op('vc', op('e2', v('x-1')), v('x')), v('x'), ['x'])

# ---------------------------------------------------------------- models
class Model:
    """Y with cells attached.  Cells: ('Y',y), ('b',name), ('op',g,vals) where vals lists the values on S_g.order."""
    def __init__(self, Y=None):
        self.Y = Y; self.basis = {}          # name -> (dim, source, target)
        self.cache_s = {}
    def attach(self, name, dim, s=None, t=None):
        if dim > 0:
            assert self.dim(s) == dim-1 and self.dim(t) == dim-1
            if dim > 1: assert self.src(s) == self.src(t) and self.tgt(s) == self.tgt(t)
        self.basis[name] = (dim, s, t); return ('b', name)
    def dim(self, c):
        if c[0] == 'Y': return self.Y.dim(c[1])
        if c[0] == 'b': return self.basis[c[1]][0]
        return GEN[c[1]][0]
    def assign(self, g, vals): return dict(zip(GEN[g][1].order, vals))
    def src(self, c):
        if c[0] == 'Y': return ('Y', self.Y.src(c[1]))
        if c[0] == 'b': return self.basis[c[1]][1]
        return self.ev(GEN[c[1]][2], self.assign(c[1], c[2]))
    def tgt(self, c):
        if c[0] == 'Y': return ('Y', self.Y.tgt(c[1]))
        if c[0] == 'b': return self.basis[c[1]][2]
        return self.ev(GEN[c[1]][3], self.assign(c[1], c[2]))
    def fill(self, S, given):                # values on all cells of S from values on some
        a = dict(given); changed = True
        while changed:
            changed = False
            for n in S.order:
                if n in a and S.dim[n] > 0:
                    for m, w in ((S.s[n], self.src(a[n])), (S.t[n], self.tgt(a[n]))):
                        if m in a: assert a[m] == w, ('not a diagram', n, m)
                        else: a[m] = w; changed = True
        return tuple(a[n] for n in S.order)
    def apply(self, g, vals):
        if all(x[0] == 'Y' for x in vals) and self.Y is not None:
            return ('Y', self.Y.op(g, dict(zip(GEN[g][1].order, [x[1] for x in vals]))))
        return ('op', g, vals)
    def ev(self, term, a):
        if term[0] == 'b': return a[term[1]]
        g = term[1]; given = {m: self.ev(x, a) for m, x in zip(MAX[g], term[2])}
        return self.apply(g, self.fill(GEN[g][1], given))

def free(S):
    M = Model()
    for n in S.order:
        M.attach(n, S.dim[n], v(S.s[n]) if S.dim[n] else None, v(S.t[n]) if S.dim[n] else None)
    return M

# ---------------------------------------------------------------- chains: dict  cell or ('pair',g,vals) -> integer
def addto(a, b, k=1):
    for x, n in b.items():
        a[x] = a.get(x, 0) + k*n
        if a[x] == 0: del a[x]
    return a

XI = {}
def push(M, g, vals, chain):                 # y_* of a chain on the free model on S_g
    a = dict(zip(GEN[g][1].order, vals)); out = {}
    for x, n in chain.items():
        if x[0] == 'pair': y = ('pair', x[1], tuple(evc(M, z, a) for z in x[2]))
        else: y = evc(M, x, a)
        addto(out, {y: n})
    return out
def evc(M, cell, a):                         # value of a cell of the free model on S_g at the diagram a
    if cell[0] == 'b': return a[cell[1]]
    return M.apply(cell[1], tuple(evc(M, z, a) for z in cell[2]))

def bd(M, x):
    if x[0] == 'pair':
        g, vals = x[1], x[2]
        out = {M.apply(g, vals): 1}
        return addto(out, push(M, g, vals, XI[g]), -1)
    if M.dim(x) == 0: return {}
    return addto(addto({}, {M.tgt(x): 1}), {M.src(x): 1}, -1)
def bdc(M, chain):
    out = {}
    for x, n in chain.items(): addto(out, bd(M, x), n)
    return out

def H(M, x):
    if x[0] in ('b', 'pair', 'Y'): return {}
    out = {('pair', x[1], x[2]): 1}
    for z, n in push(M, x[1], x[2], XI[x[1]]).items(): addto(out, H(M, z), n)
    return out
def rho(M, x):                               # to the cellular chains of |S|
    if x[0] == 'b': return {x: 1}
    if x[0] == 'pair': return {}
    out = {}
    for z, n in push(M, x[1], x[2], XI[x[1]]).items(): addto(out, rho(M, z), n)
    return out

def solve(cols, rhs):                        # integer solution of sum c_k cols[k] = rhs, by rational elimination
    rows = sorted({r for c in cols.values() for r in c} | set(rhs), key=repr)
    names = list(cols); A = [[Fraction(cols[n].get(r, 0)) for n in names]+[Fraction(rhs.get(r, 0))] for r in rows]
    piv = []; r = 0
    for c in range(len(names)):
        p = next((k for k in range(r, len(A)) if A[k][c] != 0), None)
        if p is None: continue
        A[r], A[p] = A[p], A[r]; q = A[r][c]; A[r] = [z/q for z in A[r]]
        for k in range(len(A)):
            if k != r and A[k][c] != 0:
                q = A[k][c]; A[k] = [z-q*w for z, w in zip(A[k], A[r])]
        piv.append(c); r += 1
    assert all(row[-1] == 0 for row in A[r:]), 'no solution'
    sol = {names[c]: A[k][-1] for k, c in enumerate(piv) if A[k][-1] != 0}
    assert all(z.denominator == 1 for z in sol.values())
    return {n: int(z) for n, z in sol.items()}

for g in ORDER:
    j, S, fm, fp = GEN[g]; M = free(S); idv = {n: v(n) for n in S.order}
    a, b = M.ev(fm, idv), M.ev(fp, idv)
    assert M.dim(a) == M.dim(b) == j-1, g
    if j > 1: assert M.src(a) == M.src(b) and M.tgt(a) == M.tgt(b), ('not parallel', g)
    diff = addto({b: 1}, {a: 1}, -1)
    r = addto(dict(rho(M, b)), rho(M, a), -1)
    cols = {v(n): {v(S.t[n]): 1, v(S.s[n]): -1} for n in S.order if S.dim[n] == j}
    w = solve(cols, r) if r else {}
    xi = addto(addto(dict(H(M, b)), H(M, a), -1), w)
    XI[g] = xi
    assert bdc(M, xi) == diff, ('boundary of xi', g)
print('chains xi_g computed for', len(ORDER), 'generators; the boundary of each is f^+ - f^-')
for g in ('c', 'e1', 'i', 'ass', 'lu'): print('   xi_%s has %d terms' % (g, len(XI[g])))

# ---------------------------------------------------------------- models that are not cellular
class Group:
    """the strict infinity-groupoid with one vertex and the group as 1-cells (cells of dimension >= 1: elements)"""
    def __init__(self, mul, one, elements): self.mul, self.one, self.elements = mul, one, elements
    def dim(self, y): return y[0]
    def src(self, y): return (y[0]-1, None if y[0] == 1 else y[1])
    tgt = src
    def op(self, g, a):
        j, S, fm, fp = GEN[g]
        # the value is the product along a path of 1-cells of S from the first to the last vertex of the operation
        start, end = corner(g)
        path = find_path(S, start, end); u = self.one
        for n, sign in path:
            x = a[n][1]; u = self.mul(self.inv(x) if sign < 0 else x, u)
        return (j, u)
    def inv(self, x): return next(y for y in self.elements if self.mul(x, y) == self.one)
class K2:
    """K(Z/m,2) as a strict infinity-groupoid: one vertex, one 1-cell, Z/m in every dimension >= 2"""
    def __init__(self, m): self.m = m
    def dim(self, y): return y[0]
    def src(self, y): return (y[0]-1, None if y[0] <= 2 else y[1])
    tgt = src
    def op(self, g, a):
        j, S, fm, fp = GEN[g]
        if j == 1: return (1, None)
        if j == 2:
            M = free(S); ch = {}
            for z, n in XI[g].items(): addto(ch, rho(M, z), n)
            return (2, sum(n*a[x[1]][1] for x, n in ch.items()) % self.m)
        # j >= 3: the value of the source
        M = Model(self); s = M.ev(fm, {n: ('Y', a[n]) for n in S.order}); return (j, s[1][1])
class Final:
    def dim(self, y): return y
    def src(self, y): return y-1
    tgt = src
    def op(self, g, a): return GEN[g][0]

def corner(g):
    j, S, fm, fp = GEN[g]; M = free(S); idv = {n: v(n) for n in S.order}
    a, b = M.ev(fm, idv), M.ev(fp, idv)
    while M.dim(a) > 0: a = M.src(a)
    while M.dim(b) > 0: b = M.tgt(b)
    return a[1], b[1]
def find_path(S, p, q):
    seen = {p: []}; todo = [p]
    while todo:
        x = todo.pop(0)
        if x == q: return seen[x]
        for n in S.order:
            if S.dim[n] == 1:
                for y, z, sg in ((S.s[n], S.t[n], 1), (S.t[n], S.s[n], -1)):
                    if y == x and z not in seen: seen[z] = seen[x]+[(n, sg)]; todo.append(z)
    raise ValueError

# ---------------------------------------------------------------- finite closed pieces and their homology
def closure(M, cells):
    todo = list(cells); seen = set()
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x); todo += list(bd(M, x))
        if x[0] == 'op': todo.append(('pair', x[1], x[2]))
    return seen
def degree(M, x): return GEN[x[1]][0]+1 if x[0] == 'pair' else M.dim(x)
def rank_mod(rows, p):
    rows = [dict(r) for r in rows]; rk = 0; pivots = {}
    for r in rows:
        r = {k: n % p for k, n in r.items() if n % p}
        while r:
            k = min(r, key=repr)
            if k in pivots:
                q = r[k]; b = pivots[k]
                for z, n in b.items():
                    r[z] = (r.get(z, 0)-q*n) % p
                    if r[z] == 0: del r[z]
            else:
                q = pow(r[k], -1, p); pivots[k] = {z: n*q % p for z, n in r.items()}; rk += 1; break
    return rk
def betti(M, piece, drop, p):
    by = defaultdict(list)
    for x in piece:
        if not drop(x): by[degree(M, x)].append(x)
    top = max(by) if by else 0; rk = {}
    for n in range(0, top+2):
        rk[n] = rank_mod([{y: k for y, k in bd(M, x).items() if not drop(y)} for x in by.get(n, [])], p)
    return {n: len(by.get(n, []))-rk[n]-rk.get(n+1, 0) for n in range(top+1)}, sum(len(z) for z in by.values())

def random_cells(M, pool, rounds, rng, cap=400):
    """apply operations to random diagrams made of the cells found so far"""
    pool = list(pool)
    for _ in range(rounds):
        g = rng.choice(ORDER); S = GEN[g][1]
        for _try in range(60):
            given = {}; ok = True
            for m in MAX[g]:
                cand = [x for x in pool if M.dim(x) == S.dim[m]]
                if not cand: ok = False; break
                given[m] = rng.choice(cand)
            if not ok: break
            try: vals = M.fill(S, given)
            except AssertionError: continue
            x = M.apply(g, vals)
            if x not in pool and len(repr(x)) < 6000: pool.append(x)
            break
        if len(pool) > cap: break
    return pool

rng = random.Random(20261223)
def in_Y(x): return x[0] == 'Y' or (x[0] == 'pair' and all(z[0] == 'Y' for z in x[2]))

S3 = list(itertools.permutations(range(3)))
mulS3 = lambda a, b: tuple(a[b[k]] for k in range(3))
cases = [('Z/5 as a group', Group(lambda a, b: (a+b) % 5, 0, list(range(5))), [(0, None), (1, 1), (1, 2)]),
         ('S_3 as a group', Group(mulS3, (0, 1, 2), S3), [(0, None), (1, (1, 0, 2)), (1, (1, 2, 0))]),
         ('K(Z/3,2)', K2(3), [(0, None), (1, None), (2, 1), (2, 2)]),
         ('the final model', Final(), [0, 1, 2, 3])]
total = 0
for name, Y, start in cases:
    for what in ('attach a 0-cell', 'attach a 1-cell', 'attach a 2-cell', 'attach a 3-cell', 'elementary expansion at a vertex',
                 'elementary expansion at a 1-cell', 'elementary expansion at a 2-cell'):
        for trial in range(3):
            M = Model(Y); ys = [('Y', y) for y in start]
            of = lambda d: rng.choice([y for y in ys if M.dim(y) == d]) if any(M.dim(y) == d for y in ys) else None
            if what.startswith('attach'):
                d = int(what.split()[2][0]); f = of(d-1) if d else None
                if d and f is None: continue
                if d == 2 and isinstance(Y, Group): f = of(1)
                new = [M.attach('beta', d, f, f)]
            else:
                d = {'vertex': 0, '1-cell': 1, '2-cell': 2}[what.split()[-1]]; f = of(d)
                if f is None: continue
                x1 = M.attach("x'", d, M.src(f) if d else None, M.tgt(f) if d else None)
                new = [x1, M.attach('k', d+1, f, x1)]
            pool = random_cells(M, ys+new, 60, rng)
            piece = closure(M, pool)
            for x in piece: assert bdc(M, bd(M, x)) == {}, ('dd', x)
            drop = (lambda x: in_Y(x) or x in new) if what.startswith('attach') else in_Y
            for p in (2, 3, 1000003):
                b, size = betti(M, piece, drop, p)
                assert all(n == 0 for n in b.values()), (name, what, p, b)
            total += 1
            if trial == 0: print('%-18s %-34s piece of %4d balls, relative part %4d: d d = 0, acyclic' % (name, what, len(piece), size))
print(total, 'pieces checked over Z/2, Z/3 and Z/1000003')

# free models: L(F(S)) has the homology of a point on closed pieces that contain S
for nm, S in (('D1', D1), ('D2', D2), ('P1', P1), ('Q', Q), ('V2', V2)):
    M = free(S); pool = random_cells(M, [v(n) for n in S.order], 80, rng); piece = closure(M, pool+[v(n) for n in S.order])
    for x in piece: assert bdc(M, bd(M, x)) == {}
    b, size = betti(M, piece, lambda x: False, 3); assert b[0] == 1 and all(n == 0 for k, n in b.items() if k), b
    print('F(%s): closed piece of %d balls has the homology of a point' % (nm, size))

# the final model: the whole complex for this theory
M = Model(Final()); L = [('Y', n) for n in range(5)]+[('pair', g, tuple(('Y', GEN[g][1].dim[n]) for n in GEN[g][1].order)) for g in ORDER]
for x in L: assert bdc(M, bd(M, x)) == {}
print('final model:', {(x[1] if x[0] == 'pair' else 'x_%d' % x[1]): {('x_%d' % y[1] if y[0] == 'Y' else y[1]): n for y, n in bd(M, x).items()} for x in L})
b, _ = betti(M, L, lambda x: False, 1000003); print('   Betti numbers for this theory (only degrees 0 and 1 have to be those of a point):', b); assert b[0] == 1 and b[1] == 0

# H_1 of L of a group
def smith_diag(rows, cols):
    A = [list(r) for r in rows]; m = len(A); n = cols; d = []; r = 0
    import math
    for c in range(n):
        while True:
            nz = [(abs(A[i][k]), i, k) for i in range(r, m) for k in range(r, n) if A[i][k]] if r < m and r < n else []
            if not nz: return d
            _, i, k = min(nz); A[r], A[i] = A[i], A[r]
            for row in A: row[r], row[k] = row[k], row[r]
            done = True
            for i in range(r+1, m):
                q = A[i][r]//A[r][r]
                if q: A[i] = [x-q*y for x, y in zip(A[i], A[r])]
                if A[i][r]: done = False
            for k in range(r+1, n):
                q = A[r][k]//A[r][r]
                if q:
                    for row in A: row[k] -= q*row[r]
                if A[r][k]: done = False
            if done: d.append(abs(A[r][r])); r += 1; break
        if r >= min(m, n): return d
    return d
for name, Y, _ in cases[:2]:
    M = Model(Y); els = Y.elements; idx = {('Y', (1, u)): k for k, u in enumerate(els)}; rows = []
    for g in ('e1', 'c', 'i'):
        S = GEN[g][1]; mx = MAX[g]
        for t in itertools.product(els, repeat=0 if g == 'e1' else len(mx)):
            given = {'x': ('Y', (0, None))} if g == 'e1' else {m: ('Y', (1, u)) for m, u in zip(mx, t)}
            r = [0]*len(els)
            for y, n in bd(M, ('pair', g, M.fill(S, given))).items():
                if y in idx: r[idx[y]] += n
            rows.append(r)
    d = smith_diag(rows, len(els)); print('H_1 of L(%s): invariant factors' % name, [x for x in d if x != 1], ', rank', len(els)-len(d))
print('ALL CHECKS PASSED')
