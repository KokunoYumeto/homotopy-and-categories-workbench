#!/usr/bin/env python3
"""Read-only source/derivation and closed-execution binding audit.

This program does not import or execute the producer, checker, or control
wrapper.  A separately authored peer audit owns the full old-stream filter
reconstruction.  Here the complete reviewed wrapper is bound to its exact
four-edit derivation and all three observed, closed control executions.
"""
from pathlib import Path
import ast
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
WORK = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_small_corners')
OUT = ROOT / 'acyclic/outputs/combined_small_corner_controls_independent_review.json'
assert not OUT.exists(), 'Preserve every existing review.'
CACHE = {}


def resolve(value):
    p = Path(value)
    if p.is_absolute():
        return p
    return ROOT.parent / p if p.parts[0] == ROOT.name else ROOT / p


def info(value):
    p = resolve(value)
    if str(p) not in CACHE:
        h = hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
        CACHE[str(p)] = {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}
    return CACHE[str(p)]


def refs(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            got = info(value['path'])
            assert got['sha256'] == value['sha256'], value['path']
            if 'bytes' in value:
                assert got['bytes'] == value['bytes'], value['path']
        for v in value.values():
            refs(v)
    elif isinstance(value, list):
        for v in value:
            refs(v)


def read(p):
    return json.loads(resolve(p).read_text())


deriv_path = WORK / 'control_v2_derivation.json'
deriv = read(deriv_path)
refs(deriv)
assert deriv['status'] == 'PASS_EXACT_FOUR_EDIT_CONTROL_WRAPPER_DERIVATION'
assert len(deriv['replacements']) == 4
assert deriv['parent']['sha256'] == 'ea91a96f8ca0fe4c03f92b437809489a4e4a60ec6445a74c3ee4a5ba2877d206'
assert deriv['new_source']['sha256'] == 'ebd4e4d43ec8bef42802ce3c223bda0c8ffa4ac320dbc6a7bdf93db94e2d22c4'
tree = ast.parse(resolve(deriv['program']['path']).read_text())
declared = next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'changes' for t in n.targets))
assert declared == [(r['old'], r['new']) for r in deriv['replacements']]
new = resolve(deriv['parent']['path']).read_text()
for old, replacement in declared:
    assert new.count(old) == 1
    new = new.replace(old, replacement)
assert new.encode() == resolve(deriv['new_source']['path']).read_bytes()
ast.parse(new)

source_review_path = ROOT / 'acyclic/outputs/combined_small_corner_sources_independent_review.json'
source_review = read(source_review_path)
refs(source_review)
build_path = WORK / 'builds_verified.json'
build = read(build_path)
refs(build)
assert build['status'] == 'PASS_FOUR_OBSERVED_REPRODUCIBLE_COMBINED_ENGINE_BUILDS'
assert len(build['builds']) == 4
for i, entry in enumerate(build['builds']):
    expected_source = source_review['producer' if i < 2 else 'checker']
    assert entry['source'] == expected_source
    execution = entry['execution']
    assert execution['observed_exit_code'] == 0
    assert execution['command'] == ['g++', '-O2', '-std=c++17', entry['source']['path'], '-lz', '-o', entry['binary']['path']]
assert build['builds'][0]['binary']['sha256'] == build['builds'][1]['binary']['sha256']
assert build['builds'][2]['binary']['sha256'] == build['builds'][3]['binary']['sha256']
assert build['derivation'] == source_review['derivation']
producer = build['builds'][0]['binary']['path']
checker = build['builds'][2]['binary']['path']

controls = []
stage_exits = []
shared_counts = ['raw_right_actions_over_band_forms', 'right_action_state_orbits',
                 'left_action_scopes', 'raw_left_actions', 'biset_state_orbits',
                 'proper_biset_retracts', 'wrong_H1', 'wrong_H2', 'square_zero',
                 'positive_H3', 'analytic_scope_gates']
