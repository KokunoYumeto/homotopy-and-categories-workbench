#!/usr/bin/env python3
"""Close the preserved S9 nilpotent stream with the controlled forced-image census."""
from pathlib import Path
import datetime, hashlib, json, os, subprocess, time
ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/nilpotent_four_corner')
prefix = BASE/'p5_n4_s9_nilpotent'
def old(s): return Path(str(prefix)+s)
def new(s): return Path(str(prefix)+'.forced'+s)
assert not new('.prelaunch.json').exists()
def info(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''): h.update(block)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}
def read(p): return json.loads(p.read_text())
checked = {}
def verify(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            p = Path(value['path'])
            if str(p) not in checked: checked[str(p)] = info(p)
            assert checked[str(p)]['sha256'] == value['sha256'], str(p)
            if 'bytes' in value: assert checked[str(p)]['bytes'] == value['bytes'], str(p)
        for child in value.values(): verify(child)
    elif isinstance(value, list):
        for child in value: verify(child)
control_path = BASE/'nine_forced_scope/s8_control.complete_verified.json'
control = read(control_path); verify(control)
assert control['status'] == 'PASS_EXACT_P5_FORCED_SCOPE_COUNTS_AND_DFS_NODES'
assert control['execution']['observed_exit_code'] == 0
assert all(build['execution']['observed_exit_code'] == 0 for build in control['builds'])
assert control['builds'][0]['binary']['sha256'] == control['builds'][1]['binary']['sha256']
binary = Path(control['builds'][0]['binary']['path'])
old_pre = read(old('.prelaunch_verified.json')); verify(old_pre)
assert old_pre['status'] == 'PASS_NILPOTENT_CORNER_PRELAUNCH_INPUT_SOURCE_BUILD_AND_PROOF_BINDINGS'
assert old_pre['profile'] == [5, 4, 9] and old_pre['finite_right_normal_forms'] == 54
assert old_pre['exceptional_target_index'] == 29 and old_pre['nonprojective_targets'] == 6
old_control_path = BASE/'p5_n4_s8_nilpotent.complete_verified.json'
old_control = read(old_control_path); verify(old_control)
assert old_control['status'] == 'PASS_COMPLETE_P5_NILPOTENT_EIGHT_STATE_CONTROL'
assert control['old_complete_control']['sha256'] == info(old_control_path)['sha256']
prod = read(old('.producer.stdout')); literal = read(old('.literal.stdout'))
link = read(old('.stream_join_verified.json')); verify(link)
assert prod['status'] == 'COMPLETE' and prod['profile'] == [5, 4, 9] and prod['unexcluded'] == 0
assert literal['status'] == link['status'] == 'PASS' and literal['unexcluded_records'] == 0
executions = {}
for stage in ['producer', 'literal', 'stream_join']:
    execution = read(old('.'+stage+'.exit.json')); verify(execution)
    assert execution['observed_exit_code'] == 0
    assert execution['command'] == old_pre['commands'][stage]
    executions[stage] = execution
assert prod['retained'] == literal['records'] == link['retained_literal_categories_matched']
assert prod['state_orbits'] == link['action_orbits_read']
for key in ['square_zero', 'positive_H3']: assert prod[key] == literal[key]
source_review_path = ROOT/'acyclic/outputs/p5_nilpotent_engines_independent_review.json'
source_review = read(source_review_path); verify(source_review)
assert str(source_review['status']).startswith('PASS')
command = [str(binary)] + old_pre['commands']['scope'][1:]
assert command[1:3] == ['9', '4']
original_suffixes = ['.prelaunch_verified.json', '.producer.stdout', '.producer.stderr', '.producer.exit.json',
                     '.actions.tsv.gz', '.certificates.tsv.gz', '.scope.jsonl', '.potentials.tsv',
                     '.literal.stdout', '.literal.stderr', '.literal.exit.json', '.stream_join_verified.json',
                     '.stream_join.stdout', '.stream_join.stderr', '.stream_join.exit.json']
frozen = [info(old(s)) for s in original_suffixes]
dependencies = [info(p) for p in [control_path, old_control_path, source_review_path, binary, Path(__file__)]]
new('.prelaunch.json').write_text(json.dumps({
    'status': 'PASS_NILPOTENT_S9_FORCED_SCOPE_PRELAUNCH', 'command': command,
    'original_closed_stages': frozen, 'dependencies': dependencies,
    'scope_note': 'The earlier scalar S9 scope is not used. All successful original producer/literal/link stages remain unchanged.'}, indent=2)+'\n')
stdout, stderr = new('.scope.stdout'), new('.scope.stderr'); start = time.monotonic()
with stdout.open('w') as out, stderr.open('w') as err:
    process = subprocess.Popen(command, cwd=ROOT, stdout=out, stderr=err)
    while True:
        done, status, usage = os.wait4(process.pid, os.WNOHANG)
        if done:
            code = os.waitstatus_to_exitcode(status); process.returncode = code; break
        time.sleep(.1)
execution = {'command': command, 'observed_exit_code': code, 'wall_seconds': time.monotonic()-start,
             'max_rss_kib_wait4': usage.ru_maxrss, 'user_cpu_seconds': usage.ru_utime,
             'system_cpu_seconds': usage.ru_stime, 'stdout': info(stdout), 'stderr': info(stderr)}
new('.scope.exit.json').write_text(json.dumps(execution, indent=2)+'\n'); assert code == 0, execution
scope = read(stdout); assert scope['status'] == 'PASS' and scope['profile'] == [5, 4, 9]
for key in ['raw_actions', 'state_orbits', 'wrong_H1', 'wrong_H2', 'right_normal_forms', 'analytic_scope_gates']:
    assert scope[key] == prod[key], key
assert scope['complete_ordinary_target_catalog'] == prod['all_target_monoids'] == 35
assert prod['nonprojective_targets'] == 6 and scope['right_normal_forms'] == 62
assert scope['enumerated_scopes'] == 54 and scope['analytic_scope_gates']['four_corner_graph_chains'] == 270
assert scope['retained_zero_square'] == prod['square_zero'] == literal['square_zero']
assert scope['retained_positive_H3'] == prod['positive_H3'] == literal['positive_H3']
for value in frozen+dependencies: assert info(Path(value['path'])) == value, value['path']
result = {'status': 'PASS_COMPLETE_JOINTLY_ORIENTED_P5_NINE_STATE_WITH_GRAPH_CHAIN_GATE',
          'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'profile': [5, 4, 9],
          'producer': prod, 'independent_checks': {
              'scope': {'result': scope, 'execution': execution},
              'literal': {'result': literal, 'execution': executions['literal']},
              'stream_join': {'result': link, 'execution': executions['stream_join']}},
          'producer_execution': executions['producer'], 'original_closed_files': frozen,
          'dependencies': dependencies, 'prelaunch': info(new('.prelaunch.json')),
          'controlled_forced_checker': info(control_path), 'source_review': info(source_review_path),
          'program': info(Path(__file__)),
          'scope_note': 'Complete5/4/9 piece in the joint22 orientation: the five other required target types have the proved graph-chain obstruction, and all54 exceptional-target action scopes are independently exhausted. Original incomplete scalar scope supplies no premise. This is not an isolated unrestricted ordered-profile exclusion.'}
new('_complete_verified.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'state_orbits': prod['state_orbits'], 'retained': prod['retained'],
                  'scope_seconds': execution['wall_seconds']}), flush=True)
