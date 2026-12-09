#!/usr/bin/env python3
"""Group only the previously retained 2x2-band sources by literal contracted algebra.

All changes of basis here are permutations of the nonidentity contracted
monoid basis.  No algebra or module recognition is used as an exclusion.
"""
from pathlib import Path
import datetime
import gzip
import hashlib
import itertools
import json
import time

ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = ROOT / 'acyclic/outputs/idempotent_pair_sources5_to10_v2_scope.json'
OUT = ROOT / 'acyclic/outputs/stable_syzygy_algebra_scope.json'
MAP = ROOT / 'acyclic/outputs/stable_syzygy_algebra_source_map.tsv.gz'
assert not OUT.exists() and not MAP.exists()
start = time.monotonic()


def info(p):
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


def check(ref):
    got = info(Path(ref['path']))
    assert got['sha256'] == ref['sha256']
    if 'bytes' in ref:
        assert got['bytes'] == ref['bytes']


previous = json.loads(PREVIOUS.read_text())
groups = {}
cache = {}
orders = []
mapping = []
literal = set()
for order in previous['orders']:
    m = order['order']
    retained = set(order['r3_remaining_indices'])
    check(order['source'])
    found = set()
    untouched = []
    eligible = []
    for line in Path(order['source']['path']).read_text().splitlines():
        fields = line.split('\t')
        sid, size, rows, columns = map(int, fields[:4])
        assert size == m
        if sid not in retained:
            continue
        found.add(sid)
        if (rows, columns) != (2, 2):
            untouched.append(sid)
            continue
        eligible.append(sid)
        band = tuple(map(int, fields[5]))
        assert len(band) == 4
        K = set(band)
        outside = [x for x in range(m) if x not in K]
        assert outside[0] == 0
        reverse = {x: i for i, x in enumerate(outside)}
        word = list(map(int, fields[4]))
        T = [word[i * m:(i + 1) * m] for i in range(m)]
        rowlabel = {band[2 * i + j]: i for i in range(2) for j in range(2)}
        chi = tuple(rowlabel[T[a][band[2]]] - rowlabel[T[a][band[0]]] for a in outside)
        contracted = tuple(reverse.get(T[a][b], -1) for a in outside for b in outside)
        q = len(outside)
        assert chi[0] == 1
        assert all((0 if contracted[i * q + j] < 0 else chi[contracted[i * q + j]]) == chi[i] * chi[j]
                   for i in range(q) for j in range(q))
        key = (q, chi, contracted)
        literal.add(key)
        if key not in cache:
            target_char = (1,) + tuple(sorted(chi[1:]))
            pools = [[i for i in range(1, q) if chi[i] == value] for value in [-1, 0, 1]]
            possibilities = [list(itertools.permutations(pool)) for pool in pools]
            best = None
            best_perm = None
            for chosen in itertools.product(*possibilities):
                permutation = (0,) + tuple(x for block in chosen for x in block)
                assert tuple(chi[i] for i in permutation) == target_char
                inverse = {old: new for new, old in enumerate(permutation)}
                newtable = tuple(-1 if contracted[a * q + b] == -1 else inverse[contracted[a * q + b]]
                                 for a in permutation for b in permutation)
                if best is None or newtable < best:
                    best, best_perm = newtable, permutation
            cache[key] = ((q, target_char, best), best_perm)
        canonical, permutation = cache[key]
        if canonical not in groups:
            groups[canonical] = len(groups)
        gid = groups[canonical]
        actual_labels = [outside[i] for i in permutation]
        mapping.append((m, sid, gid, actual_labels))
    assert found == retained
    orders.append({'order': m, 'source': order['source'], 'previous_retained': len(retained),
                   'eligible_2x2': len(eligible), 'eligible_indices': eligible,
                   'untouched_non2x2': len(untouched), 'untouched_indices': untouched})
    print(json.dumps({'order': m, 'sources_grouped': len(eligible), 'canonical_types_so_far': len(groups),
                      'seconds': time.monotonic() - start}), flush=True)

records = [None] * len(groups)
for (q, chi, table), gid in groups.items():
    records[gid] = {'group': gid, 'dimension': q, 'character': chi,
                    'table_zero_encoded_minus_one': [table[i * q:(i + 1) * q] for i in range(q)]}
with MAP.open('wb') as raw:
    with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as f:
        f.write(b'order\tsource_index\talgebra_group\tcanonical_basis_original_labels\n')
        for m, sid, gid, labels in mapping:
            f.write(f'{m}\t{sid}\t{gid}\t{",".join(map(str, labels))}\n'.encode())
result = {
    'status': 'PASS_EXACT_CONTRACTED_ALGEBRA_CHARACTER_GROUPING_ONLY_NO_EXCLUSIONS',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'program': info(Path(__file__)), 'previous_scope': info(PREVIOUS),
    'proof': info(ROOT / 'acyclic/notes/stable_syzygy_graph_obstruction.tex'),
    'orders': orders, 'mapped_sources': len(mapping), 'literal_types': len(literal),
    'canonical_types': len(records), 'algebras': records, 'source_map': info(MAP),
    'seconds': time.monotonic() - start,
    'scope': 'Exact basis-permutation grouping of all previously retained 2x2-band sources. Non2x2 sources are explicitly untouched. No source is omitted by this grouping or by a failed subsequent witness search.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'scope': info(OUT), 'mapped_sources': len(mapping), 'canonical_types': len(records), 'seconds': result['seconds']}, indent=2))
