"""Run disjoint reviewed bounded-cache replacements after the original stop."""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('frozen_four17_runner', HERE / 'run_four17_bisets.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
CANONICAL = Path('/tmp/finmon_four17_bisets')
WORK = Path('/workspace/library-files/FINMON_CP2_work/four17_bounded')
at = sys.argv.index('--batch')
batch = sys.argv[at + 1]
assert batch and all(c.isalnum() or c == '_' for c in batch)
del sys.argv[at:at + 2]
indices = [int(value) for value in sys.argv[sys.argv.index('--indices') + 1].split(',')]
assert len(indices) == len(set(indices))
build_path = WORK / 'build_manifest.json'
build = json.loads(build_path.read_text())
regression_path = WORK / 'bounded_cache_regression_verified.json'
regression = json.loads(regression_path.read_text())
assert regression['status'] == 'PASS_EXACT_BOUNDED_CACHE_REGRESSION_AND_LIVE_OWNERSHIP'
assert build['exact_regression_receipt_sha256'] == runner.sha(regression_path)
assert build['cache_entry_cap'] == 64
assert build['source_sha256'] == regression['bounded_source_sha256'] == runner.sha(HERE / 'four17_bisets_bounded.cpp')
assert build['binary_sha256'] == regression['bounded_binary_sha256'] == runner.sha(WORK / 'four17_bisets_bounded')
assert build['original_scope_proof_sha256'] == regression['scope_proof_sha256'] == runner.sha(runner.A / 'notes/four17_biset_scope.md')
assert build['cache_proof_sha256'] == regression['cache_proof_sha256'] == runner.sha(runner.A / 'notes/four17_bounded_cache.md')
original_manifest = json.loads((CANONICAL / 'run_manifest.json').read_text())
assert original_manifest['source_sha256']['acyclic/code/four17_bisets.cpp'] == regression['original_source_sha256']
assert original_manifest['binary_sha256'] == regression['original_binary_sha256']
assert original_manifest['profile_input_sha256'] == runner.INPUT_SHA
assert original_manifest['checker_binary_sha256'] == runner.sha(runner.CHECK)
for source in runner.SOURCES[1:]:
    assert original_manifest['source_sha256'][str(source.relative_to(runner.ROOT))] == runner.sha(source)

stop_path = runner.A / 'outputs/four17_original_intentional_stop.json'
stop = json.loads(stop_path.read_text())
assert stop['status'] == 'INTENTIONALLY_STOPPED_INCOMPLETE_UNBOUNDED_ORIGINAL_SUPERSEDED_BY_REVIEWED_BOUNDED_CACHE'
assert stop['observed_exit_code'] == 130 and stop['session_id'] == 68113
eligible = {row['index']: row for row in stop['remaining_preserved_files']}
assert set(indices) <= set(stop['remaining_disjoint_indices'])
assert not set(indices) & set(stop['active_disjoint_bounded_indices'])
failures = {}
for index in indices:
    assert index in eligible
    assert not (CANONICAL / f'profile_{index:04d}.complete.json').exists()
    record = eligible[index]
    for old in record['preserved_files']:
        path = Path(old['path'])
        assert path.stat().st_size == old['bytes'] and runner.sha(path) == old['sha256']
    failures[index] = record

runner.OUT = WORK / batch
assert not runner.OUT.exists(), 'Never overwrite an earlier bounded restart batch'
runner.OUT.mkdir()
runner.BINARY = WORK / 'four17_bisets_bounded'
runner.SOURCES = [HERE / 'four17_bisets_bounded.cpp'] + runner.SOURCES[1:]
original_popen = runner.subprocess.Popen
original_write = runner.write
binding = {'variant': 'REVIEWED_BOUNDED_BISET_MEMOIZATION_64',
           'build_manifest_path': str(build_path), 'build_manifest_sha256': runner.sha(build_path),
           'exact_regression_path': str(regression_path), 'exact_regression_sha256': runner.sha(regression_path),
           'cache_proof_sha256': build['cache_proof_sha256'],
           'restart_driver_sha256': runner.sha(Path(__file__)),
           'original_stop_receipt_path': str(stop_path), 'original_stop_receipt_sha256': runner.sha(stop_path)}


def guarded_popen(command, *args, **kwargs):
    if str(command[0]) == str(runner.BINARY):
        index = int(command[-2])
        assert index in failures and int(command[-1]) == index + 1
        assert not (CANONICAL / f'profile_{index:04d}.complete.json').exists()
    else:
        assert str(command[0]) == str(runner.CHECK)
    return original_popen(command, *args, **kwargs)


def publish(path, obj):
    if path.name == 'run_manifest.json':
        obj['bounded_cache_binding'] = binding
        obj['prior_incomplete_profiles'] = failures
    elif path.name.endswith('.complete.json'):
        obj['bounded_cache_binding'] = binding
        obj['restart_of_preserved_original_incomplete_profile'] = failures[obj['index']]
    original_write(path, obj)
    if path.name.endswith('.complete.json'):
        assert obj['status'] == 'CHECKED_COMPLETE'
        dest = CANONICAL / path.name
        assert not dest.exists()
        temp = Path(str(dest) + '.bounded_publish_tmp')
        assert not temp.exists()
        temp.write_bytes(path.read_bytes())
        temp.replace(dest)


runner.subprocess.Popen = guarded_popen
runner.write = publish
runner.main()
