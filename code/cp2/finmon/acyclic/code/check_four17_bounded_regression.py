"""Join exact old/new complete category streams and the cache-ownership control."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD = Path('/tmp/finmon_four17_bisets')
WORK = Path('/workspace/library-files/FINMON_CP2_work/four17_bounded')
NEW = WORK / 'regression'


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            value.update(block)
    return value.hexdigest()


control_path = WORK / 'cache_control.json'
control = json.loads(control_path.read_text())
assert control == {'status': 'PASS_65_KEYS_EVICTION_AND_LIVE_SHARED_OWNERSHIP',
                   'keys_inserted': 65, 'final_cache_entries': 1,
                   'retained_complete_lists': 65}
old_source = ROOT / 'acyclic/code/four17_bisets.cpp'
new_source = ROOT / 'acyclic/code/four17_bisets_bounded.cpp'
assert sha(old_source) == 'ae48f53a38c3a34d3b9e2eff50de91d7f3477ecf5eb45431f9f776ad707c7a9a'
records = []
for index in [11, 312]:
    old_receipt = OLD / f'profile_{index:04d}.complete.json'
    new_receipt = NEW / f'profile_{index:04d}.complete.json'
    old = json.loads(old_receipt.read_text())
    new = json.loads(new_receipt.read_text())
    assert old['status'] == new['status'] == 'CHECKED_COMPLETE'
    assert old['index'] == new['index'] == index and old['profile'] == new['profile']
    assert old['generator'] == new['generator'], 'Every footer counter must match exactly'
    assert old['checker'] == new['checker'], 'Independent checks must match exactly'
    for field in ['profile_ledger_sha256', 'proof_sha256', 'checker_binary_sha256',
                  'uncompressed_sha256', 'uncompressed_bytes']:
        assert old[field] == new[field]
    old_sources = dict(old['source_sha256'])
    new_sources = dict(new['source_sha256'])
    assert old_sources.pop('acyclic/code/four17_bisets.cpp') == sha(old_source)
    assert new_sources.pop('acyclic/code/four17_bisets_bounded.cpp') == sha(new_source)
    assert old_sources == new_sources
    for name, expected in old_sources.items():
        assert sha(ROOT / name) == expected
    assert old['binary_sha256'] == sha(OLD / 'four17_bisets')
    assert new['binary_sha256'] == sha(WORK / 'four17_bisets_bounded')
    old_stream, new_stream = Path(old['certificate_file']), Path(new['certificate_file'])
    assert sha(old_stream) == old['certificate_gzip_sha256']
    assert sha(new_stream) == new['certificate_gzip_sha256']
    digest = hashlib.sha256()
    byte_count = 0
    with gzip.open(old_stream, 'rb') as left, gzip.open(new_stream, 'rb') as right:
        while True:
            a, b = left.read(1 << 20), right.read(1 << 20)
            assert a == b, 'Literal complete uncompressed category bytes differ'
            if not a:
                break
            digest.update(a)
            byte_count += len(a)
    assert byte_count == new['uncompressed_bytes']
    assert digest.hexdigest() == new['uncompressed_sha256']
    old_footer = (OLD / f'profile_{index:04d}.generator.stdout').read_bytes()
    new_footer = (NEW / f'profile_{index:04d}.generator.stdout').read_bytes()
    assert old_footer == new_footer
    records.append({'profile_index': index, 'old_receipt_sha256': sha(old_receipt),
                    'new_receipt_sha256': sha(new_receipt),
                    'exact_uncompressed_stream_sha256': digest.hexdigest(),
                    'exact_generator_footer_sha256': hashlib.sha256(old_footer).hexdigest(),
                    'weighted_tables': new['generator']['corner_representative_tables'],
                    'literal_records': new['checker']['records'],
                    'all_generator_and_checker_fields_identical': True,
                    'compressed_bytes_also_identical': old_stream.read_bytes() == new_stream.read_bytes()})
out = {'status': 'PASS_EXACT_BOUNDED_CACHE_REGRESSION_AND_LIVE_OWNERSHIP',
       'original_source_sha256': sha(old_source), 'bounded_source_sha256': sha(new_source),
       'original_binary_sha256': sha(OLD / 'four17_bisets'),
       'bounded_binary_sha256': sha(WORK / 'four17_bisets_bounded'),
       'scope_proof_sha256': sha(ROOT / 'acyclic/notes/four17_biset_scope.md'),
       'cache_proof_sha256': sha(ROOT / 'acyclic/notes/four17_bounded_cache.md'),
       'cache_control_source_sha256': sha(ROOT / 'acyclic/code/four17_cache_control.cpp'),
       'cache_control_binary_sha256': sha(WORK / 'cache_control'),
       'cache_control_output_sha256': sha(control_path),
       'regression_source_sha256': sha(Path(__file__)), 'comparisons': records,
       'scope': 'Pure bounded memoization; exact complete stream/counter/weight regression and an actual65-key eviction with all prior lists still valid. No unfinished profile is declared complete.'}
(WORK / 'bounded_cache_regression_verified.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
