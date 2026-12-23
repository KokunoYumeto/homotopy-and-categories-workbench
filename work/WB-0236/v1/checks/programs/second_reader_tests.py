"""Finite tests of the second reader (Claude Opus 5.6 at effort max, 23 Dec 2026). No proof uses them.
   python -I -B second_reader_tests.py
 T1 Lemma 2.1: for finite K and m < a < K there are no c_b inside [0,m), empty for b >= m, and no even graph y on K with
    y(0) = c_0 + {a} and y(b) = c_b for 0 < b < a. Control: without the bound on the c's the same equations for one a are solvable.
 T2 Formula (2.4) for p = q = 1: X = (wedge of m circles) x S^1 has the presentation <x_b, z | [x_b,z]>; the pointed classes X -> Y over (u,0),
    counted through Fox calculus on this presentation, are N^m modulo the families (y(b))_b.
 T3 Section 3: the conjugacy classes of homomorphisms F_m -> V x L x N over x_b -> (t_b,0), counted by brute force, agree with (2.4).
 T4 Directed sets (proposal of the second reader): the compatibility of the family on random finite
    posets; and the system for the graphs z_a (a in A) and w is solvable exactly if A has a greatest element.
"""
import itertools, random
random.seed(20261223)

class Lin:                                                    # linear system over F_2 with named unknowns
    def __init__(s): s.ix={}; s.piv={}; s.ok=True
    def v(s,k): return s.ix.setdefault(k,len(s.ix)+1)          # bit 0 is the right hand side
    def eq(s,ks,rhs):
        r=rhs&1
        for k in ks: r^=1<<s.v(k)
        while r>1:
            l=r.bit_length()-1
            if l in s.piv: r^=s.piv[l]
            else: s.piv[l]=r; return
        if r==1: s.ok=False

E=lambda a,b:(a,b) if a<b else (b,a)

def even(S,name,verts):                                       # graph name on verts is even
    for a in verts: S.eq([(name,E(a,b)) for b in verts if b!=a],0)

# T1
n1=0
for K in range(3,9):
    for m in range(0,K-1):
        for a in range(max(1,m),K):
            S=Lin(); vs=range(K); even(S,'y',vs)
            for b in range(a):
                for g in range(K):
                    lhs=[('y',E(b,g))] if g!=b else []
                    c=[('c',b,g)] if (b<m or b==0) and g<max(m,1) and g<a else []
                    S.eq(lhs+c,1 if (b==0 and g==a) else 0)
            assert not S.ok,(K,m,a); n1+=1
for K in range(3,8):
    for a in range(1,K):
        S=Lin(); vs=range(K); even(S,'y',vs)
        for b in range(a):
            for g in range(K):
                S.eq(([('y',E(b,g))] if g!=b else [])+[('c',b,g)],1 if (b==0 and g==a) else 0)
        assert S.ok
print('T1 ok:',n1,'bounded systems without solution; the unbounded ones are solvable')

# T2: brute force for tiny groups
def cyc(K): return [frozenset({(0,a),(0,b),(a,b)}) for a,b in itertools.combinations(range(1,K),2)]
def nb(y,b): return frozenset(e[0] if e[1]==b else e[1] for e in y if b in e)
def span(gs):
    out={frozenset()}
    for g in gs: out|={x^g for x in out}
    return out
def subsets(K): return [frozenset(c) for r in range(K+1) for c in itertools.combinations(range(K),r)]
for K,m in ((3,1),(3,2),(3,3),(4,1),(4,2)):
    L=span(cyc(K)); N=subsets(K)
    M=[(y,n) for y in L for n in N]
    act=lambda b,x:(x[0],x[1]^nb(x[0],b))                     # x_b acts on M through t_b
    add=lambda x,w:(x[0]^w[0],x[1]^w[1])
    # 2-cocycles modulo coboundaries of the presentation complex with coefficients in M: C1=M^{m+1}, C2=M^m,
    # d(c)(r_b) = (1-z)c(x_b)+(x_b-1)c(z) with z acting trivially
    im={tuple(add(act(b,cz),cz) for b in range(m)) for cz in M}
    total=len(M)**m//len(im)
    # those over (u,0): L-component zero in H^2(X;L)=L^m (z and x_b act trivially on L, so H^2(X;L)=L^m)
    over={tuple(frozenset() for _ in range(m))}
    zero=[(frozenset(),n) for n in N]
    fam=set(itertools.product(N,repeat=m)); classes=0
    imN={tuple(t[1] for t in x) for x in im}
    assert all(all(t[0]==frozenset() for t in x) for x in im)
    seen=set()
    for f in fam:
        if f in seen: continue
        classes+=1
        for g in imN: seen.add(tuple(a^b for a,b in zip(f,g)))
    assert classes==len(N)**m//len({tuple(nb(y,b) for b in range(m)) for y in L})
