"""Verify already closed tail outputs; this driver cannot launch producers.

The first tail launcher dispatched checkers through a producer-only guard.
Its complete generator outputs remain valid inputs.  This separate driver
preserves those failure logs and performs the missing independent checks.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen_four17_runner',HERE/'run_four17_bisets.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
CANONICAL=Path('/tmp/finmon_four17_bisets')
TAIL=Path('/home/agent/FINMON_CP2_work/four17_tail')
tag=sys.argv[sys.argv.index('--tag')+1]
at=sys.argv.index('--tag');del sys.argv[at:at+2]
indices=[int(x) for x in sys.argv[sys.argv.index('--indices')+1].split(',')]
manifest=json.loads((TAIL/'run_manifest.json').read_text())
runner.OUT=TAIL;runner.BINARY=CANONICAL/'four17_bisets'
assert manifest['profile_input_sha256']==runner.INPUT_SHA
assert manifest['source_sha256']=={str(p.relative_to(runner.ROOT)):runner.sha(p) for p in runner.SOURCES}
assert manifest['binary_sha256']==runner.sha(runner.BINARY)
assert manifest['checker_binary_sha256']==runner.sha(runner.CHECK)
assert manifest['proof_sha256']==runner.sha(runner.A/'notes/four17_biset_scope.md')
for index in indices:
    stem=TAIL/f'profile_{index:04d}'
    assert Path(str(stem)+'.certificates.tsv.gz').is_file()
    assert not Path(str(stem)+'.partial.tsv.gz').exists()
    assert Path(str(stem)+'.generator.stderr').read_text().strip().splitlines()[-1].startswith('COMPLETE_PROFILE_RANGE ')
    assert not (CANONICAL/f'profile_{index:04d}.generator.stderr').exists()

original_popen=runner.subprocess.Popen
original_write=runner.write


def checker_only(command,*args,**kwargs):
    assert str(command[0])==str(runner.CHECK),'Verification-only driver cannot launch a producer'
    return original_popen(command,*args,**kwargs)


def publish(path,obj):
    if path.name=='run_manifest.json':
        path=TAIL/f'recovery_{tag}_manifest.json'
    elif path.name=='run_summary.json':
        path=TAIL/f'recovery_{tag}_summary.json'
    elif path.name.endswith('.complete.json'):
        index=obj['index'];failure=TAIL/f'profile_{index:04d}.failure.json'
        obj['recovered_after_launcher_dispatch_error']=True
        if failure.exists():
            obj['preserved_launcher_failure']={'path':str(failure),'sha256':runner.sha(failure)}
    original_write(path,obj)
    if path.name.endswith('.complete.json'):
        index=obj['index'];assert obj['status']=='CHECKED_COMPLETE'
        assert not (CANONICAL/f'profile_{index:04d}.generator.stderr').exists(),'Original unexpectedly reached this tail index'
        dest=CANONICAL/path.name
        if dest.exists():assert dest.read_bytes()==path.read_bytes()
        else:
            temporary=CANONICAL/(path.name+'.tail_publish_tmp')
            temporary.write_bytes(path.read_bytes());temporary.replace(dest)


runner.subprocess.Popen=checker_only
runner.write=publish
runner.main()
