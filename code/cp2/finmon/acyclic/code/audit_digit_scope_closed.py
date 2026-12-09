#!/usr/bin/env python3
"""Independent closed-execution binding and exact retry reconstruction."""
from pathlib import Path
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_digit_scope')
OUT = ROOT / 'acyclic/outputs/digit_scope_closed_independent_review.json'
assert not OUT.exists()
cache = {}

def info(path):
    p = Path(path)
    if str(p) not in cache:
        h = hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda: f.read(1048576), b''):
                h.update(block)
        cache[str(p)] = {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}
    return cache[str(p)]

def load(path):
    return json.loads(Path(path).read_text())

def verify(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            p = Path(value['path'])
            if not p.is_absolute():
                p = ROOT.parent / p if p.parts[0] == ROOT.name else ROOT / p
            got = info(p)
            assert got['sha256'] == value['sha256'], (p, got, value)
            if 'bytes' in value:
                assert got['bytes'] == value['bytes']
        for item in value.values():
            verify(item)
    elif isinstance(value, list):
        for item in value:
            verify(item)

review_path = ROOT / 'acyclic/outputs/digit_scope_source_independent_review.json'
review = load(review_path)
verify(review)
deriv_path = BASE / 'gc_retry_derivation.json'
deriv = load(deriv_path)
verify(deriv)
assert deriv['status'] == 'PASS_EXACT_THREE_RULE_FRESH_GCC_GC_CONTROL_RETRY'
text = Path(deriv['parent']['path']).read_text()
for change in deriv['replacements']:
    assert text.count(change['old']) == change['count']
    text = text.replace(change['old'], change['new'])
assert text.encode() == Path(deriv['new_source']['path']).read_bytes()
assert sum(x['count'] for x in deriv['replacements']) == 4
failure = load(deriv['preserved_actual_failure']['path'])
verify(failure)
assert failure['observed_exit_code'] == 1
assert 'Killed signal' in Path(failure['stderr']['path']).read_text()

closed_path = BASE / 'retry_gc/complete_verified.json'
closed = load(closed_path)
assert info(closed_path)['sha256'] == 'e73dd12a452299b0c15d4b0c5ad58f38d50303db73a9d7e623b290e80ea7791c'
assert closed['status'] == 'PASS_DIGIT_ACCESSOR_ALL_INPUTS_AND_TWO_FULL_S7_SCOPE_CONTROLS'
verify(closed)
pre = load(closed['prelaunch']['path'])
verify(pre)
assert pre['status'] == 'PASS_EXACT_DIGIT_DERIVATION_AND_CLOSED_CONTROL_BINDINGS'
assert pre['program'] == closed['program'] == deriv['new_source']
source_deriv = load(closed['derivation']['path'])
verify(source_deriv)
assert closed['builds'][0]['source'] == source_deriv['new_source'] == closed['builds'][1]['source']
assert closed['builds'][0]['binary']['sha256'] == closed['builds'][1]['binary']['sha256']
executions = [x['execution'] for x in closed['builds']]
executions += [closed['all_digits']['build'], closed['all_digits']['execution']]
executions += [x['execution'] for x in closed['regressions']]
assert len(executions) == 6
for ex in executions:
    assert ex['observed_exit_code'] == 0
    stdout = Path(ex['stdout']['path'])
    exit_path = stdout.with_suffix('.exit.json')
    assert load(exit_path) == ex
    info(exit_path)
digits = closed['all_digits']
assert load(digits['execution']['stdout']['path']) == digits['result']
assert digits['result'] == {'status': 'PASS_ALL_ENCODED_DIGITS_AND_TRAILING_ZEROS', 'comparisons': 8 * sum(s**s for s in range(4, 9))}
actual_digit_source = Path(digits['source']['path']).read_text()
assert actual_digit_source.count(source_deriv['extracted_actual_declaration']) == 1
assert [x['profile'] for x in closed['regressions']] == [[6, 4, 7], [7, 3, 7]]
for oldref, reg in zip(pre['old_controls'], closed['regressions']):
    old = load(oldref['path'])
    verify(old)
    assert old['executions']['scope'] == reg['old_execution']
    assert reg['execution']['command'][1:] == reg['old_execution']['command'][1:]
    assert reg['execution']['command'][0] == closed['builds'][0]['binary']['path']
    new = load(reg['execution']['stdout']['path'])
    previous = load(reg['old_execution']['stdout']['path'])
    assert new == reg['scope']
    assert previous == old['independent_checks']['scope']
    assert {k: v for k, v in new.items() if k != 'seconds'} == {k: v for k, v in previous.items() if k != 'seconds'}
    assert Path(reg['execution']['stderr']['path']).read_bytes() == Path(reg['old_execution']['stderr']['path']).read_bytes()
    assert reg['all_counts_and_DFS_identical'] and reg['per_source_stderr_bytes_identical']

result = {
    'status': 'PASS_FULL_DIGIT_ACCESSOR_RETRY_SOURCE_AND_CLOSED_CONTROLS',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)), 'prior_full_engine_review': info(review_path),
    'retry_derivation': info(deriv_path), 'closed_controls': info(closed_path),
    'preserved_original_failed_build': deriv['preserved_actual_failure'],
    'observed_successful_stage_exits': len(executions),
    'digit_comparisons': digits['result']['comparisons'],
    'regression_profiles': [x['profile'] for x in closed['regressions']],
    'findings': [
        'Read the full retry wrapper. The three exact rules change only fresh output paths, derivation path, and GCC garbage-collection thresholds; the source and optimization level stay fixed.',
        'The actual accessor declaration is tested on every transformation code and all eight coordinates for S=4 through8, including trailing zeros. The control performs141206368 comparisons with the original repeated-division initialization.',
        'Both independent builds have observed zero exits and identical binary hashes. All six actual execution records are bound to their separately saved exit records and complete stdout/stderr files.',
        'Both entire closed S7 scope runs have the original arguments after the executable, identical mathematical fields and DFS counts, and byte-identical complete per-source stderr records.',
        'The original killed compiler execution is preserved as a failed attempt. No production completion, new omission, or changed mathematical scope is inferred by this storage optimization.'
    ],
    'verified_files': list(cache.values())
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT), 'verified_files': len(cache)}, indent=2))
