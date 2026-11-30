#!/usr/bin/env python3
"""Explore repeated evaluation codes with natural or affine coordinate orders.

This searches a restricted family of auxiliary code distributions. An exact
integer witness and the categorical lifting argument are required before any
embedding-equalizer conclusion is promoted to a theorem.
"""
import argparse
import itertools
import json
from pathlib import Path

from flint import fmpz_mat, nmod_mat


def codes(d, affine):
    seen = set()
    for cols in itertools.product(range(8), repeat=d):
        span = {0}
        for col in cols:
            span |= {x ^ col for x in tuple(span)}
        if len(span) != 8:
            continue
        labels = [0]
        for col in cols:
            labels += [x ^ col for x in labels]
        for shift in range(8) if affine else [0]:
            code = tuple(x ^ shift for x in labels if x ^ shift)
            if code not in seen:
                seen.add(code)
                yield code


def matrix(code_list, order):
    pos = {x: i for i, x in enumerate(order)}
    planes = sorted({tuple(sorted((a, b, a ^ b), key=pos.get))
                     for a in range(1, 8) for b in range(a + 1, 8)})
    words = [[tuple(v for f in code
                    if (v := (f & a).bit_count() % 2
                            + 2 * ((f & b).bit_count() % 2)))
              for a, b, _ in planes] for code in code_list]
    types = sorted({w for row in words for w in row})
    index = {w: i for i, w in enumerate(types)}
    rows = []
    for row in words:
        eq = [0] * (6 * len(types) + 1)
        for i in range(1, 7):
            eq[(i - 1) * len(types) + index[row[i]]] += 1
            eq[(i - 1) * len(types) + index[row[0]]] -= 1
        eq[-1] = 1
        rows.append(eq)
    return planes, types, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dimension', type=int, default=4)
    parser.add_argument('--affine', action='store_true')
    parser.add_argument('--hnf', action='store_true')
    parser.add_argument('--transform', action='store_true')
    parser.add_argument('--skip-ranks', action='store_true')
    parser.add_argument('--order', default='1,2,3,4,5,6,7')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    order = [int(x) for x in args.order.split(',')]
    code_list = list(codes(args.dimension, args.affine))
    planes, types, rows = matrix(code_list, order)
    result = {'dimension': args.dimension, 'affine': args.affine,
              'reference_order': order, 'codes': len(code_list),
              'word_types': len(types), 'tests': []}
    print({k: v for k, v in result.items() if k != 'tests'}, flush=True)
    out = args.output or (Path(__file__).resolve().parents[1] / 'experiments'
                          / f'frex_repeated_code_d{args.dimension}_a{int(args.affine)}.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    for p in ([] if args.skip_ranks else [2, 3, 5, 7]):
        d = nmod_mat([r[:-1] for r in rows], p)
        aug = nmod_mat(rows, p)
        rd, ra = d.rank(), aug.rank()
        event = {'prime': p, 'difference_rank': rd,
                 'augmented_rank': ra, 'normalized_measure_exists': ra > rd}
        result['tests'].append(event)
        print(event, flush=True)
        out.write_text(json.dumps(result, indent=2) + '\n')
    if args.hnf or args.transform:
        a = fmpz_mat(rows)
        if args.transform:
            h, t = a.hnf(transform=True)
            assert h == t * a
        else:
            h = a.hnf()
        masses = []
        for i in range(h.nrows()):
            if all(h[i, j] == 0 for j in range(h.ncols() - 1)) and h[i, h.ncols() - 1]:
                masses.append(abs(int(h[i, h.ncols() - 1])))
                if args.transform:
                    weights = [int(t[i, j]) for j in range(t.ncols())]
                    result['codes_explicit'] = code_list
                    result['integer_measure'] = weights
                    result['signed_mass'] = sum(weights)
        assert len(masses) == 1, masses
        result['integer_mass'] = masses[0]
        print('Integer mass', masses[0], flush=True)
        out.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
