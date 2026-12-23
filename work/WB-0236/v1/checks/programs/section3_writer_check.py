# Independent small control for Section 3 (writer's own; no proof uses it).
# On random finite posets P (not necessarily directed) with elements o, solve over F_2 for graphs z_d with
#   boundary z_d = {o}+{d},  and  z_d + z_d' inside P_{>=d} for d <= d'.
# On a poset with a greatest element m there is a solution (z_d = {o,m}+{m,d}); we check this, and we check the steps of the proof of Lemma 3.1
# on configurations A, g, b chosen as in the proof: whenever z_a, z_b, z_g satisfy (ii), all edges of z_a+w lie in P_{>=a}.
import itertools, random
random.seed(20261223)
def poset(n,p):
    lt=[[False]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1,n):
            if random.random()<p: lt[i][j]=True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if lt[i][k] and lt[k][j]: lt[i][j]=True
    return lambda i,j: i==j or lt[i][j]
def edge(a,b): return frozenset((a,b)) if a!=b else None
def E(a,b): return frozenset([edge(a,b)]) if a!=b else frozenset()
def bd(z):
    s=set()
    for e in z:
        for v in e: s^={v}
    return frozenset(s)
ok1=ok2=0
for _ in range(400):                                   # greatest element: explicit solution
    n=random.randint(2,7); le0=poset(n,.4); m=n
    le=lambda i,j: j==m or (i!=m and le0(i,j))
    o=random.randrange(n+1)
    z={d:E(o,m)^E(m,d) for d in range(n+1)}
    for d in range(n+1):
        assert bd(z[d])==frozenset({o})^frozenset({d})
        for f in range(n+1):
            if le(d,f): assert all(all(le(d,v) for v in e) for e in z[d]^z[f]); ok1+=1
def up(le,n,a): return [v for v in range(n) if le(a,v)]
for _ in range(4000):                                  # the step with A, g, b
    n=random.randint(5,10); le=poset(n,.35)
    g=random.randrange(n); A=[a for a in range(n) if not le(g,a)]
    if len(A)<2: continue
    a=random.choice(A); B=[b for b in range(n) if le(a,b) and le(g,b)]
    if not B: continue
    b=random.choice(B)
    allA=[frozenset(e) for e in itertools.combinations(A,2)]
    za=frozenset(random.sample(allA,random.randint(0,min(4,len(allA)))))
    ua=[frozenset(e) for e in itertools.combinations(up(le,n,a),2)]; ug=[frozenset(e) for e in itertools.combinations(up(le,n,g),2)]
    zb=za^frozenset(random.sample(ua,random.randint(0,min(4,len(ua)))))
    zg=zb^frozenset(random.sample(ug,random.randint(0,min(4,len(ug)))))
    w=frozenset(e for e in zg if all(v in A for v in e))
    assert all(all(le(a,v) for v in e) for e in za^w)
    ok2+=1
# compatibility of the f_d with the pairing t_e.y = edges of y not inside P_{>=e}
ok3=0
for _ in range(3000):
    n=random.randint(3,9); le=poset(n,.4); o=random.randrange(n)
    T=lambda e,y: frozenset(x for x in y if not all(le(e,v) for v in x))
    for d in range(n):
        for f in range(n):
            if d!=f and le(d,f):
                y=E(o,d)^E(o,f)^E(d,f); assert not bd(y)
                for e in range(n):
                    if le(e,d): assert T(e,E(o,d))^T(e,E(o,f))==T(e,y); ok3+=1
print('greatest element:',ok1,'relations; step of Lemma 3.1:',ok2,'configurations; compatibility:',ok3,'identities; all hold')
