#!/usr/bin/env python3
"""Run the repeated-code rational basis search on the thirty target orders."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kind', choices=['single', 'double'], required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    out = args.output or (here.parent / 'experiments' / f'frex_repeated_batch_{args.kind}.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    records = json.loads((here.parent / 'certificates'
                          / 'frex_natural_order_obstructions.json').read_text())['records']
    results = []
    for number, record in enumerate(records):
        order = record['reference_order']
        command = [sys.executable, str(here / 'frex_repeated_code_witness.py'),
                   '--order', ','.join(map(str, order)), '--tag', f'_type{number:02d}']
        if args.kind == 'single':
            command += ['--dimension', '3', '--all-permutations', '--prime', '11']
        else:
            command += ['--dimension', '4', '--prime', '3']
        print('START', args.kind, 'type', number, order, flush=True)
        done = subprocess.run(command, text=True, capture_output=True)
        print(done.stdout, end='', flush=True)
        if done.returncode:
            print(done.stderr, end='', flush=True)
        results.append({'type': number, 'reference_order': order,
                        'returncode': done.returncode,
                        'stdout': done.stdout, 'stderr': done.stderr})
        out.write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
