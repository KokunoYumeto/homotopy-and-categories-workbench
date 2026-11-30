#!/usr/bin/env python3
"""Check exact code-marginal witnesses with the Python standard library only.

No generator, finite-field matrix package, or normal-form code is imported.
"""
import collections
import json
from pathlib import Path


def check(path, expected_mass, repetitions):
    data = json.loads(path.read_text())
    order = data['reference_order']
    assert sorted(order) == list(range(1, 8))
    pos = {x: i for i, x in enumerate(order)}
    planes = sorted({tuple(sorted({x, y, x ^ y}, key=pos.get))
                     for x in range(1, 8) for y in range(x + 1, 8)})
    assert len(planes) == 7
    marginals = [collections.defaultdict(int) for _ in planes]
    mass = 0
    seen = set()
    for raw, weight in data['codes_and_weights']:
        code = tuple(raw)
        assert isinstance(weight, int) and weight
        assert code not in seen
        seen.add(code)
        assert collections.Counter(code) == {x: repetitions for x in range(1, 8)}
        mass += weight
        for i, (a, b, c) in enumerate(planes):
            assert a ^ b == c
            word = []
            for functional in code:
                first = sum(((functional >> j) & 1) * ((a >> j) & 1)
                            for j in range(3)) % 2
                second = sum(((functional >> j) & 1) * ((b >> j) & 1)
                             for j in range(3)) % 2
                letter = first + 2 * second
                if letter:
                    word.append(letter)
            assert collections.Counter(word) == {1: 2 * repetitions,
                                                 2: 2 * repetitions,
                                                 3: 2 * repetitions}
            marginals[i][tuple(word)] += weight
    clean = [{word: value for word, value in marginal.items() if value}
             for marginal in marginals]
    assert all(marginal == clean[0] for marginal in clean)
    assert mass == data['integer_mass'] == expected_mass
    print(f'PASS: {len(seen)} codes, multiplicity {repetitions}, mass {mass}; all seven exact word marginals agree.')
    return mass


def main():
    directory = Path(__file__).resolve().parents[1] / 'certificates'
    m1 = check(directory / 'frex_repeated_witness_d3_all1_p11.json', 12, 1)
    m2 = check(directory / 'frex_repeated_witness_d4_all0_p3.json', 784, 2)
    assert m2 - 65 * m1 == 4
    print('PASS: 784 - 65*12 = 4; the combined compatible code measure normalizes over Z[1/2].')
    print('SCOPE: reference order 1<2<3<4<5<6<7 only; categorical lifting is proved separately in the manuscript.')


if __name__ == '__main__':
    main()
