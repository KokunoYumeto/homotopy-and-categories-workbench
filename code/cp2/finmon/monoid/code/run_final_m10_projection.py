#!/usr/bin/env python3
"""Run the exact44-source S4 control or, after review, the final S5 scope.

Only the source-count/profile guard differs from the reviewed engines.  All
input bytes, the complete proof complement, builds, controls and reviews are
bound before any child starts.  A fresh prefix preserves every older attempt.
The C2 minimal-group pieces remain a separate whole-budget join.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,time

ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
BASE=RUNS/'final_m10_projection'
INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
ap=argparse.ArgumentParser()
ap.add_argument('states',type=int,choices=[4,5])
ap.add_argument('--tag',required=True)
ap.add_argument('--control',type=Path)
ap.add_argument('--review',type=Path,action='append',default=[])
args=ap.parse_args();S=args.states;profile=[10,3,S]
assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
stem=BASE/f'm10_n3_s{S}_{args.tag}'
assert not any(BASE.glob(stem.name+'.*')),'Use a fresh tag; preserve all earlier attempts.'
def path(suffix):return Path(str(stem)+suffix)
def read(p):return json.loads(p.read_text())
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def resolve(value):
    p=Path(value)
    return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
verified={}
def verify(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:
            p=resolve(value['path'])
            if str(p) not in verified:verified[str(p)]=info(p)
            actual=verified[str(p)]
            assert actual['sha256']==value['sha256'],str(p)
            if 'bytes' in value:assert actual['bytes']==value['bytes'],str(p)
        for v in value.values():verify(v)
    elif isinstance(value,list):
        for v in value:verify(v)
def observe(command,label):
    out,err=path('.'+label+'.stdout'),path('.'+label+'.stderr')
    assert not out.exists() and not err.exists();start=time.monotonic()
    with out.open('w') as f,err.open('w') as g:
        proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
        while True:
            done,status,usage=os.wait4(proc.pid,os.WNOHANG)
            if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
            time.sleep(.2)
    result={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
            'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,
            'system_cpu_seconds':usage.ru_stime,'stdout':info(out),'stderr':info(err)}
    path('.'+label+'.exit.json').write_text(json.dumps(result,indent=2)+'\n')
    assert code==0,result
    print(json.dumps({'profile':profile,'stage':label,'observed_exit_code':code,
                      'seconds':result['wall_seconds']}),flush=True)
    return out,result

projection_path=ROOT/'monoid/certificates/final_m10_projection_verified.json'
projection=read(projection_path);verify(projection)
assert projection['status']=='PASS_EXACT_FORTY_FOUR_SOURCE_PROJECTION_AND_COMPLETE_PROOF_COMPLEMENT'
assert projection['full_source_classes']==157131 and projection['finite_source_count']==44
assert sum(projection['full_source_partition_counts'].values())==157131
assert len(set(projection['finite_original_source_indices']))==44
assert projection['full_source_partition_counts']['finite_projected_scope']==44
source=Path(projection['projection']['path']);flags=Path(projection['zero_proof_flags']['path'])
target=Path(projection['complete_target_catalog']['path'])
source_lines=source.read_text().splitlines()
assert len(source_lines)==44 and len(projection['local_to_full'])==44
for i,(line,row) in enumerate(zip(source_lines,projection['local_to_full'])):
    z=line.split('\t')
    assert len(z)==8 and list(map(int,z[:4]))==[i,10,3,2]
    assert row['local_index']==i and row['full_catalog_index']==projection['finite_original_source_indices'][i]
    assert row['projected_line_sha256']==hashlib.sha256((line+'\n').encode()).hexdigest()
assert flags.read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(44))
band=INPUTS/f'band_r3_c2_s{S}.tsv'
assert info(band) in projection['normal_form_inputs']
binding_path=Path(projection['filtered_input_binding']['path']);binding=read(binding_path);verify(binding)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
for p in [source,flags,target,band,Path(projection['normal_forms_manifest']['path'])]:
    assert verified[str(p)]==info(p)

deriv_path=BASE/'engine_derivations.json';deriv=read(deriv_path);verify(deriv)
assert len(deriv['source_derivations'])==2
for item in deriv['source_derivations']:
    text=Path(item['parent']['path']).read_text()
    assert len(item['replacements'])==1
    for edit in item['replacements']:
        assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
    assert text.encode()==Path(item['new_source']['path']).read_bytes()
build_path=BASE/'builds_verified.json';build=read(build_path);verify(build)
assert build['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_FINAL44_ENGINE_BUILDS'
assert build['derivation']==info(deriv_path)
assert len(build['builds'])==4
for i,b in enumerate(build['builds']):
    assert b['execution']['observed_exit_code']==0
    assert b['source']==deriv['source_derivations'][i//2]['new_source']
    assert read(Path(b['exit_record']['path']))==b['execution']
for i in [0,2]:assert build['builds'][i]['binary']['sha256']==build['builds'][i+1]['binary']['sha256']
producer=Path(build['builds'][0]['binary']['path'])
scope_binary=Path(build['builds'][2]['binary']['path'])
literal=Path('/tmp/check_literal_bisets18_wide');linker=ROOT/'monoid/code/join_biset18_streaming.py'
for p in [literal,linker]:assert verified[str(p)]==info(p)

root_projection_path=ROOT/'outputs/final44_projection_root_review.json'
root_projection=read(root_projection_path);verify(root_projection)
assert root_projection['status']=='PASS_ROOT_EXACT_FINAL44_SOURCE_PROJECTION_AND_GUARD_ONLY_DERIVATIONS'
assert root_projection['producer_projection']==info(projection_path)
assert root_projection['engine_derivation']==info(deriv_path)
assert root_projection['finite_full_indices']==projection['finite_original_source_indices']
assert root_projection['partition']==projection['full_source_partition_counts']
parent_control_paths=[RUNS/'refined_small_corners'/f'control_m{m}_n{n}_s{s}.complete_verified.json'
                      for m,n,s in [[7,3,7],[9,4,4]]]
for p,expected in zip(parent_control_paths,[[7,3,7],[9,4,4]]):
    control=read(p);verify(control)
    assert control['status']=='PASS_REFINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'
    assert control['profile']==expected and control['producer']['unexcluded']==0
    assert all(e['observed_exit_code']==0 for e in control['executions'].values())
parent_review_path=ROOT/'outputs/refined_controls_runner_root_review.json'
parent_review=read(parent_review_path);verify(parent_review)
assert parent_review['status'].startswith('PASS')
reviewed={}
def collect(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:reviewed[str(resolve(value['path']))]=value['sha256']
        for v in value.values():collect(v)
    elif isinstance(value,list):
        for v in value:collect(v)
for p in args.review:
    review=read(p);assert review['status'].startswith('PASS');verify(review);collect(review)
dependencies=[info(p) for p in [projection_path,binding_path,deriv_path,build_path,root_projection_path,
                              parent_review_path,Path(__file__)]+parent_control_paths+args.review]
if S==5:
    assert args.control and args.review,'S5 requires the closed S4 control and a source-bound root review.'
    assert any(resolve(str(p)).is_relative_to(ROOT/'outputs') for p in args.review)
    control=read(args.control);verify(control)
    assert control['status']=='PASS_FINAL44_S4_CONTROL' and control['profile']==[10,3,4]
    assert control['program']==info(Path(__file__)) and control['projection']==info(projection_path)
    assert control['builds']==info(build_path)
    assert all(e['observed_exit_code']==0 for e in control['executions'].values())
    assert control['producer']['unexcluded']==0
    for p in [Path(__file__),projection_path,build_path,args.control]:
        assert reviewed.get(str(p))==info(p)['sha256'],('exact source/control review missing',str(p))
    dependencies.append(info(args.control))
else:assert args.control is None
pre={'status':'PASS_FINAL44_EXACT_INPUT_BUILD_AND_REVIEW_PRELAUNCH','profile':profile,
     'program':info(Path(__file__)),'projection':info(projection_path),'builds':info(build_path),
     'full_source_partition_counts':projection['full_source_partition_counts'],
     'local_to_full':projection['local_to_full'],'inputs':[info(p) for p in [source,flags,target,band]],
     'dependencies':dependencies,'verified_bindings':list(verified.values()),
     'scope':'Every44 projected source is enumerated. The one-guard derivatives retain every parent action, orbit, DFS, retract and bar predicate. S4 is a control; S5 is the finite remainder of the18-arrow band-source scope.'}
path('.prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')
common=['10','3',str(S),str(source),str(INPUTS),str(target),str(stem),str(flags)]
executions={}
out,executions['producer']=observe([str(producer)]+common,'producer');prod=read(out)
assert prod['status']=='COMPLETE' and prod['profile']==profile and prod['unexcluded']==0
assert prod['source_monoids']==44 and prod['all_target_monoids']==7 and prod['nonprojective_targets_including_P5']==1
assert not any(v for k,v in prod['analytic_scope_gates'].items() if 'whole_source' in k)
out,executions['scope']=observe([str(scope_binary)]+common,'scope');scope=read(out)
assert scope['status']=='PASS'
assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==scope['omitted_reported_raw_weights']==0
assert scope['analytically_omitted_reasons']=={}
for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
            'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
            'square_zero','positive_H3','analytic_scope_gates']:
    assert prod[key]==scope[key],key
out,executions['literal']=observe([str(literal),str(path('.certificates.tsv.gz'))],'literal');lit=read(out)
_,executions['stream_join']=observe(['python',str(linker),'--m','10','--n','3','--s',str(S),
    '--sources',str(source),'--right-actions',str(path('.right_actions.tsv.gz')),
    '--target-catalog',str(target),'--left-actions',str(path('.left_actions.tsv.gz')),
    '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))],'stream_join')
link=read(path('.stream_join_verified.json'))
assert lit['status']==link['status']=='PASS' and lit['unexcluded_records']==0
assert prod['retained']==prod['square_zero']+prod['positive_H3']==lit['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==sum(prod[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['biset_state_orbits']==link['action_orbits_read']==scope['full_left_stream_records']
assert prod['right_action_state_orbits']==link['right_action_orbits_read']
for key in ['square_zero','positive_H3']:assert prod[key]==lit[key]
assert path('.potentials.tsv').stat().st_size==0
for ref in dependencies+pre['verified_bindings']:assert info(Path(ref['path']))==ref
result={'status':'PASS_FINAL44_S4_CONTROL' if S==4 else 'PASS_FINAL44_S5_FINITE_SCOPE',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':profile,
        'program':info(Path(__file__)),'projection':info(projection_path),'builds':info(build_path),
        'producer':prod,'independent_checks':{'scope':scope,'literal':lit,'stream_join':link},
        'executions':executions,'prelaunch':info(path('.prelaunch_verified.json')),
        'files':[info(p) for p in sorted(BASE.glob(stem.name+'.*')) if p.is_file()],
        'scope':'Complete literal action scope on all44 projected sources; the exact full band-source complement is bound separately in projection. Whole10/3/5 additionally requires all14 nontrivial-minimal-group source pieces.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profile':profile,'producer':prod,
                  'receipt':info(path('.complete_verified.json'))}),flush=True)
