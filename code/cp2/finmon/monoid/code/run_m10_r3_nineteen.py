#!/usr/bin/env python3
"""Fresh55-source S5 control and reviewed S6 frontier, preserving all old runs."""
from pathlib import Path
import argparse,datetime,gzip,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/m10_r3_v2')
P9=BASE.parent/'p9_r3';INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
ap=argparse.ArgumentParser();ap.add_argument('states',type=int,choices=[5,6]);ap.add_argument('--tag',required=True)
ap.add_argument('--control',type=Path);ap.add_argument('--review',type=Path,action='append',default=[])
args=ap.parse_args();S=args.states;profile=[10,3,S]
assert args.tag and all(c.isalnum()or c in '_-'for c in args.tag)
stem=BASE/f'm10_n3_s{S}_{args.tag}';assert not any(BASE.glob(stem.name+'.*')),'Use a fresh immutable attempt.'
def path(suffix):return Path(str(stem)+suffix)
def read(p):return json.loads(Path(p).read_text())
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def resolve(s):
    p=Path(s)
    return p if p.is_absolute()else(ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
verified={}
def verify(x):
    if isinstance(x,dict):
        if 'path'in x and'sha256'in x:
            p=resolve(x['path']);key=str(p)
            if key not in verified:verified[key]=info(p)
            assert verified[key]['sha256']==x['sha256'],key
            if 'bytes'in x:assert verified[key]['bytes']==x['bytes'],key
        for v in x.values():verify(v)
    elif isinstance(x,list):
        for v in x:verify(v)
def observe(command,label):
    stdout,stderr=path('.'+label+'.stdout'),path('.'+label+'.stderr')
    assert not stdout.exists()and not stderr.exists();start=time.monotonic()
    with stdout.open('w')as f,stderr.open('w')as g:
        proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
        while True:
            done,status,usage=os.wait4(proc.pid,os.WNOHANG)
            if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
            time.sleep(.2)
    result={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
            'max_rss_kib_wait4':usage.ru_maxrss,'stdout':info(stdout),'stderr':info(stderr)}
    path('.'+label+'.exit.json').write_text(json.dumps(result,indent=2)+'\n')
    assert code==0,result
    print(json.dumps({'profile':profile,'stage':label,'observed_exit_code':code,'seconds':result['wall_seconds']}),flush=True)
    return stdout,result
projection_path=BASE/'projection_and_derivations_verified.json';projection=read(projection_path);verify(projection)
assert projection['status']=='PASS_EXACT_FIFTY_FIVE_SOURCE_NINETEEN_PROJECTION_AND_GUARD_DERIVATIONS'
assert projection['full_source_classes']==157131 and projection['finite_source_classes']==55
assert sum(projection['source_class_partition'].values())==157131
assert len(projection['retained_old_finite_indices'])==44 and len(projection['reopened_old_state_limited_indices'])==11
assert projection['finite_original_source_indices']==sorted(projection['retained_old_finite_indices']+projection['reopened_old_state_limited_indices'])
source=Path(projection['source_projection']['path']);flags=Path(projection['zero_proof_flags']['path'])
target=Path(projection['complete_target_catalog']['path'])
full_lines=Path(projection['full_source_catalog']['path']).read_text().splitlines()
source_lines=source.read_text().splitlines();assert len(source_lines)==55
for i,(line,row)in enumerate(zip(source_lines,projection['local_to_full'])):
    z=line.split('\t');original=projection['finite_original_source_indices'][i]
    assert int(z[0])==i==row['local_index']and row['full_source_index']==original
    assert z[1:]==full_lines[original].split('\t')[1:]
    assert row['projected_line_sha256']==hashlib.sha256((line+'\n').encode()).hexdigest()
assert flags.read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(55))
for item in projection['source_derivations']:
    text=Path(item['parent']['path']).read_text();assert len(item['replacements'])==1
    for edit in item['replacements']:assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
    assert text==Path(item['new_source']['path']).read_text()
normal_path=Path(projection['normal_forms_manifest']['path']);normal=read(normal_path)
assert normal['status']=='PASS_COMPLETE_NO_FIXED_BAND_NORMAL_FORMS'
selected_inputs=[]
for r,c in [(3,2),(2,4)]:
    rec=next(x for x in projection['normal_form_inputs']if(x['rows'],x['columns'],x['states'])==(r,c,S))
    family=next(x for x in normal['families']if(x['rows'],x['columns'],x['states'])==(r,c,S))
    full_family=read(rec['family_receipt']['path'])
    assert {k:full_family[k]for k in family}==family
    band=INPUTS/f'band_r{r}_c{c}_s{S}.tsv';assert rec['input']==info(band)
    assert family['tsv_sha256']==rec['input']['sha256']
    assert len(band.read_text().splitlines())==family['normal_forms']==rec['normal_forms']
    selected_inputs.append(info(band))
