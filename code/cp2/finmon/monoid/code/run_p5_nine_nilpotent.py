#!/usr/bin/env python3
"""Controlled P5/nine-state scope after the proved four-corner chain gate."""
from pathlib import Path
import argparse, concurrent.futures, datetime, gzip, hashlib, json, os, subprocess, time

ROOT = Path(__file__).resolve().parents[2]
RUNS = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT = RUNS/'nilpotent_four_corner'
parser = argparse.ArgumentParser(); parser.add_argument('--states', type=int, choices=[8, 9], required=True)
S = parser.parse_args().states
stem = OUT/f'p5_n4_s{S}_nilpotent'
def path(suffix): return Path(str(stem)+suffix)
assert not any(OUT.glob(stem.name+'.*')), 'All earlier streams are immutable.'

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''): h.update(block)
    return h.hexdigest()
def info(p): return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha(p)}
def read(p): return json.loads(p.read_text())
verified = {}
def verify(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            p = Path(value['path'])
            if str(p) not in verified: verified[str(p)] = info(p)
            assert verified[str(p)]['sha256'] == value['sha256'], str(p)
            if 'bytes' in value: assert verified[str(p)]['bytes'] == value['bytes'], str(p)
        for child in value.values(): verify(child)
    elif isinstance(value, list):
        for child in value: verify(child)

def observe(command, name):
    stdout, stderr = path('.'+name+'.stdout'), path('.'+name+'.stderr')
    assert not stdout.exists() and not stderr.exists(); start = time.monotonic()
    with stdout.open('w') as out, stderr.open('w') as err:
        p = subprocess.Popen(command, cwd=ROOT, stdout=out, stderr=err)
        while True:
            done, status, usage = os.wait4(p.pid, os.WNOHANG)
            if done:
                code = os.waitstatus_to_exitcode(status); p.returncode = code; break
            time.sleep(.1)
    result = {'command': command, 'observed_exit_code': code,
              'wall_seconds': time.monotonic()-start, 'max_rss_kib_wait4': usage.ru_maxrss,
              'user_cpu_seconds': usage.ru_utime, 'system_cpu_seconds': usage.ru_stime,
              'stdout': info(stdout), 'stderr': info(stderr)}
    path('.'+name+'.exit.json').write_text(json.dumps(result, indent=2)+'\n')
    assert code == 0, result
    return stdout, result

old_control_path = RUNS/'p5_nine_engine_control_verified.json'
old_control = read(old_control_path); verify(old_control)
assert old_control['status'] == 'PASS_COMPLETE_P5_NINE_ENGINE_EIGHT_STATE_CONTROL_AND_BUILDS'
deriv_path = OUT/'engine_derivation.json'; deriv = read(deriv_path); verify(deriv)
assert deriv['status'] == 'PASS_EXACT_THREE_EDIT_FOUR_CORNER_GATE_DERIVATIONS'
for item in deriv['source_derivations']:
    source = Path(item['parent']['path']).read_text()
    assert len(item['replacements']) == 3
    for change in item['replacements']:
        assert source.count(change['old']) == 1
        source = source.replace(change['old'], change['new'])
    assert source.encode() == Path(item['new_source']['path']).read_bytes()
input_deriv_path = Path(old_control['source_and_input_derivation']['path'])
input_deriv = read(input_deriv_path)
family = next(x for x in input_deriv['inputs'] if x['states'] == S)
right = Path(family['input']); base = Path(family['source_band_input'])
assert sha(right) == family['input_sha256'] and sha(base) == family['source_band_sha256']
normal_path = base.parent/'normal_forms_complete_manifest.json'; normal = read(normal_path)
normal_row = next(x for x in normal['families'] if (x['rows'], x['columns'], x['states']) == (2, 2, S))
assert normal_row['tsv_sha256'] == sha(base) and normal_row['normal_forms'] == (31 if S == 8 else 62)
assert right.read_text() == ''.join(' '.join(line.split()[3:])+'\n' for line in base.read_text().splitlines())
target = ROOT/'outputs/monoid_census/monoids_4_ordinary.tsv'
assert sha(target) == old_control['independent_exact_link']['inputs']['target_catalog']['sha256']
exceptional = []
for index, line in enumerate(target.read_text().splitlines()[1:]):
    table = [list(map(int, line[4*i:4*i+4])) for i in range(4)]
    for e in range(1, 4):
        for f in range(1, 4):
            if e == f: continue
            a = 6-e-f
            if (table[a][a] == e and all(table[a][x] == x and table[x][a] == e for x in [e, f])
                and all(table[x][y] == y for x in [e, f] for y in [e, f])):
                exceptional.append((index, e, f, a))
assert exceptional == [(29, 3, 2, 1)]
nil_index = exceptional[0][0]

builds = []
if S == 8:
    for item in deriv['source_derivations']:
        source = Path(item['new_source']['path']); pair = []
        for suffix in ['', '_independent_rebuild']:
            binary = OUT/(source.stem+suffix); assert not binary.exists()
            _, execution = observe(['g++', '-O2', '-std=c++17', str(source), '-lz', '-o', str(binary)], 'build_'+binary.name)
            pair.append({'source': info(source), 'binary': info(binary), 'execution': execution})
        assert pair[0]['binary']['sha256'] == pair[1]['binary']['sha256']
        builds.extend(pair)
    new_control_path = None
else:
    new_control_path = OUT/'p5_n4_s8_nilpotent.complete_verified.json'
    new_control = read(new_control_path); verify(new_control)
    assert new_control['status'] == 'PASS_COMPLETE_P5_NILPOTENT_EIGHT_STATE_CONTROL'
    assert new_control['derivation']['sha256'] == sha(deriv_path)
    builds = new_control['builds']
    assert all(x['execution']['observed_exit_code'] == 0 for x in builds)
    assert builds[0]['binary']['sha256'] == builds[1]['binary']['sha256']
    assert builds[2]['binary']['sha256'] == builds[3]['binary']['sha256']
producer_binary = Path(builds[0]['binary']['path']); checker_binary = Path(builds[2]['binary']['path'])
literal_binary = Path(old_control['literal_checker_binary']['path'])
linker = Path(old_control['stream_linker']['path'])
bindings = [info(p) for p in [old_control_path, deriv_path, input_deriv_path, right, base,
                             normal_path, target, producer_binary, checker_binary, literal_binary, linker, Path(__file__)]]
bindings += deriv['proofs_and_reviews'] + [x['new_source'] for x in deriv['source_derivations']]
bindings += [old_control[key] for key in ['cup_header', 'literal_checker']]
if new_control_path is not None: bindings.append(info(new_control_path))
commands = {
    'producer': [str(producer_binary), str(S), '4', str(right), str(target), str(stem)],
    'scope': [str(checker_binary), str(S), '4', str(right), str(target), str(path('.actions.tsv.gz'))],
    'literal': [str(literal_binary), str(path('.certificates.tsv.gz'))],
    'stream_join': ['python', str(linker), '--m', '5', '--n', '4', '--s', str(S),
                    '--p5-band-input', str(right), '--target-catalog', str(target),
                    '--left-actions', str(path('.actions.tsv.gz')), '--certificates', str(path('.certificates.tsv.gz')),
                    '--out', str(path('.stream_join_verified.json'))]
}
pre = {'status': 'PASS_NILPOTENT_CORNER_PRELAUNCH_INPUT_SOURCE_BUILD_AND_PROOF_BINDINGS',
       'profile': [5, 4, S], 'complete_target_catalog': 35, 'nonprojective_targets': 6,
       'exceptional_target_index': nil_index, 'finite_right_normal_forms': 24 if S == 8 else 54,
       'builds': builds, 'bindings': bindings, 'commands': commands}
path('.prelaunch_verified.json').write_text(json.dumps(pre, indent=2)+'\n')
start = time.monotonic()
stdout, producer_execution = observe(commands['producer'], 'producer'); prod = read(stdout)
assert prod['status'] == 'COMPLETE' and prod['profile'] == [5, 4, S]
assert prod['unexcluded'] == 0, 'Potential category: independent checking required.'
print(json.dumps({'stage': 'producer_complete', 'result': prod}), flush=True)
def check(name):
    stdout, execution = observe(commands[name], name)
    result = read(path('.stream_join_verified.json')) if name == 'stream_join' else read(stdout)
    assert result['status'] == 'PASS'
    return name, {'result': result, 'execution': execution}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    checks = dict(pool.map(check, ['scope', 'literal', 'stream_join']))
scope, lit, link = (checks[key]['result'] for key in ['scope', 'literal', 'stream_join'])
for key in ['raw_actions', 'state_orbits', 'wrong_H1', 'wrong_H2', 'right_normal_forms', 'analytic_scope_gates']:
    assert prod[key] == scope[key], key
required = 24 if S == 8 else 54
assert scope['enumerated_scopes'] == required
assert prod['analytic_scope_gates']['four_corner_graph_chains'] == 5*required
assert prod['all_target_monoids'] == 35 and prod['nonprojective_targets'] == 6
assert prod['retained'] == lit['records'] == link['retained_literal_categories_matched']
assert prod['state_orbits'] == link['action_orbits_read']
assert prod['square_zero'] == scope['retained_zero_square'] == lit['square_zero']
assert prod['positive_H3'] == scope['retained_positive_H3'] == lit['positive_H3']
assert lit['unexcluded_records'] == 0
new_rows = [json.loads(line) for line in path('.scope.jsonl').read_text().splitlines()]
assert len(new_rows) == required and all(row['monoid_index'] == nil_index for row in new_rows)
regression = None
if S == 8:
    old_prefix = RUNS/'p5_nine_control_s8'
    old_rows = [json.loads(line) for line in Path(str(old_prefix)+'.scope.jsonl').read_text().splitlines()]
    assert new_rows == [row for row in old_rows if row['monoid_index'] == nil_index]
    counts = {'actions': 0, 'certificates': 0}; hashes = {key: hashlib.sha256() for key in counts}
    with gzip.open(str(old_prefix)+'.actions.tsv.gz', 'rb') as oa, gzip.open(str(old_prefix)+'.certificates.tsv.gz', 'rb') as oc, \
         gzip.open(path('.actions.tsv.gz'), 'rb') as na, gzip.open(path('.certificates.tsv.gz'), 'rb') as nc:
        assert oa.readline() == na.readline() and oc.readline() == nc.readline()
        for line in oa:
            fields = line.rstrip(b'\n').split(b'\t'); retained = int(fields[4]) >= 2
            certificate = oc.readline() if retained else None
            if retained: assert certificate
            if int(fields[1]) != nil_index: continue
            assert na.readline() == line
            counts['actions'] += 1; hashes['actions'].update(line)
            if retained:
                assert nc.readline() == certificate
                counts['certificates'] += 1; hashes['certificates'].update(certificate)
        assert not oc.readline() and not na.readline() and not nc.readline()
    assert counts['actions'] == prod['state_orbits'] and counts['certificates'] == prod['retained']
    old_prod = read(Path(str(old_prefix)+'.producer.json'))
    assert {key: value for key, value in prod['analytic_scope_gates'].items() if key != 'four_corner_graph_chains'} == old_prod['analytic_scope_gates']
    regression = {'status': 'PASS_EXACT_OLD_NILPOTENT_SUBSEQUENCE_AND_ALL_SCOPE_ROWS',
                  'scope_rows': len(new_rows), 'counts': counts,
                  'ordered_uncompressed_sha256': {key: h.hexdigest() for key, h in hashes.items()},
                  'old_bound_files': [info(Path(str(old_prefix)+suffix)) for suffix in
                                      ['.actions.tsv.gz', '.certificates.tsv.gz', '.scope.jsonl', '.producer.json']]}
for value in bindings: assert sha(Path(value['path'])) == value['sha256'], value['path']
result = {
    'status': 'PASS_COMPLETE_P5_NILPOTENT_EIGHT_STATE_CONTROL' if S == 8 else 'PASS_COMPLETE_JOINTLY_ORIENTED_P5_NINE_STATE_WITH_GRAPH_CHAIN_GATE',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'profile': [5, 4, S],
    'producer': prod, 'independent_checks': checks, 'producer_execution': producer_execution,
    'builds': builds, 'derivation': info(deriv_path), 'bindings': bindings,
    'prelaunch': info(path('.prelaunch_verified.json')), 'exact_regression': regression,
    'closed_files': [info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],
    'seconds': time.monotonic()-start,
    'scope_note': 'The five nonexceptional four-element corners are excluded by the separately checked graph-chain theorem. The unique nilpotent corner is exhaustively enumerated. S8 is a control only; S9 is one complete piece of the joint22 orientation, with no isolated unrestricted-profile claim.'
}
path('.complete_verified.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'profile': result['profile'],
                  'state_orbits': prod['state_orbits'], 'retained': prod['retained'], 'seconds': result['seconds']}), flush=True)
