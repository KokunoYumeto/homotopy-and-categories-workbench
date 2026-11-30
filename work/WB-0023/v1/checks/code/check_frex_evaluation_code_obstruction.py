#!/usr/bin/env python3
"""Verify every mod-three identity using only Python's standard library."""
from itertools import combinations, permutations
import json
from pathlib import Path


def pairing(u, v):
    return sum(((u >> j) & 1) * ((v >> j) & 1) for j in range(3)) % 2


def main():
    path = Path(__file__).resolve().parents[1] / 'certificates/frex_evaluation_code_mod3.json'
    cert = json.loads(path.read_text())
    planes = sorted(set(tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 8), 2)))
    assert planes == [tuple(p) for p in cert['planes']]
    words = sorted(set(permutations((1, 1, 2, 2, 3, 3))))
    assert words == [tuple(w) for w in cert['word_types']] and len(words) == 90
    index = {w: i for i, w in enumerate(words)}
    z = cert['dual']
    assert len(z) == 540 and all(isinstance(x, int) and 0 <= x < 3 for x in z)
    checked = 0
    for order in permutations(range(1, 8)):
        kinds = []
        for x, y, _ in planes:
            word = []
            for f in order:
                label = pairing(f, x) + 2 * pairing(f, y)
                if label:
                    word.append(label)
            kinds.append(index[tuple(word)])
        value = sum(z[(i - 1) * 90 + kinds[i]] - z[(i - 1) * 90 + kinds[0]]
                    for i in range(1, 7))
        assert value % 3 == 1
        chosen = []
        for kind in kinds[:3]:
            shortened = tuple(x for x in words[kind] if x != 2)
            chosen.append(shortened in ((1, 3, 3, 1), (3, 1, 1, 3)))
        assert sum(chosen) == 1
        checked += 1
    assert checked == 5040
    print('PASS: characteristic-three code obstruction for all 5040 coordinate orders.')
    print('PASS: the three four-point indicators sum to one over the integers in every case.')
    print('SCOPE: fixed full-dual evaluation code only; no assertion of category nonexactness.')


if __name__ == '__main__':
    main()