dimension=next(x for x in projection['dimension_controls']if x['states']==S)
assert dimension['arrows']==sum(profile)and dimension['normalized_pairs']==85+11*S
assert dimension['normalized_triples']==737+103*S
assert dimension['normalized_pairs']<=256 and dimension['normalized_triples']<=2048 and sum(profile)<32
build_path=BASE/'builds_verified.json';build=read(build_path);verify(build)
assert build['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_M10_NINETEEN_BUILDS'
assert build['derivations']==info(projection_path)and len(build['builds'])==4
for i,b in enumerate(build['builds']):
    assert b['source']==projection['source_derivations'][i//2]['new_source']
    assert b['execution']['observed_exit_code']==0 and read(b['exit_record']['path'])==b['execution']
for i in [0,2]:assert build['builds'][i]['binary']['sha256']==build['builds'][i+1]['binary']['sha256']
producer,scope_binary=[Path(build['builds'][i]['binary']['path'])for i in [0,2]]
p9build_path=P9/'builds_verified.json';p9build=read(p9build_path);verify(p9build)
assert p9build['status']=='PASS_SIX_OBSERVED_REPRODUCIBLE_P9_NINETEEN_BUILDS'
literal=Path(p9build['builds'][4]['binary']['path'])
assert p9build['builds'][4]['source']==info(ROOT/'monoid/code/check_literal_bisets19_p9.cpp')
assert p9build['builds'][4]['execution']['observed_exit_code']==0
assert p9build['builds'][4]['binary']['sha256']==p9build['builds'][5]['binary']['sha256']
linker=ROOT/'monoid/code/join_biset19_p9_streaming.py'
p9deriv=read(p9build['derivations']['path']);verify(p9deriv)
assert p9deriv['source_derivations'][-1]['new_source']==info(linker)
assert build['included_cup_header']==p9build['included_cup_header']
parent_review=ROOT/'outputs/p9_r3_s7_execution_root_review.json'
z=read(parent_review);assert z['status'].startswith('PASS');verify(z)
old44_path=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/final_m10_projection/m10_n3_s5_final_scope.complete_verified.json')
old44=read(old44_path);verify(old44)
assert old44['status']=='PASS_FINAL44_S5_FINITE_SCOPE'and old44['profile']==[10,3,5]
assert all(x['observed_exit_code']==0 for x in old44['executions'].values())
old44_projection=read(old44['projection']['path'])
assert projection['retained_old_finite_indices']==old44_projection['finite_original_source_indices']
assert source_lines[:44]==Path(old44_projection['projection']['path']).read_text().splitlines()
dependencies=[info(p)for p in [projection_path,build_path,normal_path,p9build_path,parent_review,old44_path,Path(__file__)]]
reviewed={}
def collect(x):
    if isinstance(x,dict):
        if 'path'in x and'sha256'in x:reviewed[str(resolve(x['path']))]=x['sha256']
        for v in x.values():collect(v)
    elif isinstance(x,list):
        for v in x:collect(v)
for p in args.review:
    z=read(p);assert z['status'].startswith('PASS');verify(z);collect(z);dependencies.append(info(p))
if S==6:
    assert args.control and args.review and any(resolve(str(p)).is_relative_to(ROOT/'outputs')for p in args.review)
    control=read(args.control);verify(control)
    assert control['status']=='PASS_M10_R3_FIFTY_FIVE_S5_CONTROL'and control['profile']==[10,3,5]
    assert control['program']==info(Path(__file__))and control['projection']==info(projection_path)
    assert control['builds']==info(build_path)and control['old44_exact_control']['status']=='PASS_EXACT_OLD44_STREAM_PREFIX'
    assert all(e['observed_exit_code']==0 for e in control['executions'].values())
    for p in [Path(__file__),projection_path,build_path,args.control]:
        assert reviewed.get(str(p))==info(p)['sha256'],('exact source/control review missing',str(p))
    dependencies.append(info(args.control))
else:assert args.control is None
pre={'status':'PASS_M10_R3_FIFTY_FIVE_EXACT_PRELAUNCH','profile':profile,
     'program':info(Path(__file__)),'projection':info(projection_path),'builds':info(build_path),
     'inputs':[info(source),info(flags),info(target)]+selected_inputs,'dimension_controls':dimension,
     'dependencies':dependencies,'verified_bindings':list(verified.values()),
     'scope':'All55 projected sources. S5 replays every former44 source exactly and adds11 previously analytic sources; S6 is a fresh19-arrow finite remainder. No old finite control is reused as an S6 exclusion.'}
path('.prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')
common=['10','3',str(S),str(source),str(INPUTS),str(target),str(stem),str(flags)]
executions={}
out,executions['producer']=observe([str(producer)]+common,'producer');prod=read(out)
assert prod['status']=='COMPLETE'and prod['profile']==profile and prod['source_monoids']==55
assert prod['all_target_monoids']==7 and prod['nonprojective_targets_including_P5']==1
assert not any(v for k,v in prod['analytic_scope_gates'].items()if'whole_source'in k)
if prod['unexcluded']:
    candidate={'status':'CLOSED_PRODUCER_WITH_UNEXCLUDED_CANDIDATES_NOT_AN_EXCLUSION','profile':profile,
               'producer':prod,'executions':executions,'prelaunch':info(path('.prelaunch_verified.json')),
               'potentials':info(path('.potentials.tsv'))}
    path('.candidate_frontier.json').write_text(json.dumps(candidate,indent=2)+'\n')
    print(json.dumps(candidate),flush=True);raise SystemExit(3)
out,executions['scope']=observe([str(scope_binary)]+common,'scope');scope=read(out)
assert scope['status']=='PASS'and scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==0
assert scope['analytically_omitted_reasons']=={}
for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
            'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
            'square_zero','positive_H3','analytic_scope_gates']:assert prod[key]==scope[key],key
out,executions['literal']=observe([str(literal),str(path('.certificates.tsv.gz'))],'literal');lit=read(out)
_,executions['stream_join']=observe(['python',str(linker),'--m','10','--n','3','--s',str(S),
    '--sources',str(source),'--right-actions',str(path('.right_actions.tsv.gz')),
    '--target-catalog',str(target),'--left-actions',str(path('.left_actions.tsv.gz')),
    '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))],'stream_join')
link=read(path('.stream_join_verified.json'))
assert lit['status']==link['status']=='PASS'and lit['unexcluded_records']==0
assert prod['retained']==prod['square_zero']+prod['positive_H3']==lit['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==sum(prod[k]for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['biset_state_orbits']==scope['full_left_stream_records']==link['action_orbits_read']
assert prod['right_action_state_orbits']==link['right_action_orbits_read']
for key in ['square_zero','positive_H3']:assert prod[key]==lit[key]
assert path('.potentials.tsv').stat().st_size==0
old_control=None
if S==5:
    old_prefix=Path(old44['executions']['producer']['command'][-2])
    controls=[]
    for suffix in ['.right_actions.tsv.gz','.left_actions.tsv.gz','.certificates.tsv.gz',
                   '.right_scopes.tsv.gz','.left_scopes.tsv.gz']:
        oldfile=Path(str(old_prefix)+suffix);newfile=path(suffix);count=0;digest=hashlib.sha256()
        with gzip.open(oldfile,'rb')as oldstream,gzip.open(newfile,'rb')as newstream:
            for line in oldstream:assert next(newstream)==line;digest.update(line);count+=1
            for line in newstream:pass
        controls.append({'old_input':info(oldfile),'new_input':info(newfile),
                         'exact_old_prefix_lines':count,'old_uncompressed_sha256':digest.hexdigest()})
    old_control={'status':'PASS_EXACT_OLD44_STREAM_PREFIX','old_control':info(old44_path),'streams':controls,
                 'scope':'All five old44 decompressed streams, including both DFS/scope logs, equal the initial55-run prefix. Every new suffix belongs only to the11 appended source rows and is independently checked by the full scope/literal/link stages.'}
for ref in dependencies+pre['verified_bindings']:assert info(ref['path'])==ref
result={'status':'PASS_M10_R3_FIFTY_FIVE_S5_CONTROL'if S==5 else'PASS_M10_R3_FIFTY_FIVE_S6_FINITE_SCOPE',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':profile,
        'program':info(Path(__file__)),'projection':info(projection_path),'builds':info(build_path),
        'producer':prod,'independent_checks':{'scope':scope,'literal':lit,'stream_join':link},
        'old44_exact_control':old_control,'executions':executions,'prelaunch':info(path('.prelaunch_verified.json')),
        'files':[info(p)for p in sorted(BASE.glob(stem.name+'.*'))if p.is_file()],
        'scope':'Exactly55 projected source classes; complete full-source algebraic complement and nontrivial-group comparison require their separate whole-budget join.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profile':profile,'producer':prod,
                  'receipt':info(path('.complete_verified.json'))}),flush=True)
