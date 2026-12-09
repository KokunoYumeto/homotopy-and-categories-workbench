"""Run a disjoint far-tail batch, publishing only checked canonical receipts.

The original scheduler keeps its two live producers.  This batch writes
all partial streams in a separate directory.  A frontier monitor stops
new tail work with a thirty-profile safety margin before the original
scheduler can reach its assigned indices.  Source/table/checker code is
the same frozen canonical census code.
"""
import importlib.util
import json
from pathlib import Path
import signal
import sys
import threading
import time

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen_four17_runner',HERE/'run_four17_bisets.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
CANONICAL=Path('/tmp/finmon_four17_bisets')
TAIL=Path('/home/agent/FINMON_CP2_work/four17_tail')
TAIL.mkdir(parents=True,exist_ok=True)
order=json.loads((CANONICAL/'run_manifest.json').read_text())['profiles']
position={index:i for i,index in enumerate(order)}
indices=[int(x) for x in sys.argv[sys.argv.index('--indices')+1].split(',')]
assert len(indices)==len(set(indices))
for index in indices:
    assert not (CANONICAL/f'profile_{index:04d}.generator.stderr').exists()
    assert not (CANONICAL/f'profile_{index:04d}.complete.json').exists()

runner.OUT=TAIL
runner.BINARY=CANONICAL/'four17_bisets'
cancel=threading.Event();finished=threading.Event();lock=threading.Lock();children={}
original_popen=runner.subprocess.Popen
original_write=runner.write


def frontier():
    seen=[int(p.name.split('_')[1].split('.')[0]) for p in CANONICAL.glob('profile_*.generator.stderr')]
    return max(position[i] for i in seen)


def guarded_popen(command,*args,**kwargs):
    index=int(command[-2])
    with lock:
        assert not cancel.is_set(),'Tail scheduling stopped before original frontier'
        assert position[index]-frontier()>30,'Tail safety margin exhausted'
        assert not (CANONICAL/f'profile_{index:04d}.generator.stderr').exists(),'Original owns this index'
        proc=original_popen(command,*args,**kwargs)
        children[index]=proc
        return proc


def publish(path,obj):
    original_write(path,obj)
    if path.name.endswith('.complete.json'):
        index=obj['index']
        assert obj['status']=='CHECKED_COMPLETE'
        with lock:
            children.pop(index,None)
            assert not (CANONICAL/f'profile_{index:04d}.generator.stderr').exists(),'Original unexpectedly reached tail index'
            dest=CANONICAL/path.name
            assert not dest.exists(),'Canonical completion already exists'
            temp=CANONICAL/(path.name+'.tail_publish_tmp')
            temp.write_bytes(path.read_bytes());temp.replace(dest)


def monitor():
    while not finished.wait(0.2):
        with lock:
            live={i:p for i,p in children.items() if p.poll() is None}
            current=frontier()
            if any(position[i]-current<=30 for i in live):
                cancel.set()
                for proc in live.values():proc.send_signal(signal.SIGINT)
                (TAIL/'frontier_safety_stop.json').write_text(json.dumps({
                    'status':'INTENTIONAL_TAIL_STOP_BEFORE_ORIGINAL_FRONTIER',
                    'frontier_position':current,'live_indices':list(live),
                    'reason':'Preserve a thirty-profile separation; no tail output is a completion until checked.'},indent=2)+'\n')
                return


runner.subprocess.Popen=guarded_popen
runner.write=publish
watch=threading.Thread(target=monitor,daemon=True);watch.start()
try:
    runner.main()
finally:
    finished.set();watch.join()
