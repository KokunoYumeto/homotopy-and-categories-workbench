#!/usr/bin/env python3
"""Independent complete source/scope join for the 23 rank-two 3x4 hulls.

No constructor or search implementation is imported.  Structural tests use
the entire two-dimensional form space.  Literal projective/bar checks are
rerun after every actor, multiplication and affine-cocycle source link is
reconstructed.  The two failed exploratory degree-five constructions are
not used; their separate successful cup certificates are checked instead.
"""
from pathlib import Path
from itertools import product
import gzip
import hashlib
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
MONOID = ROOT / 'monoid'
C = MONOID / 'certificates'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def padded(f):
    assert len(f) == 6
    return [[0, 0, 0]] + [[0, f[2 * j], f[2 * j + 1]] for j in range(3)]


def actors(h):
    identity = [list(range(3)), list(range(4))]
    band = [[[i] * 3, [j] * 4] for i in range(3) for j in range(4)]
    return [identity] + band + [a for a in h['actors'] if a != identity and a not in band]


def multiply(a, b):
    return (tuple(a[0][x] for x in b[0]), tuple(b[1][x] for x in a[1]))


def literal_table(A):
    index = {tuple(map(tuple, a)): i for i, a in enumerate(A)}
    assert len(index) == len(A)
    return [[index[multiply(a, b)] for b in A] for a in A]


