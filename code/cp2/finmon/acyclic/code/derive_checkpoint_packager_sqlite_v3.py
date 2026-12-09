#!/usr/bin/env python3
"""Freeze a narrow disk-backed predecessor index derivative; never pack data."""
from pathlib import Path
import datetime
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
B = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
PARENT = R / 'code/make_checkpoint_multipart_streamed_v2.py'
CHILD = B / 'code/make_checkpoint_multipart_streamed_v3.py'
RECEIPT = B / 'checkpoint_packager_v3/derivation.json'

HELPERS = '''
def progress(phase, **fields):
    """Bounded stderr diagnostics; stdout remains the original final receipt."""
    current_rss_kib = None
    try:
        with open('/proc/self/status') as stream:
            for line in stream:
                if line.startswith('VmRSS:'):
                    current_rss_kib = int(line.split()[1])
                    break
    except OSError:
        pass
    event = {'phase': phase, 'utc': utc(), 'rss_kib': current_rss_kib,
             'max_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    event.update(fields)
    print(json.dumps(event), file=sys.stderr, flush=True)


class DiskPredecessor:
    """The old dict's last-row-wins lookup and key difference, on disk.

    JSON-encoded keys preserve arbitrary Python path strings without SQLite
    text-encoding restrictions. Removed paths are sorted in Python, exactly
    as in v2. Marking presence is independent of all capture/exclusion rules.
    """
    def __init__(self, output_dir):
        self.directory = Path(tempfile.mkdtemp(prefix='multipart-index-', dir=output_dir))
        self.connection = sqlite3.connect(self.directory / 'predecessor.sqlite3')
        self.connection.execute('PRAGMA cache_size=-4096')
        self.connection.execute('PRAGMA temp_store=FILE')
        self.connection.execute('PRAGMA mmap_size=0')
        self.connection.execute('PRAGMA journal_mode=DELETE')
        self.connection.execute('CREATE TABLE previous (key TEXT PRIMARY KEY, row_json TEXT NOT NULL, present INTEGER NOT NULL DEFAULT 0)')
        progress('predecessor_index_created', index_directory=str(self.directory), sqlite_cache_kib=4096)

    def load(self, rows):
        # INSERT OR REPLACE has the same final-row-wins behavior as v2's dict.
        self.connection.executemany('INSERT OR REPLACE INTO previous (key, row_json, present) VALUES (?, ?, 0)',
                                    ((json.dumps(row['path']), json.dumps(row, separators=(',', ':'))) for row in rows))
        self.connection.commit()
        return self.connection.execute('SELECT COUNT(*) FROM previous').fetchone()[0]

    def mark_present(self, paths):
        # ALL inventory paths are marked before any file can be excluded,
        # disappear, shrink, or match an attached background source.
        self.connection.executemany('UPDATE previous SET present=1 WHERE key=?',
                                    ((json.dumps(path),) for path in paths))
        self.connection.commit()

    def get(self, path):
        found = self.connection.execute('SELECT row_json FROM previous WHERE key=?', (json.dumps(path),)).fetchone()
        return None if found is None else json.loads(found[0])

    def removed(self):
        return sorted(json.loads(row[0]) for row in self.connection.execute('SELECT key FROM previous WHERE present=0'))

    def clear(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None
            shutil.rmtree(self.directory)


'''

