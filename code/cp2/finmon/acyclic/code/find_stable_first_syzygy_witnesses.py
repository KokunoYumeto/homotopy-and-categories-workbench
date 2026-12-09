#!/usr/bin/env python3
"""Find positive exact first-syzygy witnesses; an unsuccessful search omits nothing.

The verifier can ignore this search strategy.  Each positive record supplies
literal idempotents, principal-ideal bases and an invertible intertwiner onto
the full character kernel of the canonical free cover A -> V.
"""
from pathlib import Path
import datetime
import gzip
import hashlib
import itertools
import json
import random
import time
from flint import fmpq, fmpq_mat

ROOT = Path(__file__).resolve().parents[2]
SCOPE = ROOT / 'acyclic/outputs/stable_syzygy_algebra_scope.json'
OUT = ROOT / 'acyclic/outputs/stable_first_syzygy_witnesses.jsonl.gz'
RECEIPT = ROOT / 'acyclic/outputs/stable_first_syzygy_search_summary.json'
assert not OUT.exists() and not RECEIPT.exists()
start = time.monotonic()


def info(p):
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


def columns(vs, rows=None):
    if not vs:
        return fmpq_mat(rows, 0)
    return fmpq_mat([[v[i] for v in vs] for i in range(len(vs[0]))])


def col(M, j):
    return [M[i, j] for i in range(M.nrows())]


def eye(n):
    return fmpq_mat([[int(i == j) for j in range(n)] for i in range(n)])


def pivots(M):
    reduced, rank = M.rref()
    return [next(j for j in range(M.ncols()) if reduced[i, j]) for i in range(rank)]


def image_basis(M):
    chosen = pivots(M)
    return columns([col(M, j) for j in chosen], M.nrows()), chosen


def kernel_basis(M):
    reduced, rank = M.rref()
    pivot = [next(j for j in range(M.ncols()) if reduced[i, j]) for i in range(rank)]
    answer = []
    for free in range(M.ncols()):
        if free in pivot:
            continue
        v = [fmpq(0)] * M.ncols()
        v[free] = fmpq(1)
        for i, p in enumerate(pivot):
            v[p] = -reduced[i, free]
        answer.append(v)
    return columns(answer, M.ncols())


def left_inverse(B):
    selected = pivots(B.transpose())
    square = fmpq_mat([[B[i, j] for j in range(B.ncols())] for i in selected])
    inverse = square.inv()
    L = fmpq_mat(B.ncols(), B.nrows())
    for i in range(B.ncols()):
        for j, old in enumerate(selected):
            L[i, old] = inverse[i, j]
    assert L * B == eye(B.ncols())
    return L


def block_diag(parts):
    n = sum(p.nrows() for p in parts)
    ans = fmpq_mat(n, n)
    at = 0
    for p in parts:
        assert p.nrows() == p.ncols()
        for i in range(p.nrows()):
            for j in range(p.ncols()):
                ans[at + i, at + j] = p[i, j]
        at += p.nrows()
    return ans


def serial_matrix(M):
    return [[str(M[i, j]) for j in range(M.ncols())] for i in range(M.nrows())]


