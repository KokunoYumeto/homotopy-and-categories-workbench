#!/usr/bin/env python3
"""Closed S6 control and separately reviewed S7 frontier for pure P9/R3.

No input, source, binary, or older attempt is modified. A surviving mod-two
candidate is reported separately; it is never a completed exclusion receipt.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,time

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3')
INPUTS=BASE/'inputs'
ap=argparse.ArgumentParser();ap.add_argument('states',type=int,choices=[6,7])
ap.add_argument('--tag',required=True);ap.add_argument('--control',type=Path)
ap.add_argument('--review',type=Path,action='append',default=[])
args=ap.parse_args();S=args.states;profile=[9,3,S]
assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
stem=BASE/f'm9_n3_s{S}_{args.tag}'
assert not any(BASE.glob(stem.name+'.*')),'Preserve all prior attempts; choose a fresh tag.'
def path(suffix):return Path(str(stem)+suffix)
def read(p):return json.loads(p.read_text())
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def resolve(s):
    p=Path(s)
    return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
verified={}
def verify(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x:
            p=resolve(x['path']);key=str(p)
            if key not in verified:verified[key]=info(p)
            assert verified[key]['sha256']==x['sha256'],key
            if 'bytes' in x:assert verified[key]['bytes']==x['bytes'],key
        for v in x.values():verify(v)
    elif isinstance(x,list):
        for v in x:verify(v)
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

deriv_path=BASE/'derivations_and_projection.json';deriv=read(deriv_path);verify(deriv)
assert deriv['status']=='PASS_EXACT_P9_R3_NINETEEN_GUARDS_AND_SOURCE_PROJECTION'
assert deriv['full_source_index']==8042 and len(deriv['source_derivations'])==6
for item in deriv['source_derivations']:
    text=Path(item['parent']['path']).read_text()
    for edit in item['replacements']:
        assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
    assert text.encode()==Path(item['new_source']['path']).read_bytes()
source=Path(deriv['source_projection']['path']);flags=Path(deriv['proof_flags']['path'])
target=Path(deriv['complete_target_catalog']['path'])
full=Path(deriv['full_source_catalog']['path']).read_text().splitlines()[8042].split('\t')
line=source.read_text().strip().split('\t')
assert len(line)==8 and list(map(int,line[:4]))==[0,9,2,4]
assert line[1:]==full[1:] and int(full[0])==8042
assert flags.read_text()=='source_index\tproof_mask\n0\t0\n'
table=[[ord(c)-48 for c in line[4][9*i:9*i+9]]for i in range(9)]
assert table==deriv['literal_table']
assert all(table[0][a]==table[a][0]==a for a in range(9))
assert all(table[1+4*i+j][1+4*k+l]==1+4*i+l
           for i in range(2)for j in range(4)for k in range(2)for l in range(4))

normal_path=BASE/'normal_forms_independent_verified.json';normal=read(normal_path);verify(normal)
assert normal['status']=='PASS_INDEPENDENT_COMPLETE_P9_RIGHT_ACT_NORMAL_FORMS'
assert normal['derivations']==info(deriv_path)
assert [r['normal_forms']for r in normal['rows']]==[546,1737]
row=next(r for r in normal['rows'] if r['states']==S)
band=INPUTS/f'band_r2_c4_s{S}.tsv';assert row['input']==info(band)
assert normal['total_literal_action_equations']==987840

build_path=BASE/'builds_verified.json';build=read(build_path);verify(build)
assert build['status']=='PASS_SIX_OBSERVED_REPRODUCIBLE_P9_NINETEEN_BUILDS'
assert build['derivations']==info(deriv_path) and len(build['builds'])==6
expected=['p9_r3_nineteen_bisets.cpp','p9_r3_nineteen_scope_check.cpp','check_literal_bisets19_p9.cpp']
for i,b in enumerate(build['builds']):
    assert b['execution']['observed_exit_code']==0
    assert b['source']==info(ROOT/'monoid/code'/expected[i//2])
    assert read(Path(b['exit_record']['path']))==b['execution']
for i in [0,2,4]:assert build['builds'][i]['binary']['sha256']==build['builds'][i+1]['binary']['sha256']
producer,scope_binary,literal=[Path(build['builds'][i]['binary']['path'])for i in [0,2,4]]
linker=ROOT/'monoid/code/join_biset19_p9_streaming.py'
assert deriv['source_derivations'][-1]['new_source']==info(linker)
assert build['included_cup_header']==info(ROOT/'monoid/code/cup19_p9_producer.hpp')
dimension=next(d for d in deriv['dimension_controls'] if d['states']==S)
assert dimension['arrows']==sum(profile) and dimension['normalized_pairs']==68+10*S
assert dimension['normalized_triples']==520+84*S
assert dimension['normalized_pairs']<=256 and dimension['normalized_triples']<=2048 and sum(profile)<32

proofs=[ROOT/'converse/scope18/two_row_band_row_independent.tex',
        ROOT/'monoid/sections_two_object18_orientation.tex',
        ROOT/'sections/cut_retracts.tex',
        ROOT/'outputs/global_eighteen_complete_root_review.json',
        ROOT/'outputs/seven_all_states_root_review.json',
        ROOT/'outputs/final44_s5_execution_root_review.json']
assert all(p.is_file()for p in proofs)
for p in proofs:
    if p.suffix=='.json':assert read(p)['status'].startswith('PASS')
reviewed={}
def collect(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x:reviewed[str(resolve(x['path']))]=x['sha256']
        for v in x.values():collect(v)
    elif isinstance(x,list):
        for v in x:collect(v)
for p in args.review:
    review=read(p);assert review['status'].startswith('PASS');verify(review);collect(review)
dependencies=[info(p)for p in [deriv_path,normal_path,build_path,Path(__file__)]+proofs+args.review]
if S==7:
    assert args.control and args.review,'S7 requires a closed S6 control and exact source-bound root review.'
    assert any(resolve(str(p)).is_relative_to(ROOT/'outputs')for p in args.review)
    control=read(args.control);verify(control)
    assert control['status']=='PASS_P9_R3_S6_CONTROL' and control['profile']==[9,3,6]
    assert control['program']==info(Path(__file__)) and control['derivations']==info(deriv_path)
    assert control['builds']==info(build_path) and control['normal_forms']==info(normal_path)
    assert all(x['observed_exit_code']==0 for x in control['executions'].values())
    assert control['producer']['unexcluded']==0
    for p in [Path(__file__),deriv_path,normal_path,build_path,args.control]:
        assert reviewed.get(str(p))==info(p)['sha256'],('exact review binding missing',str(p))
    dependencies.append(info(args.control))
else:assert args.control is None
pre={'status':'PASS_P9_R3_EXACT_INPUT_BUILD_AND_REVIEW_PRELAUNCH','profile':profile,
     'program':info(Path(__file__)),'derivations':info(deriv_path),'normal_forms':info(normal_path),
     'builds':info(build_path),'inputs':[info(p)for p in [source,flags,target,band]],
     'dimension_controls':dimension,'dependencies':dependencies,'verified_bindings':list(verified.values()),
     'scope':'One fixed pure2x4-band source, every no-fixed right act and every commuting R3 left act, except the explicitly proved row-independent and proper-retract cases. S6 is a control; S7 is one19-arrow family, not the complete9/3/7 budget.'}
path('.prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')
common=['9','3',str(S),str(source),str(INPUTS),str(target),str(stem),str(flags)]
executions={}
out,executions['producer']=observe([str(producer)]+common,'producer');prod=read(out)
assert prod['status']=='COMPLETE' and prod['profile']==profile
assert prod['source_monoids']==1 and prod['all_target_monoids']==7 and prod['nonprojective_targets_including_P5']==1
assert not any(v for k,v in prod['analytic_scope_gates'].items()if 'whole_source' in k)
if prod['unexcluded']:
    candidate={'status':'CLOSED_PRODUCER_WITH_UNEXCLUDED_CANDIDATES_NOT_AN_EXCLUSION',
               'profile':profile,'producer':prod,'executions':executions,'prelaunch':info(path('.prelaunch_verified.json')),
               'potentials':info(path('.potentials.tsv'))}
    path('.candidate_frontier.json').write_text(json.dumps(candidate,indent=2)+'\n')
    print(json.dumps(candidate),flush=True);raise SystemExit(3)
out,executions['scope']=observe([str(scope_binary)]+common,'scope');scope=read(out)
assert scope['status']=='PASS'
assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==scope['omitted_reported_raw_weights']==0
assert scope['analytically_omitted_reasons']=={}
for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
            'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
            'square_zero','positive_H3','analytic_scope_gates']:assert prod[key]==scope[key],key
out,executions['literal']=observe([str(literal),str(path('.certificates.tsv.gz'))],'literal');lit=read(out)
_,executions['stream_join']=observe(['python',str(linker),'--m','9','--n','3','--s',str(S),
    '--sources',str(source),'--right-actions',str(path('.right_actions.tsv.gz')),
    '--target-catalog',str(target),'--left-actions',str(path('.left_actions.tsv.gz')),
    '--certificates',str(path('.certificates.tsv.gz')),'--out',str(path('.stream_join_verified.json'))],'stream_join')
link=read(path('.stream_join_verified.json'))
assert lit['status']==link['status']=='PASS' and lit['unexcluded_records']==0
assert prod['retained']==prod['square_zero']+prod['positive_H3']==lit['records']==link['retained_literal_categories_matched']
assert prod['biset_state_orbits']==sum(prod[k]for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['biset_state_orbits']==link['action_orbits_read']==scope['full_left_stream_records']
assert prod['right_action_state_orbits']==link['right_action_orbits_read']
for key in ['square_zero','positive_H3']:assert prod[key]==lit[key]
assert path('.potentials.tsv').stat().st_size==0
for ref in dependencies+pre['verified_bindings']:assert info(Path(ref['path']))==ref
result={'status':'PASS_P9_R3_S6_CONTROL'if S==6 else 'PASS_P9_R3_S7_FINITE_FAMILY',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':profile,
        'program':info(Path(__file__)),'derivations':info(deriv_path),'normal_forms':info(normal_path),
        'builds':info(build_path),'producer':prod,
        'independent_checks':{'scope':scope,'literal':lit,'stream_join':link},'executions':executions,
        'prelaunch':info(path('.prelaunch_verified.json')),
        'files':[info(p)for p in sorted(BASE.glob(stem.name+'.*'))if p.is_file()],
        'scope':'Complete fixed pureP9/R3 family under the proved gates. This receipt alone does not close every source in the9/3/S cardinality budget.'}
path('.complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profile':profile,'producer':prod,
                  'receipt':info(path('.complete_verified.json'))}),flush=True)
