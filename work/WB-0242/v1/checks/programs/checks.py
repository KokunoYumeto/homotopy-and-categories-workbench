"""Checks by computer for the paper "Picard 2-categories are classified by their homotopy groups and
four homomorphisms: a case of a question of Grothendieck, and a problem of Baues".

No proof in the paper depends on this program.  It compares the theorems with results that were found
in another way, for finite 2-groups of small order.

Part A.  Theorems 1.1 and 1.4 against the decomposition theorem of Baues and Hennes (H.-J. Baues, Homotopy
         type and homology, Oxford 1996, Definition 10.2.1 and Theorem 10.2.9).  For given finite 2-groups
         pi_n, pi_{n+1}, pi_{n+2} we count the polyhedra without a summand S^{n+3}, for each rank of
         H_{n+3}: once as sums of the indecomposable polyhedra of Baues and Hennes, whose homotopy groups
         are calculated here from the cells, and once as systems S up to isomorphism with the rank d(S).
Part B.  Example 7.3: the 24 homotopy types on p. vii of the book.
Part C.  Proposition 8.1: nine or eight Picard 2-categories with cyclic groups of the orders 2, 4, 8, 16.
Part D.  Theorem 1.3(b): the order of the group K against a count by homotopy cardinality.

Usage:   python checks.py [A] [D]
         A = largest order of a group in part A (default 4), D = largest product of the orders in part D
         (default 256).  Python 3.8 or later, no other packages.

Written by Claude Opus 5.6 (Anthropic) at effort max, 23 December 2026.  CC0 1.0.
"""
import sys
import time
from collections import Counter
from functools import lru_cache
from itertools import product
from math import gcd

START = time.time()


def say(*args):
    print(*args, "[%.0f s]" % (time.time() - START), flush=True)


# ------------------------------------------------------------------------------------------------------
# Finite abelian 2-groups.  A group is the sorted tuple of the orders of its cyclic factors, and its
# elements are tuples.
# ------------------------------------------------------------------------------------------------------
def elements(G):
    return list(product(*[range(n) for n in G]))


def zero(G):
    return (0,) * len(G)


def add(G, x, y):
    return tuple((a + b) % n for a, b, n in zip(x, y, G))


def times(k, G, x):
    return tuple((k * a) % n for a, n in zip(x, G))


def order(G):
    n = 1
    for a in G:
        n *= a
    return n


def log2(n):
    return n.bit_length() - 1


def two_groups(largest):
    """all abelian 2-groups of order at most `largest`"""
    def partitions(k, m):
        if k == 0:
            yield ()
        for i in range(min(k, m), 0, -1):
            for p in partitions(k - i, i):
                yield (i,) + p
    return [tuple(sorted(2 ** i for i in p)) for k in range(log2(largest) + 1) for p in partitions(k, k)]


def torsion(G):
    """the elements x with 2x = 0"""
    return [x for x in elements(G) if times(2, G, x) == zero(G)]


def doubles(G):
    return {times(2, G, x) for x in elements(G)}


def classes_modulo(H, subgroup):
    """dictionary: element of H -> smallest element of its class modulo the subgroup"""
    return {q: min(add(H, q, h) for h in subgroup) for q in elements(H)}


def homomorphisms(domain, G, H, rep):
    """all homomorphisms from the subgroup `domain` of G to the quotient of H that is described by `rep`"""
    homs = [{zero(G): rep[zero(H)]}]
    values = sorted(set(rep.values()))
    for g in domain:
        new = []
        for h in homs:
            if g in h:
                new.append(h)
                continue
            k, x = 1, g
            while x not in h:
                k, x = k + 1, add(G, x, g)
            for v in values:
                if rep[times(k, H, v)] != h[x]:
                    continue
                extended = {}
                for a, b in h.items():
                    for _ in range(k):
                        extended[a] = b
                        a, b = add(G, a, g), rep[add(H, b, v)]
                new.append(extended)
        homs = new
    return homs


@lru_cache(None)
def hom(G, H):
    return homomorphisms(elements(G), G, H, {q: q for q in elements(H)})


