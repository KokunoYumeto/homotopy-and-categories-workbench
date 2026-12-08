"""Finite diagnostics for the actual nerve in Lemma 5.9, with adverse controls.

Run with Python 3; no dependencies or input files. Objects use ordered vertex
sets range(n), and arrows are literal increasing injections. The check covers
every two-graph and every (possibly degenerate) nerve 3-simplex whose target has
at most five vertices. It also constructs the twelve-triangle 2-cycle with its
actual three nerve faces. This is finite evidence, not a proof of all sizes.
Written by /root, GPT-6 Astra Pro, after reading the target proof, 7 Dec 2026.
"""

from collections import Counter
from itertools import combinations, product
import json


def all_twographs(n):
    triples = tuple(combinations(range(n), 3))
    quads = tuple(combinations(range(n), 4))
    answer = []
    for bits in product(range(2), repeat=len(triples)):
        c = dict(zip(triples, bits))
        if all(sum(c[t] for t in combinations(q, 3)) % 2 == 0 for q in quads):
            answer.append(c)
    return answer


def value(c, vertices):
    return 0 if len(set(vertices)) < 3 else c[tuple(sorted(vertices))]


def anchor_twographs(n):
    # A separate enumeration from free pair values away from vertex zero.
    pairs = tuple(combinations(range(1, n), 2))
    answer = set()
    triples = tuple(combinations(range(n), 3))
    for bits in product(range(2), repeat=len(pairs)):
        b = dict(zip(pairs, bits))
        answer.add(tuple(sum(b.get(p, 0) for p in combinations(t, 2)) % 2
                         for t in triples))
    return answer


def coboundary_value(c, maxima):
    return sum(value(c, maxima[:i] + maxima[i + 1:]) for i in range(4)) % 2


def object_id(n, c):
    return (n, tuple(c[t] for t in combinations(range(n), 3)))


def edge(source, target, injection):
    assert len(injection) == source[0]
    assert tuple(sorted(set(injection))) == injection
    assert all(0 <= i < target[0] for i in injection)
    source_colors = dict(zip(combinations(range(source[0]), 3), source[1]))
    target_colors = dict(zip(combinations(range(target[0]), 3), target[1]))
    for t, color in source_colors.items():
        assert value(target_colors, tuple(injection[i] for i in t)) == color
    return (source, target, injection)


def boundary_triangle(triangle):
    p, q, x, f, g = triangle
    return (edge(q, x, g), edge(p, x, tuple(g[i] for i in f)), edge(p, q, f))


def boundary(chain):
    counts = Counter(face for triangle in chain for face in boundary_triangle(triangle))
    return {face: count % 2 for face, count in counts.items() if count % 2}


def phi(triangle):
    p, q, x, f, g = triangle
    c = dict(zip(combinations(range(x[0]), 3), x[1]))
    return value(c, (g[f[-1]], g[-1], x[0] - 1))


def graph_betti(vertices, edges):
    # H_1 of a graph over F_2: E - V + number of connected components.
    parent = {v: v for v in vertices}

    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v

    for u, v in edges:
        parent[find(u)] = find(v)
    components = len({find(v) for v in vertices})
    return len(edges) - len(vertices) + components


def main():
    counts = {}
    checked = 0
    for n in range(1, 6):
        objects = all_twographs(n)
        triples = tuple(combinations(range(n), 3))
        assert {tuple(c[t] for t in triples) for c in objects} == anchor_twographs(n)
        chains = []
        for birth in product(range(4), repeat=n):
            if 0 not in birth:
                continue
            # Images of a three-arrow chain are the four nested nonempty sets.
            subsets = [tuple(i for i, stage in enumerate(birth) if stage <= k)
                       for k in range(4)]
            chains.append(tuple(s[-1] for s in subsets))
        assert len(chains) == 4 ** n - 3 ** n
        for c in objects:
            for maxima in chains:
                assert coboundary_value(c, maxima) == 0
                checked += 1
        counts[str(n)] = {"two_graphs": len(objects), "nerve_3_simplices": len(objects) * len(chains)}

    p = object_id(1, {})
    q = object_id(2, {})
    cycle = []
    for color in range(2):
        x = object_id(3, {(0, 1, 2): color})
        for pair in combinations(range(3), 2):
            for vertex in pair:
                cycle.append((p, q, x, (pair.index(vertex),), pair))
    assert len(cycle) == len(set(cycle)) == 12
    assert boundary(cycle) == {}
    contributions = [phi(t) for t in cycle]
    assert sum(contributions) == 1
    assert sum(contributions) % 2 == 1
    unique = cycle[contributions.index(1)]
    assert unique[3:] == ((0,), (0, 1))
    assert unique[2] == (3, (1,))

    bad_c = {t: int(t == (0, 1, 2)) for t in combinations(range(4), 3)}
    assert coboundary_value(bad_c, (0, 1, 2, 3)) == 1
    punctured = [t for t in cycle if t != unique]
    assert len(boundary(punctured)) == 3

    # A contractible base nerve alone does not establish totality. For the
    # category 0->1, 0->2 the specified set-valued functor has category of
    # elements K_{2,2}; these are actual categories with no nonidentity
    # composable pair, so their nerves are exactly the following graphs.
    base_betti = graph_betti((0, 1, 2), ((0, 1), (0, 2)))
    elements_betti = graph_betti(("0a", "0b", "1*", "2*"),
                                (("0a", "1*"), ("0a", "2*"),
                                 ("0b", "1*"), ("0b", "2*")))
    assert base_betti == 0 and elements_betti == 1

    result = {
        "enumeration": counts,
        "checked_cocycle_values": checked,
        "independent_anchor_enumeration_agrees": True,
        "twelve_triangle_cycle": {
            "triangles": len(cycle),
            "nonzero_boundary_edges": len(boundary(cycle)),
            "integer_count_of_nonzero_phi_terms": sum(contributions),
            "pairing_F2": sum(contributions) % 2,
            "unique_contributing_triangle": unique,
        },
        "adverse_controls": {
            "violating_four_vertex_parity_has_coboundary": 1,
            "omitting_contributing_triangle_leaves_boundary_edges": 3,
            "contractible_base_action_counterexample": {
                "base_graph_H1_F2_dimension": base_betti,
                "elements_graph_H1_F2_dimension": elements_betti,
            },
        },
        "scope": "All targets of size1..5; actual twelve-triangle cycle; no unbounded-size proof claimed.",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
