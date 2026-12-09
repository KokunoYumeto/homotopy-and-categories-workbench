#!/usr/bin/env python3
"""Bind the full source review and independently verify its exact data joins."""
from pathlib import Path
from datetime import datetime, timezone
import gzip
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SCOPE = ROOT / 'converse/scope18'
WORK = Path('/workspace/library-files/FINMON_CP2_work/linear18')
OUT = ROOT / 'acyclic/outputs'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def record(path):
    p = Path(path)
    return {'path': str(p), 'sha256': digest(p), 'bytes': p.stat().st_size}


def read(path):
    return json.loads(Path(path).read_text())


checked = {}


def rehash(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            p = Path(value['path'])
            actual = record(p)
            assert actual['sha256'] == value['sha256'], str(p)
            assert 'bytes' not in value or actual['bytes'] == value['bytes'], str(p)
            checked[str(p)] = actual
        for item in value.values():
            rehash(item)
    elif isinstance(value, list):
        for item in value:
            rehash(item)


def exact_derivative(parent, child, replacements):
    text = Path(parent).read_text()
    for item in replacements:
        assert text.count(item['before']) == 1
        text = text.replace(item['before'], item['after'])
    assert text == Path(child).read_text()


control_path = WORK / 'v3/controls_001/controls_verified.json'
assert digest(control_path) == 'c2a06e35752ef20295367cd32374580310ec29c8f0c85913d86be2cf24b63a59'
controls = read(control_path)
assert controls['status'] == 'PASS_EXACT17_AND_INDEPENDENT_EDGE_FIXED_TRIVIAL_FILTERED18_V3_CONTROLS'
rehash(controls)
derivation_path = SCOPE / 'linear18_v3_derivation.json'
derivation = read(derivation_path)
rehash(derivation)
assert len(derivation['exact_replacements']) == 7
exact_derivative(derivation['parent_source']['path'], derivation['new_source']['path'], derivation['exact_replacements'])
assert read(derivation['build_exit']['path'])['observed_returncode'] == 0

profile_reports = []
for item in controls['profiles']:
    source = read(item['old_receipt']['path'])
    new = Path(item['new_stream']['path']).read_bytes()
    assert new.startswith(b'source\ttarget\tcomposition\treason\talpha\tprimitive\n')
    if item['arrows'] == 17:
        old = (WORK / 'regression17_profile68.tsv').read_bytes()
        assert old == new
        assert hashlib.sha256(old).hexdigest() == source['uncompressed_sha256']
        assert len(old) == source['uncompressed_bytes']
        assert read(item['observed_exit']['path'])['observed_returncode'] == 0
        rehash(read(item['observed_exit']['path']))
        new_fields = {'edge_h2_evaluations', 'adjacent_pair_cuts', 'long_fixed_arrow_cuts', 'trivial_extreme_triples'}
        assert {k: v for k, v in item['generator'].items() if k not in new_fields} == source['generator']
        assert all(item['generator'][k] == 0 for k in new_fields)
        profile_reports.append({'arrows': 17, 'index': item['index'], 'exact_bytes': len(new), 'exact_old_footer': True})
    else:
        with gzip.open(item['old_stream']['path'], 'rb') as stream:
            old = stream.read()
        with gzip.open(item['new_gzip']['path'], 'rb') as stream:
            assert stream.read() == new
        assert hashlib.sha256(old).hexdigest() == source['uncompressed_sha256']
        assert len(old) == source['uncompressed_bytes']
        old_count = len(old.splitlines()) - 1
        new_count = len(new.splitlines()) - 1
        counts = item['counts']
        assert old_count == counts['old'] == source['checker']['records']
        assert new_count == counts['retained'] == item['checker']['records']
        assert old_count == new_count + counts['removed']
        assert item['generator']['hom_orbit_candidates_written'] == new_count
        assert item['generator']['biset_triples'] == source['generator']['biset_triples']
        assert item['generator']['orbit_cache_resets'] == source['generator']['orbit_cache_resets'] == 0
        assert item['checker']['status'] == 'PASS' and item['checker']['unexcluded_records'] == 0
        for key in ['producer_exit', 'checker_exit']:
            exit_record = read(item[key]['path'])
            rehash(exit_record)
            assert exit_record['observed_returncode'] == 0
        profile_reports.append({'arrows': 18, 'index': item['index'], 'old_records': old_count,
                                'new_records': new_count, 'removed_records': counts['removed'],
                                'literal_filtered_stream_source_fully_reviewed': True})

runner_derivation_path = SCOPE / 'linear18_v3_runner_derivation.json'
runner_derivation = read(runner_derivation_path)
assert runner_derivation['status'] == 'EXACT_SEPARATE_IMMUTABLE_LINEAR18_V3_RUNNER_DERIVATION'
assert len(runner_derivation['changes']) == 9
assert digest(runner_derivation['parent_path']) == runner_derivation['parent_sha256']
assert digest(runner_derivation['new_path']) == runner_derivation['new_sha256']
assert digest(SCOPE / 'derive_linear18_v3_runner.py') == runner_derivation['deriver_sha256']
exact_derivative(runner_derivation['parent_path'], runner_derivation['new_path'], runner_derivation['changes'])

command = ['python', str(SCOPE / 'run_linear18_v3.py'), '--bind-only']
run = subprocess.run(command, capture_output=True, text=True)
stdout = OUT / 'linear18_v3_runner_independent_bind.stdout'
stderr = OUT / 'linear18_v3_runner_independent_bind.stderr'
with stdout.open('x') as stream:
    stream.write(run.stdout)
with stderr.open('x') as stream:
    stream.write(run.stderr)
assert run.returncode == 0, run.stderr
binding_output = json.loads(run.stdout)
assert binding_output['status'] == 'FROZEN_BINDINGS_PASS'
manifest_path = Path(binding_output['manifest'])
assert digest(manifest_path) == binding_output['sha256'] == 'a1564c83018b76b63e333481f64a9944658baa14655681aa9c8d3c362fe56fe5'
manifest = read(manifest_path)
assert manifest['status'] == 'FROZEN_LINEAR18_V3_IMMUTABLE_RUN'
rehash(manifest['bindings'])
assert manifest['bindings']['runner_source'] == record(SCOPE / 'run_linear18_v3.py')

result = {
    'status': 'PASS_FULL_LINEAR18_V3_CONTROL_AND_NINE_EDIT_RUNNER_REVIEW',
    'utc': datetime.now(timezone.utc).isoformat(),
    'source': record(SCOPE / 'run_linear18_v3.py'),
    'review_checker_source': record(Path(__file__)),
    'control_source': record(SCOPE / 'check_linear18_v3_controls.py'),
    'controls': record(control_path),
    'producer_derivation': record(derivation_path),
    'runner_derivation': record(runner_derivation_path),
    'runner_deriver': record(SCOPE / 'derive_linear18_v3_runner.py'),
    'manifest': record(manifest_path),
    'full_read_findings': [
        'The control filter constructs each complete two-object normalized nerve literally. Identities precede all other arrows after restriction; the table convention is checked as table[after,before].',
        'The independent integer Bareiss determinant modulo 32003 matches the sufficient semisimplicity test. Binary second homology zero implies rational second homology zero.',
        'The union of adjacent and long fixed-arrow predicates agrees exactly with a fixed incident arrow at the opposite corner. Triviality requires all arrows on both relevant stalks.',
        'The exact17 control preserves the ordered bytes and every old footer field. Both18 controls have zero cache resets and compare the exact ordered old stream after literal filtering; no orbit representative can be exchanged silently.',
        'All nine runner edits were fully read and reconstructed. The entire V2 source/catalog/proof/input reconstruction remains in force before new V3 bindings are added.',
        'Closed-producer recovery, immutable attempts, observed zero exits, complete footer, typed stream, independent checker and atomic publication are unchanged. Every requested profile rehashes all bound files.',
        'CHECKED_COMPLETE means a profile was checked; a final exclusion must additionally require zero unexcluded records and a disjoint complete profile partition.'
    ],
    'profiles': profile_reports,
    'bound_files': list(checked.values()),
    'binding_execution': {'command': command, 'observed_returncode': run.returncode,
                          'stdout': record(stdout), 'stderr': record(stderr)},
    'scope': 'Executed control-data/provenance joins and bind-only check, plus full source review. No production was started and no complete18 census is asserted.'
}
target = OUT / 'linear18_v3_controls_runner_independent_review.json'
with target.open('x') as stream:
    stream.write(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': record(target), 'bound_files': len(checked)}))
