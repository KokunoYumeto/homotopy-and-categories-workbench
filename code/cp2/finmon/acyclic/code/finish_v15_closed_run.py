"""Wait for complete independent receipts, then run the frozen exact joins."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('stem', type=Path)
p.add_argument('arrows', type=int)
p.add_argument('--run-build', choices=['O0', 'O2-noinline'], required=True)
args = p.parse_args()
HERE = Path(__file__).resolve().parent
status_path = Path(str(args.stem) + '.completion_job.json')


def status(stage):
    data = {'status': stage, 'arrows': args.arrows, 'utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
            'scope_note': 'Only COMPLETE_SCOPE_AND_PROVENANCE means that every independent join has finished.'}
    temporary = Path(str(status_path) + '.tmp')
    temporary.write_text(json.dumps(data, indent=2) + '\n')
    temporary.replace(status_path)


deadline = time.monotonic() + 10800
status('WAITING_FOR_COMPLETE_INDEPENDENT_RECEIPTS')
for suffix, expected in [('universal_prunes.verified.json', 'PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE'),
                         ('partial_long_prunes.verified.json', 'PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX')]:
    receipt = Path(str(args.stem) + '.' + suffix)
    while True:
        try:
            data = json.loads(receipt.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            if time.monotonic() > deadline:
                status('INCOMPLETE_TIMEOUT_WAITING_FOR_RECEIPT')
                raise RuntimeError('No complete independent receipt')
            time.sleep(1)
            continue
        assert data['status'] == expected
        break
status('RUNNING_FULL_FROZEN_SCOPE_JOIN')
subprocess.run([sys.executable, str(HERE / 'audit_scope_v15.py'), str(args.stem), str(args.arrows)], check=True)
status('RUNNING_SUPPLEMENTAL_PROVENANCE_JOIN')
subprocess.run([sys.executable, str(HERE / 'bind_v15_complete_provenance.py'), str(args.stem), str(args.arrows),
                '--run-build', args.run_build], check=True)
status('COMPLETE_SCOPE_AND_PROVENANCE')
print(status_path.read_text())
