"""Preserve stopped31 bytes on the disk-backed work volume.

Only files named and hashed in the intentional-stop receipt are eligible.
The original pathname is atomically replaced by a symlink after copy and
independent byte-length/hash verification. No active-writer file is eligible.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parents[2]
SOURCE_RECEIPT = ROOT / 'acyclic/outputs/older31_intentional_stops.json'
DESTINATION = Path('/workspace/library-files/FINMON_CP2_work/stopped31')
OUTPUT = ROOT / 'acyclic/outputs/stopped31_relocation_verified.json'


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1 << 20), b''):
            value.update(block)
    return value.hexdigest()


def main():
    assert not OUTPUT.exists(), 'Preserve an existing relocation receipt'
    records = json.loads(SOURCE_RECEIPT.read_text())
    cfg_path = ROOT / 'outputs/external_working_files.json'
    cfg = json.loads(cfg_path.read_text())
    result = []
    for record in records:
        assert record['status'] == 'INTENTIONALLY_STOPPED_INCOMPLETE_SUPERSEDED_BY_V14'
        assert record['exit_code'] == 130
        for name, expected in record['preserved_files'].items():
            source = Path(name)
            assert not source.is_symlink(), 'Each source relocation is performed once'
            before = source.stat()
            assert before.st_size == expected['bytes']
            assert sha(source) == expected['sha256']
            target = DESTINATION / ('v' + str(record['version'])) / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            assert not target.exists()
            partial = Path(str(target) + '.copying')
            assert not partial.exists()
            shutil.copy2(source, partial)
            assert partial.stat().st_size == expected['bytes']
            assert sha(partial) == expected['sha256']
            after = source.stat()
            assert (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns)
            partial.replace(target)
            link = Path(str(source) + '.verified_relocation_link')
            assert not link.exists() and not link.is_symlink()
            link.symlink_to(target)
            os.replace(link, source)
            assert source.is_symlink() and source.resolve() == target.resolve()
            assert source.stat().st_size == expected['bytes'] and sha(source) == expected['sha256']
            covered = (any(row['path'] == str(source) for row in cfg['files']) or
                       any(Path(row['path']) in source.parents for row in cfg['roots']))
            if not covered:
                cfg['files'].append({'path': str(source), 'archive_path':
                                     'acyclic/outputs/stopped31_preserved/' + source.name})
            result.append({'original_path': str(source), 'physical_path': str(target),
                           **expected, 'original_path_is_verified_symlink': True})
    cfg_tmp = Path(str(cfg_path) + '.relocation_tmp')
    cfg_tmp.write_text(json.dumps(cfg, indent=2) + '\n')
    cfg_tmp.replace(cfg_path)
    out = {'status': 'PASS_EXACT_BYTE_PRESERVING_RELOCATION',
           'utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
           'source_stop_receipt': str(SOURCE_RECEIPT),
           'source_stop_receipt_sha256': sha(SOURCE_RECEIPT),
           'relocation_source_sha256': sha(Path(__file__)),
           'files': result, 'bytes_preserved': sum(row['bytes'] for row in result),
           'original_paths_and_archive_mappings_preserved': True,
           'no_active_writer_files_moved': True}
    OUTPUT.write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({'status': out['status'], 'files': len(result),
                      'bytes': out['bytes_preserved']}))


if __name__ == '__main__':
    main()
