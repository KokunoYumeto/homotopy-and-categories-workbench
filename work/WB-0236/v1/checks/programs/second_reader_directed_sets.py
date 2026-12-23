"""The directed-set example of the second reader in its group form (Claude Opus 5.6 at effort max, 23 Dec 2026).
   python -I -B second_reader_directed_sets.py
D is a finite poset with a chosen element o; H = V x L x N with (v,y,n)(v',y',n') = (v+v', y+y', n+n'+v.y'), V with the basis t_e (e in D),
N = all graphs on D, L = the even graphs, t_e.y = the edges of y that are not contained in D_{>=e}. phi_d maps the generator x_e, e <= d, to
(t_e, 0, t_e.{o,d}).
(1) H is a group. (2) For d < d' the restriction of phi_d' is conjugate to phi_d by (0, triangle, 0).
(3) Control: if D has a greatest element, there is one homomorphism whose restrictions are conjugate to all phi_d.
(4) D = A + {g} + {b_a : a in A} with b_a >= a and b_a >= g, as in the proof, and the graphs z_a (a in A) have their vertices in A: if A has no
    greatest element, there is no such homomorphism; if it has one, there is."""
import itertools, random
random.seed(7)
def closure(n,rel):
    le=[[i==j or (i,j) in rel for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if le[i][k] and le[k][j]: le[i][j]=True
    return le
E=lambda a,b:frozenset((a,b))
def T(le,e,y): return frozenset(x for x in y if not all(le[e][v] for v in x))
def dot(le,v,y):
    s=frozenset()
    for e in v: s^=T(le,e,y)
    return s
def even(y,n): return all(sum(1 for x in y if v in x)%2==0 for v in range(n))
def rnd_even(n):
    y=frozenset()
    for _ in range(random.randint(0,5)):
        a,b,c=random.sample(range(n),3); y^=frozenset({E(a,b),E(b,c),E(a,c)})
    return y
def rnd_graph(n): return frozenset(E(a,b) for a,b in itertools.combinations(range(n),2) if random.random()<.4)
cnt=0
for _ in range(400):
    n=random.randint(3,7); perm=list(range(n)); random.shuffle(perm)
    le=closure(n,{(perm[i],perm[j]) for i in range(n) for j in range(i+1,n) if random.random()<random.choice((.2,.5))})
    mul=lambda g,h:(g[0]^h[0],g[1]^h[1],g[2]^h[2]^dot(le,g[0],h[1]))
    def inv(g):
        h=(g[0],g[1],g[2]^dot(le,g[0],g[1])); assert mul(g,h)==(frozenset(),)*3; return h
    rg=lambda:(frozenset(random.sample(range(n),random.randint(0,n))),rnd_even(n),rnd_graph(n))
    for _ in range(5):
        a,b,c=rg(),rg(),rg(); assert mul(mul(a,b),c)==mul(a,mul(b,c)); assert even(a[1],n)
    o=random.randrange(n); k=lambda d: frozenset() if d==o else frozenset({E(o,d)})
    phi=lambda d,e:(frozenset({e}),frozenset(),T(le,e,k(d)))
    for d in range(n):
        for d2 in range(n):
            if d!=d2 and le[d][d2]:
                y=k(d)^k(d2)^frozenset({E(d,d2)}); assert even(y,n)
                g=(frozenset(),y,frozenset())
                for e in range(n):
                    if le[e][d]: assert mul(mul(g,phi(d2,e)),inv(g))==phi(d,e); cnt+=1
print('(1),(2) ok:',cnt,'conjugations checked')

class Lin:
    def __init__(s): s.ix={}; s.piv={}; s.ok=True
    def eq(s,ks,rhs):
        r=rhs&1
        for x in ks: r^=1<<s.ix.setdefault(x,len(s.ix)+1)
        while r>1:
            l=r.bit_length()-1
            if l in s.piv: r^=s.piv[l]
            else: s.piv[l]=r; return
        if r: s.ok=False
def exists(le,o,inA=None):
    n=len(le); S=Lin(); P=[E(a,b) for a,b in itertools.combinations(range(n),2)]
    for d in range(n):
        for v in range(n): S.eq([('y',d,x) for x in P if v in x],0)
        for e in range(n):
            if le[e][d]:
                for x in P:
                    out=not all(le[e][v] for v in x)
                    S.eq([('c',e,x)]+([('y',d,x)] if out else []), 1 if (out and d!=o and x==E(o,d)) else 0)
        if inA and d in inA:
            for x in P:
                if not x<=inA: S.eq([('y',d,x)],0)     # vertices of z_d inside A (k_d already is)
    return S.ok
k1=k2=k3=0
for _ in range(500):
    n=random.randint(2,6); perm=list(range(n)); random.shuffle(perm)
    le=closure(n,{(perm[i],perm[j]) for i in range(n) for j in range(i+1,n) if random.random()<.45})
    if any(all(le[a][s] for a in range(n)) for s in range(n)):
        assert exists(le,random.randrange(n)); k1+=1
for _ in range(260):
    m=random.randint(2,4); rel={(i,j) for i in range(m) for j in range(i+1,m) if random.random()<.4}
    A=set(range(m)); g=m; n=2*m+1
    rel|={(a,m+1+a) for a in A}|{(g,m+1+a) for a in A}
    if random.random()<.5: rel|={(g,a) for a in ()}       # g is not below any element of A
    le=closure(n,rel); o=random.choice(sorted(A))
    great=any(all(le[a][s] for a in A) for s in A)
    r=exists(le,o,A)
    if not great: assert not r; k2+=1
    else: k3+=1; assert r
print('(3) ok:',k1,'posets with greatest element: the extension exists')
print('(4) ok:',k2,'configurations as in the proof without greatest element in A: no extension;',k3,'with one: extension exists')
