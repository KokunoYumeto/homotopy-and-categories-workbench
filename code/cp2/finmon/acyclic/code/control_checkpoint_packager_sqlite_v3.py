#!/usr/bin/env python3
"""Compare frozen v2/v3 on one immutable small fixture; no user checkpoint."""
from pathlib import Path
import argparse
import copy
import datetime
import hashlib
import json
import subprocess
import sys
import zipfile

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
B = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
PARENT = R / 'code/make_checkpoint_multipart_streamed_v2.py'
CHILD = B / 'code/make_checkpoint_multipart_streamed_v3.py'
RESTORE = R / 'code/restore_checkpoint_multipart.py'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def info(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha(data))


def write_json(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    assert info(PARENT)['sha256'] == '03032151fc6abea623585e6a58058a72acd9fa2bcb8b383c886b5c62105f5e24'
    assert info(CHILD)['sha256'] == '128ec44cd1a35fa26c0d8a989295b18906ed7718b9b880a4897afdd269055217'
    bindings = [info(Path(__file__)), info(PARENT), info(CHILD), info(RESTORE),
                info(B / 'checkpoint_packager_v3/derivation.json')]
    work = out / 'fixture'
    root = work / 'FINMON_CP2'
    (root / 'data').mkdir(parents=True)
    (root / 'outputs').mkdir()
    (work / 'background').mkdir()
    live = work / 'external_live'
    live.mkdir()
    actual_exits = []

    def run(label, command, expected=0, contains=None):
        stdout = out / (label + '.stdout')
        stderr = out / (label + '.stderr')
        with stdout.open('xb') as output, stderr.open('xb') as errors:
            child = subprocess.Popen(command, stdout=output, stderr=errors)
            code = child.wait()
        row = dict(label=label, command=command, exit_code=code, stdout=info(stdout), stderr=info(stderr))
        actual_exits.append(row)
        write_json(out / (label + '.observed_exit.json'), row)
        assert code == expected, (label, code, stderr.read_text()[-3000:])
        if contains is not None:
            assert contains in stderr.read_text(), label
        return stdout

    contents = {
        'data/unchanged.bin': b'unchanged inherited bytes\n',
        'data/empty.bin': b'',
        'data/inherited_chunks.bin': bytes(range(256)) * 273 + b'last old chunk',
        'data/changed.bin': b'new changed payload\n',
        'data/caf\u00e9_\u65e7.bin': b'Unicode predecessor lookup\n',
        'data/new.bin': b'new ordinary payload\n',
        'data/large.bin': bytes(range(251)) * 373,
        'paper.tex': b'\\documentclass{article}\nunchanged authored deliverable\n',
        'root_payload.bin': b'root deliverable is retained even if unchanged\n',
        'qa.png': b'present but excluded QA\n',
        'earlier.zip': b'present but excluded archive\n',
        'cache.pyc': b'present but excluded cache\n',
        '__pycache__/plain.txt': b'present but excluded cache directory\n',
        'tmp/fontcache/font.dat': b'present but excluded font cache\n',
        'data/attached_copy.txt': b'unchanged attached source\n',
    }
    for rel, data in contents.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (work / 'background/attachment.txt').write_bytes(contents['data/attached_copy.txt'])
    (live / 'partial.bin').write_bytes(b'root-mapped value must be overridden\n')
    (live / 'normal.bin').write_bytes(b'external ordinary prefix snapshot\n')
    (live / 'excluded.png').write_bytes(b'external excluded source is still present\n')
    override = work / 'external_override.dat'
    override.write_bytes(b'explicit-file mapping wins over the root mapping\n')
    (root / 'data/symlink.bin').symlink_to(live / 'normal.bin')
    cfg = dict(roots=[dict(path=str(live), archive_prefix='outputs/live')],
               files=[dict(path=str(override), archive_path='outputs/live/partial.bin')])
    write_json(root / 'outputs/external_working_files.json', cfg)

    # Build an ordinary ancestor plus a saved two-part predecessor. The
    # predecessor includes duplicate paths (last wins), inherited chunks,
    # paths now absent, and paths now excluded but still physically present.
    ancestor_name = 'FINMON_CP2_checkpoint_01.zip'
    ancestor = work / ancestor_name
    ancestor_payloads = {key: value for key, value in contents.items()
                         if key not in {'data/large.bin', 'data/new.bin', 'data/inherited_chunks.bin'}}
    ancestor_payloads['data/changed.bin'] = b'old changed payload\n'
    absent = ['data/deleted.bin', 'outputs/vanished_external.bin', '\u00e9_old_removed.bin']
    for key in absent:
        ancestor_payloads[key] = b'old bytes no longer in the inventory\n'
    ancestor_payloads['outputs/live/excluded.png'] = (live / 'excluded.png').read_bytes()
    with zipfile.ZipFile(ancestor, 'x', compression=zipfile.ZIP_STORED) as archive:
        for key, data in ancestor_payloads.items():
            archive.writestr('FINMON_CP2/' + key, data)
        archive.writestr('FINMON_CP2/CHECKPOINT_MANIFEST.json', json.dumps(dict(checkpoint=ancestor_name, files=[])))
    ancestor_ref = dict(checkpoint=ancestor_name, sha256=info(ancestor)['sha256'])
    rows = []
    for key, data in ancestor_payloads.items():
        rows.append(dict(path=key, bytes=len(data), sha256=sha(data), included_here=False,
                         holding_checkpoint=ancestor_name, archive_member='FINMON_CP2/' + key,
                         storage='file', snapshot_status='current file'))
    duplicate = copy.deepcopy(next(row for row in rows if row['path'] == 'data/unchanged.bin'))
    duplicate['sha256'] = '0' * 64
    duplicate['holding_checkpoint'] = 'INVALID_EARLIER_DUPLICATE.zip'
    rows.insert(0, duplicate)
    old_parts = [work / 'FINMON_CP2_checkpoint_07_part1.zip', work / 'FINMON_CP2_checkpoint_07_part2.zip']
    old_big = contents['data/inherited_chunks.bin']
    chunk_rows = []
    for index, start in enumerate(range(0, len(old_big), 35000)):
        data = old_big[start:start + 35000]
        part = index % 2
        chunk_rows.append(dict(index=index, offset=start, bytes=len(data), sha256=sha(data),
                               archive_member=f'FINMON_CP2/__CHECKPOINT_CHUNKS__/old/{index:05d}.bin',
                               holding_checkpoint=old_parts[part].name, holding_part=part + 1))
    rows.append(dict(path='data/inherited_chunks.bin', bytes=len(old_big), sha256=sha(old_big), included_here=True,
                     holding_checkpoint=old_parts[0].name, holding_parts=[p.name for p in old_parts],
                     storage='chunks', chunks=chunk_rows, snapshot_status='current file'))
    previous = dict(checkpoint=old_parts[0].name, checkpoint_set='FINMON_CP2_checkpoint_07', multipart=True,
                    parts=[dict(part=i + 1, file=p.name) for i, p in enumerate(old_parts)],
                    predecessors=[ancestor_ref], files=rows)
    for part_index, path in enumerate(old_parts):
        with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_STORED) as archive:
            if part_index == 0:
                archive.writestr('FINMON_CP2/CHECKPOINT_MANIFEST.json', json.dumps(previous, indent=2) + '\n')
            for chunk in chunk_rows:
                if chunk['holding_part'] == part_index + 1:
                    archive.writestr(chunk['archive_member'], old_big[chunk['offset']:chunk['offset'] + chunk['bytes']])
    saved = dict(status='PASS_ALL_PARTS_SAVED',
                 parts=[dict(status='succeeded', physical_file=str(path), sha256=info(path)['sha256']) for path in old_parts])
    write_json(root / 'outputs/checkpoint_07_saved.json', saved)
    protected = [info(path) for path in [ancestor] + old_parts]
    source_files = {str(path): info(path) for path in root.rglob('*') if path.is_file()}
    for path in list(live.rglob('*')) + [override]:
        if path.is_file():
            source_files[str(path)] = info(path)

    manifests = {}
    receipts = {}
    archive_contents = {}
    for version, source in [('v2', PARENT), ('v3', CHILD)]:
        archive_dir = out / ('archives_' + version)
        command = [sys.executable, str(source), '--index', '8', '--predecessor-index', '7',
                   '--root', str(root), '--output-dir', str(archive_dir),
                   '--target-bytes', '55000', '--part-cap', '65000', '--chunk-bytes', '12000']
        stdout = run(version + '_pack', command)
        receipt = json.loads(stdout.read_text())
        receipts[version] = receipt
        assert receipt['status'] == 'PASS_IMMUTABLE_MULTIPART_SNAPSHOT'
        assert len(receipt['parts']) >= 2
        archive_contents[version] = []
        for part in receipt['parts']:
            path = Path(part['physical_file'])
            assert info(path)['sha256'] == part['sha256']
            assert path.stat().st_size == part['bytes'] < 65000
            with zipfile.ZipFile(path) as archive:
                assert archive.testzip() is None
                entries = []
                for entry in archive.infolist():
                    assert entry.compress_type == zipfile.ZIP_STORED
                    data = archive.read(entry.filename)
                    entries.append(dict(name=entry.filename, bytes=entry.file_size,
                                        stored_bytes=entry.compress_size, payload=data))
                    if entry.filename == 'FINMON_CP2/CHECKPOINT_MANIFEST.json':
                        manifests[version] = json.loads(data)
                archive_contents[version].append(entries)
        manifest = manifests[version]
        current = {row['path']: row for row in manifest['files']}
        assert manifest['predecessors'] == [ancestor_ref] + [dict(checkpoint=p.name, sha256=info(p)['sha256']) for p in old_parts]
        assert manifest['removed_since_predecessor'] == sorted(absent)
        assert current['data/unchanged.bin']['holding_checkpoint'] == ancestor_name
        assert not current['data/unchanged.bin']['included_here']
        assert current['data/inherited_chunks.bin']['chunks'] == chunk_rows
        assert not current['data/inherited_chunks.bin']['included_here']
        assert current['paper.tex']['included_here'] and current['root_payload.bin']['included_here']
        assert current['data/changed.bin']['included_here']
        assert not current['data/caf\u00e9_\u65e7.bin']['included_here']
        assert current['data/large.bin']['storage'] == 'chunks'
        assert len(current['data/large.bin']['chunks']) == 8
        assert current['outputs/live/partial.bin']['sha256'] == info(override)['sha256']
        assert current['outputs/live/normal.bin']['snapshot_status'].startswith('snapshot only')
        excluded = {row['path']: row for row in manifest['excluded']}
        expected_excluded = {'qa.png', 'earlier.zip', 'cache.pyc', '__pycache__/plain.txt',
                             'tmp/fontcache/font.dat', 'data/attached_copy.txt', 'outputs/live/excluded.png'}
        assert set(excluded) == expected_excluded
        assert excluded['data/attached_copy.txt']['reason'] == 'unchanged attached source'
        assert not set(excluded).intersection(manifest['removed_since_predecessor'])
        restore_dir = out / ('restored_' + version)
        restore_command = [sys.executable, str(RESTORE), str(work / 'FINMON_CP2_checkpoint_08_part1.zip'),
                           '--output-dir', str(restore_dir)]
        restored = json.loads(run(version + '_restore', restore_command).read_text())
        assert restored['restored'] == len(current)
        for rel, row in current.items():
            actual = info(restore_dir / rel)
            assert (actual['bytes'], actual['sha256']) == (row['bytes'], row['sha256'])
        repeated = json.loads(run(version + '_restore_identical', restore_command).read_text())
        assert repeated['already_identical'] == len(current) and repeated['restored'] == 0
        (restore_dir / 'data/unchanged.bin').write_bytes(b'intentionally different restore target')
        run(version + '_restore_refuses_changed', restore_command, expected=1, contains='Refusing to overwrite')
        run(version + '_pack_refuses_overwrite', command, expected=1, contains='Refusing to overwrite')
        assert not list(archive_dir.glob('multipart-stage-*'))
        assert not list(archive_dir.glob('multipart-index-*'))
        preserved_links = out / ('published_' + version)
        preserved_links.mkdir()
        for part in receipt['parts']:
            Path(part['file']).rename(preserved_links / Path(part['file']).name)
        (work / 'tmp/checkpoint_08_multipart_receipt.json').rename(out / (version + '_pack_receipt.json'))

    def without_clock(value):
        if isinstance(value, dict):
            return {key: without_clock(item) for key, item in value.items()
                    if key not in {'created_utc', 'capture_started_utc'}}
        if isinstance(value, list):
            return [without_clock(item) for item in value]
        return value

    assert without_clock(manifests['v2']) == without_clock(manifests['v3'])
    assert len(archive_contents['v2']) == len(archive_contents['v3'])
    byte_equal_members = 0
    for old_part, new_part in zip(archive_contents['v2'], archive_contents['v3']):
        assert len(old_part) == len(new_part)
        for old, new in zip(old_part, new_part):
            assert {key: value for key, value in old.items() if key != 'payload'} == {key: value for key, value in new.items() if key != 'payload'}
            if old['name'] == 'FINMON_CP2/CHECKPOINT_MANIFEST.json':
                assert without_clock(json.loads(old['payload'])) == without_clock(json.loads(new['payload']))
            else:
                assert old['payload'] == new['payload']
                byte_equal_members += 1
    assert [p['bytes'] for p in receipts['v2']['parts']] == [p['bytes'] for p in receipts['v3']['parts']]
    for key in ['status', 'part_cap_exclusive_bytes', 'files_current', 'files_included',
                'unchanged_predecessor_references', 'chunked_included_files', 'excluded', 'restore_helper_sha256']:
        assert receipts['v2'][key] == receipts['v3'][key]
    for row in protected + list(source_files.values()) + bindings:
        assert info(Path(row['path'])) == row
    events = [json.loads(line) for line in (out / 'v3_pack.stderr').read_text().splitlines()]
    phases = [event['phase'] for event in events]
    assert phases.index('predecessor_rows_released') < phases.index('source_inventory_complete') < phases.index('snapshot_capture_started')
    assert phases.index('snapshot_capture_complete_index_released') < phases.index('manifest_layout_attempt') < phases.index('archive_part_complete')
    assert phases[-1] == 'checkpoint_receipt_complete'
    assert all(isinstance(event['max_rss_kib'], int) for event in events)
    result = dict(status='PASS_SQLITE_V3_EXACT_V2_FIXTURE_AND_RESTORATION',
                  utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), actual_user_checkpoint_created=False,
                  bindings=bindings, fixture_root=str(work), actual_exits=actual_exits,
                  current_files=len(manifests['v3']['files']), excluded=len(manifests['v3']['excluded']),
                  removed_paths=manifests['v3']['removed_since_predecessor'],
                  manifest_semantics_identical_except_observed_clock_fields=True,
                  archive_part_sizes_identical=[p['bytes'] for p in receipts['v3']['parts']],
                  ordered_nonmanifest_members_byte_identical=byte_equal_members,
                  full_restorations_hashed=2, predecessor_duplicate_last_row_wins=True,
                  present_excluded_paths_not_marked_removed=True, predecessor_chunk_references_identical=True,
                  current_chunk_records_and_bytes_identical=True, external_mapping_override_preserved=True,
                  all_original_sources_and_predecessors_unchanged=True,
                  identical_restores_reused=True, differing_restore_and_repeated_pack_refused=True,
                  sqlite_and_snapshot_private_directories_released=True, rss_phase_progress=events,
                  scope='Only a small separately created fixture was packaged. The production checkpoint has not been run; the new source still requires root approval.')
    write_json(out / 'complete_verified.json', result)
    print(json.dumps(dict(status=result['status'], receipt=info(out / 'complete_verified.json'),
                          files=result['current_files'], parts=len(result['archive_part_sizes_identical']),
                          actual_stage_exits=[r['exit_code'] for r in actual_exits])))


if __name__ == '__main__':
    main()
