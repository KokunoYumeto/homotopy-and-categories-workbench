#!/usr/bin/env python3
"""Test evaluation codes whose dual coordinates have a natural order.

Integer witnesses here concern auxiliary code distributions. A separate
categorical exactness proof is needed to turn them into actual equalizers.
"""
import argparse
import itertools
import json
from pathlib import Path

from flint import fmpz_mat

from frex_natural_order_obstructions import gl


def bezout(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def kernel_mass(matrix):
    a = fmpz_mat(matrix)
    h, t = a.hnf(transform=True)
    assert h == t * a
    mass, weights = 0, [0] * a.nrows()
    for i in range(h.nrows()):
        if any(h[i, j] for j in range(h.ncols())):
            continue
        row = [int(t[i, j]) for j in range(t.ncols())]
        value = sum(row)
        mass, u, v = bezout(mass, value)
        weights = [u * x + v * y for x, y in zip(weights, row)]
    assert sum(weights) == mass
    assert fmpz_mat([weights]) * a == fmpz_mat(1, a.ncols())
    return mass, weights


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    workbench = Path(__file__).resolve().parents[1]
    out = args.output or (workbench / 'experiments/frex_dual_natural_order_experiment.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    records = json.loads((workbench / 'certificates/frex_natural_order_obstructions.json').read_text())['records']
    orders = list(gl(3))
    results = []
    for number, rec in enumerate(records):
        words = []
        for order in orders:
            all_words = []
            for a, b, _ in rec['plane_maps']:
                all_words.append(tuple(z for f in order
                                       if (z := ((f & a).bit_count() % 2)
                                           + 2 * ((f & b).bit_count() % 2))))
            words.append(all_words)
        types = sorted(set(w for row in words for w in row))
        index = {w: i for i, w in enumerate(types)}
        matrix = []
        for row in words:
            equation = [0] * (6 * len(types))
            for i in range(1, 7):
                equation[(i - 1) * len(types) + index[row[i]]] += 1
                equation[(i - 1) * len(types) + index[row[0]]] -= 1
            matrix.append(equation)
        mass, weights = kernel_mass(matrix)
        results.append({'reference_order': rec['reference_order'],
                        'word_type_count': len(types), 'mass': mass,
                        'integer_measure': weights})
        print(json.dumps({'type': number, 'word_types': len(types), 'mass': mass}), flush=True)
        out.write_text(json.dumps({'coordinate_orders': orders, 'records': results}, indent=2) + '\n')


if __name__ == '__main__':
    main()
