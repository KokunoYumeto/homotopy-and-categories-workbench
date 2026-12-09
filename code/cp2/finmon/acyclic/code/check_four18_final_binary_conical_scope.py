#!/usr/bin/env python3
"""Independent arrow-cardinality reconstruction of the final 585-row union.

No producer, scope, or finalizer module is imported.  The binary tests are
implemented as lists of literal hom-set obligations, rather than comparison
with the producer's flattened matrix templates.  This checks arithmetic
scope, not the contents of the 566 finite certificate streams.
"""
import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'acyclic/outputs/four18_final_binary_conical_independent_audit.json'
SUP = ROOT / 'converse/scope18/four18_final_binary_conical_scope.json'


def record(p):
    p = Path(p)
    b = p.read_bytes()
    return {'path': str(p), 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}


def read(p):
    return json.loads(Path(p).read_text())


def bound(r):
    assert record(r['path']) == r, r
    return Path(r['path'])


scope = read(SUP)
assert record(SUP)['sha256'] == 'f3a9ea097befc97735444186d4c900e909d368cc8e9e7667679c3afefdcc04ca'
dependencies = []
for key in ['source', 'previous_scope', 'previous_independent_scope',
            'original_ledger', 'previous_ledger', 'new_ledger', 'global17_proof']:
    bound(scope[key]); dependencies.append(scope[key])
for r in scope['proofs'] + scope['dependencies']:
    bound(r); dependencies.append(r)
prior = read(scope['previous_scope']['path'])
prior_audit = read(scope['previous_independent_scope']['path'])
indices = prior['remaining_original_indices']
assert len(indices) == len(set(indices)) == 585
assert indices == prior_audit['remaining_original_indices']
assert scope['original_ledger'] == prior['original_ledger']
assert scope['previous_ledger'] == prior['new_ledger']
rows = [list(map(int, s.split())) for s in Path(scope['original_ledger']['path']).read_text().splitlines()]
assert len(rows) == 2724
assert all(len(h) == 16 and sum(h) == 18 for h in rows)
assert all(h[5*i] >= 1 for h in rows for i in range(4))
assert all(h[4*i+j] == 0 for h in rows for i in range(4) for j in range(i))


def ledger(which):
    return ''.join(' '.join(map(str, rows[i])) + '\n' for i in which).encode()


assert ledger(indices) == Path(scope['previous_ledger']['path']).read_bytes()
perms = list(itertools.permutations(range(4)))
assert scope['permutations'] == [list(p) for p in perms]
binary_bits = []
conical_bits = []
proved = []
remaining = []
gates = {k: [] for k in ['binary_terminal_block', 'parallel_binary_stalks', 'singleton_conical_block']}

for index in indices:
    h = rows[index]
    # Each literal arrow is distinguished by its typed source, target, and index.
    hom = {(i,j): tuple((i,j,t) for t in range(h[4*i+j]))
           for i in range(4) for j in range(4)}
    witnesses = []
    hit = set()
    for opposite in (False, True):
        def count(i, j):
            return len(hom[(j,i) if opposite else (i,j)])
        for order in perms:
            p, s, q, r = order
            allowed1 = {(p,q), (p,r), (s,q), (s,r), (q,r)}
            empty1 = all(count(i,j) == 0 for i in range(4) for j in range(4)
                         if i != j and (i,j) not in allowed1)
            first = (empty1 and all(count(i,i) == 1 for i in (p,s,q))
                     and count(r,r) >= 1 and count(s,r) >= 1
                     and count(p,q) == count(s,q) == 1
                     and count(p,r) == count(q,r) == 2)
            allowed2 = {(p,r), (s,q), (s,r), (q,r)}
            empty2 = all(count(i,j) == 0 for i in range(4) for j in range(4)
                         if i != j and (i,j) not in allowed2)
            second = (empty2 and count(p,p) == count(q,q) == 1
                      and count(s,s) >= 1 and count(r,r) >= 1
                      and count(p,r) >= 1 and count(s,q) >= 1
                      and count(s,r) == count(q,r) == 2
                      and (count(s,s) == 1 or count(s,q) == 1))
            binary_bits.extend('1' if test else '0' for test in (first, second))
            H = [count(i,j) for i in order for j in order]
            if first:
                hit.add('binary_terminal_block')
                witnesses.append({'theorem': 'CP2:A-four-binary-map-dichotomy',
                    'opposite': opposite, 'object_order': list(order),
                    'parameters': {'m': count(r,r), 't': count(s,r)}, 'permuted_matrix': H})
            if second:
                hit.add('parallel_binary_stalks')
                witnesses.append({'theorem': 'CP2:A-four-binary-stalk-map-family',
                    'opposite': opposite, 'object_order': list(order),
                    'parameters': {'a': count(s,s), 'x': count(s,q),
                                   'z': count(p,r), 'm': count(r,r)}, 'permuted_matrix': H})
    for p in range(4):
        rest = [i for i in range(4) if i != p]
        source = not any(hom[j,p] for j in rest)
        sink = not any(hom[p,j] for j in rest)
        new = []
        for direction, is_extreme in [('source', source), ('sink', sink)]:
            if not is_extreme:
                continue
            for kind in ['initial', 'terminal']:
                for q in rest:
                    cells = [hom[q,j] if kind == 'initial' else hom[j,q] for j in rest]
                    if not all(len(cell) == 1 for cell in cells):
                        continue
                    for neighbor in rest:
                        stalk = hom[p,neighbor] if direction == 'source' else hom[neighbor,p]
                        if len(stalk) != 1:
                            continue
                        new.append({'theorem': 'CP2:A-singleton-stalk-conical-block',
                            'extreme_object': p, 'extreme_direction': direction,
                            'corner_order': len(hom[p,p]), 'singleton_neighbor': neighbor,
                            'deletion_objects': rest, 'conical_kind': kind, 'conical_object': q,
                            'deletion_matrix': [len(hom[i,j]) for i in rest for j in rest]})
        conical_bits.append('1' if new else '0')
        if new:
            hit.add('singleton_conical_block')
            witnesses.extend(new)
    for gate in gates:
        if gate in hit:
            gates[gate].append(index)
    if witnesses:
        proved.append({'original_index': index, 'hom_matrix': h, 'witnesses': witnesses})
    else:
        remaining.append(index)