class Algebra:
    def __init__(self, table, chi):
        self.T = table
        self.chi = chi
        self.q = q = len(table)
        self.k = q - 1
        assert chi[0] == 1
        assert all(table[0][i] == table[i][0] == i for i in range(q))
        for i in range(q):
            for j in range(q):
                t = table[i][j]
                assert (0 if t == -1 else chi[t]) == chi[i] * chi[j]
                for k in range(q):
                    a = -1 if t == -1 else table[t][k]
                    b = -1 if table[j][k] == -1 else table[i][table[j][k]]
                    assert a == b
        self.units = [tuple(fmpq(int(i == j)) for j in range(q)) for i in range(q)]
        self.L = []
        for a in range(q):
            self.L.append(fmpq_mat([[int(table[a][b] == c) for b in range(q)] for c in range(q)]))
        self.Jbasis = columns([[-chi[j]] + [int(i == j) for i in range(1, q)] for j in range(1, q)])
        self.J = []
        for L in self.L:
            value = L * self.Jbasis
            action = fmpq_mat([[value[i, j] for j in range(q - 1)] for i in range(1, q)])
            assert self.Jbasis * action == value
            self.J.append(action)
        equations = []
        for a, J in enumerate(self.J):
            equations.extend([[J[i, j] - chi[a] * int(i == j) for j in range(q - 1)] for i in range(q - 1)])
        self.eigen = kernel_basis(fmpq_mat(equations))

    def mul(self, v, w):
        ans = [fmpq(0)] * self.q
        for i, a in enumerate(v):
            if not a:
                continue
            for j, b in enumerate(w):
                t = self.T[i][j]
                if b and t >= 0:
                    ans[t] += a * b
        return tuple(ans)

    def actor(self, vector, regular=False):
        mats = self.L if regular else self.J
        n = self.q if regular else self.k
        result = fmpq_mat(n, n)
        for coefficient, matrix in zip(vector, mats):
            if coefficient:
                result += coefficient * matrix
        return result

    def projectives(self):
        q, k = self.q, self.k
        one = self.units[0]
        pool = set()
        def include(v):
            v = tuple(v)
            if any(v) and self.mul(v, v) == v:
                pool.add(v)
        for u in self.units:
            include(u)
            include(tuple(a - b for a, b in zip(one, u)))
        # The two rational character projectors of every literal C2 corner.
        for e in self.units:
            if self.mul(e, e) != e:
                continue
            for a in self.units:
                if self.mul(a, a) == e and self.mul(a, e) == self.mul(e, a) == a:
                    for sign in [-1, 1]:
                        v = tuple((x + sign * y) / 2 for x, y in zip(e, a))
                        include(v)
                        include(tuple(x - y for x, y in zip(one, v)))
        first = list(pool)
        for i, e in enumerate(first):
            for f in first[i + 1:]:
                if not any(self.mul(e, f)) and not any(self.mul(f, e)):
                    v = tuple(x + y for x, y in zip(e, f))
                    include(v)
                    include(tuple(x - y for x, y in zip(one, v)))
        answer = []
        for e in sorted(pool, key=lambda v: tuple(str(x) for x in v)):
            Re = columns([self.mul(a, e) for a in self.units])
            basis, actors = image_basis(Re)
            dimension = basis.ncols()
            if not 1 <= dimension < k:
                continue
            W, _ = image_basis(self.actor(e))
            if W.ncols() == 0:
                continue
            trace = []
            for L in self.L:
                C = L * Re
                trace.append(sum((C[i, i] for i in range(q)), fmpq(0)))
            answer.append({'e': e, 'basis': basis, 'actors': actors,
                           'dimension': dimension, 'trace': tuple(trace), 'W': W})
        return answer

    def witness(self, seed):
        k = self.k
        if self.eigen.ncols() == 0:
            return None, {'eigen_dimension': 0, 'projective_candidates': 0, 'trace_compatible_decompositions': 0}
        candidates = self.projectives()
        target = tuple(sum((J[i, i] for i in range(k)), fmpq(0)) for J in self.J)
        idem_indices = [i for i in range(self.q) if self.T[i][i] == i]
        considered = 0
        rng = random.Random(seed)

        def decompositions(start_index, dimension, trace, chosen):
            if dimension == 0:
                if all(x == 0 for x in trace):
                    yield tuple(chosen)
                return
            for index in range(start_index, len(candidates)):
                P = candidates[index]
                if P['dimension'] > dimension:
                    continue
                remaining = tuple(a - b for a, b in zip(trace, P['trace']))
                if any(remaining[i] < 0 for i in idem_indices):
                    continue
                yield from decompositions(index, dimension - P['dimension'], remaining, chosen + [index])

        for r in range(min(k, self.eigen.ncols()), 0, -1):
            wanted = tuple(target[i] - r * self.chi[i] for i in range(self.q))
            for choice in decompositions(0, k - r, wanted, []):
                considered += 1
                for trial in range(96):
                    images = []
                    # Deterministic basis choices first; later fixed-seed small
                    # rational combinations can only create checked positives.
                    for block in range(r):
                        if trial < self.eigen.ncols():
                            v = col(self.eigen, (trial + block) % self.eigen.ncols())
                        else:
                            coefficients = fmpq_mat([[rng.choice([-2, -1, 0, 1, 2])] for _ in range(self.eigen.ncols())])
                            v = col(self.eigen * coefficients, 0)
                        images.append(v)
                    for block, index in enumerate(choice):
                        P = candidates[index]
                        W = P['W']
                        if trial < W.ncols():
                            w = columns([col(W, (trial + block) % W.ncols())])
                        else:
                            coefficients = fmpq_mat([[rng.choice([-2, -1, 0, 1, 2])] for _ in range(W.ncols())])
                            w = W * coefficients
                        for actor in P['actors']:
                            images.append(col(self.J[actor] * w, 0))
                    Phi = columns(images)
                    assert Phi.nrows() == Phi.ncols() == k
                    determinant = Phi.det()
                    if not determinant:
                        continue
                    ideals = []
                    domain_actions = [self.chi[a] * eye(r) for a in range(self.q)]
                    pieces = [[domain_actions[a]] for a in range(self.q)]
                    for index in choice:
                        P = candidates[index]
                        B = P['basis']
                        inverse = left_inverse(B)
                        for a in range(self.q):
                            action = inverse * self.L[a] * B
                            assert B * action == self.L[a] * B
                            pieces[a].append(action)
                        ideals.append({'idempotent': [str(x) for x in P['e']],
                                       'basis_columns': serial_matrix(B),
                                       'basis_left_actor_indices': P['actors']})
                    for a in range(self.q):
                        assert self.J[a] * Phi == Phi * block_diag(pieces[a])
                    return {'return_multiplicity': r, 'projective_ideals': ideals,
                            'character_kernel_basis_columns': serial_matrix(self.Jbasis),
                            'intertwiner_columns_in_kernel_basis': serial_matrix(Phi),
                            'intertwiner_determinant': str(determinant)}, {
                                'eigen_dimension': self.eigen.ncols(), 'projective_candidates': len(candidates),
                                'trace_compatible_decompositions': considered, 'successful_trial': trial}
        return None, {'eigen_dimension': self.eigen.ncols(), 'projective_candidates': len(candidates),
                      'trace_compatible_decompositions': considered}


