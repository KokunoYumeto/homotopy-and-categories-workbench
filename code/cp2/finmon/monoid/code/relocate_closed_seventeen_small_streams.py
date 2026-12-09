#!/usr/bin/env python3
"""Relocate only completed, manifest-bound streams, preserving logical paths."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import tempfile

ROOT = Path(__file__).resolve().parents[2]
MONOID = ROOT / 'monoid'
DEST = Path('/workspace/library-files/FINMON_CP2_work/monoid_closed')
INVENTORY = MONOID / 'certificates/closed_small_stream_relocations.json'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def writable_handles(paths):
    targets = {str(p): p for p in paths}
    found = []
    for directory in Path('/proc').iterdir():
        if not directory.name.isdigit():
            continue
        try:
            descriptors = list((directory / 'fd').iterdir())
        except (PermissionError, FileNotFoundError):
            continue
        for fd in descriptors:
            try:
                target = os.readlink(fd)
                if target not in targets:
                    continue
                info = (directory / 'fdinfo' / fd.name).read_text()
                flags = int(next(line.split()[1] for line in info.splitlines() if line.startswith('flags:')), 8)
                if flags & os.O_ACCMODE:
                    found.append({'pid': directory.name, 'fd': fd.name, 'path': target})
            except (PermissionError, FileNotFoundError, ProcessLookupError):
                continue
    return found


def main():
    manifest_path = MONOID / 'certificates/two_object17_manifest.json'
    manifest = json.loads(manifest_path.read_text())
    assert manifest['status'] == 'PASS_COMPLETE_TWO_OBJECT_SEVENTEEN_SCOPE' and not manifest['unfinished_pieces']
    allowed_roots = [Path('/tmp/FINMON_CP2_triangular17_runs'), Path('/tmp/FINMON_CP2_p5_seventeen'), Path('/tmp/FINMON_CP2_positive_nine')]
    planned = []
    for row in manifest['files']:
        if row['bytes'] <= 1_000_000:
            continue
        logical = ROOT / row['path']
        source = logical.resolve()
        if source.suffix == '.zip' or not any(source.is_relative_to(base) for base in allowed_roots):
            continue
        planned.append((logical, source, row))
    writers = writable_handles([source for _, source, _ in planned])
    assert not writers, writers
    prior = json.loads(INVENTORY.read_text()) if INVENTORY.exists() else {'status': 'IN_PROGRESS', 'files': []}
    prior['finished_scope_manifest'] = {'path': str(manifest_path), 'sha256': sha(manifest_path)}
    DEST.mkdir(parents=True, exist_ok=True)

    def save():
        temp = INVENTORY.with_name(INVENTORY.name + '.new')
        temp.write_text(json.dumps(prior, indent=2) + '\n')
        os.replace(temp, INVENTORY)

    for logical, source, row in planned:
        before = source.stat()
        assert before.st_size == row['bytes'] and sha(source) == row['sha256']
        assert not writable_handles([source])
        target = DEST / source.relative_to('/tmp')
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            assert target.stat().st_size == row['bytes'] and sha(target) == row['sha256']
        else:
            fd, name = tempfile.mkstemp(prefix=target.name + '.copy-', dir=target.parent)
            copied = Path(name)
            h = hashlib.sha256()
            count = 0
            with source.open('rb') as inp, os.fdopen(fd, 'wb') as out:
                for block in iter(lambda: inp.read(1024 * 1024), b''):
                    out.write(block)
                    h.update(block)
                    count += len(block)
                out.flush()
                os.fsync(out.fileno())
            assert count == row['bytes'] and h.hexdigest() == row['sha256']
            assert copied.stat().st_size == row['bytes'] and sha(copied) == row['sha256']
            os.link(copied, target)
            copied.unlink()
        after = source.stat()
        assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
        assert not writable_handles([source])
        temporary_link = source.with_name(source.name + '.relocation-link-' + str(os.getpid()))
        temporary_link.symlink_to(target)
        os.replace(temporary_link, source)
        assert source.is_symlink() and logical.stat().st_size == row['bytes'] and sha(logical) == row['sha256']
        prior['files'].append({'logical_certificate_path': str(logical), 'original_closed_stream_path': str(source),
                               'physical_destination': str(target), 'bytes': row['bytes'], 'sha256': row['sha256'],
                               'copy_length_and_sha256_verified': True, 'atomic_same_path_symlink': True,
                               'no_writable_handle_observed_before_replacement': True,
                               'completed_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
        save()
    prior['status'] = 'PASS_CLOSED_STREAM_RELOCATION_WITH_IDENTICAL_LOGICAL_BYTES'
    prior['files_relocated'] = len(prior['files'])
    prior['bytes_offloaded'] = sum(row['bytes'] for row in prior['files'])
    prior['script_sha256'] = sha(Path(__file__))
    prior['scope_note'] = 'Only completed17-scope manifest-bound files above1MB remain eligible. All selected streams were closed by the previously completed theorem; PID inspection is limited to the current executor namespace. No active18 stream or checkpoint ZIP is selected, and all logical bytes/digests are preserved.'
    save()
    print(json.dumps({'status': prior['status'], 'files_relocated': prior['files_relocated'], 'bytes_offloaded': prior['bytes_offloaded']}))


if __name__ == '__main__':
    main()