for profile in [(7, 3, 7), (6, 4, 7), (9, 4, 4)]:
    m, n, s = profile
    stem = WORK / f'control_m{m}_n{n}_s{s}'
    receipt_path = Path(str(stem) + '.complete_verified.json')
    receipt = read(receipt_path)
    refs(receipt)
    assert receipt['status'] == 'PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'
    assert receipt['profile'] == list(profile)
    assert receipt['program'] == deriv['new_source']
    pre = read(receipt['prelaunch']['path'])
    refs(pre)
    assert pre['status'] == 'PASS_COMBINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS'
    assert pre['profile'] == list(profile)
    assert pre['baseline_receipt'] == receipt['baseline_receipt']
    dependency_paths = {resolve(d['path']) for d in pre['dependencies']}
    assert resolve(deriv['new_source']['path']) in dependency_paths
    assert build_path in dependency_paths
    assert WORK / 'engine_derivations.json' in dependency_paths
    prod = receipt['producer']
    scope = receipt['independent_checks']['scope']
    lit = receipt['independent_checks']['literal']
    link = receipt['independent_checks']['stream_join']
    assert prod['status'] == 'COMPLETE' and prod['unexcluded'] == 0
    assert prod['profile'] == scope['profile'] == link['profile'] == list(profile)
    assert scope['status'] == lit['status'] == link['status'] == 'PASS'
    for k in shared_counts:
        assert prod[k] == scope[k], (profile, k)
    assert scope['analytically_omitted_left_records'] == scope['analytically_omitted_left_scopes'] == 0
    assert prod['retained'] == prod['square_zero'] + prod['positive_H3'] == lit['records'] == link['retained_literal_categories_matched']
    assert prod['right_action_state_orbits'] == link['right_action_orbits_read']
    assert prod['biset_state_orbits'] == link['action_orbits_read']
    assert lit['unexcluded_records'] == 0
    assert prod['biset_state_orbits'] == sum(prod[k] for k in ['proper_biset_retracts', 'wrong_H1', 'wrong_H2', 'square_zero', 'positive_H3', 'unexcluded'])
    filt = receipt['exact_old_stream_filter']
    assert filt['kept_right'] == prod['right_action_state_orbits']
    assert filt['kept_left'] == prod['biset_state_orbits']
    assert filt['kept_certificates'] == prod['retained']
    assert filt['matched_left_scope_rows'] == prod['left_action_scopes']
    assert filt['nil_actor_pruned_DFS_rows'] == (106 if profile == (6, 4, 7) else 0)
    for name, expected in [('producer', prod), ('scope', scope), ('literal', lit)]:
        execution = receipt['executions'][name]
        assert execution['observed_exit_code'] == 0
        assert execution == read(Path(str(stem) + f'.{name}.exit.json'))
        assert read(execution['stdout']['path']) == expected
        if name in ('producer', 'scope'):
            command = execution['command']
            assert command[0] == (producer if name == 'producer' else checker)
            assert command[1:4] == [str(v) for v in profile]
            assert command[7] == str(stem)
            assert info(command[4]) == next(x for x in pre['verified_bindings'] if x['path'] == command[4])
            assert info(command[6]) == next(x for x in pre['verified_bindings'] if x['path'] == command[6])
            assert info(command[8]) == next(x for x in pre['verified_bindings'] if x['path'] == command[8])
        else:
            assert execution['command'] == ['/tmp/check_literal_bisets18_wide', str(stem) + '.certificates.tsv.gz']
        stage_exits.append({'profile': list(profile), 'stage': name, 'observed_exit_code': 0})
    execution = receipt['executions']['stream_join']
    assert execution['observed_exit_code'] == 0
    assert execution == read(Path(str(stem) + '.link.exit.json'))
    assert read(Path(str(stem) + '.stream_join_verified.json')) == link
    assert execution['command'][-2:] == ['--out', str(stem) + '.stream_join_verified.json']
    stage_exits.append({'profile': list(profile), 'stage': 'stream_join', 'observed_exit_code': 0})
    baseline = read(receipt['baseline_receipt']['path'])
    if profile == (6, 4, 7):
        refs(baseline)
        assert baseline['status'] == 'PASS_FRESH_ORIGINAL_SIX_FOUR_SEVEN_CONTROL_BASELINE'
        baseline_pre = read(Path(str(stem) + '.baseline_prelaunch.json'))
        refs(baseline_pre)
        assert baseline_pre['status'] == 'PASS_FRESH_ORIGINAL_BASELINE_PRELAUNCH_BINDINGS'
        assert baseline_pre['program'] == deriv['new_source']
        for name, ex in baseline['executions'].items():
            assert ex['observed_exit_code'] == 0
            stage_exits.append({'profile': list(profile), 'stage': 'baseline_' + name, 'observed_exit_code': 0})
        oldprod = baseline['producer']
    elif profile == (7, 3, 7):
        refs(baseline)
        assert baseline['status'] == 'PASS_COMPLETE_R3_GRAPH_SOURCE_CONTROL_AND_EXACT_OLD_SUBSEQUENCES'
        oldprod = baseline['producer']
    else:
        oldpiece = next(x for x in baseline['complete_pieces'] if x['profile'] == list(profile))
        refs(oldpiece)
        oldprod = oldpiece['producer']
    assert filt['old_right'] == oldprod['right_action_state_orbits']
    assert filt['old_left'] == oldprod['biset_state_orbits']
    assert filt['old_certificates'] == oldprod['retained']
    controls.append({'profile': list(profile), 'receipt': info(receipt_path),
                     'right_orbits': prod['right_action_state_orbits'],
                     'raw_left_actions': prod['raw_left_actions'],
                     'biset_orbits': prod['biset_state_orbits'],
                     'literal_square_certificates': prod['square_zero'],
                     'positive_H3': prod['positive_H3'], 'survivors': prod['unexcluded'],
                     'exact_filter_summary': filt})

