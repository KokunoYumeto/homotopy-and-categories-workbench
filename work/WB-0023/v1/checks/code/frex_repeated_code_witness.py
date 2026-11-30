#!/usr/bin/env python3
"""Produce exact integer kernel vectors from modularly chosen rational bases."""
import argparse
import itertools
import json
import math
import random
from pathlib import Path

from flint import fmpz_mat, nmod_mat

from frex_repeated_code_lift import codes, matrix


def pivots(a, p):
    h, rank = nmod_mat(a, p).rref()
    return [next(j for j in range(h.ncols()) if h[i, j])
            for i in range(rank)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dimension', type=int, default=4)
    parser.add_argument('--all-permutations', action='store_true')
    parser.add_argument('--prime', type=int, default=3)
    parser.add_argument('--order', default='1,2,3,4,5,6,7')
    parser.add_argument('--tag', default='')
    parser.add_argument('--seed', type=int, default=0)
    args = parser.parse_args()
    order = [int(x) for x in args.order.split(',')]
    code_list = (list(itertools.permutations(range(1, 8)))
                 if args.all_permutations else list(codes(args.dimension, False)))
    if args.seed:
        random.Random(args.seed).shuffle(code_list)
    planes, types, rows = matrix(code_list, order)
    p = args.prime
    print('Built', len(rows), 'by', len(rows[0]), 'matrix', flush=True)
    row_indices = pivots(list(map(list, zip(*rows))), p)
    chosen_rows = [rows[i] for i in row_indices]
    column_indices = pivots(chosen_rows, p)
    assert len(row_indices) == len(column_indices)
    assert len(rows[0]) - 1 in column_indices
    print('Selected square basis', len(row_indices), 'mod', p, flush=True)
    square = fmpz_mat([[rows[i][j] for i in row_indices]
                      for j in column_indices])
    rhs = fmpz_mat([[int(j == len(rows[0]) - 1)] for j in column_indices])
    solution = square.solve(rhs)
    denominator = math.lcm(*(int(solution[i, 0].denominator)
                             for i in range(solution.nrows())))
    weights = [int(solution[i, 0] * denominator)
               for i in range(solution.nrows())]
    sums = [sum(w * rows[i][j] for w, i in zip(weights, row_indices))
            for j in range(len(rows[0]))]
    assert sums[:-1] == [0] * (len(rows[0]) - 1)
    assert sums[-1] == denominator
    assert denominator % p
    result = {'dimension': args.dimension, 'all_permutations': args.all_permutations,
              'row_shuffle_seed': args.seed,
              'reference_order': order, 'prime_used_for_basis': p,
              'code_count': len(code_list), 'word_types': len(types),
              'integer_mass': denominator,
              'codes_and_weights': [[list(code_list[i]), w]
                                    for i, w in zip(row_indices, weights) if w],
              'scope': 'Exact integer word-marginal equalizer for the stated reference order.'}
    out = (Path(__file__).resolve().parents[1] / 'certificates'
           / f'frex_repeated_witness_d{args.dimension}_all{int(args.all_permutations)}_p{p}{args.tag}.json')
    out.write_text(json.dumps(result, indent=2) + '\n')
    print('Verified integer mass', denominator, 'gcd with 5040',
          math.gcd(denominator, 5040), 'support', len(result['codes_and_weights']), flush=True)


if __name__ == '__main__':
    main()
