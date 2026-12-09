#!/usr/bin/env python3
"""Independently check the graph-source partition against a closed old census.

The control reads the full completed (7,3,7) action and certificate streams.
After deleting exactly the proved source classes and renumbering right IDs,
every remaining action, scope row and certificate must be identical.  Fresh
independent scope, literal and ordered-link checks are also required.
"""
from pathlib import Path
import collections, datetime, gzip, hashlib, json, os, subprocess, time

ROOT = Path(__file__).resolve().parents[2]
RUNS = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
INPUTS = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
OUT = RUNS/'graph_source_r3'
stem = OUT/'control_m7_n3_s7'
old = Path('/tmp/FINMON_CP2_triangular17_runs/m7_n3_s7_full_retract')
def path(suffix): return Path(str(stem)+suffix)
def oldpath(suffix): return Path(str(old)+suffix)
assert not any(OUT.glob(stem.name+'.*')), 'Do not overwrite an earlier control.'
def info(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''): h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p): return json.loads(p.read_text())
def resolve(value):
    p = Path(value)
    if p.is_absolute(): return p
    return (ROOT.parent/p) if p.parts[0] == ROOT.name else (ROOT/p)
verified = {}
def verify(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            p = resolve(value['path'])
            if str(p) not in verified: verified[str(p)] = info(p)
            actual = verified[str(p)]
            assert actual['sha256'] == value['sha256'], str(p)
            if 'bytes' in value: assert actual['bytes'] == value['bytes'], str(p)
        for child in value.values(): verify(child)
    elif isinstance(value, list):
        for child in value: verify(child)
def observe(command, label):
    stdout, stderr = path('.'+label+'.stdout'), path('.'+label+'.stderr')
    assert not stdout.exists() and not stderr.exists()
    started = time.monotonic()
    with stdout.open('w') as out, stderr.open('w') as err:
        process = subprocess.Popen(command, cwd=ROOT, stdout=out, stderr=err)
        while True:
            done, status, usage = os.wait4(process.pid, os.WNOHANG)
            if done:
                code = os.waitstatus_to_exitcode(status)
                process.returncode = code
                break
            time.sleep(.15)
    result = {'command':command,'observed_exit_code':code,
              'wall_seconds':time.monotonic()-started,'max_rss_kib_wait4':usage.ru_maxrss,
              'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
              'stdout':info(stdout),'stderr':info(stderr)}
    path('.'+label+'.exit.json').write_text(json.dumps(result,indent=2)+'\n')
    assert code == 0, result
    print(json.dumps({'stage':label,'observed_exit_code':code,'seconds':result['wall_seconds']}),flush=True)
    return stdout, result

deriv_path = OUT/'inputs_and_engine_derivations.json'
deriv = read(deriv_path); verify(deriv)
assert deriv['status'] == 'PASS_EXACT_GRAPH_SOURCE_FLAGS_AND_FIVE_EDIT_R3_ENGINE_DERIVATIONS'
assert len(deriv['source_derivations']) == 2
for item in deriv['source_derivations']:
    text = Path(item['parent']['path']).read_text()
    assert len(item['replacements']) == 5
    for change in item['replacements']:
        assert text.count(change['old']) == 1
        text = text.replace(change['old'],change['new'])
    assert text.encode() == Path(item['new_source']['path']).read_bytes()
source_row = next(x for x in deriv['orders'] if x['order'] == 7)
source = Path(source_row['source']['path']); flags = Path(source_row['flags']['path'])
assert source_row['source_rows'] == 43
assert source_row['omitted_source_classes'] == 28 and source_row['retained_source_classes'] == 15
omit = set()
with flags.open() as f:
    assert next(f) == 'source_index\tomit\n'
    for i,line in enumerate(f):
        sid,flag = map(int,line.split()); assert sid == i and flag in [0,1]
        if flag: omit.add(sid)
assert len(omit) == 28 and i == 42

binding_path = RUNS/'input_build_bindings_verified.json'; binding = read(binding_path); verify(binding)
assert binding['status'] == 'PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
normal_path = INPUTS/'normal_forms_complete_manifest.json'; normal = read(normal_path)
assert normal['status'] == 'PASS_COMPLETE_NO_FIXED_BAND_NORMAL_FORMS'
target = ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
inventory_path = INPUTS/'oriented18_cost_inventory.json'
inventory_row = next(x for x in read(inventory_path)['profiles'] if x['profile'] == [7,4,7])
assert inventory_row['source_catalog']['sha256'] == info(source)['sha256']
for family in inventory_row['band_families']:
    verify(family['normal_form_input'])
    assert str(Path(family['normal_form_input']['path'])) in verified
for p in [source,target,normal_path,inventory_path]:
    assert str(p) in verified, str(p)

manifest_path = ROOT/'monoid/certificates/two_object17_manifest.json'
manifest = read(manifest_path)
oldrow = next(x for x in manifest['complete_pieces'] if x['profile'] == [7,3,7])
assert oldrow['runtime_prefix'] == str(old)
verify(oldrow)
old_prod = read(oldpath('.out')); old_scope = read(oldpath('.scope_verified.json'))
assert old_prod == oldrow['producer'] and old_scope == oldrow['independent_scope']
assert old_prod['status'] == 'COMPLETE' and old_scope['status'] == 'PASS'
assert old_prod['biset_state_orbits'] == 617214 and old_prod['retained'] == 23295
assert read(oldpath('.literal_verified.json')) == oldrow['independent_literal']
assert read(oldpath('.stream_join_verified.json')) == oldrow['independent_exact_linkage']

builds = []
for item in deriv['source_derivations']:
    cpp = Path(item['new_source']['path']); pair = []
    for suffix in ['binary','independent_rebuild']:
        binary = OUT/(cpp.stem+'_'+suffix); assert not binary.exists()
        _, execution = observe(['g++','-O2','-std=c++17',str(cpp),'-lz','-o',str(binary)],cpp.stem+'_'+suffix)
        pair.append({'source':info(cpp),'binary':info(binary),'execution':execution})
    assert pair[0]['binary']['sha256'] == pair[1]['binary']['sha256']
    builds += pair
producer_binary, scope_binary = (Path(builds[i]['binary']['path']) for i in [0,2])
literal_binary = Path('/tmp/check_literal_bisets18_wide')
assert str(literal_binary) in verified
assert verified[str(literal_binary)] == info(literal_binary)
deps = [info(p) for p in [deriv_path,binding_path,normal_path,manifest_path,inventory_path,Path(__file__)]]
old_files = [info(oldpath(s)) for s in ['.out','.scope_verified.json','.literal_verified.json',
    '.stream_join_verified.json','.right_actions.tsv.gz','.left_actions.tsv.gz','.certificates.tsv.gz',
    '.right_scopes.tsv.gz','.left_scopes.tsv.gz']]
path('.prelaunch.json').write_text(json.dumps({'status':'PASS_COMPLETE_GRAPH_SOURCE_CONTROL_PRELAUNCH',
    'builds':builds,'dependencies':deps,'old_closed_files':old_files,
    'verified_inputs':list(verified.values()),'omitted_source_indices':sorted(omit)},indent=2)+'\n')

common = ['7','3','7',str(source),str(INPUTS),str(target),str(stem),str(flags)]
prod_out, prod_execution = observe([str(producer_binary)]+common,'producer')
prod = read(prod_out)
assert prod['status'] == 'COMPLETE' and prod['unexcluded'] == 0
scope_out, scope_execution = observe([str(scope_binary)]+common,'scope')
scope = read(scope_out); assert scope['status'] == 'PASS'
assert scope['analytically_omitted_left_records'] == scope['analytically_omitted_left_scopes'] == 0
assert scope['omitted_reported_raw_weights'] == 0 and scope['analytically_omitted_reasons'] == {}
assert set(scope['row_sign_projective_source_indices']) <= omit
for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
            'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
            'square_zero','positive_H3','analytic_scope_gates']:
    assert prod[key] == scope[key], key
