#!/usr/bin/env python3
"""Independent normalized-nerve H4(F2) check of literal profile251 categories.

No producer imports, Tor formula, supplied pivots, or homology ranks are used
in construction or elimination. Products are chronological: T[a][b]=b o a.
"""
import argparse
import hashlib
import itertools
import json
import time
from datetime import datetime, timezone
from pathlib import Path


def ref(path):
    path = Path(path).absolute()
    b = path.read_bytes()
    return dict(path=str(path), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def checked(record):
    p = Path(record['path'])
    now = ref(p)
    assert now['sha256'] == record['sha256'] and now['bytes'] == record['bytes']
    return p


def save_new(path, value):
    with Path(path).open('x') as f:
        json.dump(value, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')


def literal_category(actor_input, complement):
    actors = [(tuple(a), tuple(b)) for a, b in actor_input['actors']]
    lookup = {a: i for i, a in enumerate(actors)}
    assert len(lookup) == len(actors)
    assert actors[0] == (tuple(range(4)), tuple(range(4)))
    assert set(actors[1:17]) == {( (i,)*4, (j,)*4 ) for i in range(4) for j in range(4)}
    products = []
    for s, t in actors:
        row = []
        for u, v in actors:
            a = (tuple(s[u[i]] for i in range(4)), tuple(v[t[i]] for i in range(4)))
            row.append(lookup[a])
        products.append(row)
    assert products == actor_input['table']
    C = tuple(complement)
    assert len(C) == len(set(C)) == 8 and C == tuple(sorted(C)) and C[0] == 0
    assert not (set(C) & set(range(1, 17)))
    assert all(products[a][b] in C for a in C for b in C)
    # Three identities, seven middle loops, four arrows in each adjacent stalk,
    # and the one long arrow. The order is part of this certificate's schema.
    ends = [(0, 0), (1, 1), (2, 2)] + [(1, 1)]*7 + [(0, 1)]*4 + [(1, 2)]*4 + [(0, 2)]
    amid = {0: 1, **{a: i+3 for i, a in enumerate(C[1:])}}
    midactor = {b: a for a, b in amid.items()}
    T = [[-1]*19 for _ in range(19)]
    for a, (u, v) in enumerate(ends):
        for b, (w, z) in enumerate(ends):
            if v != w:
                continue
            if a < 3:
                c = b
            elif b < 3:
                c = a
            elif a in midactor and b in midactor:
                c = amid[products[midactor[b]][midactor[a]]]
            elif 10 <= a < 14 and b in midactor:
                c = 10 + actors[midactor[b]][0][a-10]
            elif a in midactor and 14 <= b < 18:
                c = 14 + actors[midactor[a]][1][b-14]
            elif 10 <= a < 14 and 14 <= b < 18:
                c = 18
            else:
                raise AssertionError(('uncovered product', a, b))
            assert ends[c] == (u, z)
            T[a][b] = c
    return ends, T, len(actors)**2


def acyclic_control(path):
    x = json.loads(Path(path).read_text())
    profile = x['table']['profile']
    assert len(profile) == 10
    ends = [(i, i) for i in range(5)]
    for pair, size in zip(itertools.combinations(range(5), 2), profile):
        assert type(size) is int and size > 0
        ends.extend([pair]*size)
    assert len(ends) == x['arrows'] == 32
    values = iter(x['table']['products'])
    T = [[-1]*32 for _ in range(32)]
    for a, (u, v) in enumerate(ends):
        for b, (w, z) in enumerate(ends):
            if v == w:
                T[a][b] = b if a < 5 else a if b < 5 else next(values)
    assert next(values, None) is None
    return ends, T


def gaussian(columns, rows):
    pivots = [0]*rows
    independent = []
    for col_index, col in enumerate(columns):
        assert 0 <= col < (1 << rows)
        v = col
        while v:
            top = v.bit_length()-1
            if pivots[top]:
                v ^= pivots[top]
            else:
                pivots[top] = v
                independent.append(col_index)
                break
    h = hashlib.sha256()
    width = (rows+7)//8
    for v in pivots:
        h.update(v.to_bytes(width, 'little'))
    return len(independent), independent, h.hexdigest()


def nerve(ends, T, objects):
    n = len(ends)
    assert len(T) == n and all(len(row) == n for row in T)
    assert ends[:objects] == [(i, i) for i in range(objects)]
    typed = associativity = 0
    for a, (u, v) in enumerate(ends):
        for b, (w, z) in enumerate(ends):
            c = T[a][b]
            if v != w:
                assert c == -1
                continue
            assert type(c) is int and 0 <= c < n and ends[c] == (u, z)
            assert a >= objects or c == b
            assert b >= objects or c == a
            typed += 1
            for d, (y, t) in enumerate(ends):
                if z == y:
                    assert T[c][d] == T[a][T[b][d]]
                    associativity += 1
    # Every nondegenerate nerve simplex is exactly a composable list of
    # nonidentity arrows. No distinct-object condition is imposed.
    chains = [[(i,) for i in range(objects)], [(a,) for a in range(objects, n)]]
    next_arrows = {v: [a for a in range(objects, n) if ends[a][0] == v] for v in range(objects)}
    for degree in range(2, 6):
        chains.append([c+(a,) for c in chains[-1] for a in next_arrows[ends[c[-1]][1]]])
    assert all(c == sorted(c) and len(c) == len(set(c)) for c in chains)
    boundaries = [[]]
    ranks = [0]
    data = []
    dd_checked = 0
    for degree in range(1, 6):
        index = {c: i for i, c in enumerate(chains[degree-1])}
        columns = []
        for c in chains[degree]:
            if degree == 1:
                u, v = ends[c[0]]
                boundary = (1 << u) ^ (1 << v)
            else:
                boundary = (1 << index[c[1:]]) ^ (1 << index[c[:-1]])
                for j in range(degree-1):
                    composite = T[c[j]][c[j+1]]
                    assert composite >= 0
                    if composite >= objects:
                        face = c[:j] + (composite,) + c[j+2:]
                        boundary ^= 1 << index[face]
            if degree >= 2:
                second, rest = 0, boundary
                while rest:
                    bit = rest & -rest
                    second ^= boundaries[degree-1][bit.bit_length()-1]
                    rest ^= bit
                assert second == 0, ('nonzero d squared', degree, c)
                dd_checked += 1
            columns.append(boundary)
        rows = len(chains[degree-1])
        rank, pivots, reduced_hash = gaussian(columns, rows)
        width = (rows+7)//8
        digest = hashlib.sha256()
        for col in columns:
            digest.update(col.to_bytes(width, 'little'))
        data.append(dict(degree=degree, rows=rows, columns=len(columns), rank=rank,
                         independent_column_indices=pivots,
                         full_matrix_sha256=digest.hexdigest(), reduced_basis_sha256=reduced_hash,
                         matrix_encoding='lexicographic normalized chains; fixed-width little-endian binary columns'))
        ranks.append(rank)
        boundaries.append(columns)
    betti = [len(chains[j])-ranks[j]-ranks[j+1] for j in range(5)]
    assert all(b >= 0 for b in betti)
    return dict(objects=objects, arrows=n, typed_products=typed, associativity_triples=associativity,
                f_vector=[len(c) for c in chains], boundary_ranks=ranks[1:], betti_0_through_4=betti,
                consecutive_composite_columns_checked=dd_checked, boundary_certificates=data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scope', type=Path, required=True)
    ap.add_argument('--scout', type=Path, required=True)
    ap.add_argument('--positive-control', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    assert not (args.out/'verified.json').exists()
    started = time.monotonic()
    scope = json.loads(args.scope.read_text())
    scout = json.loads(args.scout.read_text())
    assert checked(scout['closed_scope']) == args.scope
    inputs = {}
    candidate_sets = {}
    bindings = [ref(__file__), ref(args.scope), ref(args.scout), ref(args.positive_control)]
    for row in scope['summaries']:
        p = checked(row['data'])
        x = json.loads(p.read_text())
        ip = checked(x['input'])
        inputs[row['orbit']] = json.loads(ip.read_text())
        candidate_sets[row['orbit']] = {tuple(z['complement']) for z in x['exact_eight_rank_one_candidates']}
        assert len(candidate_sets[row['orbit']]) == row['candidates']
        bindings.extend([ref(p), ref(ip)])
    ends, T = acyclic_control(args.positive_control)
    positive = nerve(ends, T, 5)
    assert positive['betti_0_through_4'] == [1, 0, 1, 0, 1]
    save_new(args.out/'positive_control.json', positive)
    records = []
    keys = set()
    for i, r in enumerate(scout['representatives']):
        h, C = r['hull'], tuple(r['complement'])
        assert C in candidate_sets[h] and (h, C) not in keys
        keys.add((h, C))
        ends, T, actor_equations = literal_category(inputs[h], C)
        result = nerve(ends, T, 3)
        assert result['f_vector'] == [3, 16, 121, 847, 5929, 41503]
        assert result['betti_0_through_4'][2:] == r['betti_2_3_4']
        assert result['betti_0_through_4'][4] == 0
        result.update(hull=h, complement=list(C), endpoints=ends, chronological_products=T,
                      actor_product_equations=actor_equations, symmetry_orbit_size=r['symmetry_orbit_size'])
        p = args.out/f'category_{i+1:02d}.json'
        save_new(p, result)
        records.append(dict(hull=h, complement=list(C), betti=result['betti_0_through_4'],
                            ranks=result['boundary_ranks'], result=ref(p)))
        print(json.dumps(dict(index=i+1, hull=h, ranks=result['boundary_ranks'], betti=result['betti_0_through_4'])), flush=True)
    assert len(records) == 11 and sum(r['symmetry_orbit_size'] for r in scout['representatives']) == 124
    result = dict(status='PASS_ELEVEN_ACTUAL_CATEGORY_NORMALIZED_NERVE_H4_F2_ZERO',
                  utc=datetime.now(timezone.utc).isoformat(), inputs=bindings,
                  profile=[1, 8, 1, 4, 4, 1], representatives=records,
                  positive_control=ref(args.out/'positive_control.json'),
                  scope='Exactly the eleven listed literal actual three-object categories. Exhaustiveness of the124-complement symmetry reduction and the prior149-hull mathematical partition are separate proof inputs. No Tor implementation or supplied pivot witness was used.',
                  seconds=time.monotonic()-started)
    save_new(args.out/'verified.json', result)
    print(json.dumps(ref(args.out/'verified.json')), flush=True)


if __name__ == '__main__':
    main()