assert len(stage_exits) == 16
result = {
    'status': 'PASS_FULL_CONTROL_WRAPPER_REVIEW_EXACT_FOUR_EDITS_AND_CLOSED_EXECUTION_BINDINGS',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)), 'control_source': deriv['new_source'],
    'control_derivation': info(deriv_path), 'prior_engine_source_review': info(source_review_path),
    'build_manifest': info(build_path), 'controls': controls, 'stage_exits': stage_exits,
    'verified_file_count': len(CACHE),
    'verified_file_bindings': list(CACHE.values()),
    'full_source_findings': [
        'Read the complete v2 wrapper and the complete four-edit deriver. The exact recorded edits reconstruct the wrapper byte for byte from the frozen original.',
        'The corrected required-target set is derived from the literal minimal ideal and its principal left ideals. It is used before right-orbit retention and again for every scope count, so a discarded projective target cannot spuriously keep an otherwise omitted right orbit.',
        'The source reductions are reconstructed from literal tables, including signed integral centrality and the sole-pair congruence. The nil target is found independently by all identity-fixing table isomorphisms. The nil actor filter is applied to the decoded full old action.',
        'Every retained right row is compared after only ID renumbering. Every retained left row and certificate is compared exactly, with exhaustion on both sides; all raw left weights are reconstructed as right-automorphism order divided by left stabilizer.',
        'Right scope rows are unchanged except for independently recomputed active-target counts and zeroed empty scopes. Left raw/orbit/reason counts are rebuilt; only the expressly restricted nil-target DFS node count may decrease.',
        'The fresh 6/4/7 baseline is independently produced, scope-checked, literally checked and stream-joined because its historical predecessor used an older retraction gate. All four baseline stage exits and all twelve combined-control stage exits are observed zero and bound to immutable logs.',
        'Control completion is written only after complete producer status, zero survivors, all independent checks, exact old-stream comparisons and final dependency rehashes. Failed stages cannot create a completed-control receipt.'
    ],
    'scope': 'Full source and exact derivation review, with rehashed closed-control receipts, stage outputs and dependency bindings. The independent peer old-stream reconstruction remains a separately named data audit. No eighteen-arrow production completion is asserted.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT), 'controls': [{k: v for k, v in c.items() if k != 'exact_filter_summary'} for c in controls], 'stage_exit_count': len(stage_exits), 'verified_file_count': len(CACHE)}, indent=2))
