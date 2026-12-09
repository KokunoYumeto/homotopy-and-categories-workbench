#!/usr/bin/env python3
"""Small temporary-fixture test; never creates a user checkpoint."""
from pathlib import Path
import hashlib
import json
import random
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    W = Path(tempfile.mkdtemp(prefix='FINMON_CP2_packager_fixture_', dir='/home/agent'))
    R = W / 'FINMON_CP2'
    (R / 'data').mkdir(parents=True)
    (R / 'outputs').mkdir()
    (W / 'background').mkdir()
    unchanged = b'unchanged computational bytes\n'
    paper = b'\\documentclass{article}\nfixture\n'
    (R / 'data/unchanged.bin').write_bytes(unchanged)
    (R / 'paper.tex').write_bytes(paper)
    predecessors = []
    for i in range(1, 8):
        name = f'FINMON_CP2_checkpoint_{i:02d}.zip'
        rows = [{'path': 'data/unchanged.bin', 'bytes': len(unchanged), 'sha256': hashlib.sha256(unchanged).hexdigest(),
                 'holding_checkpoint': 'FINMON_CP2_checkpoint_01.zip', 'included_here': i == 1, 'snapshot_status': 'current file'},
                {'path': 'paper.tex', 'bytes': len(paper), 'sha256': hashlib.sha256(paper).hexdigest(),
                 'holding_checkpoint': name, 'included_here': True, 'snapshot_status': 'current file'}]
        manifest = {'checkpoint': name, 'predecessors': list(predecessors), 'files': rows}
        with zipfile.ZipFile(W / name, 'x') as z:
            if i == 1:
                z.writestr('FINMON_CP2/data/unchanged.bin', unchanged)
            z.writestr('FINMON_CP2/paper.tex', paper)
            z.writestr('FINMON_CP2/CHECKPOINT_MANIFEST.json', json.dumps(manifest))
        predecessors.append({'checkpoint': name, 'sha256': sha(W / name)})
    rng = random.Random(20261125)
    (R / 'data/large.bin').write_bytes(rng.randbytes(75000))
    (R / 'data/new.bin').write_bytes(rng.randbytes(9000))
    attached = b'original attached unchanged text\n'
    (W / 'background/attached.txt').write_bytes(attached)
    (R / 'data/copied_attached.txt').write_bytes(attached)
    (R / 'qa.png').write_bytes(b'excluded QA')
    (R / 'earlier.zip').write_bytes(b'excluded earlier archive')
    (R / '__pycache__').mkdir()
    (R / '__pycache__/junk.pyc').write_bytes(b'excluded cache')
    external = W / 'live_work'
    external.mkdir()
    (external / 'partial_stream.jsonl.gz').write_bytes(rng.randbytes(11000))
    (R / 'outputs/external_working_files.json').write_text(json.dumps({'roots': [{'path': str(external), 'archive_prefix': 'outputs/live'}], 'files': []}))
    command = [sys.executable, str(ROOT / 'code/make_checkpoint_multipart.py'), '--index', '8', '--root', str(R),
               '--output-dir', str(W / 'archives'), '--target-bytes', '32000', '--part-cap', '40000', '--chunk-bytes', '12000']
    child = subprocess.run(command, capture_output=True, text=True)
    assert child.returncode == 0, (child.stdout, child.stderr)
    receipt = json.loads(child.stdout)
    assert len(receipt['parts']) >= 2 and receipt['chunked_included_files'] == 1
    for part in receipt['parts']:
        path = Path(part['physical_file'])
        assert path.stat().st_size == part['bytes'] < 40000 and sha(path) == part['sha256']
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
    part1 = W / 'FINMON_CP2_checkpoint_08_part1.zip'
    with zipfile.ZipFile(part1) as z:
        manifest = json.loads(z.read('FINMON_CP2/CHECKPOINT_MANIFEST.json'))
        assert z.read('FINMON_CP2/CHECKPOINT_FILES.tsv')
        assert z.read('FINMON_CP2/RESTORE_CHECKPOINT.py')
    assert manifest['predecessors'] == predecessors
    rows = {r['path']: r for r in manifest['files']}
    assert rows['data/unchanged.bin']['holding_checkpoint'] == 'FINMON_CP2_checkpoint_01.zip'
    assert not rows['data/unchanged.bin']['included_here']
    assert rows['paper.tex']['included_here']
    assert rows['data/large.bin']['storage'] == 'chunks' and len(rows['data/large.bin']['chunks']) == 7
    assert 'snapshot only' in rows['outputs/live/partial_stream.jsonl.gz']['snapshot_status']
    excluded = {r['path']: r for r in manifest['excluded']}
    assert excluded['data/copied_attached.txt']['reason'] == 'unchanged attached source'
    assert all(x in excluded for x in ['qa.png', 'earlier.zip', '__pycache__/junk.pyc'])
    restore = [sys.executable, str(ROOT / 'code/restore_checkpoint_multipart.py'), str(part1), '--output-dir', str(W / 'restored')]
    child = subprocess.run(restore, capture_output=True, text=True)
    assert child.returncode == 0, child.stderr
    restored = json.loads(child.stdout)
    assert restored['restored'] == len(rows)
    for rel, row in rows.items():
        target = W / 'restored' / rel
        assert target.stat().st_size == row['bytes'] and sha(target) == row['sha256']
    child = subprocess.run(restore, capture_output=True, text=True)
    assert child.returncode == 0 and json.loads(child.stdout)['already_identical'] == len(rows)
    (W / 'restored/data/unchanged.bin').write_bytes(b'deliberate changed existing target')
    child = subprocess.run(restore, capture_output=True, text=True)
    assert child.returncode != 0 and 'Refusing to overwrite' in child.stderr
    # Existing checkpoint parts and every predecessor must be unchanged after
    # a second packaging attempt, which is required to refuse immediately.
    child = subprocess.run(command, capture_output=True, text=True)
    assert child.returncode != 0 and 'Refusing to overwrite' in child.stderr
    for old in predecessors:
        assert sha(W / old['checkpoint']) == old['sha256']
    for part in receipt['parts']:
        assert sha(Path(part['physical_file'])) == part['sha256']
    result = {'status': 'PASS_TEMPORARY_MULTIPART_FIXTURE', 'fixture_root': str(W),
              'actual_user_checkpoint_created': False, 'parts': len(receipt['parts']),
              'part_sizes': [r['bytes'] for r in receipt['parts']], 'exclusive_fixture_cap': 40000,
              'files_restored_and_hashed': len(rows), 'large_file_bytes': 75000, 'large_file_chunks': 7,
              'predecessor_references_01_through_07_preserved': True, 'all_original_archives_unchanged': True,
              'required_exclusions_and_live_status_checked': True, 'identical_restore_idempotent': True,
              'differing_existing_restore_and_repeat_packaging_refused': True,
              'packager_sha256': sha(ROOT / 'code/make_checkpoint_multipart.py'),
              'restore_helper_sha256': sha(ROOT / 'code/restore_checkpoint_multipart.py'),
              'fixture_driver_sha256': sha(Path(__file__))}
    out = ROOT / 'monoid/certificates/multipart_packager_fixture_verified.json'
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
