"""Restart past killed profiles without changing or overwriting old files.

Only indices whose original scheduler already recorded a generator -9
failure are eligible. All mathematical source/input/proof and binary hashes
must equal the frozen original run. Outputs go to a distinct disk directory.
Only independently checked receipts are published to the canonical join.
"""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('frozen_four17_runner', HERE / 'run_four17_bisets.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
CANONICAL = Path('/tmp/finmon_four17_bisets')
RESTARTS = Path('/workspace/library-files/FINMON_CP2_work/four17_restarts')
indices = [int(value) for value in sys.argv[sys.argv.index('--indices') + 1].split(',')]
assert len(indices) == len(set(indices))
manifest = json.loads((CANONICAL / 'run_manifest.json').read_text())
assert manifest['profile_input_sha256'] == runner.INPUT_SHA
assert manifest['source_sha256'] == {str(p.relative_to(runner.ROOT)): runner.sha(p) for p in runner.SOURCES}
assert manifest['binary_sha256'] == runner.sha(CANONICAL / 'four17_bisets')
assert manifest['checker_binary_sha256'] == runner.sha(runner.CHECK)
assert manifest['proof_sha256'] == runner.sha(runner.A / 'notes/four17_biset_scope.md')
failures = {}
for index in indices:
    failure_path = CANONICAL / f'profile_{index:04d}.failure.json'
    failure = json.loads(failure_path.read_text())
    assert failure['status'] == 'FAILED_NOT_COMPLETE' and failure['index'] == index
    assert failure['error'] == repr(RuntimeError(('generator', index, -9)))
    assert not (CANONICAL / f'profile_{index:04d}.complete.json').exists()
    partial = CANONICAL / f'profile_{index:04d}.partial.tsv.gz'
    log = CANONICAL / f'profile_{index:04d}.generator.stderr'
    failures[index] = {'failure_path': str(failure_path), 'failure_sha256': runner.sha(failure_path),
                       'preserved_partial_path': str(partial), 'preserved_partial_sha256': runner.sha(partial),
                       'preserved_generator_log': str(log), 'preserved_generator_log_sha256': runner.sha(log)}

runner.OUT = RESTARTS
runner.BINARY = CANONICAL / 'four17_bisets'
original_popen = runner.subprocess.Popen
original_write = runner.write


def guarded_popen(command, *args, **kwargs):
    if str(command[0]) == str(runner.BINARY):
        index = int(command[-2])
        assert index in failures and int(command[-1]) == index + 1
        assert not (CANONICAL / f'profile_{index:04d}.complete.json').exists()
    else:
        assert str(command[0]) == str(runner.CHECK), 'Only frozen producer and checker allowed'
    return original_popen(command, *args, **kwargs)


def publish(path, obj):
    if path.name == 'run_manifest.json':
        obj['prior_failures'] = failures
        obj['restart_driver_sha256'] = runner.sha(Path(__file__))
        obj['original_manifest_sha256'] = runner.sha(CANONICAL / 'run_manifest.json')
    elif path.name.endswith('.complete.json'):
        index = obj['index']
        obj['restart_of_preserved_killed_profile'] = failures[index]
        obj['restart_driver_sha256'] = runner.sha(Path(__file__))
    original_write(path, obj)
    if path.name.endswith('.complete.json'):
        assert obj['status'] == 'CHECKED_COMPLETE'
        dest = CANONICAL / path.name
        assert not dest.exists(), 'Never replace an existing completion receipt'
        temporary = Path(str(dest) + '.restart_publish_tmp')
        assert not temporary.exists()
        temporary.write_bytes(path.read_bytes())
        temporary.replace(dest)


runner.subprocess.Popen = guarded_popen
runner.write = publish
runner.main()
