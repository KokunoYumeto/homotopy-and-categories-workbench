"""Supplement an existing full v15 scope receipt with exact build provenance.

The previously frozen producer, auditor and mathematical receipts are never
rewritten. Both actual compiler variants are bound, and the caller specifies
which already recorded build was used for this complete run.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / 'acyclic'
WORK = Path('/home/agent/FINMON_CP2_work/acyclic_v15')


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            value.update(block)
    return value.hexdigest()


def bound(path):
    return {'path': str(path), 'sha256': sha(path), 'bytes': path.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stem', type=Path)
    parser.add_argument('arrows', type=int)
    parser.add_argument('--run-build', choices=['O0', 'O2-noinline'], required=True)
    args = parser.parse_args()
    file = lambda suffix: Path(str(args.stem) + '.' + suffix)
    output = file('provenance.json')
    assert not output.exists(), 'Never replace a completed provenance receipt'
    summary = json.loads(file('summary.json').read_text())
    scope = json.loads(file('scope.json').read_text())
    assert summary['status'] == 'COMPLETE' and summary['skipped_profiles'] == 0
    assert summary['arrows'] == args.arrows
    assert scope['status'] == 'PASS' and scope['arrows'] == args.arrows
    assert scope['search_summary'] == summary

    proof_manifest_path = A / 'outputs/five_v15_source_manifest.json'
    proof_manifest = json.loads(proof_manifest_path.read_text())
    assert proof_manifest['status'] == 'FROZEN_V15_PRODUCER_AND_TREE_PROOF'
    frozen_files = []
    for relative, expected in proof_manifest['files'].items():
        path = ROOT / relative
        assert sha(path) == expected
        frozen_files.append(bound(path))
    producer = A / 'code/search_five_v15.cpp'
    original_binary = Path(proof_manifest['binary_path'])
    assert sha(original_binary) == proof_manifest['binary_sha256']
    assert proof_manifest['compiler_flags'] == ['-std=c++17', '-O0', '-lz']

    optimized_manifest_path = WORK / 'optimized_build_manifest.json'
    optimized = json.loads(optimized_manifest_path.read_text())
    assert Path(optimized['source_path']).resolve() == producer.resolve()
    assert optimized['source_sha256'] == sha(producer)
    optimized_binary = Path(optimized['binary_path'])
    assert sha(optimized_binary) == optimized['binary_sha256']
    assert optimized['compiler_flags'] == ['-std=c++17', '-O2', '-fno-inline', '-lz']
    selected = original_binary if args.run_build == 'O0' else optimized_binary

    auditor = A / 'code/audit_scope_v15.py'
    assert scope['scope_auditor_source_sha256'] == sha(auditor)
    imports = [A / 'code' / name for name in
               ['profile_gates.py', 'compare_partial_subtree_cover.py',
                'compare_v10_v11_regression.py']]
    assert scope['subtree_join_source_sha256'] == sha(imports[1])
    checked_files = {
        'profiles.jsonl': 'profile_sha256',
        'tables.jsonl.gz': 'table_gzip_sha256',
        'universal_prunes.jsonl.gz': 'universal_prune_gzip_sha256',
        'universal_prunes.verified.json': 'universal_prune_receipt_sha256',
        'partial_long_prunes.jsonl.gz': 'partial_prefix_gzip_sha256',
        'partial_long_prunes.verified.json': 'partial_prefix_receipt_sha256'}
    for suffix, key in checked_files.items():
        assert sha(file(suffix)) == scope[key]
    for key in ['universal_checker_source', 'partial_prefix_checker_source']:
        item = scope[key]
        assert sha(Path(item['path'])) == item['sha256']
        if 'infrastructure' in item:
            dependency = item['infrastructure']
            assert sha(Path(dependency['path'])) == dependency['sha256']

    result = {'status': 'PASS_COMPLETE_V15_SCOPE_AND_PROVENANCE',
              'arrows': args.arrows, 'run_build': args.run_build,
              'producer_source': bound(producer), 'run_binary': bound(selected),
              'original_build_binary': bound(original_binary),
              'optimized_build_binary': bound(optimized_binary),
              'proof_and_original_build_manifest': bound(proof_manifest_path),
              'optimized_build_manifest': bound(optimized_manifest_path),
              'frozen_source_and_proof_files': frozen_files,
              'scope_auditor': bound(auditor),
              'scope_auditor_imported_sources': [bound(path) for path in imports],
              'complete_summary': bound(file('summary.json')),
              'full_scope_receipt': bound(file('scope.json')),
              'independently_checked_streams_and_receipts':
                  [bound(file(suffix)) for suffix in checked_files],
              'all_profiles': scope['all_euler_profiles'],
              'profiles_after_theorems': scope['profiles_after_theorems'],
              'retained_tables': summary['retained'],
              'new_provenance_join_source': bound(Path(__file__)),
              'scope': 'Binds an already complete independent mathematical scope to the literal producer, actual selected build, both build manifests, tree proof and every imported scope-helper source. Does not change prior receipts.'}
    regression = file('v14_regression.json')
    if regression.exists():
        check = json.loads(regression.read_text())
        assert check['status'] == 'PASS_V14_V15_EXACT_PROFILE_AND_STREAM_REGRESSION'
        assert check['new_summary_sha256'] == sha(file('summary.json'))
        assert check['new_profile_log_sha256'] == sha(file('profiles.jsonl'))
        result['closed_v14_regression'] = bound(regression)
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'arrows': args.arrows,
                      'all_profiles': result['all_profiles'],
                      'profiles_after_theorems': result['profiles_after_theorems']}))


if __name__ == '__main__':
    main()
