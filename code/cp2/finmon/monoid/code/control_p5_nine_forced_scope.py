#!/usr/bin/env python3
"""Compare every count and DFS node of the forced-image P5 scope checker."""
from pathlib import Path
import datetime, hashlib, json, os, subprocess, time
ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/nilpotent_four_corner')
OUT = BASE/'nine_forced_scope'; stem = OUT/'s8_control'
def path(s): return Path(str(stem)+s)
assert not path('.complete_verified.json').exists()
def info(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''): h.update(b)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}
def read(p): return json.loads(p.read_text())
verified = {}
def verify(x):
    if isinstance(x, dict):
        if 'path' in x and 'sha256' in x:
            p = Path(x['path'])
            if str(p) not in verified: verified[str(p)] = info(p)
            assert verified[str(p)]['sha256'] == x['sha256']
            if 'bytes' in x: assert verified[str(p)]['bytes'] == x['bytes']
        for child in x.values(): verify(child)
    elif isinstance(x, list):
        for child in x: verify(child)
def observe(command, name):
    stdout, stderr = path('.'+name+'.stdout'), path('.'+name+'.stderr')
    assert not stdout.exists() and not stderr.exists(); start = time.monotonic()
    with stdout.open('w') as out, stderr.open('w') as err:
        p = subprocess.Popen(command, cwd=ROOT, stdout=out, stderr=err)
        while True:
            done, status, usage = os.wait4(p.pid, os.WNOHANG)
            if done: code = os.waitstatus_to_exitcode(status); p.returncode = code; break
            time.sleep(.1)
    result = {'command': command, 'observed_exit_code': code, 'wall_seconds': time.monotonic()-start,
              'max_rss_kib_wait4': usage.ru_maxrss, 'user_cpu_seconds': usage.ru_utime,
              'system_cpu_seconds': usage.ru_stime, 'stdout': info(stdout), 'stderr': info(stderr)}
    path('.'+name+'.exit.json').write_text(json.dumps(result, indent=2)+'\n')
    assert code == 0, result
    return stdout, result
oldpath = BASE/'p5_n4_s8_nilpotent.complete_verified.json'; old = read(oldpath); verify(old)
assert old['status'] == 'PASS_COMPLETE_P5_NILPOTENT_EIGHT_STATE_CONTROL'
derivpath = OUT/'derivation.json'; deriv = read(derivpath); verify(deriv)
assert len(deriv['replacements']) == 1
change = deriv['replacements'][0]; parent = Path(deriv['parent']['path']).read_text()
assert parent.count(change['old']) == 1
source = Path(deriv['new_source']['path'])
assert parent.replace(change['old'], change['new']).encode() == source.read_bytes()
assert deriv['parent']['sha256'] == old['builds'][2]['source']['sha256']
builds = []
for suffix in ['binary', 'independent_rebuild']:
    binary = OUT/('forced_scope_'+suffix); assert not binary.exists()
    _, execution = observe(['g++', '-O2', '-std=c++17', str(source), '-lz', '-o', str(binary)], 'build_'+suffix)
    builds.append({'source': info(source), 'binary': info(binary), 'execution': execution})
assert builds[0]['binary']['sha256'] == builds[1]['binary']['sha256']
command = [builds[0]['binary']['path']] + old['independent_checks']['scope']['execution']['command'][1:]
deps = [info(p) for p in [oldpath, derivpath, source, Path(__file__)]]
path('.prelaunch.json').write_text(json.dumps({'status': 'PASS_FORCED_SCOPE_CONTROL_PRELAUNCH', 'builds': builds, 'dependencies': deps, 'command': command}, indent=2)+'\n')
stdout, execution = observe(command, 'scope'); new = read(stdout)
old_counts = old['independent_checks']['scope']['result']
assert {k: v for k, v in new.items() if k != 'seconds'} == {k: v for k, v in old_counts.items() if k != 'seconds'}
for item in deps: assert info(Path(item['path'])) == item
result = {'status': 'PASS_EXACT_P5_FORCED_SCOPE_COUNTS_AND_DFS_NODES',
          'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'old_complete_control': info(oldpath),
          'derivation': info(derivpath), 'builds': builds, 'execution': execution,
          'new_scope_counts': new, 'program': info(Path(__file__)),
          'scope': 'Every count, old/new analytic gate and independent DFS-node count is identical to the complete scalar S8 control. Only impossible candidate values forced by older products are skipped; no new exclusion gate is introduced.'}
path('.complete_verified.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'wall_seconds': execution['wall_seconds'], 'CPU_seconds': execution['user_cpu_seconds']}), flush=True)
