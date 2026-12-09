"""Exact regression for the v15 theorem-only profile reduction.

All uncut profile logs and record bytes must be identical. The only removed
records may belong to profiles explicitly marked by the new tree theorem.
This comparison is independent of the producer and imports no producer code.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path


def sha(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            result.update(block)
    return result.hexdigest()


def tree_cut(h):
    # Order:01,02,03,04,12,13,14,23,24,34.
    return ((h[1] <= 2 and h[2] <= 2) or
            (h[0] <= 2 and h[2] <= 2 and h[4] <= 3) or
            (h[8] <= 2 and h[6] <= 2) or
            (h[9] <= 2 and h[6] <= 2 and h[7] <= 3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('old_stem', type=Path)
    p.add_argument('new_stem', type=Path)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    path = lambda stem, ext: Path(str(stem) + '.' + ext)
    old_summary = json.loads(path(args.old_stem, 'summary.json').read_text())
    new_summary = json.loads(path(args.new_stem, 'summary.json').read_text())
    assert old_summary['status'] == new_summary['status'] == 'COMPLETE'
    assert old_summary['arrows'] == new_summary['arrows']
    old_rows = [json.loads(line) for line in path(args.old_stem, 'profiles.jsonl').read_text().splitlines()]
    new_rows = [json.loads(line) for line in path(args.new_stem, 'profiles.jsonl').read_text().splitlines()]
    assert len(old_rows) == len(new_rows) == old_summary['profiles'] == new_summary['profiles']
    newly_cut = 0
    for old, new in zip(old_rows, new_rows):
        h = tuple(old['profile'])
        assert h == tuple(new['profile'])
        assert old['f_vector'] == new['f_vector']
        assert new['tree_act_skip'] == tree_cut(h)
        old_cut = any(value for name, value in old.items() if name.endswith('_skip'))
        new_copy = {key: value for key, value in new.items() if key != 'tree_act_skip'}
        if tree_cut(h):
            newly_cut += not old_cut
            for key, value in new_copy.items():
                if key in ('profile', 'f_vector') or key.endswith('_skip'):
                    assert value == old[key]
                elif key == 'partial_raw_short_completions':
                    assert value == '0'
                else:
                    assert value == 0
        else:
            assert old == new_copy, 'An uncut profile changed its search or counters'
    streams = []
    for ext in ('tables.jsonl.gz', 'universal_prunes.jsonl.gz', 'partial_long_prunes.jsonl.gz'):
        old_path = path(args.old_stem, ext)
        new_path = path(args.new_stem, ext)
        removed = retained = 0
        old_hash = hashlib.sha256()
        new_hash = hashlib.sha256()
        with gzip.open(old_path, 'rb') as old_stream, gzip.open(new_path, 'rb') as new_stream:
            for line in old_stream:
                old_hash.update(line)
                record = json.loads(line)
                if tree_cut(record['profile']):
                    removed += 1
                else:
                    observed = next(new_stream, None)
                    assert observed == line, 'A remaining literal record changed'
                    new_hash.update(observed)
                    retained += 1
            assert next(new_stream, None) is None, 'New stream contains an extra record'
        streams.append({'extension': ext, 'old_file_sha256': sha(old_path),
                        'new_file_sha256': sha(new_path), 'old_uncompressed_sha256': old_hash.hexdigest(),
                        'new_uncompressed_sha256': new_hash.hexdigest(),
                        'records_removed_by_tree_theorem': removed,
                        'remaining_byte_identical_records': retained})
    result = {'status': 'PASS_V14_V15_EXACT_PROFILE_AND_STREAM_REGRESSION',
              'arrows': new_summary['arrows'], 'all_profiles': len(old_rows),
              'newly_cut_profiles': newly_cut, 'streams': streams,
              'old_summary_sha256': sha(path(args.old_stem, 'summary.json')),
              'new_summary_sha256': sha(path(args.new_stem, 'summary.json')),
              'old_profile_log_sha256': sha(path(args.old_stem, 'profiles.jsonl')),
              'new_profile_log_sha256': sha(path(args.new_stem, 'profiles.jsonl')),
              'regression_source_sha256': sha(Path(__file__)),
              'scope': 'Every uncut profile/counter and record byte is identical; all omitted records are covered by the new proved profile predicate.'}
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'arrows': result['arrows'],
                      'newly_cut_profiles': newly_cut}))


if __name__ == '__main__':
    main()