@lru_cache(None)
def automorphisms(G):
    return [f for f in hom(G, G) if len(set(f.values())) == len(f)]


# ------------------------------------------------------------------------------------------------------
# Systems (M, N, P, s, t, u, v)
# ------------------------------------------------------------------------------------------------------
def pairs_s_t(M, N, P):
    """the pairs (s, t) with t(s(x)) in 2P for all x with 2x = 0: condition (1.2)"""
    for s in hom(M, N):
        if any(s[x] != zero(N) for x in doubles(M)):
            continue
        for t in hom(N, P):
            if any(t[y] != zero(P) for y in doubles(N)):
                continue
            if all(t[s[x]] in doubles(P) for x in torsion(M)):
                yield s, t


def pairs_u_v(M, N, P, s, t):
    """the lists of all u and of all v that satisfy the relations (1.1)"""
    mod_t, mod_2 = classes_modulo(P, set(t.values())), classes_modulo(P, doubles(P))
    kernel = [x for x in elements(M) if s[x] == zero(N)]
    U = [u for u in homomorphisms(torsion(M), M, P, mod_t)
         if all(times(2, P, u[x]) == t[s[x]] for x in torsion(M))]
    V = [v for v in homomorphisms(kernel, M, P, mod_2)
         if all(v[times(2, M, y)] == mod_2[t[s[y]]] for y in elements(M))]
    return U, V


