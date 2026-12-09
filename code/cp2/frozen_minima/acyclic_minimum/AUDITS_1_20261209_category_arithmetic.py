#!/usr/bin/env python3
"""Independent exact category arithmetic derived from the ordinary nerve.

No input table is embedded. The argument is the path of anonymous literal data.
Only unit pivots are cancelled; a residual nonunit differential causes failure.
The saved contraction is checked against the original integer chain complex.
"""
import argparse
import copy
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np


def read_category(data):
    objects = tuple(data['objects'])
    arrows = {r['arrow']: (r['source'], r['target']) for r in data['arrows']}
    ids = {int(k): v for k, v in data['identity_at_object'].items()}
    comp = {(a, b): c for a, b, c in data['compositions']}
    assert len(arrows) == len(data['arrows'])
    assert len(comp) == len(data['compositions'])
    for x in objects:
        assert arrows[ids[x]] == (x, x)
    expected = {(a, b) for a, (x, y) in arrows.items()
                for b, (u, v) in arrows.items() if y == u}
    assert set(comp) == expected, 'composition domain'
    for (a, b), c in comp.items():
        assert arrows[c] == (arrows[a][0], arrows[b][1]), 'composition endpoints'
    for a, (x, y) in arrows.items():
        assert comp[ids[x], a] == a == comp[a, ids[y]], 'unit law'
    for a, b in expected:
        for c in arrows:
            if (b, c) in expected:
                assert comp[comp[a, b], c] == comp[a, comp[b, c]], 'associativity'
    nonids = tuple(a for a in arrows if a not in ids.values())
    assert all(arrows[a][0] < arrows[a][1] for a in nonids), 'acyclic order'
    return objects, arrows, ids, comp, nonids


def nerve(data):
    objects, arrows, ids, comp, nonids = read_category(data)
    cells = [[(x,) for x in objects], [(a,) for a in nonids]]
    while cells[-1]:
        cells.append([seq + (b,) for seq in cells[-1] for b in nonids
                      if arrows[seq[-1]][1] == arrows[b][0]])
    cells.pop()
    idx = [{c: i for i, c in enumerate(cs)} for cs in cells]
    D = [np.zeros((0, len(cells[0])), dtype=object)]
    for n in range(1, len(cells)):
        mat = np.zeros((len(cells[n-1]), len(cells[n])), dtype=object)
        for col, seq in enumerate(cells[n]):
            if n == 1:
                x, y = arrows[seq[0]]
                faces = [(y,), (x,)]
            else:
                faces = [seq[1:]] + [seq[:k-1] + (comp[seq[k-1], seq[k]],) + seq[k+1:]
                                               for k in range(1, n)] + [seq[:-1]]
            for k, face in enumerate(faces):
                mat[idx[n-1][face], col] += (-1)**k
        D.append(mat)
    D.append(np.zeros((len(cells[-1]), 0), dtype=object))
    for n in range(1, len(D)-1):
        assert not np.any(D[n] @ D[n+1]), 'boundary square'
    return cells, D


def unit_contract(original):
    D = [a.copy() for a in original]
    dims = [a.shape[1] for a in D[:-1]]
    inc = [np.eye(d, dtype=object) for d in dims]
    proj = [np.eye(d, dtype=object) for d in dims]
    events = []
    while True:
        found = None
        for n in range(1, len(D)-1):
            positions = np.argwhere((D[n] == 1) | (D[n] == -1))
            if len(positions):
                r, c = map(int, positions[0])
                found = (n, r, c)
                break
        if found is None:
            break
        n, r, c = found
        s = int(D[n][r, c])
        events.append([n, r, c, s])
        for j in range(D[n].shape[1]):
            if j == c or not D[n][r, j]:
                continue
            q = int(D[n][r, j]) // s
            D[n][:, j] -= q * D[n][:, c]
            D[n+1][c, :] += q * D[n+1][j, :]
            inc[n][:, j] -= q * inc[n][:, c]
            proj[n][c, :] += q * proj[n][j, :]
        for i in range(D[n].shape[0]):
            if i == r or not D[n][i, c]:
                continue
            q = int(D[n][i, c]) // s
            D[n][i, :] -= q * D[n][r, :]
            D[n-1][:, r] += q * D[n-1][:, i]
            inc[n-1][:, r] += q * inc[n-1][:, i]
            proj[n-1][i, :] -= q * proj[n-1][r, :]
        D[n] = np.delete(np.delete(D[n], r, axis=0), c, axis=1)
        D[n-1] = np.delete(D[n-1], r, axis=1)
        D[n+1] = np.delete(D[n+1], c, axis=0)
        inc[n] = np.delete(inc[n], c, axis=1)
        proj[n] = np.delete(proj[n], c, axis=0)
        inc[n-1] = np.delete(inc[n-1], r, axis=1)
        proj[n-1] = np.delete(proj[n-1], r, axis=0)
    for a in D:
        assert not np.any(a), 'residual nonunit differential; no conclusion'
    for n in range(len(inc)):
        assert np.array_equal(proj[n] @ inc[n], np.eye(inc[n].shape[1], dtype=object))
        if n:
            assert not np.any(original[n] @ inc[n]), 'cycle representative'
            assert not np.any(proj[n-1] @ original[n]), 'cocycle representative'
    return inc, proj, events


