#!/usr/bin/env python3
"""Verify the Fano natural-order certificate using Python's standard library.

This intentionally does not call the generator, SymPy or a normal-form routine.
"""
import itertools
import json
from pathlib import Path


def main():
    p = Path(__file__).resolve().parents[1] / 'certificates' / 'frex_natural_order_obstructions.json'
    cert = json.loads(p.read_text())
    bases = []
    for a, b, c in itertools.permutations(range(1, 8), 3):
        values = (a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        if len(set(values)) == 7:
            bases.append(values)
    assert len(bases) == 168
    permutations = list(itertools.permutations(range(3)))
    covered = set()
    masses = {1: 0, 2: 0}
    for record in cert['records']:
        order = tuple(record['reference_order'])
        orbit = {tuple(g[x - 1] for x in order) for g in bases}
        assert len(orbit) == 168
        assert not orbit & covered
        covered |= orbit
        position = {v: i for i, v in enumerate(order)}
        triples = sorted({tuple(sorted({a, b, a ^ b}, key=position.__getitem__))
                          for a in range(1, 8) for b in range(1, 8) if a != b})
        assert triples == [tuple(t) for t in record['plane_maps']]
        mass, weight = record['minimum_integral_mass'], record['integer_measure']
        assert mass in (1, 2) and len(weight) == 168 and sum(weight) == mass
        marginals = [[0] * 6 for _ in triples]
        dual = record['parity_dual']
        for g, coefficient in zip(bases, weight):
            position_g = {v: i for i, v in enumerate(g)}
            types = [permutations.index(tuple(sorted(range(3), key=lambda j: position_g[t[j]])))
                     for t in triples]
            for i, kind in enumerate(types):
                marginals[i][kind] += coefficient
            if mass == 2:
                assert dual is not None and len(dual) == 36
                value = sum(dual[6 * (i - 1) + types[i]] - dual[6 * (i - 1) + types[0]]
                            for i in range(1, 7))
                assert value % 2 == 1
        assert all(v == marginals[0] for v in marginals)
        if mass == 1:
            assert dual is None
        masses[mass] += 1
    assert covered == set(itertools.permutations(range(1, 8)))
    assert len(cert['records']) == 30 and masses == {1: 8, 2: 22}
    print('PASS: 5040 reference orders, 30 isomorphism types; minimum masses 1 (8 types), 2 (22 types).')
    print('PASS: all integer marginal equations and all 22 parity lower-bound certificates.')


if __name__ == '__main__':
    main()
