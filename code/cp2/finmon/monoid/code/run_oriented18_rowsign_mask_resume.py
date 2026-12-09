#!/usr/bin/env python3
"""Independently close one existing full producer stream with bounded memory.

The original producer, literal checker and exact linker must already have
closed successfully.  Their bytes are preserved.  The old scope is neither
needed nor used.  The new finite census and the proved row-sign subset are
accounted for separately in the entire original action stream.
"""
from pathlib import Path
import argparse, collections, datetime, gzip, hashlib, json, os, subprocess, time

ROOT = Path(__file__).resolve().parents[2]
RUNS = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
INPUTS = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
GATE = RUNS / 'permutation_row_gate'
parser = argparse.ArgumentParser()
for key in ['m', 'n', 's']: parser.add_argument(key, type=int)
parser.add_argument('--tag', default='band')
parser.add_argument('--output-tag', default='rowsign_mask')
parser.add_argument('--replay-completed-control', action='store_true')
args = parser.parse_args()
M, N, S = args.m, args.n, args.s
profile = [M, N, S]
assert M + N + S == 18 and 5 <= M <= 10 and 3 <= N <= 7 and 1 <= S <= 8
prefix = RUNS / f'm{M}_n{N}_s{S}_{args.tag}'
stem = Path(str(prefix) + '.' + args.output_tag)

def old(suffix): return Path(str(prefix) + suffix)
def new(suffix): return Path(str(stem) + suffix)
assert not any(RUNS.glob(stem.name + '.*')), 'Preserve every earlier run; choose a new output tag.'

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''): h.update(block)
    return h.hexdigest()

def info(path):
    return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': sha(path)}

def read(path): return json.loads(path.read_text())

