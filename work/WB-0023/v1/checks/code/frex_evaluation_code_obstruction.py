#!/usr/bin/env python3
"""Find a characteristic-three obstruction for one fixed evaluation-code scheme.

This is not an obstruction to exactness of the original vector category.
"""
import itertools
import json
from pathlib import Path

import numpy as np

from frex_dimension_four_search import solve


def main():
    planes = sorted({tuple(sorted((a, b, a ^ b)))
                     for a in range(1, 8) for b in range(a + 1, 8)})
    coordinate_orders = list(itertools.permutations(range(1, 8)))
    words = []
    for order in coordinate_orders:
        words.append([tuple(z for f in order
                            if (z := (f & a).bit_count() % 2
                                + 2 * ((f & b).bit_count() % 2)))
                      for a, b, _ in planes])
    types = sorted(set(w for row in words for w in row))
    assert len(types) == 90
    index = {w: i for i, w in enumerate(types)}
    matrix = np.zeros((5040, 541), dtype=np.int16)
    for j, row in enumerate(words):
        for i in range(1, 7):
            matrix[j, (i - 1) * 90 + index[row[i]]] += 1
            matrix[j, (i - 1) * 90 + index[row[0]]] -= 1
    matrix[:, -1] = 1
    rank, dual = solve(matrix, 3)
    assert dual is not None
    out = Path(__file__).resolve().parents[1] / 'certificates/frex_evaluation_code_mod3.json'
    out.write_text(json.dumps({'reference_order': list(range(1, 8)), 'planes': planes,
                               'word_types': types, 'rank_mod_3': rank, 'dual': dual,
                               'scope': 'Only the full nonzero-dual evaluation code, with arbitrary coordinate order.'},
                              indent=2) + '\n')
    print(f'Found a mod-three code obstruction: {len(dual)} coefficients, rank {rank}.')


if __name__ == '__main__':
    main()