def reduce_word(word):
    out = []
    for x in word:
        if out and out[-1] == -x:
            out.pop()
        else:
            out.append(x)
    return out


def invert_word(word):
    return [-x for x in reversed(word)]


def trivial_group_certificate(data):
    objects, arrows, ids, comp, nonids = read_category(data)
    first = objects[0]
    tree = {next(a for a in nonids if arrows[a] == (first, x)) for x in objects[1:]}
    gen = {a: k+1 for k, a in enumerate(a for a in nonids if a not in tree)}
    rels = []
    for a in nonids:
        for b in nonids:
            if (a, b) in comp:
                c = comp[a, b]
                rels.append(reduce_word(([gen[a]] if a in gen else []) +
                                        ([gen[b]] if b in gen else []) +
                                        ([-gen[c]] if c in gen else [])))
    live = set(gen.values())
    steps = []
    while live:
        choices = [(len(w), i, x) for i, w in enumerate(rels) for x in live
                   if sum(abs(t) == x for t in w) == 1]
        assert choices, 'Tietze elimination stalled; no conclusion about pi_1'
        _, ri, x = min(choices)
        w = rels[ri]
        k = next(k for k, t in enumerate(w) if abs(t) == x)
        before, after = w[:k], w[k+1:]
        value = invert_word(before) + invert_word(after)
        if w[k] < 0:
            value = invert_word(value)
        value = reduce_word(value)
        steps.append({'generator': x, 'relation': w, 'substitution': value})
        newrels = []
        for word in rels:
            nw = []
            for t in word:
                nw.extend(value if t == x else invert_word(value) if t == -x else [t])
            nw = reduce_word(nw)
            if nw:
                newrels.append(nw)
        rels = newrels
        live.remove(x)
    assert not rels
    return {'tree_arrows': sorted(tree), 'generators': gen, 'steps': steps}


def analyze(data):
    cells, D = nerve(data)
    inc, proj, pivots = unit_contract(D)
    betti = [a.shape[1] for a in inc]
    assert betti == [1, 0, 1, 0, 1], ('homology mismatch', betti)
    alpha = proj[2][0, :]
    z = inc[4][:, 0]
    idx2 = {c: i for i, c in enumerate(cells[2])}
    square = sum(int(z[k]) * int(alpha[idx2[seq[:2]]]) * int(alpha[idx2[seq[2:]]])
                 for k, seq in enumerate(cells[4]))
    assert abs(square) == 1, ('nonprimitive square', square)
    fundamental = trivial_group_certificate(data)
    return {'simplex_counts': [len(cs) for cs in cells], 'integral_betti_numbers': betti,
            'unit_cancellations': len(pivots), 'cup_square': square,
            'cocycle2': [[list(cells[2][k]), int(v)] for k, v in enumerate(alpha) if v],
            'cycle4': [[list(cells[4][k]), int(v)] for k, v in enumerate(z) if v],
            'pivots': pivots, 'fundamental_group': fundamental}


def controls(data):
    rejected = []
    bad = copy.deepcopy(data)
    for triple in bad['compositions']:
        a, b, c = triple
        if (a, b) == (5, 13):
            triple[2] = 9
            break
    try:
        read_category(bad)
    except AssertionError as e:
        rejected.append(['altered_composition', str(e)])
    else:
        raise AssertionError('must-fail composition control passed')
    bad = copy.deepcopy(data)
    bad['compositions'].pop()
    try:
        read_category(bad)
    except AssertionError as e:
        rejected.append(['missing_composition', str(e)])
    else:
        raise AssertionError('must-fail domain control passed')
    try:
        unit_contract([np.zeros((0,1), dtype=object), np.array([[2]], dtype=object),
                       np.zeros((1,0), dtype=object)])
    except AssertionError as e:
        rejected.append(['torsion_differential', str(e)])
    else:
        raise AssertionError('must-fail torsion control passed')
    return rejected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    raw = Path(args.input).read_bytes()
    data = json.loads(raw)
    result = analyze(data)
    result['input_sha256'] = hashlib.sha256(raw).hexdigest()
    result['must_fail_controls'] = controls(data)
    Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ['input_sha256','simplex_counts',
                     'integral_betti_numbers','unit_cancellations','cup_square','must_fail_controls']}, indent=2))


if __name__ == '__main__':
    main()