print('T2 ok: classes over (u,0) = |N|^m / |{(y(b))_b}| for K<=4')

# T3: conjugacy classes in V x L x N
def dot(v,y):
    s=frozenset()
    for b in v: s^=nb(y,b)
    return s
for K,m in ((3,1),(3,2),(3,3),(4,1),(4,2)):
    L=span(cyc(K)); N=subsets(K); V=subsets(K)
    mul=lambda g,h:(g[0]^h[0],g[1]^h[1],g[2]^h[2]^dot(g[0],h[1]))
    def inv(g): return (g[0],g[1],g[2]^dot(g[0],g[1]))
    G=[(v,y,n) for v in V for y in L for n in N]
    homs=set(itertools.product(N,repeat=m)); cl=0; seen=set()
    for f in homs:
        if f in seen: continue
        cl+=1
        base=tuple((frozenset({b}),frozenset(),f[b]) for b in range(m))
        for g in (G if K==3 else [(v,y,frozenset()) for v in V for y in L]):
            gi=inv(g); w=tuple(mul(mul(g,x),gi) for x in base)
            assert all(w[b][0]==frozenset({b}) and w[b][1]==frozenset() for b in range(m))
            seen.add(tuple(x[2] for x in w))
    assert cl==len(N)**m//len({tuple(nb(y,b) for b in range(m)) for y in L})
print('T3 ok: free homotopy classes of maps from the wedge of m circles to Y_{1,0} over (u,0), by conjugation in the group')

# T4: directed sets
def random_poset(n,p):
    le=[[i==j for j in range(n)] for i in range(n)]
    perm=list(range(n)); random.shuffle(perm)
    for i in range(n):
        for j in range(i+1,n):
            if random.random()<p: le[perm[i]][perm[j]]=True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if le[i][k] and le[k][j]: le[i][j]=True
    return le
def T(le,e,y): return frozenset(x for x in y if not (le[e][x[0]] and le[e][x[1]]))
nc=ns=0
for _ in range(1500):
    n=random.randint(2,8); le=random_poset(n,random.choice((.15,.3,.5,.8))); d0=random.randrange(n)
    c=lambda d,e: T(le,e,frozenset({E(d0,d)}) if d!=d0 else frozenset())
    for d in range(n):
        for d2 in range(n):
            if d!=d2 and le[d][d2]:
                tri=frozenset({E(d0,d)} if d!=d0 else ())^frozenset({E(d0,d2)} if d2!=d0 else ())^frozenset({E(d,d2)})
                if d0 in (d,d2): assert tri==frozenset()
                for e in range(n):
                    if le[e][d]:
                        assert c(d,e)^c(d2,e)==T(le,e,tri); nc+=1
    great=[s for s in range(n) if all(le[a][s] for a in range(n))]
    # unknown graphs z_a (a in A) and w on A: boundary of z_a = {d0}+{a}, all edges of z_a+w inside A_{>=a}
    S=Lin(); vs=range(n)
    for a in vs:
        for x in vs: S.eq([('z',a,E(x,y)) for y in vs if y!=x],((x==d0)+(x==a))%2)
        for x,y in itertools.combinations(vs,2):
            if not (le[a][x] and le[a][y]): S.eq([('z',a,(x,y)),('w',(x,y))],0)
    assert S.ok==bool(great),(le,d0,S.ok,great); ns+=1
print('T4 ok:',nc,'compatibility identities;',ns,'posets: the system for (z_a),w is solvable exactly if there is a greatest element')