def rank_d(M, N, P, system):
    """d(S) = dim Ker(t) + dim Ker(u) - dim sbar(Ker(u)), formula (1.3)"""
    s, t, u, v = system
    ker_t = log2(sum(1 for q in t if q == zero(P)) // len(doubles(N)))
    ker_u = [i for i in range(len(u)) if u[i] == zero(P)]
    mod_2 = classes_modulo(N, doubles(N))
    return ker_t + log2(len(ker_u)) - log2(len({mod_2[s[i]] for i in ker_u}))


def isomorphism_classes(M, N, P, keep=lambda s, t, u, v: True):
    """one system for each isomorphism class; s, t, u, v are written as tuples of values"""
    EM, EN = elements(M), elements(N)
    left = set()
    for s, t in pairs_s_t(M, N, P):
        U, V = pairs_u_v(M, N, P, s, t)
        for u in U:
            for v in V:
                if keep(s, t, u, v):
                    left.add((tuple(s[x] for x in EM), tuple(t[y] for y in EN),
                              tuple(u.get(x) for x in EM), tuple(v.get(x) for x in EM)))
    place_M, place_N = {x: i for i, x in enumerate(EM)}, {y: i for i, y in enumerate(EN)}
    mod_2 = classes_modulo(P, doubles(P))
    result = []
    while left:
        first = left.pop()
        result.append(first)
        todo = [first]
        while todo:
            s, t, u, v = todo.pop()
            images = []
            for f in automorphisms(M):
                p = [place_M[f[x]] for x in EM]
                images.append((tuple(s[i] for i in p), t, tuple(u[i] for i in p), tuple(v[i] for i in p)))
            for f in automorphisms(N):
                inverse = {b: a for a, b in f.items()}
                images.append((tuple(f[y] for y in s), tuple(t[place_N[inverse[y]]] for y in EN), u, v))
            for f in automorphisms(P):
                t2 = tuple(f[q] for q in t)
                mod_t = classes_modulo(P, set(t2))
                images.append((s, t2, tuple(None if q is None else mod_t[f[q]] for q in u),
                               tuple(None if q is None else mod_2[f[q]] for q in v)))
            for image in images:
                if image in left:
                    left.discard(image)
                    todo.append(image)
    return result


# ------------------------------------------------------------------------------------------------------
# The indecomposable polyhedra of Baues and Hennes.  A word is a path.  Its vertices are cells of the
# dimensions n, ..., n+3 ("levels" 0 to 3), and its letters are the attaching maps between them:
#   r: level 1 on level 0, degree r      t: level 2 on level 1, degree t      s: level 3 on level 2, degree s
#   eta: level 2 on level 0, by eta      xi: level 3 on level 1, by eta       eps: level 3 on level 0, by eta^2
# ------------------------------------------------------------------------------------------------------
LEVELS = {'xi': (1, 3), 'eta': (0, 2), 'eps': (0, 3), 's': (2, 3), 'r': (0, 1), 't': (1, 2)}
INFINITY = 10 ** 9


def levels(word, start):
    result = [start]
    for letter in word:
        a, b = LEVELS[letter[0]]
        assert result[-1] in (a, b)
        result.append(b if result[-1] == a else a)
    return result


def invariant_factors(rows, n):
    """orders of the cyclic factors of Z^n / rows, sorted; 0 means an infinite factor, trivial ones are left out"""
    A = [list(r) for r in rows if any(r)]
    result = []
    while A and n:
        _, i, j = min((abs(v), i, j) for i, r in enumerate(A) for j, v in enumerate(r) if v)
        A[0], A[i] = A[i], A[0]
        for r in A:
            r[0], r[j] = r[j], r[0]
        for i in range(1, len(A)):
            q = A[i][0] // A[0][0]
            A[i] = [a - q * b for a, b in zip(A[i], A[0])]
        for j in range(1, n):
            q = A[0][j] // A[0][0]
            for r in A:
                r[j] -= q * r[0]
        if any(A[0][1:]) or any(r[0] for r in A[1:]):
            continue
        bad = next((r for r in A[1:] if any(v % A[0][0] for v in r)), None)
        if bad:
            A[0] = [a + b for a, b in zip(A[0], bad)]
            continue
        result.append(abs(A[0][0]))
        A = [r[1:] for r in A[1:] if any(r[1:])]
        n -= 1
    return tuple(sorted([r for r in result if r != 1] + [0] * n))


def homotopy_groups(word, start):
    """pi_n, pi_{n+1}, pi_{n+2} of the polyhedron X(word), from the cells"""
    level = levels(word, start)
    at = [{} for _ in level]                                   # at[i][letter] = (other end, degree)
    for k, letter in enumerate(word):
        degree = letter[1] if len(letter) > 1 else None
        at[k][letter[0]], at[k + 1][letter[0]] = (k + 1, degree), (k, degree)
    cells = lambda j: [i for i in range(len(level)) if level[i] == j]
    X, C, E = cells(0), cells(2), cells(3)
    Y = [i for i in cells(1) if 'r' not in at[i]]              # cells of level 1 that are cycles
    R = [i for i in cells(1) if 'r' in at[i]]                  # cells of level 1 on a cell of level 0

    def group(names, relations):
        place = {a: i for i, a in enumerate(names)}
        rows = []
        for relation in relations:
            row = [0] * len(names)
            for a, k in relation:
                row[place[a]] += k
            rows.append(row)
        return invariant_factors(rows, len(names))

    pi0 = group(X, [[(at[i]['r'][0], at[i]['r'][1])] for i in R])
    # pi_1: generated by eta x and y
    relations = [[(('eta', x), 2)] for x in X]
    for c in C:
        relation = []
        if 't' in at[c]:
            relation.append((('y', at[c]['t'][0]), at[c]['t'][1]))
        if 'eta' in at[c]:
            relation.append((('eta', at[c]['eta'][0]), 1))
        relations.append(relation)
    pi1 = group([('eta', x) for x in X] + [('y', y) for y in Y], relations)
    # pi_2: generated by eta^2 x, eta y, an element over eta for each cell in R (twice this element is
    # eta^2 x if r = 2 and 0 if r > 2), and an element for each cell c without t (it is twice c if c has eta)
    names = ([('eta2', x) for x in X] + [('etatilde', i) for i in R] + [('eta', y) for y in Y]
             + [('c', c) for c in C if 't' not in at[c]])
    relations = [[(('eta2', x), 2)] for x in X] + [[(('eta', y), 2)] for y in Y]
    for i in R:
        x, r = at[i]['r']
        relations.append([(('etatilde', i), 2)] + ([(('eta2', x), -1)] if r == 2 else []))
    for c in C:                                                # eta times the attaching map of c
        relation = []
        if 't' in at[c]:
            relation.append((('eta', at[c]['t'][0]), at[c]['t'][1]))
        if 'eta' in at[c]:
            relation.append((('eta2', at[c]['eta'][0]), 1))
        relations.append(relation)
    for e in E:                                                # the attaching map of e
        relation = []
        if 's' in at[e]:
            c, s = at[e]['s']
            relation.append((('c', c), s // 2 if 'eta' in at[c] else s))
        if 'xi' in at[e]:
            i = at[e]['xi'][0]
            relation.append((('etatilde' if i in R else 'eta', i), 1))
        if 'eps' in at[e]:
            relation.append((('eta2', at[e]['eps'][0]), 1))
        relations.append(relation)
    return pi0, pi1, group(names, relations)


def rank_of_last_homology(word, start):
    """rank of H_{n+3}: the number of cells of level 3 without a letter s"""
    level = levels(word, start)
    return sum(1 for i, j in enumerate(level) if j == 3 and not any(a[0] == 's' for a in word[max(0, i - 1):i + 1]))


def tails(first, number_r, number_s, values):
    """all pieces, also the empty one, of the sequence xi, s, eta, r, xi, s, eta, r, ... that begin with `first`"""
    sequence = ['xi', 's', 'eta', 'r']
    result = [[]]

    def extend(word, k, nr, ns):
        a = sequence[k % 4]
        for v in values if a in 'rs' else [None]:
            if (a == 'r' and not nr) or (a == 's' and not ns):
                continue
            longer = word + [(a,) if v is None else (a, v)]
            result.append(longer)
            extend(longer, k + 1, nr - (a == 'r'), ns - (a == 's'))
    extend([], sequence.index(first), number_r, number_s)
    return result


def is_special(a, b):
    """the condition of Definition 10.2.1 on the words  a eps b;  a is given from the middle to the left"""
    def numbers(w):
        s, r = [x[1] for x in w if x[0] == 's'], [x[1] for x in w if x[0] == 'r']
        if w and w[-1][0] == 'xi':
            s.append(INFINITY)
        if w and w[-1][0] == 'eta':
            r.append(INFINITY)
        return s + [1] * 12, r + [1] * 12
    if not b and a == [('r', 2), ('xi',)]:
        return False
    if not a and b == [('s', 2), ('eta',)]:
        return False
    if a and b:
        (sa, ra), (sb, rb) = numbers(a), numbers(b)
        if sb[0] == 2:
            left, right = [2 * rb[0]], [ra[0]]
            for i in range(1, 8):
                left += [-sb[i], rb[i]]
                right += [-sa[i - 1], ra[i]]
            if ra[0] < 4 or not left < right:
                return False
        if ra[0] == 2:
            left, right = [-sb[0]], [-2 * sa[0]]
            for i in range(1, 8):
                left += [rb[i - 1], -sb[i]]
                right += [ra[i], -sa[i]]
            if sb[0] < 4 or not left < right:
                return False
    return True


def cyclic_factors(v):
    """number of the indecomposable automorphisms of F_2^v up to conjugation: powers of irreducible
    polynomials different from T"""
    def mobius(k):
        m, p = 1, 2
        while k > 1:
            if k % p == 0:
                k //= p
                if k % p == 0:
                    return 0
                m = -m
            p += 1
        return m

    def irreducible(d):
        return sum(mobius(d // e) * 2 ** e for e in range(1, d + 1) if d % e == 0) // d
    return sum(irreducible(d) - (d == 1) for d in range(1, v + 1) if v % d == 0)


def indecomposables(largest):
    """(pi_n, pi_{n+1}, pi_{n+2}, rank of H_{n+3}) for all indecomposable polyhedra whose groups are 2-groups
    of order at most `largest`; the sphere S^{n+3} is left out"""
    powers = [2 ** i for i in range(1, log2(largest) + 1)]
    m = len(powers)
    values = powers + [2 * largest]
    found = [((r,), (2,), (4,) if r == 2 else (2, 2), 0) for r in powers]            # Moore spaces
    found += [((), (t,), (2,), 0) for t in powers] + [((), (), (s,), 0) for s in powers]
    words = set()
    for first, start in (('xi', 1), ('s', 3), ('eta', 2), ('r', 0)):                  # basic words
        for w in tails(first, m, m + 1, values):
            if any(a[0] in ('xi', 'eta') for a in w):
                words.add((tuple(w), start))
    few = lambda w: sum(a[0] == 'r' for a in w) <= m
    for a in tails('eta', m, m + 1, values):                                          # central words
        for b in tails('xi', m, m + 1, values):
            if (a or b) and few(a + b):
                for t in values:
                    words.add((tuple(a[::-1] + [('t', t)] + b), levels(a, 2)[-1]))
    for a in tails('r', m, m + 1, values):                                            # epsilon-words
        for b in tails('s', m, m + 1, values):
            if few(a + b) and is_special(a, b):
                words.add((tuple(a[::-1] + [('eps',)] + b), levels(a, 0)[-1]))
    # basic words are listed once: a word and the same word read from right to left are the same path
    canonical = {}
    for w, start in words:
        back = (w[::-1], levels(w, start)[-1])
        canonical[min((w, start), back)] = None
    for w, start in canonical:
        found.append(homotopy_groups(w, start) + (rank_of_last_homology(w, start),))
    for p in range(1, m + 1):                                                         # cyclic words
        seen = set()
        for w in product(product(powers, powers), repeat=p):
            rotations = [w[i:] + w[:i] for i in range(p)]
            if min(rotations) in seen or len(set(rotations)) < p:
                continue
            seen.add(min(rotations))
            for v in range(1, m + 1):
                M = tuple(sorted(r for s, r in w for _ in range(v)))
                P = tuple(sorted(s for s, r in w for _ in range(v)))
                found += [(M, (), P, 0)] * cyclic_factors(v)
    return [f for f in found if all(0 not in g and order(g) <= largest for g in f[:3])]


def count_sums(target, types):
    """number of sums of indecomposable types with the homotopy groups `target`, for each rank of H_{n+3}"""
    def subtract(a, b):
        a = Counter(a)
        a.subtract(b)
        return None if any(k < 0 for k in a.values()) else tuple(sorted(a.elements()))
    types = [f for f in types if all(subtract(target[i], f[i]) is not None for i in range(3))]

    @lru_cache(None)
    def count(i, rest):
        if not any(rest):
            return ((0, 1),)
        if i == len(types):
            return ()
        total = Counter(dict(count(i + 1, rest)))
        smaller = tuple(subtract(rest[j], types[i][j]) for j in range(3))
        if None not in smaller:
            for rank, number in count(i, smaller):
                total[rank + types[i][3]] += number
        return tuple(sorted(total.items()))
    return dict(count(0, tuple(target)))


def part_A(largest):
    print("Part A: groups of order at most %d" % largest)
    types = indecomposables(largest)
    say("indecomposable types:", len(types))
    groups = two_groups(largest)
    total = different = 0
    for M, N, P in product(groups, repeat=3):
        ours = Counter(rank_d(M, N, P, S) for S in isomorphism_classes(M, N, P))
        theirs = count_sums((M, N, P), types)
        total += sum(ours.values())
        if dict(ours) != theirs:
            different += 1
            say("DIFFERENT", M, N, P, dict(ours), theirs)
    say("triples of groups: %d, different: %d, homotopy types without S^{n+3}: %d" % (len(groups) ** 3, different, total))
    assert not different


def part_B():
    print("Part B: H_n = Z/2 (the 3-part splits off), H_{n+1} = Z/2, H_{n+2} = Z/2, H_{n+3} = Z")
    M, result = (2,), Counter()
    for N in ((2,), (4,), (2, 2)):
        for P in two_groups(16):
            def right_homology(s, t, u, v):
                image = {add(P, u[x], h) for x in torsion(M) for h in t.values()}      # of H_3(Y_1) in P
                kernel = sum(1 for x in elements(M) if s[x] == zero(N)) // len(doubles(M))
                return order(N) == 2 * len(set(s.values())) and order(P) // len(image) * kernel == 2
            result[N] += sum(1 for S in isomorphism_classes(M, N, P, right_homology) if rank_d(M, N, P, S) <= 1)
    say(dict(result), "together", sum(result.values()))
    assert sum(result.values()) == 24


def part_C():
    print("Part C: cyclic groups of the orders 2, 4, 8, 16")
    numbers = {G: len(isomorphism_classes(*G)) for G in product([(2,), (4,), (8,), (16,)], repeat=3)}
    say("numbers of Picard 2-categories:", dict(Counter(numbers.values())), "for the orders 2, 2, 2:", numbers[(2,), (2,), (2,)])
    assert all(k == (8 if G == ((2,), (2,), (2,)) else 9) for G, k in numbers.items())


def part_D(largest):
    """The space of all Picard 2-categories with the homotopy groups M, N, P and given s and t has a homotopy
    cardinality.  By the Postnikov tower it is
       |Hom(M,N)| / |Ext(M,N)|  *  #{k over t}  *  |[Y1, S HP]| / ( |[Y1, S^2 HP]| |Hom(M,P)| ),
    where S is the suspension.  By Theorem 1.1 it is the sum over the pairs (u, v) of
       |[S Y, Y]| / ( |K| |Hom(M,P)| )."""
    print("Part D: product of the orders at most %d" % largest)
    triples = 0
    for M, N, P in product([(2,), (4,), (8,), (2, 2), (2, 4)], repeat=3):
        if order(M) * order(N) * order(P) > largest:
            continue
        triples += 1
        ext_order = lambda A, B: order([gcd(a, b) for a in A for b in B])
        mod_2P, mod_2N = classes_modulo(P, doubles(P)), classes_modulo(N, doubles(N))

        def ext(A, B):                              # Ext(Z/m, B) = B/mB
            parts = [sorted(set(classes_modulo(B, {times(a, B, b) for b in elements(B)}).values())) for a in A]
            return list(product(*parts))

        def pull_back(e, x, A, B, mod):             # along Z/2 -> A, 1 -> x, with values in B/2B
            y = zero(B)
            for a, xi, b in zip(A, x, e):
                y = add(B, y, times(2 * xi // a, B, b))
            return mod[y]
        basis = [tuple(int(i == j) for i in range(len(M))) for j in range(len(M))]
        killed_by_2 = sum(1 for f in hom(M, P) if all(f[x] == zero(P) for x in doubles(M)))     # Hom(M/2M, P)
        for s, t in pairs_s_t(M, N, P):
            U, V = pairs_u_v(M, N, P, s, t)
            # Theorem 1.3(b)
            quotient_1 = sum(1 for b in ext(N, P) if all(pull_back(b, s[x], N, P, mod_2P) == zero(P) for x in basis))
            quotient_2 = sum(1 for a in ext(M, N)
                             if all(t[pull_back(a, x, M, N, mod_2N)] == zero(P) for x in torsion(M)))
            image = {tuple(add(P, t[f[x]], g[s[x]]) for x in basis) for f in hom(M, N) for g in hom(N, P)}
            K = quotient_1 * quotient_2 * (killed_by_2 // len(image))
            # Theorem 1.3(a)
            loops = ext_order(M, P) * sum(1 for f in hom(M, N) for g in hom(N, P) if all(g[s[x]] == t[f[x]] for x in basis))
            # the Postnikov tower
            zero_on_s = sum(1 for g in hom(N, P) if all(g[s[x]] == zero(P) for x in basis))
            Y1_1 = ext_order(M, P) * zero_on_s
            Y1_2 = killed_by_2 * zero_on_s // len(hom(N, P)) * quotient_1
            kernel = sum(1 for x in elements(M) if s[x] == zero(N)) // len(doubles(M))
            over_t = (len(torsion(P)) ** log2(len(torsion(M)))
                      * (order(P) // len(doubles(P))) ** log2(kernel))                          # Corollary 4.1
            assert (len(hom(M, N)) * over_t * Y1_1 * K == len(U) * len(V) * loops * ext_order(M, N) * Y1_2), (M, N, P, s, t)
    say("triples of groups: %d, the order of K agrees for every pair (s, t)" % triples)


if __name__ == "__main__":
    part_A(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
    part_B()
    part_C()
    part_D(int(sys.argv[2]) if len(sys.argv) > 2 else 256)
