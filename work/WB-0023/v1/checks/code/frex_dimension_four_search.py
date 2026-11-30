#!/usr/bin/env python3
"""Exploratory finite search; absence of a dual is not category exactness.

For a prescribed order on F_2^4, test whether a linear combination of
natural-order plane-marginal differences is identically one over F_p.
This file does not claim to classify the reference orders in dimension four.
"""
import argparse
import itertools
import json
from pathlib import Path
import random
import time

import numpy as np


def all_natural_ranks():
    ranks = []
    for a, b, c, d in itertools.permutations(range(1, 16), 4):
        values = [0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c,
                  d, a ^ d, b ^ d, a ^ b ^ d, c ^ d,
                  a ^ c ^ d, b ^ c ^ d, a ^ b ^ c ^ d]
        if len(set(values)) == 16:
            r = [0] * 16
            for i, x in enumerate(values):
                r[x] = i
            ranks.append(r)
    assert len(ranks) == 20160
    return np.array(ranks, dtype=np.int16)


def equations(reference, ranks):
    pos = {x: i for i, x in enumerate(reference)}
    triples = sorted({tuple(sorted((a, b, a ^ b), key=pos.__getitem__))
                      for a in range(1, 16) for b in range(a + 1, 16)})
    assert len(triples) == 35
    ordering = np.argsort(ranks[:, np.array(triples)], axis=2)
    code = ordering[:, :, 0] * 9 + ordering[:, :, 1] * 3 + ordering[:, :, 2]
    codes = [a * 9 + b * 3 + c for a, b, c in itertools.permutations(range(3))]
    lookup = np.zeros(27, dtype=np.int16)
    for i, c in enumerate(codes):
        lookup[c] = i
    types = lookup[code]
    matrix = np.zeros((20160, 205), dtype=np.int16)
    row = np.arange(20160)
    for i in range(1, 35):
        matrix[row, (i - 1) * 6 + types[:, i]] += 1
        matrix[row, (i - 1) * 6 + types[:, 0]] -= 1
    matrix[:, -1] = 1
    return triples, matrix


def solve(matrix, p):
    a = matrix.copy() % p
    rank, pivots = 0, []
    for j in range(a.shape[1] - 1):
        nz = np.flatnonzero(a[rank:, j])
        if len(nz) == 0:
            continue
        k = rank + int(nz[0])
        a[[rank, k]] = a[[k, rank]]
        a[rank, j:] = a[rank, j:] * pow(int(a[rank, j]), -1, p) % p
        a[rank + 1:, j:] = (a[rank + 1:, j:]
                                - a[rank + 1:, j:j + 1] * a[rank, j:]) % p
        pivots.append(j)
        rank += 1
    if np.any(a[rank:, -1]):
        return rank, None
    z = np.zeros(a.shape[1] - 1, dtype=np.int64)
    for i, j in reversed(list(enumerate(pivots))):
        z[j] = (int(a[i, -1]) - int(a[i, :-1] @ z)) % p
    assert np.all(matrix[:, :-1] @ z % p == 1)
    return rank, list(map(int, z))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--samples', type=int, default=8)
    parser.add_argument('--primes', type=int, nargs='+', default=[2, 3, 5])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    out = args.output or (Path(__file__).resolve().parents[1] / 'experiments'
                          / 'frex_dimension_four_search.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    ranks = all_natural_ranks()
    rng = random.Random(20261127)
    records = []
    for sample in range(args.samples):
        order = list(range(1, 16))
        if sample:
            rng.shuffle(order)
        triples, matrix = equations(order, ranks)
        outcomes = {}
        for p in args.primes:
            start = time.monotonic()
            rank, dual = solve(matrix, p)
            outcomes[str(p)] = {'rank': rank, 'constant_dual': dual}
            print(json.dumps({'sample': sample, 'prime': p, 'rank': rank,
                              'obstruction': dual is not None,
                              'seconds': round(time.monotonic() - start, 3)}), flush=True)
        records.append({'reference_order': order, 'planes': triples, 'outcomes': outcomes})
        out.write_text(json.dumps({'seed': 20261127, 'scope': 'Exploratory plane-natural-order dual search only.',
                                   'records': records}, indent=2) + '\n')


if __name__ == '__main__':
    main()