checked = {}
def verify_refs(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            path = Path(value['path'])
            if str(path) not in checked: checked[str(path)] = info(path)
            actual = checked[str(path)]
            assert actual['sha256'] == value['sha256'], str(path)
            if 'bytes' in value: assert actual['bytes'] == value['bytes'], str(path)
        for child in value.values(): verify_refs(child)
    elif isinstance(value, list):
        for child in value: verify_refs(child)

inventory_path = INPUTS / 'oriented18_cost_inventory.json'
inventory = read(inventory_path)
row = next(x for x in inventory['profiles'] if x['profile'] == profile)
assert row['engine'] == 'oriented_band_S_at_most8'
source = Path(row['source_catalog']['path'])
target = ROOT / f'outputs/monoid_census/monoids_{N}_ordinary.tsv'
legacy_control_binding = None
if args.replay_completed_control:
    assert profile == [6, 7, 5]
    legacy_control_binding = RUNS / 'first_two_v1_runs_binding_verified.json'
    legacy = read(legacy_control_binding); verify_refs(legacy)
    assert legacy['status'] == 'PASS_TWO_COMPLETED_V1_PROFILE_UPSTREAM_AND_ROOT_BUILD_BINDINGS'
    legacy_row = next(x for x in legacy['profiles'] if x['profile'] == profile)
    assert legacy_row['closed_receipt']['path'] == str(old('.complete_verified.json'))
    complete_control = read(old('.complete_verified.json')); verify_refs(complete_control)
    assert complete_control['status'] == 'PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE'
    pre_paths = {x['path']: x['sha256'] for x in legacy_row['checked_bindings']}
else:
    pre = read(old('.prelaunch_verified.json'))
    assert pre['status'] == 'PASS_EXACT_VERIFIED_INPUTS_AND_BUILDS_BEFORE_LAUNCH'
    assert pre['profile'] == profile
    verify_refs(pre)
    pre_paths = {x['path']: x['sha256'] for x in pre['bindings']}
for path in [source, target, inventory_path, INPUTS / 'normal_forms_complete_manifest.json']:
    assert pre_paths[str(path)] == sha(path), str(path)
for family in row['band_families']:
    value = family['normal_form_input']; verify_refs(value)
    assert pre_paths[value['path']] == value['sha256']

prod = read(old('.producer.json'))
literal = read(old('.literal_verified.json'))
link = read(old('.stream_join_verified.json'))
assert prod['status'] == 'COMPLETE' and prod['profile'] == profile
assert prod['source_monoids'] == row['band_sources']
assert prod['nonprojective_targets_including_P5'] == row['required_opposite_monoids']
assert literal['status'] == link['status'] == 'PASS'
assert prod['unexcluded'] == literal['unexcluded_records'] == 0
assert prod['retained'] == prod['square_zero'] + prod['positive_H3']
assert prod['retained'] == literal['records'] == link['retained_literal_categories_matched']
assert prod['biset_state_orbits'] == link['action_orbits_read']
assert prod['right_action_state_orbits'] == link['right_action_orbits_read']
for key in ['square_zero', 'positive_H3']: assert prod[key] == literal[key]
verify_refs(link)
if args.replay_completed_control:
    assert complete_control['producer'] == prod
    assert complete_control['independent_checks']['literal'] == literal
    assert complete_control['independent_checks']['stream_join'] == link
else:
    for suffix in ['.producer.json.exit.json', '.literal_verified.json.exit.json',
                   '.stream_join.stdout.json.exit.json']:
        assert read(old(suffix))['observed_exit_code'] == 0

control_path = GATE / 'mask_control_m6_n7_s5.complete_verified.json'
control = read(control_path)
assert control['status'] == 'PASS_ALL_COUNTS_AND_DFS_NODES_EXACT_MASK_CONTROL'
verify_refs(control)
control_pre = read(Path(control['prelaunch']['path'])); verify_refs(control_pre)
assert all(x['execution']['observed_exit_code'] == 0 for x in control_pre['builds'])
assert control_pre['builds'][0]['binary']['sha256'] == control_pre['builds'][1]['binary']['sha256']
binary = Path(control_pre['builds'][0]['binary']['path'])
assert str(binary) == control['execution']['command'][0]
assert control['execution']['observed_exit_code'] == 0
scalar_path = Path(control['old_complete_control']['path'])
scalar_control = read(scalar_path); verify_refs(scalar_control)
assert scalar_control['status'] == 'PASS_FULL_STREAMING_ROW_SIGN_CONTROL_AND_SEPARATE_ANALYTIC_PARTITION'
negative_path = GATE / 'mask_negative_controls/negative_controls_verified.json'
negative = read(negative_path); verify_refs(negative)
assert negative['status'] == 'PASS_FIVE_STREAMING_RECORD_NEGATIVE_CONTROLS'
assert negative['binary']['sha256'] == sha(binary)
review_paths = [ROOT / 'converse/scope18/row_sign_streaming_source_review.json',
                ROOT / 'converse/scope18/row_sign_mask_source_review.json']
for path in review_paths:
    review = read(path); assert str(review['status']).startswith('PASS'); verify_refs(review)

qual_path = GATE / 'source_witnesses_verified.json'
qual = read(qual_path)
qrow = next(x for x in qual['source_orders'] if x['order'] == M)
verify_refs(qrow)
assert qrow['source']['sha256'] == sha(source)
command = [str(binary), str(M), str(N), str(S), str(source), str(INPUTS), str(target), str(prefix)]

# Only closed original files enter this immutable snapshot.  In particular,
# other live refinement outputs at the same prefix are never included.
original_suffixes = [
    '.producer.json', '.producer.stderr',
    '.right_actions.tsv.gz', '.right_scopes.tsv.gz', '.left_actions.tsv.gz', '.left_scopes.tsv.gz',
    '.certificates.tsv.gz', '.potentials.tsv', '.literal_verified.json', '.literal.stderr',
    '.stream_join_verified.json', '.stream_join.stdout.json', '.stream_join.stderr'
]
if args.replay_completed_control:
    original_suffixes += ['.complete_verified.json']
else:
    original_suffixes += ['.prelaunch_verified.json', '.producer.json.exit.json',
                          '.literal_verified.json.exit.json', '.stream_join.stdout.json.exit.json']
old_scope_exit = None
if old('.scope_verified.json.exit.json').exists():
    old_scope_exit = read(old('.scope_verified.json.exit.json'))['observed_exit_code']
    original_suffixes += ['.scope_verified.json', '.scope.stderr', '.scope_verified.json.exit.json']
if old('.scope_interruption_observed.json').exists():
    original_suffixes.append('.scope_interruption_observed.json')
frozen = [info(old(suffix)) for suffix in original_suffixes]
dependency_paths = [control_path, Path(control['prelaunch']['path']), scalar_path,
                    negative_path, qual_path, binary, Path(__file__)] + review_paths
if legacy_control_binding is not None: dependency_paths.append(legacy_control_binding)
dependencies = [info(path) for path in dependency_paths]
preout = {
    'status': 'PASS_MASK_RESUME_CLOSED_STAGES_AND_CONTROL_BINDINGS',
    'profile': profile, 'command': command, 'original_scope_exit_if_observed': old_scope_exit,
    'frozen_original_files': frozen, 'dependencies': dependencies,
    'replays_already_observed_control': args.replay_completed_control,
    'scope_note': 'The old scope is not a premise. The full original producer, literal checker and exact linker are closed and bound. New finite and proved-omitted counts stay separate.'
}
new('.prelaunch.json').write_text(json.dumps(preout, indent=2)+'\n')

if args.replay_completed_control:
    assert profile == [6, 7, 5] and command == control['execution']['command']
    execution = control['execution']
    stdout = Path(control['new_scope_output']['path'])
else:
    stdout, stderr = new('.scope.stdout'), new('.scope.stderr')
    started = time.monotonic(); samples = []
    with stdout.open('w') as out, stderr.open('w') as err:
        process = subprocess.Popen(command, cwd=ROOT, stdout=out, stderr=err)
        while True:
            done, status, usage = os.wait4(process.pid, os.WNOHANG)
            if done:
                code = os.waitstatus_to_exitcode(status); process.returncode = code; break
            try:
                fields = {line.split(':', 1)[0]: line.split(':', 1)[1].strip()
                          for line in Path(f'/proc/{process.pid}/status').read_text().splitlines() if ':' in line}
                high = max(int(fields.get('VmRSS', '0 kB').split()[0]),
                           int(fields.get('VmHWM', '0 kB').split()[0]))
                if not samples or high > samples[-1]['peak_kib']:
                    samples.append({'seconds': time.monotonic()-started, 'peak_kib': high})
            except (FileNotFoundError, ProcessLookupError): pass
            time.sleep(.2)
    execution = {'command': command, 'observed_exit_code': code,
                 'wall_seconds': time.monotonic()-started, 'max_rss_kib_wait4': usage.ru_maxrss,
                 'user_cpu_seconds': usage.ru_utime, 'system_cpu_seconds': usage.ru_stime,
                 'observed_RSS_high_water_samples': samples, 'stdout': info(stdout), 'stderr': info(stderr)}
    new('.scope.exit.json').write_text(json.dumps(execution, indent=2)+'\n')
    assert code == 0, execution

scope = read(stdout)
assert scope['status'] == 'PASS' and scope['profile'] == profile
assert scope['row_sign_projective_source_indices'] == qrow['eligible_source_indices']
for key in ['raw_right_actions_over_band_forms', 'right_action_state_orbits']:
    assert scope[key] == prod[key], key
assert scope['left_action_scopes'] + scope['analytically_omitted_left_scopes'] == prod['left_action_scopes']
assert scope['biset_state_orbits'] + scope['analytically_omitted_left_records'] == prod['biset_state_orbits'] == scope['full_left_stream_records']
assert scope['raw_left_actions'] + scope['omitted_reported_raw_weights'] == prod['raw_left_actions']
reason_keys = {-1: 'proper_biset_retracts', 0: 'wrong_H1', 1: 'wrong_H2', 2: 'square_zero', 3: 'positive_H3'}
for reason, key in reason_keys.items():
    assert scope[key] + scope['analytically_omitted_reasons'].get(str(reason), 0) == prod[key], key
old_gates = {key: value for key, value in scope['analytic_scope_gates'].items()
             if not key.startswith('row_independent_projective_source_')}
assert old_gates == prod['analytic_scope_gates']

source_tables = {}
with source.open() as f:
    for line in f:
        z = line.rstrip('\n').split('\t')
        source_tables[int(z[0])] = (list(map(int, z[4])), list(map(int, z[5])))
assert len(source_tables) == row['band_sources']
eligible = set()
with gzip.open(qrow['witness_stream']['path'], 'rt') as f:
    for line in f:
        witness = json.loads(line); sid = witness['source_index']
        table, K = source_tables[sid]
        assert len(table) == M*M and len(K) == 4
        mul = lambda a, b: table[M*a+b]
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    for l in range(2): assert mul(K[2*i+j], K[2*k+l]) == K[2*i+l]
        outside = witness['outside']; chi = dict(zip(outside, witness['row_character']))
        vector = witness['signed_idempotent_numerator']; denominator = witness['denominator']
        assert len(vector) == M and denominator > 0
        assert set(outside) == set(range(M))-set(K) and all(vector[k] == 0 for k in K)
        for a in outside:
            rows = [K.index(mul(a, K[2*i]))//2 for i in range(2)]
            assert rows in [[0, 1], [1, 0]] and chi[a] == (1 if rows == [0, 1] else -1)
            for i in range(2):
                for j in range(2): assert mul(a, K[2*i+j]) == K[2*rows[i]+j]
            value = [0]*M
            for b in outside:
                assert mul(a, b) in outside
                value[mul(a, b)] += vector[b]
            assert value == [chi[a]*x for x in vector]
        assert sum(vector[a]*chi[a] for a in outside) == denominator
        square = [0]*M
        for a in outside:
            for b in outside: square[mul(a, b)] += vector[a]*vector[b]
        assert square == [denominator*x for x in vector]
        assert sid not in eligible; eligible.add(sid)
assert sorted(eligible) == qrow['eligible_source_indices']

rights, omitted = {}, []
with gzip.open(old('.right_actions.tsv.gz'), 'rt') as f:
    assert f.readline().startswith('right_index\t')
    for line in f:
        z = line.rstrip('\n').split('\t'); rid, sid, band = map(int, z[:3])
        maps = list(map(int, z[3].split(','))); K = source_tables[sid][1]
        omit = sid in eligible and z[7] == 'enumerate' and maps[K[0]] == maps[K[2]] and maps[K[1]] == maps[K[3]]
        assert rid not in rights
        rights[rid] = {'omit': omit, 'aut': int(z[5])}
        if omit:
            assert all(any((code//(S**state)) % S != state for code in maps) for state in range(S))
            omitted.append(rid)
assert len(rights) == prod['right_action_state_orbits']
counts = {False: collections.Counter(), True: collections.Counter()}
digests = {False: hashlib.sha256(), True: hashlib.sha256()}
with gzip.open(old('.left_actions.tsv.gz'), 'rb') as f:
    assert f.readline().startswith(b'right_index\t')
    for line in f:
        z = line.decode().rstrip('\n').split('\t'); right = rights[int(z[0])]
        omit = right['omit']; count = counts[omit]; stabilizer = int(z[3])
        assert stabilizer > 0 and right['aut'] % stabilizer == 0
        count['records'] += 1; count['reason_'+z[4]] += 1
        count['reported_raw_weight'] += right['aut']//stabilizer
        digests[omit].update(line)
for omit, record_key, raw_key in [(False, 'biset_state_orbits', 'raw_left_actions'),
                                  (True, 'analytically_omitted_left_records', 'omitted_reported_raw_weights')]:
    assert counts[omit]['records'] == scope[record_key]
    assert counts[omit]['reported_raw_weight'] == scope[raw_key]
for reason, key in reason_keys.items():
    assert counts[False]['reason_'+str(reason)] == scope[key]
    assert counts[True]['reason_'+str(reason)] == scope['analytically_omitted_reasons'].get(str(reason), 0)
assert len(omitted)*prod['nonprojective_targets_including_P5'] == scope['analytically_omitted_left_scopes']
for value in frozen + dependencies:
    assert sha(Path(value['path'])) == value['sha256'], value['path']

result = {
    'status': 'PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_PROVED_ROW_SIGN_SUBSET',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'profile': profile,
    'producer': prod, 'independent_checks': {'scope': scope, 'literal': literal, 'stream_join': link},
    'finite_left_partition': dict(counts[False]), 'proved_omitted_left_partition': dict(counts[True]),
    'finite_ordered_stream_sha256': digests[False].hexdigest(),
    'omitted_ordered_stream_sha256': digests[True].hexdigest(),
    'omitted_right_indices': omitted, 'checked_source_witnesses': sorted(eligible),
    'control': info(control_path), 'negative_controls': info(negative_path),
    'source_reviews': [info(path) for path in review_paths], 'prelaunch': info(new('.prelaunch.json')),
    'scope_execution': execution, 'program': info(Path(__file__)),
    'frozen_original_files': frozen, 'dependencies': dependencies,
    'separate_C2_source_classes_still_required_for_profile': row['separate_C2_sources'],
    'scope_note': 'Complete jointly oriented band-source piece only. The old scope is not used. Finite and theorem-omitted records are separate; full literal and exact-link checks cover every retained original table. Separate C2 source pieces are still required where indicated.'
}
new('_complete_verified.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'profile': profile,
                  'finite': result['finite_left_partition'], 'omitted': result['proved_omitted_left_partition'],
                  'max_rss_kib': execution['max_rss_kib_wait4']}), flush=True)
