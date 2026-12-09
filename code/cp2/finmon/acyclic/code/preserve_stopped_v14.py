"""Record the authorized, observed exit130 of the incomplete31 v14 job.

This is storage/provenance recording, not a mathematical completeness check.
The stop was performed through write_stdin on session72255 and returned130.
Only the now stopped producer's files are relocated; all original paths stay.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parents[2]
STEM = Path('/home/agent/FINMON_CP2_work/acyclic_v14/five_31_v14')
DEST = Path('/workspace/library-files/FINMON_CP2_work/stopped31/v14')
OUTPUT = ROOT / 'acyclic/outputs/five_31_v14_intentional_stop.json'


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            value.update(block)
    return value.hexdigest()


assert not OUTPUT.exists()
profile_log = Path(str(STEM) + '.profiles.jsonl')
rows = [json.loads(line) for line in profile_log.read_text().splitlines()]
prefix = Path(str(STEM) + '.closed_profile_prefix.jsonl')
assert not prefix.exists()
prefix.write_bytes(profile_log.read_bytes())
files = {}
DEST.mkdir(parents=True, exist_ok=True)
for source in sorted(STEM.parent.glob(STEM.name + '.*')):
    assert source.is_file() and not source.is_symlink()
    before = source.stat()
    expected_hash = sha(source)
    target = DEST / source.name
    assert not target.exists()
    temp = Path(str(target) + '.copying')
    shutil.copy2(source, temp)
    assert temp.stat().st_size == before.st_size and sha(temp) == expected_hash
    after = source.stat()
    assert (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns)
    temp.replace(target)
    link = Path(str(source) + '.verified_relocation_link')
    assert not link.exists() and not link.is_symlink()
    link.symlink_to(target)
    os.replace(link, source)
    assert source.stat().st_size == before.st_size and sha(source) == expected_hash
    files[str(source)] = {'bytes': before.st_size, 'sha256': expected_hash,
                          'physical_path': str(target)}
source = ROOT / 'acyclic/code/search_five_v14.cpp'
out = {'status': 'INTENTIONALLY_STOPPED_INCOMPLETE_SUPERSEDED_BY_V15',
       'utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
       'version': 14, 'arrows': 31, 'session_id': 72255, 'observed_exit_code': 130,
       'authorization': 'Root explicitly authorized stoppingv14 after source/proof review and completedv15 regressions.',
       'reason': 'The currently unfinished profile is covered in its entirety by the proved tree-stalk theorem; v15 passed beyond this prefix.',
       'closed_profile_rows': len(rows), 'last_closed_profile': rows[-1]['profile'],
       'closed_profile_counter_sums': {key: sum(int(row[key]) for row in rows) for key in
          ['nodes', 'retained', 'universal_H3_pruned', 'universal_H2zero_pruned',
           'universal_square_pruned', 'partial_long03_pruned', 'partial_long14_pruned']},
       'closed_profile_prefix_path': str(prefix), 'closed_profile_prefix_sha256': sha(prefix),
       'source_path': str(source), 'source_sha256': sha(source),
       'preserved_files': files, 'bytes_preserved': sum(v['bytes'] for v in files.values()),
       'original_paths_atomically_preserved_by_verified_symlinks': True,
       'literal_gzip_footer_not_claimed': True,
       'stream_coverage_of_all_logged_records_not_independently_recovered': True,
       'recording_source_sha256': sha(Path(__file__))}
OUTPUT.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps({'status': out['status'], 'closed_profiles': len(rows),
                  'files': len(files), 'bytes_preserved': out['bytes_preserved']}))
