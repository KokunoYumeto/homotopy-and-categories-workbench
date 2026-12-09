#!/usr/bin/env python3
"""Exact, literal order-eight scope of the common-left-identity theorem."""
from pathlib import Path
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'acyclic/outputs/constant_actor_eight_scope.json'
assert not OUT.exists()

def info(path):
    p = Path(path)
    return {'path': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
            'bytes': p.stat().st_size}

def check(binding):
    assert info(binding['path']) == binding

catalog = Path('/tmp/FINMON_CP2_triangular_inputs/sources_8.tsv')
previous = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners/proof_flags_verified.json')
prior = json.loads(previous.read_text())
order = next(row for row in prior['orders'] if row['order'] == 8)
check(order['source'])
assert order['source']['path'] == str(catalog)
check(order['proof_flags'])
old = order['remaining_indices_before_other_theorems']
assert old == sorted(set(old)) and len(old) == 69
records = []
all_positive = []
assoc = quotient_products = predicate_tests = 0
for sid, line in enumerate(catalog.read_text().splitlines()):
    f = line.split('\t')
    assert int(f[0]) == sid and int(f[1]) == 8
    r, c = map(int, f[2:4])
    entries = [int(a, 36) for a in f[4]]
    assert len(entries) == 64 and all(0 <= a < 8 for a in entries)
    T = [entries[8*i:8*i+8] for i in range(8)]
    assert all(T[0][a] == T[a][0] == a for a in range(8))
    for a in range(8):
        for b in range(8):
            for z in range(8):
                assert T[T[a][b]][z] == T[a][T[b][z]]
                assoc += 1
    K = [int(a, 36) for a in f[5]]
    assert len(K) == r*c and len(set(K)) == r*c and 0 not in K
    for i in range(r):
        for j in range(c):
            for u in range(r):
                for v in range(c):
                    assert T[K[i*c+j]][K[u*c+v]] == K[i*c+v]
    assert all(T[a][k] in K and T[k][a] in K for a in range(8) for k in K)
    V = [a for a in range(8) if a not in [0] + K]
    witnesses = []
    if (r, c) == (2, 2) and V:
        for e in K:
            for q in V:
                predicate_tests += 1
                constant = all(T[v][k] == T[e][k] and T[k][v] == T[k][e]
                               for v in V for k in K)
                left_identity = all(T[q][v] == v for v in V)
                if not (constant and left_identity):
                    continue
                rho = [a if a in [0]+K else e for a in range(8)]
                assert T[q][q] == q and T[q][e] == T[e][q] == e
                for a in range(8):
                    for b in range(8):
                        assert rho[T[a][b]] == T[rho[a]][rho[b]]
                        quotient_products += 1
                witnesses.append({'band_idempotent': e, 'common_left_identity': q,
                                  'retraction': rho})
    if witnesses:
        all_positive.append(sid)
    records.append({'source_index': sid, 'rows': r, 'columns': c, 'band': K,
                    'outside': V, 'qualifies': bool(witnesses), 'witnesses': witnesses})
assert len(records) == 510
new = [i for i in old if records[i]['qualifies']]
remaining = [i for i in old if not records[i]['qualifies']]
assert new == [7, 18, 46, 47, 58, 93, 139]
assert len(remaining) == 62
result = {
    'status': 'PASS_EXACT_CONSTANT_ACTOR_ORDER_EIGHT_SCOPE',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)),
    'proof': info(ROOT/'acyclic/notes/constant_actor_left_identity_quotient.tex'),
    'catalog': info(catalog), 'previous_scope': info(previous),
    'previous_order_record': order, 'source_rows': len(records),
    'associativity_equations': assoc, 'predicate_tests': predicate_tests,
    'quotient_product_equations': quotient_products,
    'positive_indices_all_catalog': all_positive, 'records': records,
    'previous_remaining_indices': old, 'newly_excluded_indices': new,
    'remaining_indices': remaining,
    'scope': 'Literal common-left-identity hypotheses and retractions only. The linked theorem gives zero degree-two products for every finite nonempty R3-biset. All negative and all other-band rows are retained. No running engine or production ledger is modified.'}
OUT.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT),
                  'catalog_positive_count': len(all_positive), 'newly_excluded': new,
                  'remaining': len(remaining), 'predicate_tests': predicate_tests}, indent=2))
