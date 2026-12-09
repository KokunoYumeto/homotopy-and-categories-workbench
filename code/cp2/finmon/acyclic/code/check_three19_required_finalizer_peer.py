#!/usr/bin/env python3
"""Independent source, scope-chain and closed binding-receipt audit; no imports of finalizers."""
import ast
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
HERE = ROOT / 'converse/scope19'
WORK = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
BOUND = Path('/workspace/library-files/FINMON_CP2_work/three19/continuation_001/finalizer_bindings_001')
OUT = WORK / 'three19_required_finalizer_independent_review_001.json'
SEEN = {}

def rec(path):
    p = Path(path).resolve()
    if str(p) not in SEEN:
        d = hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                d.update(b)
        SEEN[str(p)] = {'path': str(p), 'bytes': p.stat().st_size, 'sha256': d.hexdigest()}
    return SEEN[str(p)]

def bind(r):
    a = rec(r['path'])
    assert a['sha256'] == r['sha256'], r
    assert 'bytes' not in r or a['bytes'] == r['bytes'], r
    return a

def walk(v):
    if isinstance(v, dict):
        if 'path' in v and 'sha256' in v:
            bind(v)
        for x in v.values():
            walk(x)
    elif isinstance(v, list):
        for x in v:
            walk(x)

def read(p):
    rec(p)
    return json.loads(Path(p).read_text())

def function(text, name):
    n = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ''.join(text.splitlines(keepends=True)[n.lineno - 1:n.end_lineno])

def gate(label, p):
    if len(p) == 6:
        a, b, c, x, y, z = p
        values = {
            'CP2:A-small-endpoints-binary-adjacent-nineteen': b == 1 and x == 2 and y == 2 and max(a, c) <= 3,
            'CP2:A-five-middle-three-stalk-singleton-long': a == 1 and c == 1 and b <= 5 and z == 1 and x <= 3,
            'CP2:A-linear-singleton-long-binary-any-corners': z == 1 and y <= 2,
            'CP2:A-linear-four-middle-binary-short-long': a <= 2 and b <= 4 and c <= 11 and y == 2 and z <= 3,
        }
    else:
        a, b, c, x, y = p
        values = {
            'CP2:A-six-center-binary-trivial-leaf-nineteen': a <= 6 and b == 1 and x == 2 and c <= 11,
            'CP2:A-star-thirteen-two-binary-stalks': a <= 13 and max(b, c, x, y) <= 2,
            'CP2:A-star-twelve-binary-ternary-stalks': a <= 12 and b == c == 1 and x == 2 and y <= 3,
            'CP2:A-star-eight-four-state-four-leaf': a <= 8 and b == 1 and c <= 4 and y <= 4,
            'CP2:A-star-eight-five-binary-ternary-nineteen': (a, b, c, x, y) == (8, 1, 5, 2, 3),
        }
    assert label in values, label
    return values[label]

LABELS = {
    'linear': [['CP2:A-small-endpoints-binary-adjacent-nineteen'], ['CP2:A-five-middle-three-stalk-singleton-long'],
               ['CP2:A-linear-singleton-long-binary-any-corners', 'CP2:A-linear-four-middle-binary-short-long']],
    'star': [['CP2:A-six-center-binary-trivial-leaf-nineteen'],
             ['CP2:A-star-thirteen-two-binary-stalks', 'CP2:A-star-twelve-binary-ternary-stalks'],
             ['CP2:A-star-eight-four-state-four-leaf'], ['CP2:A-star-eight-five-binary-ternary-nineteen']],
}