assert len(binary_bits) == 56160 and len(conical_bits) == 2340
assert ''.join(binary_bits) == scope['binary_predicate_bits']
assert ''.join(conical_bits) == scope['conical_predicate_bits']
assert scope['binary_predicate_tests'] == len(binary_bits)
assert scope['conical_predicate_tests'] == len(conical_bits)
assert gates == scope['gate_rows']
assert proved == scope['proved_rows']
assert remaining == scope['remaining_original_indices']
assert ledger(remaining) == Path(scope['new_ledger']['path']).read_bytes()
assert gates == {
 'binary_terminal_block': [1498,1506,1508],
 'parallel_binary_stalks': [106,109,110,113,114,115,449,453,454,670,675,791],
 'singleton_conical_block': [2246,2265,2285,2515]}
assert sum(map(len, gates.values())) == len({x for v in gates.values() for x in v}) == 19
assert len(proved) == 19 and len(remaining) == 566
assert set(indices) == set(remaining) | {r['original_index'] for r in proved}
assert {115,454,1508,2285} <= {r['original_index'] for r in proved}
assert (scope['canonical_profiles'], scope['previous_proved_profiles'],
        scope['previous_finite_profiles'], scope['new_proved_profiles'],
        scope['proved_profiles'], scope['finite_profiles']) == (61420,60835,585,19,60854,566)

stop_path = ROOT/'outputs/four18_original_intentionally_stopped.json'
stop_rec = record(stop_path)
assert stop_rec['sha256'] == '2ecb340575fc5da959387045f42d755093445dec9d17d7ebab45aefb3e79b7ad'
stop = read(stop_path)
assert stop['observed_exit_code'] == 130
old = {int(i) for i in stop['closed_receipts']}
assert len(old) == 1255
old_selection = [i for i in remaining if i in old]
v2_selection = [i for i in remaining if i not in old]
assert (len(old_selection),len(v2_selection)) == (306,260)
assert scope['old_selected'] == 306 and scope['v2_selected'] == 260
work = Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
missing = [i for i in remaining if not (work/('four18_v2_run001' if i in old else 'four18_engine_v2_run001')/f'profile_{i:04d}.complete.json').is_file()]
assert missing == scope['currently_missing_snapshot'] == []
reviews = [ROOT/'acyclic/outputs/four18_binary_map_dichotomy_independent_review.json',
           ROOT/'acyclic/outputs/singleton_stalk_conical_independent_review.json']
result = {
 'status': 'PASS_INDEPENDENT_ALL585_FINAL_BINARY_CONICAL_PREDICATES_WITNESSES_AND_EXACT566_LEDGER',
 'utc': datetime.now(timezone.utc).isoformat(), 'source': record(__file__),
 'supplement': record(SUP), 'previous_scope': scope['previous_scope'],
 'previous_independent_scope': scope['previous_independent_scope'],
 'original_ledger': scope['original_ledger'], 'previous_ledger': scope['previous_ledger'],
 'new_ledger': scope['new_ledger'], 'proofs': scope['proofs'],
 'proof_reviews': [record(p) for p in reviews], 'rehash_dependencies': dependencies,
 'frozen_original_stop': stop_rec, 'canonical_profiles': 61420,
 'previous_proved_profiles': 60835, 'previous_finite_profiles': 585,
 'new_proved_profiles': 19, 'proved_profiles': 60854, 'finite_profiles': 566,
 'binary_predicate_tests': len(binary_bits), 'binary_predicate_bits': ''.join(binary_bits),
 'conical_predicate_tests': len(conical_bits), 'conical_predicate_bits': ''.join(conical_bits),
 'gate_rows': gates, 'proved_rows': proved, 'remaining_original_indices': remaining,
 'old_selected': 306, 'v2_selected': 260, 'old_selected_indices': old_selection,
 'v2_selected_indices': v2_selection, 'currently_missing_snapshot': missing,
 'independence': 'No producer, scope, or finalizer module imported. Literal typed-arrow sets and per-cell obligations reconstruct both binary predicates; explicit conical witnesses reconstruct the extreme predicate.',
 'scope': 'Complete structural arithmetic audit only. File existence is a snapshot, not verification of the 566 finite certificate streams; their separate finalizer must complete.'}
with OUT.open('x') as f:
    f.write(json.dumps(result, indent=2)+'\n')
print(json.dumps({'audit': record(OUT), 'proved': 19, 'remaining': 566,
                  'binary_tests': 56160, 'conical_tests': 2340,
                  'selected': [306,260], 'missing_receipt_filenames': missing}))
