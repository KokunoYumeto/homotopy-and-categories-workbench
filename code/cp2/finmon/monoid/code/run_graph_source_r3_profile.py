#!/usr/bin/env python3
"""Complete one fresh N3 budget after the checked whole-source graph gate."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,time

ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
BASE=RUNS/'graph_source_r3'
INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
parser=argparse.ArgumentParser()
parser.add_argument('m',type=int);parser.add_argument('s',type=int)
parser.add_argument('--review',type=Path,action='append',required=True)
parser.add_argument('--tag',default='graph')
args=parser.parse_args();M,S=args.m,args.s;profile=[M,3,S]
assert 7<=M<=10 and 5<=S<=8 and M+3+S==18
stem=BASE/f'm{M}_n3_s{S}_{args.tag}'
assert not any(BASE.glob(stem.name+'.*')),'Preserve an existing attempt; use a fresh tag.'
def path(suffix):return Path(str(stem)+suffix)
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
verified={}
def verify(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:
            p=Path(value['path'])
            if str(p) not in verified:verified[str(p)]=info(p)
            assert verified[str(p)]['sha256']==value['sha256'],str(p)
            if 'bytes' in value:assert verified[str(p)]['bytes']==value['bytes'],str(p)
        for v in value.values():verify(v)
    elif isinstance(value,list):
        for v in value:verify(v)
def observe(command,label):
    out,err=path('.'+label+'.stdout'),path('.'+label+'.stderr')
    assert not out.exists() and not err.exists();start=time.monotonic()
    with out.open('w') as f,err.open('w') as g:
        process=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
        while True:
            done,status,usage=os.wait4(process.pid,os.WNOHANG)
            if done:
                code=os.waitstatus_to_exitcode(status);process.returncode=code;break
            time.sleep(.2)
    result={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
            'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,
            'system_cpu_seconds':usage.ru_stime,'stdout':info(out),'stderr':info(err)}
    path('.'+label+'.exit.json').write_text(json.dumps(result,indent=2)+'\n')
    assert code==0,result
    print(json.dumps({'profile':profile,'stage':label,'observed_exit_code':code,'seconds':result['wall_seconds']}),flush=True)
    return out,result

deriv_path=BASE/'inputs_and_engine_derivations.json';deriv=read(deriv_path);verify(deriv)
assert deriv['status']=='PASS_EXACT_GRAPH_SOURCE_FLAGS_AND_FIVE_EDIT_R3_ENGINE_DERIVATIONS'
source_row=next(x for x in deriv['orders'] if x['order']==M)
source=Path(source_row['source']['path']);flags=Path(source_row['flags']['path'])
target=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
inventory_path=INPUTS/'oriented18_cost_inventory.json';inventory=read(inventory_path)
budget=next(x for x in inventory['profiles'] if x['profile']==profile)
assert budget['engine']=='oriented_band_S_at_most8'
assert budget['source_catalog']['sha256']==info(source)['sha256']
assert budget['band_sources']==source_row['source_rows']
assert budget['required_opposite_monoids']==1
assert source_row['source_rows']==source_row['omitted_source_classes']+source_row['retained_source_classes']
binding_path=RUNS/'input_build_bindings_verified.json';binding=read(binding_path);verify(binding)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
for p in [source,target,inventory_path,INPUTS/'normal_forms_complete_manifest.json']:
    assert str(p) in verified and verified[str(p)]==info(p),str(p)
for family in budget['band_families']:
    verify(family['normal_form_input'])
    assert family['states']==S if 'states' in family else True

control_path=BASE/'control_m7_n3_s7.complete_verified.json';control=read(control_path);verify(control)
assert control['status']=='PASS_COMPLETE_R3_GRAPH_SOURCE_CONTROL_AND_EXACT_OLD_SUBSEQUENCES'
assert control['source_class_partition']=={'all':43,'proved_omitted':28,'finite_retained':15}
assert all(x['observed_exit_code']==0 for x in control['executions'].values())
control_pre=read(Path(control['prelaunch']['path']));verify(control_pre)
assert all(b['execution']['observed_exit_code']==0 for b in control_pre['builds'])
assert control_pre['builds'][0]['binary']['sha256']==control_pre['builds'][1]['binary']['sha256']
producer=Path(control_pre['builds'][0]['binary']['path'])
assert control['executions']['producer']['command'][0]==str(producer)
compact_path=BASE/'compact_maps/control.complete_verified.json';compact=read(compact_path);verify(compact)
assert compact['status']=='PASS_COMPACT_R3_MAPS_ALL_COUNTS_AND_DFS_EXACT'
assert compact['execution']['observed_exit_code']==0 and compact['all_old_source_stderr_bytes_identical']
assert all(b['execution']['observed_exit_code']==0 for b in compact['builds'])
assert compact['builds'][0]['binary']['sha256']==compact['builds'][1]['binary']['sha256']
scope_binary=Path(compact['builds'][0]['binary']['path'])
assert compact['execution']['command'][0]==str(scope_binary)
neg_path=BASE/'negative_controls/complete_verified.json';negative=read(neg_path);verify(negative)
assert negative['status']=='PASS_SIX_GRAPH_SOURCE_NEGATIVE_CONTROLS'
assert len(negative['cases'])==6 and all(x['observed_exit_code']!=0 for x in negative['cases'])
assert negative['binary']['sha256']==control_pre['builds'][2]['binary']['sha256']

# Source audits are bound explicitly, separately from executed numerical controls.
reviewed={}
def collect(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:reviewed[value['path']]=value['sha256']
        for v in value.values():collect(v)
    elif isinstance(value,list):
        for v in value:collect(v)
for p in args.review:
    review=read(p);assert str(review['status']).startswith('PASS');verify(review);collect(review)
required_source_refs=[control_pre['builds'][0]['source'],control_pre['builds'][2]['source'],compact['builds'][0]['source']]
for ref in required_source_refs:
    assert reviewed.get(ref['path'])==ref['sha256'],('source review binding missing',ref['path'])

literal_binary=Path('/tmp/check_literal_bisets18_wide')
assert str(literal_binary) in verified and verified[str(literal_binary)]==info(literal_binary)
linker=ROOT/'monoid/code/join_biset18_streaming.py'
assert str(linker) in verified and verified[str(linker)]==info(linker)
dependencies=[info(p) for p in [deriv_path,binding_path,control_path,compact_path,neg_path,inventory_path,Path(__file__)]+args.review]
pre={'status':'PASS_REVIEWED_CONTROLLED_GRAPH_SOURCE_PROFILE_PRELAUNCH','profile':profile,
     'source_class_partition':source_row,'budget':budget,'controlled_producer':info(producer),
     'controlled_scope':info(scope_binary),'dependencies':dependencies,'verified_bindings':list(verified.values()),
     'scope_note':'Full positive band-source catalog. Only literal-witness source classes are omitted for the unique right-zero-three opposite corner. Nontrivial-local-group sources remain a separate required piece.'}
path('.prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')

common=[str(M),'3',str(S),str(source),str(INPUTS),str(target),str(stem),str(flags)]
out,prod_execution=observe([str(producer)]+common,'producer');prod=read(out)
assert prod['status']=='COMPLETE' and prod['profile']==profile and prod['unexcluded']==0
assert prod['source_monoids']==source_row['source_rows']
assert prod['all_target_monoids']==7 and prod['nonprojective_targets_including_P5']==1
assert prod['analytic_scope_gates']['projective_or_local_graph_source_classes']==source_row['omitted_source_classes']
out,scope_execution=observe([str(scope_binary)]+common,'scope');scope=read(out)
assert scope['status']=='PASS'
assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==scope['omitted_reported_raw_weights']==0
assert scope['analytically_omitted_reasons']=={}
for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
            'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
            'square_zero','positive_H3','analytic_scope_gates']:
    assert prod[key]==scope[key],key
out,literal_execution=observe([str(literal_binary),str(path('.certificates.tsv.gz'))],'literal');literal=read(out)
_,link_execution=observe(['python',str(linker),'--m',str(M),'--n','3','--s',str(S),
    '--sources',str(source),'--right-actions',str(path('.right_actions.tsv.gz')),'--target-catalog',str(target),
    '--left-actions',str(path('.left_actions.tsv.gz')),'--certificates',str(path('.certificates.tsv.gz')),
    '--out',str(path('.stream_join_verified.json'))],'stream_join');link=read(path('.stream_join_verified.json'))
assert literal['status']==link['status']=='PASS' and literal['unexcluded_records']==0
assert prod['retained']==prod['square_zero']+prod['positive_H3']==literal['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==sum(prod[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['biset_state_orbits']==link['action_orbits_read']==scope['full_left_stream_records']
assert prod['right_action_state_orbits']==link['right_action_orbits_read']
for key in ['square_zero','positive_H3']:assert prod[key]==literal[key]
for item in dependencies+pre['verified_bindings']:
    assert info(Path(item['path']))==item
result={'status':'PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_GRAPH_SOURCE_PARTITION',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':profile,
        'source_class_partition':{'all':source_row['source_rows'],'proved_omitted':source_row['omitted_source_classes'],
                                  'finite_retained':source_row['retained_source_classes']},
        'producer':prod,'independent_checks':{'scope':scope,'literal':literal,'stream_join':link},
        'executions':{'producer':prod_execution,'scope':scope_execution,'literal':literal_execution,'stream_join':link_execution},
        'prelaunch':info(path('.prelaunch_verified.json')),
        'files':[info(p) for p in sorted(BASE.glob(stem.name+'.*')) if p.is_file()],
        'separate_C2_source_classes_still_required_for_profile':budget['separate_C2_sources'],
        'program':info(Path(__file__)),
        'scope_note':'This is the complete jointly oriented band-source piece, using the checked sufficient source-algebra gate for the unique right-zero-three target. A whole budget additionally requires every separately listed C2 source piece. Earlier interrupted/unfiltered streams are not premises.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profile':profile,'partition':result['source_class_partition'],'producer':prod}),flush=True)