def reconstruct(kind, frozen, manifest):
    previous_ref = manifest['bindings']['previous_scope']
    previous = read(previous_ref['path'])
    summaries = []
    for stage, item in enumerate(frozen['scope_chains'][kind]):
        data = read(item['supplement']['path'])
        assert data['previous_scope'] == previous_ref and data['previous_ledger'] == previous['new_ledger']
        raw = Path(previous['new_ledger']['path']).read_bytes().splitlines(keepends=True)
        ids = previous['remaining_original_indices']
        assert len(raw) == len(ids) == len(set(ids))
        matrices = [list(map(int, line.split())) for line in raw]
        assert all(len(h) == 9 and sum(h) == 19 and not (h[3] or h[6] or h[7]) for h in matrices)
        key = 'opposite' if kind == 'linear' else 'leaf_swap'
        tests = data['tested_orientation_predicates' if kind == 'linear' else 'tested_leaf_predicates']
        covered = set()
        hits = {i: [] for i in range(len(ids))}
        for t in tests:
            i = t['previous_index']; h = matrices[i]
            assert t['original_index'] == ids[i] and type(t[key]) is bool
            if kind == 'linear':
                q = [h[8], h[4], h[0], h[5], h[1], h[2]] if t[key] else [h[0], h[4], h[8], h[1], h[5], h[2]]
            else:
                assert h[5] == 0
                q = [h[0], h[8], h[4], h[2], h[1]] if t[key] else [h[0], h[4], h[8], h[1], h[2]]
            assert t['profile'] == q
            if isinstance(t['matches'], dict):
                assert list(t['matches']) == LABELS[kind][stage]
                pairs = list(t['matches'].items())
            else:
                pairs = [(t.get('gate', LABELS[kind][stage][0]), t['matches'])]
            for label, hit in pairs:
                assert label in LABELS[kind][stage] and type(hit) is bool and hit == gate(label, q)
                coordinate = (i, t[key], label)
                assert coordinate not in covered
                covered.add(coordinate)
                if hit:
                    hits[i].append({key: t[key], 'profile': q, 'proof': label})
        expected = {(i, opposite, label) for i in range(len(ids)) for opposite in [False, True] for label in LABELS[kind][stage]}
        assert covered == expected
        proved = [{'previous_index': i, 'original_index': ids[i], 'hom_matrix': matrices[i], 'witnesses': hits[i]}
                  for i in range(len(ids)) if hits[i]]
        assert proved == data['proved_rows'] and len(proved) == data['proved_profiles']
        kept = [i for i in range(len(ids)) if not hits[i]]
        assert data['remaining_original_indices'] == [ids[i] for i in kept]
        assert data['remaining_profiles'] == len(kept)
        assert Path(data['new_ledger']['path']).read_bytes() == b''.join(raw[i] for i in kept)
        assert data['unchanged_numerical_ledger'] == manifest['bindings']['ledger']
        summaries.append({'stage': stage, 'supplement': bind(item['supplement']), 'predicates': len(covered),
                          'proved_original_indices': [p['original_index'] for p in proved], 'remaining': len(kept)})
        previous_ref, previous = item['supplement'], data
    return previous, summaries