# Exact literal controls exercise a pure return, a return plus two projectives,
# and a finite-projective-dimension triangular character with no V return.
control_algebras = [
    ([[0, 1], [1, -1]], [1, 0], True),
    ([[0, 1, 2, 3], [1, 1, -1, 3], [2, -1, -1, -1], [3, -1, -1, -1]], [1, 0, 0, 0], True),
    ([[0, 1, 2], [1, 1, 2], [2, -1, -1]], [1, 0, 0], False)
]
controls = []
for i, (table, chi, expected) in enumerate(control_algebras):
    witness, stats = Algebra(table, chi).witness(9000 + i)
    assert bool(witness) == expected
    controls.append({'table': table, 'character': chi, 'witness_found': bool(witness), 'witness': witness, 'search_statistics': stats})

scope = json.loads(SCOPE.read_text())
assert scope['status'] == 'PASS_EXACT_CONTRACTED_ALGEBRA_CHARACTER_GROUPING_ONLY_NO_EXCLUSIONS'
positives = []
ordered = hashlib.sha256()
with OUT.open('wb') as raw:
    with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as out:
        for record in scope['algebras']:
            gid = record['group']
            alg = Algebra(record['table_zero_encoded_minus_one'], record['character'])
            witness, stats = alg.witness(172903 + gid)
            answer = {'group': gid, 'status': 'POSITIVE_EXACT_FIRST_SYZYGY_WITNESS' if witness else 'NO_WITNESS_FOUND_NO_EXCLUSION',
                      'dimension': record['dimension'], 'character': record['character'],
                      'table_zero_encoded_minus_one': record['table_zero_encoded_minus_one'],
                      'witness': witness, 'search_statistics': stats}
            data = (json.dumps(answer, separators=(',', ':')) + '\n').encode()
            out.write(data)
            ordered.update(data)
            if witness:
                positives.append(gid)
            if (gid + 1) % 100 == 0:
                print(json.dumps({'groups': gid + 1, 'positive': len(positives), 'seconds': time.monotonic() - start}), flush=True)

summary = {
    'status': 'COMPLETE_POSITIVE_FIRST_SYZYGY_SEARCH_INDEPENDENT_WITNESS_CHECK_PENDING',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'program': info(Path(__file__)), 'scope': info(SCOPE),
    'proof': info(ROOT / 'acyclic/notes/stable_syzygy_graph_obstruction.tex'),
    'records': len(scope['algebras']), 'positive_witness_groups': len(positives), 'positive_group_indices': positives,
    'details': info(OUT), 'uncompressed_details_sha256': ordered.hexdigest(),
    'controls': controls, 'seconds': time.monotonic() - start,
    'limitations': 'A negative record means only that this bounded deterministic witness search found no certificate. It is never an exclusion or a proof of nonexistence. Only the positive literal idempotent/module witnesses can support a source omission after a separately authored checker and complete source-map join.'
}
RECEIPT.write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({'status': summary['status'], 'receipt': info(RECEIPT), 'records': summary['records'],
                  'positive_witness_groups': len(positives), 'seconds': summary['seconds']}, indent=2))
