#!/usr/bin/env python3
"""Independent exact derivative and all-source proof-mask reconstruction."""
from pathlib import Path
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners')
OUT = ROOT / 'acyclic/outputs/refined_small_corner_sources_independent_review.json'
assert not OUT.exists()
cache = {}

def info(path):
    p = Path(path)
    if str(p) not in cache:
        cache[str(p)] = {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
    return cache[str(p)]

def load(path):
    return json.loads(Path(path).read_text())

def verify(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            got = info(value['path'])
            assert got['sha256'] == value['sha256']
            if 'bytes' in value:
                assert got['bytes'] == value['bytes']
        for child in value.values():
            verify(child)
    elif isinstance(value, list):
        for child in value:
            verify(child)

deriv_path = BASE / 'engine_derivations.json'
deriv = load(deriv_path); verify(deriv)
assert deriv['status'] == 'PASS_EXACT_FIVE_PLUS_FIVE_REFINED_SMALL_CORNER_ENGINE_DERIVATIONS'
assert len(deriv['source_derivations']) == 2
for record in deriv['source_derivations']:
    text = Path(record['parent']['path']).read_text()
    assert len(record['replacements']) == 5
    for change in record['replacements']:
        assert text.count(change['old']) == 1
        text = text.replace(change['old'], change['new'])
    assert text.encode() == Path(record['new_source']['path']).read_bytes()
    assert 'if((proof_flags[A.id]&2)&&(N==3||S<=4))' in text
    assert 'if((proof_flags[A.id]&4)&&N==3)' in text
    assert 'if(N==3&&A.c==2&&M==A.r*A.c+1)' in text
    assert 'if(N==3&&A.r==2&&M==A.r*A.c+1)' in text

flags = load(deriv['proof_flags']['path']); verify(flags)
assert flags['status'] == 'PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS'
stable = load(ROOT / 'outputs/stable_syzygy_sources_root_review.json')
old = load(ROOT / 'acyclic/outputs/idempotent_pair_sources5_to10_v2_scope.json')
family = load(ROOT / 'converse/scope18/seven_triangular_family_literal_binding.json')
assert stable['status'] == 'PASS_ROOT_INDEPENDENT_ALL_POSITIVE_STABLE_SYZYGY_WITNESSES_AND_COMPLETE_SOURCE_MAP'
assert family['source_indices'] == [3,15,19,28,34,39]
orders = []
pure = []
total = 0
for row in flags['orders']:
    m = row['order']
    previous = next(x for x in old['orders'] if x['order'] == m)
    checked = next(x for x in stable['orders'] if x['order'] == m)
    assert row['source'] == previous['source'] == checked['source']
    lines = Path(row['source']['path']).read_text().splitlines()
    oldlines = Path(row['old_graph_flags']['path']).read_text().splitlines()
    assert oldlines[0] == 'source_index\tomit'
    assert len(lines) == row['source_rows'] == len(oldlines)-1
    positive = set(checked['positive_source_indices'])
    triangular = set(family['source_indices']) if m == 7 else set()
    expected = ['source_index\tproof_mask\n']
    graph_count = 0
    for i, line in enumerate(lines):
        fields = line.split('\t')
        sid, size, nr, nc = map(int, fields[:4])
        assert sid == i and size == m
        oldsid, bit = map(int, oldlines[i+1].split('\t'))
        assert oldsid == i and bit in (0,1)
        graph_count += bit
        mask = bit | (2 if i in positive else 0) | (4 if i in triangular else 0)
        if mask:
            assert (nr,nc) == (2,2)
        expected.append(f'{i}\t{mask}\n')
        if nr*nc+1 == m:
            labels = list(map(int, fields[5])); word = list(map(int, fields[4]))
            assert sorted(labels) == list(range(1,m)) and len(word) == m*m
            table = [word[a*m:(a+1)*m] for a in range(m)]
            for a in range(m):
                assert table[0][a] == table[a][0] == a
            for a in range(nr):
                for b in range(nc):
                    for c in range(nr):
                        for d in range(nc):
                            assert table[labels[a*nc+b]][labels[c*nc+d]] == labels[a*nc+d]
            pure.append({'order':m,'source_index':i,'rows':nr,'columns':nc,'literal_table':table,
                         'whole_two_column_gate_when_N3':nc==2,'row_independent_gate_when_N3':nr==2})
    assert ''.join(expected).encode() == Path(row['proof_flags']['path']).read_bytes()
    remain = sorted(set(previous['r3_remaining_indices'])-positive-triangular)
    assert remain == row['remaining_indices_before_other_theorems']
    assert graph_count == row['graph_flag_rows']
    assert len(positive) == row['stable_flag_rows'] and len(triangular) == row['triangular_family_flag_rows']
    assert len(remain) == row['after_stable_and_family']
    orders.append({'order':m,'source_rows':len(lines),'graph_flags':graph_count,
                   'stable_flags':len(positive),'triangular_flags':len(triangular),'remaining_before_pure_band_gates':len(remain)})
    total += len(lines)
assert total == flags['flag_rows'] == 165734
assert pure == deriv['pure_band_source_bindings']
assert [(r['order'],r['source_index'],r['rows'],r['columns']) for r in pure] == [(5,0,2,2),(7,41,2,3),(7,42,3,2),(9,8042,2,4),(9,8043,4,2),(10,157130,3,3)]
prior_reviews = [ROOT / ('acyclic/outputs/'+name) for name in [
    'combined_small_corner_sources_independent_review.json',
    'digit_scope_closed_independent_review.json',
    'stable_syzygy_scope_complete.json',
    'seven_triangular_family_independent_review.json',
    'two_column_band_independent_review.json',
    'two_row_band_row_independent_review.json']]
for p in prior_reviews:
    assert str(load(p)['status']).startswith('PASS')

result = {
    'status':'PASS_FULL_REFINED_ENGINE_SOURCES_EXACT_DERIVATIONS_AND_ALL_PROOF_MASKS_CONTROLS_PENDING',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source':info(Path(__file__)), 'derivation':info(deriv_path),
    'proof_flags':deriv['proof_flags'], 'prior_full_reviews':[info(p) for p in prior_reviews],
    'source_derivations':[{k:r[k] for k in ['role','parent','new_source']} for r in deriv['source_derivations']],
    'orders':orders,'total_flag_rows':total,
    'pure_band_bindings':[{k:r[k] for k in ['order','source_index','rows','columns']} for r in pure],
    'full_source_findings':[
        'Read both full refined sources and both derivation/flag programs. Exact5+5 replacements reproduce both frozen successors; all action enumeration, orbit weights, literal certificates, scalar checks and stream traversal remain inherited unchanged.',
        'The strict mask parser checks full ordered catalog length, no suffix, bit range,2x2 shape for nonzero masks and order7 for triangular flags. Every mask byte was separately reconstructed from the independent stable receipt, preceding graph flags and literal six-source family.',
        'Stable whole-source gates apply only toN3 or the already boundedN4 state<=4 scope. The six triangular sources apply only toN3. No N4/S8 stable omission is introduced.',
        'Pure-band cardinality and literal tables identify exactly the six listed catalogs. The two-column gate applies only toN3. The row-independent two-row gate compares every column in the correct validated band order and applies only toN3.',
        'The row-independent theorem is used as a CP2 exclusion requiring rationalb2<=1; the gate does not assert unconditional product vanishing on every skipped higher-b2 action.',
        'The independent scope checker uses explicit digitwise row-map equality while the producer uses equality of complete encoded maps. These tests are equivalent, and both precede all action/count streams in the same scope.',
        'The new all-state2x3 source41 proof is not present in these frozen engines and is not used as a dependency of this review.'
    ],
    'verified_bindings':list(cache.values()),
    'scope':'Source and complete mask review only. Fresh build/control receipts and observed production/scope joins remain required before adopting new run outputs.'
}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),'orders':orders},indent=2))