rules = [
    ("This script never modifies an earlier archive or the original packager.\n", "This script never modifies an earlier archive or the original packager.\nThe predecessor row index is disk-backed with a 4 MiB SQLite page cache;\nparsed predecessor rows are released before the current source inventory.\n"),
    ("import datetime\n", "import datetime\nimport gc\n"),
    ("import shutil\n", "import shutil\nimport resource\nimport sqlite3\nimport sys\n"),
    ("\ndef main():\n", '\n' + HELPERS + 'def main():\n'),
    ("    previous = {}\n", "    previous = DiskPredecessor(out)\n    progress('predecessor_parse_started')\n"),
    ("        previous = {r['path']: r for r in prev['files']}\n", "        previous_count = previous.load(prev['files'])\n"),
    ("            predecessors.append({'checkpoint': name, 'sha256': digest(path)})\n    background = {}\n", "            predecessors.append({'checkpoint': name, 'sha256': digest(path)})\n        prev.clear()\n        del prev\n        gc.collect()\n        progress('predecessor_rows_released', predecessor_rows=previous_count)\n    background = {}\n"),
    ("    started = utc()\n    stage = Path(tempfile.mkdtemp(prefix='multipart-stage-', dir=out))\n", "    previous.mark_present(sources)\n    progress('source_inventory_complete', source_files=len(sources), attached_hashes=len(background))\n    started = utc()\n    stage = Path(tempfile.mkdtemp(prefix='multipart-stage-', dir=out))\n    progress('snapshot_capture_started', stage=str(stage))\n"),
    ("            rel = safe_relative(rel)\n            if '__pycache__'", "            rel = safe_relative(rel)\n            if sequence % 1000 == 0:\n                progress('snapshot_capture_progress', sequence=sequence, source_files=len(sources), rows=len(rows), included=included, referenced=referenced, excluded=len(excluded))\n            if '__pycache__'"),
    ("        # Capture is complete; freeze the last index-derived value first.\n        removed_paths = sorted(set(previous) - set(sources))\n        previous.clear()\n        sources.clear()\n        background.clear()\n        if a.index > 1:\n            prev.clear()\n", "        # Capture is complete; freeze the same all-source key difference.\n        removed_paths = previous.removed()\n        previous.clear()\n        sources.clear()\n        background.clear()\n        gc.collect()\n        progress('snapshot_capture_complete_index_released', rows=len(rows), included=included, referenced=referenced, excluded=len(excluded), removed=len(removed_paths))\n"),
    ("            if needed <= metadata_reserve:\n", "            progress('manifest_layout_attempt', attempt=attempt, parts=len(parts), manifest_bytes=manifest_bytes, listing_bytes=listing_bytes, needed=needed)\n            if needed <= metadata_reserve:\n"),
    ("            physical.append({'file': str(W / name), 'physical_file': str(path), 'bytes': actual_size,\n", "            progress('archive_part_complete', part=part_index, parts=len(parts), bytes=actual_size, payload_entries=len(items))\n            physical.append({'file': str(W / name), 'physical_file': str(path), 'bytes': actual_size,\n"),
    ("        print(json.dumps(record), flush=True)\n", "        progress('checkpoint_receipt_complete', parts=len(physical), rows=len(rows))\n        print(json.dumps(record), flush=True)\n"),
    ("    finally:\n        # Only newly created private staging bytes are removed.", "    finally:\n        previous.clear()\n        # Only newly created private staging bytes are removed."),
]


def info(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


assert info(PARENT)['sha256'] == '03032151fc6abea623585e6a58058a72acd9fa2bcb8b383c886b5c62105f5e24'
assert not CHILD.exists() and not RECEIPT.exists()
text = PARENT.read_text()
for old, new in rules:
    assert text.count(old) == 1, old
    text = text.replace(old, new, 1)
assert 'sorted(set(previous) - set(sources))' not in text
inverse = text
for old, new in reversed(rules):
    assert inverse.count(new) == 1, new
    inverse = inverse.replace(new, old, 1)
assert inverse.encode() == PARENT.read_bytes()
compile(text, str(CHILD), 'exec')
CHILD.parent.mkdir(parents=True, exist_ok=True)
CHILD.open('x').write(text)
helper = R / 'code/restore_checkpoint_multipart.py'
physical_helper = CHILD.parent / helper.name
if physical_helper.exists():
    assert physical_helper.read_bytes() == helper.read_bytes()
else:
    physical_helper.open('xb').write(helper.read_bytes())
RECEIPT.parent.mkdir(parents=True, exist_ok=True)
record = dict(status='PASS_EXACT_FOURTEEN_EDIT_SQLITE_PREDECESSOR_DERIVATION_NOT_PRODUCTION',
              utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              deriver=info(Path(__file__)), parent=info(PARENT), source=info(CHILD), restore_helper=info(helper),
              physical_helper=info(physical_helper), edits=[dict(old=old, new=new, count=1) for old, new in rules],
              exact_inverse_reconstruction=True,
              scope='Only predecessor storage/lifetime and bounded stderr RSS/phase diagnostics change. Snapshot reads, hashes, exclusion rules, current inventory, manifest row construction, chunk sizes and ZIP assignment/restoration semantics remain identical. Production packing requires separate root source/control approval.',
              limitations='The predecessor manifest is still parsed once before source inventory; the current inventory/current manifest remain in memory. SQLite bounds predecessor lookup storage during capture. This derivative makes no claim of a global constant-memory bound.',
              execution='When invoking the physical source, pass --root explicitly; its restore helper is byte-identical to the reviewed helper.')
with RECEIPT.open('x') as stream:
    json.dump(record, stream, indent=2)
    stream.write('\n')
logical = R / 'code/make_checkpoint_multipart_streamed_v3.py'
assert not logical.exists() and not logical.is_symlink()
logical.symlink_to(CHILD)
print(json.dumps(dict(status=record['status'], source=info(CHILD), derivation=info(RECEIPT), edits=len(rules))))