def main():
    start = time.monotonic()
    inputs = {}

    def read(path):
        inputs[str(path.relative_to(ROOT))] = sha(path)
        with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as f:
            return json.load(f)

    lp = C / 'relation_lattice_3x4.json'
    lattice = read(lp)
    lattice_proof = read(C / 'relation_lattice_3x4_verified.json')
    assert lattice['complete'] and lattice_proof['status'] == 'PASS'
    assert lattice_proof['certificate_sha256'] == sha(lp)
    assert lattice['proper_relation_spaces'] == lattice_proof['proper_relation_spaces'] == 2767
    assert lattice['orbit_count'] == lattice_proof['permutation_orbits'] == 53
    H = {h['orbit']: h for h in lattice['orbits'] if h['H2_rational_rank'] == 2}
    assert len(H) == 23
    exploration_path = ROOT / 'outputs/three_by_four_rank_two_exploration.json'
    remaining_path = ROOT / 'outputs/three_by_four_rank_two_remaining.json'
    exploration = read(exploration_path)
    remaining = read(remaining_path)
    assert exploration['relation_lattice_sha256'] == remaining['lattice_sha256'] == sha(lp)
    for name, record in [('explore_three_by_four_rank_two.py', exploration), ('finish_three_by_four_rank_two.py', remaining)]:
        path = ROOT / 'code' / name
        assert record['source_sha256'] == sha(path)
        inputs[str(path.relative_to(ROOT))] = sha(path)
    E = {x['orbit']: x for x in exploration['records']}
    assert len(E) == len(exploration['records']) == 23 and set(E) == set(H)
    R = {(x['orbit'], x.get('form_index')): x for x in remaining['records']}
    expected_remaining = {(35, None)} | {(o, i) for o in [29, 47] for i in range(3)}
    assert len(R) == len(remaining['records']) == 7 and set(R) == expected_remaining
    checker = MONOID / 'code/projective_prefix_check.py'
    inputs[str(checker.relative_to(ROOT))] = sha(checker)
    checks = []
    prefixes = []
    totals = {'literal_actor_products': 0, 'affine_cocycle_entries': 0, 'balancing_equations': 0,
              'duplicate_actor_congruence_equations': 0, 'duplicate_quotient_product_equations': 0,
              'projective_prefixes_rerun': 0, 'character_cocycle_equations': 0}

    def prefix(record, A, form, gate):
        path = ROOT / record['certificate']
        assert path.parent == C and sha(path) == record['certificate_sha256']
        cert = read(path)
        L = padded(form)
        assert cert['actors'] == A and cert['balanced_matrix_with_zero_row_column'] == L
        T = literal_table(A)
        assert cert['table'] == T
        totals['literal_actor_products'] += len(A) ** 2
        if 'cocycle' in cert:
            expected = [[L[a[1][0]][b[0][0]] for b in A] for a in A]
            assert cert['cocycle'] == expected
            totals['affine_cocycle_entries'] += len(A) ** 2
        child = subprocess.run([sys.executable, str(checker), path.name], capture_output=True, text=True)
        assert child.returncode == 0, (path.name, child.stdout, child.stderr)
        actual = json.loads(child.stdout)
        assert actual['status'] == 'PASS' and actual['certificate_sha256'] == sha(path)
        expected = dict(record['independent_verification'])
        expected.pop('seconds')
        actual_without_time = dict(actual)
        actual_without_time.pop('seconds')
        assert actual_without_time == expected, path.name
        if gate == 'zero_H4':
            assert (actual['finite_resolution'] and len(actual['rational_betti']) <= 4) or (actual['exact_through_degree'] >= 4 and actual['rational_betti'][4] == 0)
        elif gate == 'zero_square':
            assert actual['exact_through_degree'] >= 3
            assert actual['cup_contents']['4'] == 0 and not any(actual['tensor_cochains']['4'])
            assert actual['integral_homology']['2'] == {'rank': 2, 'torsion': []}
        else:
            assert gate == 'diagnostic_not_an_exclusion'
        totals['projective_prefixes_rerun'] += 1
        entry = {'certificate': record['certificate'], 'sha256': sha(path), 'gate': gate,
                 'balanced_form': form, 'literal_actor_products': len(A) ** 2,
                 'independent_verification': actual}
        prefixes.append(entry)
        return actual

    duplicates = []
    rank_one = []
    direct = []
    unresolved = []
    for orbit, h in sorted(H.items()):
        forms = h['balanced_forms']
        assert len(forms) == 2 and all(len(f) == 6 for f in forms)
        rec = E[orbit]
        assert rec['balanced_forms'] == forms and rec['hull_order'] == len(h['actors'])
        A = actors(h)
        matrices = [padded(f) for f in forms]
        for sigma, tau in A:
            for L in matrices:
                for j, i in product(range(1, 4), range(1, 3)):
                    assert L[tau[j]][i] - L[tau[0]][i] == L[j][sigma[i]] - L[j][sigma[0]]
                    totals['balancing_equations'] += 1
        duplicate = [(j, k) for j in range(4) for k in range(j) if all(L[j] == L[k] for L in matrices)]
        # Every 2x2 minor is a quadratic polynomial in the two coefficients.
        # Check both square coefficients and the mixed coefficient directly.
        every_rank_one = True
        for j, k in product(range(4), repeat=2):
            for i, l in product(range(3), repeat=2):
                X, Y = matrices
                coefficients = [X[j][i] * X[k][l] - X[j][l] * X[k][i],
                                Y[j][i] * Y[k][l] - Y[j][l] * Y[k][i],
                                X[j][i] * Y[k][l] + Y[j][i] * X[k][l] - X[j][l] * Y[k][i] - Y[j][l] * X[k][i]]
                every_rank_one &= not any(coefficients)
        if duplicate:
            assert rec['gate'] == 'common duplicate column values'
            assert rec['duplicate_pairs'] == [list(z) for z in duplicate]
            values = [tuple(L[j][i] for L in matrices for i in range(3)) for j in range(4)]
            unique = list(dict.fromkeys(values))
            classes = [unique.index(v) for v in values]
            representatives = [classes.index(i) for i in range(len(unique))]
            assert 1 <= len(unique) <= 3 and classes[0] == 0
            Q = []
            for sigma, tau in A:
                induced = [classes[tau[j]] for j in representatives]
                for j, k in product(range(4), repeat=2):
                    if classes[j] == classes[k]:
                        assert classes[tau[j]] == classes[tau[k]]
                        totals['duplicate_actor_congruence_equations'] += 1
                Q.append((tuple(sigma), tuple(induced)))
            T = literal_table(A)
            for a, b in product(range(len(A)), repeat=2):
                assert multiply(Q[a], Q[b]) == Q[T[a][b]]
                totals['duplicate_quotient_product_equations'] += 1
            quotient_forms = [[L[j] for j in representatives] for L in matrices]
            for L, quotient in zip(matrices, quotient_forms):
                assert all(L[j] == quotient[classes[j]] for j in range(4))
            duplicates.append(orbit)
            checks.append({'orbit': orbit, 'gate': 'common-column quotient to separately proved relative 3x3/two-column obstruction',
                           'balanced_matrices': matrices, 'duplicate_pairs': [list(x) for x in duplicate],
                           'column_class_map': classes, 'representatives': representatives,
                           'quotient_band_shape': [3, len(unique)], 'quotient_forms': quotient_forms,
                           'all_actor_quotient_maps': [[list(x), list(y)] for x, y in Q]})
        elif every_rank_one:
            assert rec['gate'] == 'every balanced form has rank at most one'
            rank_one.append(orbit)
            checks.append({'orbit': orbit, 'gate': 'every polynomial minor coefficient is zero', 'balanced_matrices': matrices})
        elif rec['gate'] == 'zero fourth rational homology':
            v = prefix(rec, A, forms[0], 'zero_H4')
            direct.append(orbit)
            checks.append({'orbit': orbit, 'gate': 'independently rerun exact prefix with H4(Q)=0', 'certificate': rec['certificate']})
        else:
            unresolved.append(orbit)
            assert orbit in [29, 35, 47]
            if orbit == 35:
                assert rec['gate'] == 'remaining nonzero fourth homology'
                prefix(rec, A, forms[0], 'diagnostic_not_an_exclusion')
            else:
                assert rec['gate'] == 'construction failed; no exclusion'

    assert duplicates == [9, 10, 11, 14, 15, 16, 18, 19, 20, 27]
    assert rank_one == [17]
    assert direct == [12, 13, 21, 30, 32, 41, 42, 43, 45]
    assert unresolved == [29, 35, 47]

    # Recompute every local cyclic restriction for both integral basis forms.
    rec = R[35, None]
    h = H[35]
    A = actors(h)
    T = literal_table(A)
    forms = h['balanced_forms']
    assert rec['actors'] == A and rec['table'] == T and rec['balanced_forms'] == forms
    totals['literal_actor_products'] += len(A) ** 2
    us = [[[L[a[1][0]][b[0][0]] for b in A] for a in A] for L in map(padded, forms)]
    claimed = {z['actor']: z for z in rec['characters']}
    assert len(claimed) == len(rec['characters']) == len(A) and set(claimed) == set(range(len(A)))
    for u in us:
        for a, b, c in product(range(len(A)), repeat=3):
            assert u[b][c] - u[T[a][b]][c] + u[a][T[b][c]] - u[a][b] == 0
            totals['character_cocycle_equations'] += 1
    forbidden = []
    characters = []
    for x in range(len(A)):
        seq = []
        positions = {}
        y = 0
        while y not in positions:
            positions[y] = len(seq)
            seq.append(y)
            y = T[y][x]
        G = set(seq[positions[y]:])
        es = [e for e in G if all(T[e][g] == g == T[g][e] for g in G)]
        assert len(es) == 1
        e = es[0]
        g = T[e][x]
        residues = [sum(u[y][g] - u[e][e] for y in G) % len(G) for u in us]
        claim = claimed[x]
        assert set(claim['eventual_group']) == G and claim['identity'] == e and claim['generator'] == g and claim['residues'] == residues
        if any(residues):
            forbidden.append(x)
        characters.append({'actor': x, 'group': sorted(G), 'identity': e, 'generator': g, 'residues': residues})
    allowed = [x for x in range(len(A)) if x not in forbidden]
    assert forbidden == rec['forbidden'] == [17, 20]
    assert allowed == rec['allowed'] and len(allowed) == 19
    assert set(range(13)) <= set(allowed)
    assert all(T[a][b] in allowed for a in allowed for b in allowed)
    prefix(rec, [A[x] for x in allowed], forms[0], 'zero_H4')
    checks.append({'orbit': 35, 'gate': 'two integral-character exclusions; entire allowed set is a closed H4-zero target',
                   'characters': characters, 'forbidden': forbidden, 'allowed': allowed,
                   'finite_CW_hypothesis_applied_to': 'original source space, by the separately proved local-cyclic nilpotence lemma',
                   'certificate': rec['certificate']})

    for orbit in [29, 47]:
        A = actors(H[orbit])
        forms = H[orbit]['balanced_forms']
        full = forms + [[x + y for x, y in zip(*forms)]]
        vectors = []
        paths = []
        for i, form in enumerate(full):
            rec = R[orbit, i]
            assert rec['balanced_form'] == form
            v = prefix(rec, A, form, 'zero_square')
            vectors.append(v['tensor_cochains']['2'])
            paths.append(rec['certificate'])
        assert all(len(v) == 2 for v in vectors)
        assert vectors[2] == [x + y for x, y in zip(vectors[0], vectors[1])]
        determinant = vectors[0][0] * vectors[1][1] - vectors[0][1] * vectors[1][0]
        assert abs(determinant) == 1
        checks.append({'orbit': orbit, 'gate': 'zero squares of u,v,u+v; rational polarization',
                       'certificates': paths, 'degree_two_coinvariant_vectors': vectors,
                       'basis_determinant': determinant, 'every_degree_four_square_cochain_zero': True})

    assert {x['orbit'] for x in checks} == set(H) and len(checks) == 23
    assert len(prefixes) == totals['projective_prefixes_rerun'] == 17
    result = {'status': 'PASS_COMPLETE_THREE_BY_FOUR_RANK_TWO_SOURCE_SCOPE',
              'scope': 'Exactly all23 rank-two balanced-form hull orbits in the complete3x4 relation lattice. The ten common-column gates use the separately proved relative3x3/two-column obstruction; orbit35 uses finite-CW nilpotence on the original source. No assertion about other H2 ranks or an incomplete exploratory prefix is made.',
              'all_rank_two_orbits': sorted(H), 'partition': {'common_duplicate_columns': duplicates, 'all_forms_rank_at_most_one': rank_one,
                                                           'direct_zero_H4': direct, 'character_allowed_zero_H4': [35], 'three_zero_square_certificates': [29, 47]},
              **totals, 'checks': checks, 'literal_prefix_checks': prefixes,
              'inputs': [{'path': path, 'sha256': digest} for path, digest in sorted(inputs.items())],
              'checker_sha256': sha(Path(__file__)), 'seconds': time.monotonic() - start}
    out = C / 'three_by_four_rank_two_scope_verified.json'
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'orbits': len(H), **totals, 'seconds': result['seconds']}))


if __name__ == '__main__':
    main()
