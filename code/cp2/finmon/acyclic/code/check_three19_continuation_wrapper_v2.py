#!/usr/bin/env python3
"""Independent source/partition audit of the unchanged-runner continuation."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
HERE = ROOT / 'converse/scope19'
DERIVATION = HERE / 'three19_continuation_v2_derivation.json'
PREPARED = Path('/workspace/library-files/FINMON_CP2_work/three19/continuation_001/continuation_prepared.json')
OUT = WORK / 'three19_continuation_wrapper_v2_independent_review_001.json'
seen = {}


def ref(path):
    path = Path(path)
    h = sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return dict(path=str(path), bytes=path.stat().st_size, sha256=h.hexdigest())


def checked(item):
    path = item['path']
    if path not in seen:
        seen[path] = ref(path)
    assert seen[path]['sha256'] == item['sha256'], path
    if 'bytes' in item:
        assert seen[path]['bytes'] == item['bytes'], path
    return Path(path)


def walk(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            checked(value)
        for v in value.values():
            walk(v)
    elif isinstance(value, list):
        for v in value:
            walk(v)


def load(path):
    return json.loads(Path(path).read_text())


assert not OUT.exists()
derivation = load(DERIVATION)
walk(derivation)
assert derivation['status'] == 'EXACT_TWO_EDIT_LAUNCH_SCOPE_REHASH_SUCCESSOR'
assert derivation['successor']['sha256'] == '59438563d835e5b74ee4b54a0e8cfdb5905d951db67bc40fa5fdb23ca8c29c2f'
parent = checked(derivation['parent']).read_text()
child = checked(derivation['successor']).read_text()
rebuilt = parent
assert len(derivation['replacements']) == 2
for edit in derivation['replacements']:
    assert rebuilt.count(edit['old']) == 1
    rebuilt = rebuilt.replace(edit['old'], edit['new'])
assert rebuilt == child
for edit in reversed(derivation['replacements']):
    assert rebuilt.count(edit['new']) == 1
    rebuilt = rebuilt.replace(edit['new'], edit['old'])
assert rebuilt == parent

assert ref(PREPARED)['sha256'] == '3225531e4eecc204c7fa8a8d6d17e2116585726575a4667dc1b86e7bbfd020ae'
plan = load(PREPARED)
walk(plan)
assert plan['status'] == 'PREPARED_NO_PRODUCTION_PENDING_ROOT_REVIEW'
assert plan['program'] == derivation['parent'] and plan['workers_each_kind'] == 1
runner = checked(plan['unchanged_runner'])
assert plan['unchanged_runner']['sha256'] == '3d713e1df160831a859b6f598eabb4ff4830089c65af6a4ac62f89193e933ee2'
assert "lock=(out/'active_run.lock').open('a');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)" in runner.read_text()
capacity = load(checked(plan['capacity_partition']))
scope_peers = {
    'linear': WORK / 'linear19_binary_middle_scope_independent_review_001.json',
    'star': WORK / 'star19_last_large_independent_review_001.json',
}
kind_results = {}
for kind, expected in [('linear', (550, 228, 322, 235)), ('star', (60, 16, 44, 17))]:
    part = plan['kinds'][kind]
    scope_path = checked(part['scope'])
    scope = load(scope_path)
    walk(scope)
    peer = load(scope_peers[kind])
    assert peer['supplement'] == part['scope']
    assert peer['required_numerical_local_indices'] == part['required_local_indices']
    cap = next(p for p in capacity['parts'] if p['support'] == kind)
    rows = [list(map(int, line.split())) for line in checked(part['ledger']).read_text().splitlines()]
    required = scope['required_numerical_local_indices']
    assert len(required) == len(set(required)) == expected[0]
    assert required == part['required_local_indices']
    assert [cap['engine_original_indices'][i] for i in required] == part['required_original_indices'] == scope['required_numerical_original_indices']
    manifest_path = checked(part['manifest'])
    manifest = load(manifest_path)
    walk(manifest)
    for field in ['producer_source', 'producer_binary', 'checker_source', 'checker_binary']:
        assert part[field] == manifest['bindings'][field]
    frozen_complete = part['all_old_complete_local_indices']
    assert len(frozen_complete) == len(set(frozen_complete)) == expected[3]
    for index in frozen_complete:
        p = manifest_path.parent / f'profile_{index:04d}.complete.json'
        d = load(p)
        assert ref(p) in part['old_complete_receipt_bindings']
        assert d['status'] == 'CHECKED_COMPLETE' and d['index'] == index and d['profile_matrix'] == rows[index]
        assert d['manifest_sha256'] == part['manifest']['sha256']
        assert d['records'] == d['checker']['records'] and d['checker']['status'] == 'PASS'
        assert d['checker']['unexcluded_records'] == d['generator']['surviving'] == 0
        marker = load(checked(d['producer_marker']))
        assert marker['status'] == 'PRODUCER_CLOSED_EXIT_ZERO' and marker['generator'] == d['generator']
        assert marker['certificate_gzip_sha256'] == d['certificate_gzip_sha256']
        assert load(checked(marker['generator_exit']))['returncode'] == 0
        assert load(checked(d['checker_exit']))['returncode'] == 0
        assert load(checked(d['checker_stdout'])) == d['checker']
    closed = sorted(set(required) & set(frozen_complete))
    missing = [i for i in required if i not in frozen_complete]
    assert closed == part['closed_required_local_indices'] and len(closed) == expected[1]
    assert missing == part['missing_local_indices'] and len(missing) == expected[2]
    assert [cap['engine_original_indices'][i] for i in missing] == part['missing_original_indices']
    command = part['command']
    assert command[1:] == [str(runner), '--kind', kind, '--workers', '1', '--indices', ','.join(map(str, missing))]
    bind = load(checked(part['bind_only_execution']))
    walk(bind)
    assert bind['returncode'] == 0
    result = load(checked(bind['stdout']))
    assert result['status'] == 'FROZEN_BINDINGS_PASS' and result['sha256'] == part['manifest']['sha256']
    for entry in part['preserved_unknown_invocation_files']:
        checked(entry['preserved_copy'])
        assert entry['source_stable_during_copy'] == (
            (entry['original_size_before'], entry['original_mtime_ns_before']) ==
            (entry['original_size_after'], entry['original_mtime_ns_after']))
    kind_results[kind] = dict(required=len(required), snapshot_closed_required=len(closed), selected_missing=len(missing),
                              all_snapshot_complete=len(frozen_complete), preserved_files=len(part['preserved_unknown_invocation_files']),
                              selected_local_indices=missing, selected_original_indices=part['missing_original_indices'],
                              scope=part['scope'], scope_peer=ref(scope_peers[kind]), manifest=part['manifest'])

record = dict(status='PASS_FULL_THREE19_CONTINUATION_V2_SOURCE_AND_PREPARED_PARTITIONS',
              utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)),
              reviewed_wrapper=derivation['successor'], parent_wrapper=derivation['parent'],
              exact_derivation=ref(DERIVATION), prepared=ref(PREPARED), unchanged_runner=plan['unchanged_runner'],
              full_source_read=True, fresh_file_bindings=len(seen), kinds=kind_results,
              findings=[
                  'The two derivative edits reconstruct and invert exactly. The successful preparation remains bound to the parent program, while the launch successor additionally rehashes the selected proof-scope contents.',
                  'Preparation acquires both original lifetime locks nonblockingly and holds them throughout enumeration, copying, and bind-only validation. Failure at any point does not manufacture a preparation receipt.',
                  'Only fully closed producer/checker metadata enters the frozen closed set. Copied unknown invocation or incomplete attempt files are historical preservation only; a copy-stability observation is not a completion claim.',
                  'Neither missing inherited tool handle is converted to an invented return code. The lock observation concerns the parent runners; it is not described as proof of host-wide absence of orphan C++ writers.',
                  'An old orphan can write only its old attempt paths. The unchanged runner creates numbered fresh attempts and retains prior data; C++ children do not publish the Python completion records.',
                  'The launch guard remains held through subprocess completion. The old lifetime lock is checked and then the unchanged runner acquires its own exclusive lock; an intervening competitor causes a fail-closed invocation, not duplicate adopted completion.',
                  'The root review must bind the exact prepared file, successor source and selected scope. All prepared references and current direct proof/literal/ledger references are rehashed before launch.',
                  'Each new observed exit is recorded before any assertion of success. Completion additionally requires the exact selected list, no failures, correct closed count and zero unexcluded records.',
                  'The full finalizer must still revalidate every adopted compressed stream and support the explicit multi-invocation history. This continuation preparation is not a substitute for that final proof obligation.'
              ],
              scope='Source and frozen continuation partition review only. No historical wrapper exit, new invocation, or full finite scope completion is asserted by this receipt.')
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT), fresh_bindings=len(seen),
                      selected={k: v['selected_missing'] for k, v in kind_results.items()})))
