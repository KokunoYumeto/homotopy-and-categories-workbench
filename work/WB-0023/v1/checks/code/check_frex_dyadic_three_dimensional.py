#!/usr/bin/env python3
"""Independent standard-library check of all thirty actual code certificates.

The program imports no generator and no matrix/normal-form library. It rebuilds
the linear group, its reference-order orbits, the seven planes, every binary
pairing, and every integer marginal identity directly.
"""
import collections
import itertools
import json
from pathlib import Path


def linear_automorphisms():
    maps = []
    for a in range(1, 8):
        for b in range(1, 8):
            if b == a:
                continue
            for c in range(1, 8):
                if c in {a, b, a ^ b}:
                    continue
                mapping = [0] * 8
                for x in range(8):
                    mapping[x] = ((a if x & 1 else 0)
                                  ^ (b if x & 2 else 0)
                                  ^ (c if x & 4 else 0))
                assert sorted(mapping) == list(range(8))
                maps.append(mapping)
    assert len(maps) == 168
    return maps


def pairing(a, b):
    return sum(((a >> i) & 1) * ((b >> i) & 1) for i in range(3)) % 2


def main():
    root = Path(__file__).resolve().parents[1] / 'certificates'
    data = json.loads((root / 'frex_dyadic_three_dimensional.json').read_text())
    assert data['integer_mass'] == 16
    records = data['records']
    assert len(records) == 30
    gl = linear_automorphisms()
    covered = set()
    supports = []
    for number, record in enumerate(records):
        assert record['type'] == number
        order = record['reference_order']
        assert sorted(order) == list(range(1, 8))
        orbit = {tuple(g[x] for x in order) for g in gl}
        assert len(orbit) == 168 and not orbit & covered
        covered |= orbit
        pos = {x: i for i, x in enumerate(order)}
        planes = sorted({tuple(sorted({a, b, a ^ b}, key=pos.get))
                         for a in range(1, 8) for b in range(a + 1, 8)})
        assert len(planes) == 7
        marginals = [collections.defaultdict(int) for _ in planes]
        seen = set()
        mass = 0
        for raw, weight in record['codes_and_weights']:
            code = tuple(raw)
            assert code not in seen and isinstance(weight, int) and weight
            seen.add(code)
            multiplicity, remainder = divmod(len(code), 7)
            assert not remainder and multiplicity in {1, 2}
            assert collections.Counter(code) == {x: multiplicity for x in range(1, 8)}
            mass += weight
            for i, (a, b, c) in enumerate(planes):
                assert a ^ b == c
                word = tuple(letter for functional in code
                             if (letter := pairing(functional, a)
                                 + 2 * pairing(functional, b)))
                assert collections.Counter(word) == {1: 2 * multiplicity,
                                                     2: 2 * multiplicity,
                                                     3: 2 * multiplicity}
                marginals[i][word] += weight
        cleaned = [{word: weight for word, weight in marginal.items() if weight}
                   for marginal in marginals]
        assert all(marginal == cleaned[0] for marginal in cleaned)
        assert mass == record['mass'] == 16
        assert sum(a * b for a, b in zip(record['source_masses'],
                                        record['bezout_coefficients'])) == 16
        supports.append(len(seen))
    assert covered == set(itertools.permutations(range(1, 8)))
    print('PASS: all 5040 reference orders covered by thirty disjoint GL3(F2) orbits.')
    print('PASS: every integer code measure has mass16 and all seven plane-word marginals agree.')
    print('PASS: every code repeats each nonzero functional once or twice; all Bezout mass identities hold.')
    print('Supports range from', min(supports), 'to', max(supports), 'codes.')
    print('SCOPE: target dimension at most three; categorical lifting is proved separately.')


if __name__ == '__main__':
    main()