assert prod['analytic_scope_gates']['projective_or_local_graph_source_classes'] == 28
lit_out, lit_execution = observe([str(literal_binary),str(path('.certificates.tsv.gz'))],'literal')
literal = read(lit_out)
link_out, link_execution = observe(['python',str(ROOT/'monoid/code/join_biset18_streaming.py'),
    '--m','7','--n','3','--s','7','--sources',str(source),'--right-actions',str(path('.right_actions.tsv.gz')),
    '--target-catalog',str(target),'--left-actions',str(path('.left_actions.tsv.gz')),
    '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))],'stream_join')
link = read(path('.stream_join_verified.json'))
assert literal['status'] == link['status'] == 'PASS' and literal['unexcluded_records'] == 0
assert prod['retained'] == prod['square_zero']+prod['positive_H3'] == literal['records'] == link['retained_literal_categories_matched']
assert prod['biset_state_orbits'] == link['action_orbits_read']
assert prod['right_action_state_orbits'] == link['right_action_orbits_read']

# Check exact subsequences, including the complete old streams through CRC EOF.
right_ids = {}; right_source = {}; matched_right = 0; old_right_count = 0
with gzip.open(oldpath('.right_actions.tsv.gz'),'rt') as older, gzip.open(path('.right_actions.tsv.gz'),'rt') as newer:
    assert next(older) == next(newer)
    for line in older:
        z = line.rstrip('\n').split('\t'); rid,sid = map(int,z[:2])
        assert rid == old_right_count; old_right_count += 1; right_source[rid] = sid
        if sid in omit: continue
        right_ids[rid] = matched_right; z[0] = str(matched_right)
        assert next(newer) == '\t'.join(z)+'\n', ('right',rid)
        matched_right += 1
    assert next(newer,None) is None
assert old_right_count == old_prod['right_action_state_orbits']
assert matched_right == prod['right_action_state_orbits']
matched_left = matched_cert = old_left_count = old_cert_count = 0
omitted_reasons = collections.Counter(); retained_reasons = collections.Counter()
with gzip.open(oldpath('.left_actions.tsv.gz'),'rt') as older, gzip.open(path('.left_actions.tsv.gz'),'rt') as newer, \
     gzip.open(oldpath('.certificates.tsv.gz'),'rt') as oldcert, gzip.open(path('.certificates.tsv.gz'),'rt') as newcert:
    assert next(older) == next(newer) and next(oldcert) == next(newcert)
    for line in older:
        z = line.rstrip('\n').split('\t'); rid,reason = int(z[0]),int(z[4]); old_left_count += 1
        assert rid in right_source
        certificate = None
        if reason >= 2:
            certificate = next(oldcert); old_cert_count += 1
        if rid not in right_ids:
            assert right_source[rid] in omit; omitted_reasons[reason] += 1; continue
        z[0] = str(right_ids[rid]); assert next(newer) == '\t'.join(z)+'\n', ('left',old_left_count)
        matched_left += 1; retained_reasons[reason] += 1
        if certificate is not None:
            assert next(newcert) == certificate, ('certificate',old_cert_count)
            matched_cert += 1
    assert next(newer,None) is None and next(oldcert,None) is None and next(newcert,None) is None
assert old_left_count == old_prod['biset_state_orbits'] and old_cert_count == old_prod['retained']
assert matched_left == prod['biset_state_orbits'] and matched_cert == prod['retained']
scope_counts = {}
for kind in ['right','left']:
    kept = old_count = 0
    with gzip.open(oldpath('.'+kind+'_scopes.tsv.gz'),'rt') as older, gzip.open(path('.'+kind+'_scopes.tsv.gz'),'rt') as newer:
        assert next(older) == next(newer)
        for line in older:
            z = line.rstrip('\n').split('\t'); old_count += 1
            if kind == 'right':
                if int(z[0]) in omit or int(z[2]) == 0: continue
            else:
                rid = int(z[0])
                if rid not in right_ids: continue
                z[0] = str(right_ids[rid])
            assert next(newer) == '\t'.join(z)+'\n', (kind+' scope',old_count)
            kept += 1
        assert next(newer,None) is None
    scope_counts[kind] = {'old_rows':old_count,'exact_retained_rows':kept}
assert scope_counts['left']['exact_retained_rows'] == prod['left_action_scopes']
assert scope_counts['left']['old_rows'] == old_prod['left_action_scopes']
for record in deps+old_files:
    assert info(Path(record['path'])) == record
result = {'status':'PASS_COMPLETE_R3_GRAPH_SOURCE_CONTROL_AND_EXACT_OLD_SUBSEQUENCES',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[7,3,7],
    'prelaunch':info(path('.prelaunch.json')),'producer':prod,
    'independent_checks':{'scope':scope,'literal':literal,'stream_join':link},
    'executions':{'producer':prod_execution,'scope':scope_execution,'literal':lit_execution,'stream_join':link_execution},
    'source_class_partition':{'all':43,'proved_omitted':28,'finite_retained':15},
    'exact_old_stream_control':{'old_right_records':old_right_count,'matched_right_records':matched_right,
        'old_left_records':old_left_count,'matched_left_records':matched_left,
        'old_certificates':old_cert_count,'matched_certificates':matched_cert,
        'omitted_left_reasons':dict(omitted_reasons),'retained_left_reasons':dict(retained_reasons),
        'scope_rows':scope_counts,'scope_note':'All surviving fields and DFS-node counts agree exactly after only the stated source deletion and right-ID renumbering.'},
    'files':[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],
    'program':info(Path(__file__)),
    'scope_note':'This is a complete controlled rerun of the already excluded17-arrow profile. It adopts no unclosed18-arrow result. The new class omission is justified separately by the bound literal witnesses and proved graph-source theorem.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'producer':prod,'exact_old_stream_control':result['exact_old_stream_control']}),flush=True)
