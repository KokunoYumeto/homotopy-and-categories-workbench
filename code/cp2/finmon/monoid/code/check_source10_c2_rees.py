#!/usr/bin/env python3
"""Independent direct-multiplier census and exact bar check for C2-Rees order10."""
import argparse
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def rank_q(rows, dimension):
    """Primitive integer elimination; no modular-rank assumption."""
    basis = {}
    for original in rows:
        v = list(original)
        for pivot in sorted(basis):
            if v[pivot]:
                row = basis[pivot]
                a, b = v[pivot], row[pivot]
                v = [b * x - a * y for x, y in zip(v, row)]
                common = math.gcd(*v)
                if common:
                    v = [x // common for x in v]
        pivot = next((i for i in range(dimension) if v[i]), None)
        if pivot is not None:
            common = math.gcd(*v)
            v = [x // common for x in v]
            if v[pivot] < 0:
                v = [-x for x in v]
            basis[pivot] = v
    return len(basis)


def bar_h2(table):
    n = len(table)
    pairs = list(itertools.product(range(1, n), repeat=2))
    position = {p: i for i, p in enumerate(pairs)}
    d2 = []
    for a, b in pairs:
        row = [0] * (n - 1)
        row[a - 1] += 1
        row[b - 1] += 1
        if table[a][b]:
            row[table[a][b] - 1] -= 1
        d2.append(row)
    d3 = []
    for a, b, c in itertools.product(range(1, n), repeat=3):
        row = [0] * len(pairs)
        for pair, sign in [((b, c), 1), ((table[a][b], c), -1),
                           ((a, table[b][c]), 1), ((a, b), -1)]:
            if 0 not in pair:
                row[position[pair]] += sign
        d3.append(row)
    r2, r3 = rank_q(d2, n - 1), rank_q(d3, len(pairs))
    return len(pairs) - r2 - r3, [r2, r3]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("catalog", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.catalog.read_text())
    expected = {(r["sandwich_bit"], r["canonical_table"]): r for r in data["classes"]}
    require(len(expected) == len(data["classes"]), "duplicate catalog row")
    counts = Counter()
    receipts = []
    complete_keys = set()
    for bit in (0, 1):
        def encode(i, g, j):
            return 1 + 4 * i + 2 * g + j

        def decode(x):
            z = x - 1
            return z // 4, (z // 2) % 2, z % 2

        ideal = range(1, 9)
        product = {}
        for x, y in itertools.product(ideal, repeat=2):
            i, g, j = decode(x)
            k, h, l = decode(y)
            product[x, y] = encode(i, (g + h + bit * j * k) % 2, l)
        idempotents = [x for x in ideal if product[x, x] == x]
        others = [x for x in ideal if x not in idempotents]
        idempotents_closed = all(product[x, y] in idempotents
                                 for x in idempotents for y in idempotents)
        require(idempotents_closed == (bit == 0), "the two ideal types differ")
        # Any ideal automorphism must permute the literal idempotent set and
        # its complement. Enumerate every such bijection; use no Rees-map form.
        autos = []
        for pi, po in itertools.product(itertools.permutations(idempotents),
                                        itertools.permutations(others)):
            rename = dict(zip(idempotents + others, pi + po))
            if all(rename[product[x, y]] == product[rename[x], rename[y]]
                   for x, y in itertools.product(ideal, repeat=2)):
                autos.append((0,) + tuple(rename[x] for x in ideal) + (9,))
        # A left multiplier is fixed by its images on the two row generators.
        # Generate these from arbitrary ideal values and check every equation.
        lefts, rights = set(), set()
        for values in itertools.product(ideal, repeat=2):
            left = []
            right = []
            for x in ideal:
                i, g, j = decode(x)
                h = encode(0, g, 0)
                left.append(product[product[values[i], h], encode(0, 0, j)])
                right.append(product[product[encode(i, 0, 0), h], values[j]])
            if all(left[product[x, y] - 1] == product[left[x - 1], y]
                   for x, y in itertools.product(ideal, repeat=2)):
                lefts.add(tuple(left))
            if all(right[product[x, y] - 1] == product[x, right[y - 1]]
                   for x, y in itertools.product(ideal, repeat=2)):
                rights.add(tuple(right))
        labelled = set()
        orbits = Counter()
        compatible = 0
        for left, right in itertools.product(sorted(lefts), sorted(rights)):
            if not all(product[right[x - 1], y] == product[x, left[y - 1]]
                       for x, y in itertools.product(ideal, repeat=2)):
                continue
            if not all(left[right[x - 1] - 1] == right[left[x - 1] - 1] for x in ideal):
                continue
            compatible += 1
            for square in reversed(range(10)):
                table = [[-1] * 10 for _ in range(10)]
                for x in range(10):
                    table[x][0] = table[0][x] = x
                for x, y in itertools.product(ideal, repeat=2):
                    table[x][y] = product[x, y]
                for x in ideal:
                    table[9][x], table[x][9] = left[x - 1], right[x - 1]
                table[9][9] = square
                associative = True
                for a, b, c in itertools.product(range(10), repeat=3):
                    counts["candidate_associativity_equations"] += 1
                    if table[table[a][b]][c] != table[a][table[b][c]]:
                        associative = False
                        break
                if not associative:
                    continue
                word = "".join(map(str, itertools.chain.from_iterable(table)))
                require(word not in labelled, "unique literal multiplier table")
                labelled.add(word)
                keys = []
                for p in autos:
                    target = [0] * 100
                    for a, b in itertools.product(range(10), repeat=2):
                        target[10 * p[a] + p[b]] = p[table[a][b]]
                    keys.append("".join(map(str, target)))
                canonical = min(keys)
                orbits[canonical] += 1
                require((bit, canonical) in expected, "missing ordinary class")
                # Inspect the ideal directly from all principal two-sided ideals.
                principals = [
                    {table[table[a][x]][b] for a, b in itertools.product(range(10), repeat=2)}
                    for x in range(10)
                ]
                require(set.intersection(*principals) == set(ideal), "literal minimal ideal")
                # Collapse exactly the C2 coordinate, checking every quotient product.
                quotient_map = [0] + [1 + 2 * decode(x)[0] + decode(x)[2] for x in ideal] + [5]
                quotient = [[None] * 6 for _ in range(6)]
                for a, b in itertools.product(range(10), repeat=2):
                    i, j, value = quotient_map[a], quotient_map[b], quotient_map[table[a][b]]
                    require(quotient[i][j] in (None, value), "group-collapse congruence")
                    quotient[i][j] = value
                    counts["group_quotient_product_equations"] += 1
                betti, ranks = bar_h2(quotient)
                require(betti == expected[bit, canonical]["H2_Q"], "exact quotient bar H2")
                counts["exact_bar_homology_checks"] += 1
                complete_keys.add((bit, canonical))
        family = next(f for f in data["families"] if f["sandwich_bit"] == bit)
        require(sorted(autos) == sorted(map(tuple, family["ideal_automorphisms"])), "full ideal automorphisms")
        require(compatible == family["compatible_actors"], "compatible multiplier-pair count")
        require(len(labelled) == family["labelled_associative_tables"], "literal table count")
        require(len(orbits) == family["ordinary_classes"], "ordinary class count")
        require(hashlib.sha256(("\n".join(sorted(labelled)) + "\n").encode()).hexdigest()
                == family["labelled_set_sha256"], "exact literal set digest")
        for word, multiplicity in orbits.items():
            require(expected[bit, word]["labelled_orbit_size"] == multiplicity, "ordinary orbit multiplicity")
        receipts.append({
            "sandwich_bit": bit,
            "all_left_multipliers": len(lefts),
            "all_right_multipliers": len(rights),
            "compatible_pairs": compatible,
            "ideal_automorphisms": len(autos),
            "literal_tables": len(labelled),
            "ordinary_classes": len(orbits),
            "positive_H2_classes": sum(expected[bit, w]["H2_Q"] > 0 for w in orbits),
        })
    require(complete_keys == set(expected), "complete class coverage")
    positive = sum(r["H2_Q"] > 0 for r in expected.values())
    require(positive == data["positive_H2_classes"], "total positive count")
    result = {
        "status": "PASS_COMPLETE_C2_REES_ORDER10_SOURCE_SCOPE",
        "ordinary_classes": len(expected),
        "positive_H2_classes": positive,
        "families": receipts,
        "checks": dict(counts),
        "input_sha256": hashlib.sha256(args.catalog.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_sha256": data["source_sha256"],
        "scope": "Complete nontrivial-minimal-group source portion at order10; no band source or biset profile is certified.",
    }
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