def main():
    assert not OUT.exists()
    derivation = read(HERE / 'three19_required_subset_finalizer_derivation.json')
    walk(derivation)
    parent = Path(derivation['parent']['path']).read_text()
    source = Path(derivation['derived']['path']).read_text()
    assert len(derivation['edits']) == 8
    forward = parent
    for e in derivation['edits']:
        assert forward.count(e['old']) == e['occurrences']
        forward = forward.replace(e['old'], e['new'])
    assert forward == source
    inverse = source
    for e in reversed(derivation['edits']):
        assert inverse.count(e['new']) == e['occurrences']
        inverse = inverse.replace(e['new'], e['old'])
    assert inverse == parent
    assert function(parent, 'finite_profile') == function(source, 'finite_profile')
    assert function(parent, 'bindings') == function(source, 'bindings')
    frozen = next(ast.literal_eval(n.value) for n in ast.parse(source).body if isinstance(n, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == 'SUBSET_FROZEN' for t in n.targets))
    assert frozen == derivation['frozen_dependencies']
    assert Path(derivation['helper']['path']).read_text() in source
    observed = read(BOUND / 'observed_executions.json'); walk(observed)
    assert observed['source'] == derivation['derived']
    assert observed['derivation'] == rec(HERE / 'three19_required_subset_finalizer_derivation.json')
    cases = []
    for k, required_count, old_count, selected_count in [('linear', 550, 228, 322), ('star', 60, 16, 44)]:
        d = read(BOUND / f'{k}.json'); walk(d)
        assert d['status'] == 'PASS_REQUIRED_THREE19_SUBSET_BINDINGS_ONLY_NOT_COMPLETE' and not d['full_scope_claim']
        assert d['program'] == derivation['derived'] and d['required_profiles'] == required_count
        manifest = read(d['manifest']['path'])
        final, stages = reconstruct(k, frozen, manifest)
        required = final['required_numerical_local_indices']
        original_ids = manifest['bindings']['original_indices']
        assert d['required_local_indices'] == required and d['original_indices'] == final['required_numerical_original_indices']
        assert [original_ids[i] for i in required] == d['original_indices']
        subset = d['required_subset_and_continuation']
        old, selected = subset['old_required_local_indices'], subset['continuation_local_indices']
        assert (len(old), len(selected)) == (old_count, selected_count)
        assert sorted(old + selected) == required and not set(old) & set(selected)
        closed = [x['local_index'] for x in d['profiles']]
        assert closed == sorted(set(closed)) and set(closed) <= set(required)
        assert d['missing_local_indices'] == sorted(set(required) - set(closed))
        assert d['closed_receipts_present'] == len(closed)
        assert all(not p['literal_stream_fully_rehashed'] and p['stream'] is None for p in d['profiles'])
        assert d['totals'] == {key: sum(p['checker'][key] for p in d['profiles']) for key in d['totals']}
        assert d['weighted_tables'] == sum(p['generator']['corner_representative_tables'] for p in d['profiles'])
        execution = next(e for e in observed['executions'] if e['kind'] == k)
        assert execution['observed_exit_code'] == 0 and execution['receipt'] == rec(BOUND / f'{k}.json')
        assert execution['closed_required'] == len(closed) and execution['missing'] == len(d['missing_local_indices'])
        printed = json.loads(Path(execution['stdout']['path']).read_text().splitlines()[-1])
        assert printed['receipt'] == execution['receipt'] and printed['status'] == d['status']
        assert not Path(execution['stderr']['path']).read_bytes()
        cases.append({'kind': k, 'required': required_count, 'old_required': old_count, 'selected': selected_count,
                      'source_bound_binding_receipt': execution['receipt'], 'observed_exit': execution,
                      'scope_reconstruction': stages, 'historical_closed_at_binding_time': len(closed),
                      'historical_missing_at_binding_time': len(d['missing_local_indices'])})
    result = {
        'status': 'PASS_FULL_REQUIRED550_60_FINALIZER_SOURCE_AND_BINDING_AUDIT_NOT_FINITE_COMPLETION',
        'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'program': rec(__file__),
        'source': derivation['derived'], 'derivation': rec(HERE / 'three19_required_subset_finalizer_derivation.json'),
        'full_human_source_read': ['597-line finalizer including inherited literal/profile checks', '252-line inserted helper',
                                   '139-line exact deriver and complete frozen dependency mapping'],
        'exact_forward_inverse_edits': 8, 'finite_profile_and_base_bindings_byte_identical': True,
        'review_findings': [
            'Every required profile has the unchanged literal typing, gzip EOF/hash, producer/checker exit and count obligations in complete mode.',
            'The exact old-required/selected partitions are 228+322 and 16+44; proof-redundant closed rows are excluded from adopted counts.',
            'Complete mode additionally requires the hard-bound invocation summary, observed runner exit and separate observed outer tool exit, all zero and joined to the selected indices.',
            'Unknown prior wrapper outcomes remain explicit; their closed individual receipts are independently checked.',
            'Frozen550/60 is a conservative earlier scope; this audit does not modify later538 arithmetic or production schedules.',
        ],
        'cases': cases, 'verified_bindings_count': len(SEEN), 'verified_bindings': list(SEEN.values()),
        'scope': 'Source and exact closed binding-receipt audit only. No new full literal-stream execution, continuation completion or global nineteen-arrow exclusion is asserted.'
    }
    with OUT.open('x') as f:
        json.dump(result, f, indent=2); f.write('\n')
    print(json.dumps({'status': result['status'], 'receipt': rec(OUT), 'bindings': len(SEEN),
                      'predicate_booleans': sum(s['predicates'] for c in cases for s in c['scope_reconstruction'])}), flush=True)

if __name__ == '__main__':
    main()
