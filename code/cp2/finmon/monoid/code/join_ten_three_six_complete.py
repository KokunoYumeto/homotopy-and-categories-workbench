#!/usr/bin/env python3
"""Join the complete19-arrow(10,3,6) budget only after its55-source run closes.

All44 old finite rows and all11 previously state-limited rows are reopened.
The14 group sources use the new all-state averaged-column theorem, not
the old five-state action certificates. Every old artifact stays immutable.
"""
from pathlib import Path
from collections import Counter
import argparse,datetime,gzip,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
INPUTS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
OUT=BASE/'ten_three_six_complete.json'
LINK=ROOT/'monoid/certificates/ten_three_six_complete.json'
ap=argparse.ArgumentParser();ap.add_argument('--finite',type=Path,required=True)
ap.add_argument('--execution-review',type=Path,action='append',required=True)
args=ap.parse_args();assert not OUT.exists()and not LINK.exists()
def read(p):return json.loads(Path(p).read_text())
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def resolve(s):
    p=Path(s)
    return p if p.is_absolute()else(ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
bound={}
def verify(x):
    if isinstance(x,dict):
        if 'path'in x and'sha256'in x:
            p=resolve(x['path']);key=str(p)
            if key not in bound:bound[key]=info(p)
            assert bound[key]['sha256']==x['sha256'],key
            if 'bytes'in x:assert bound[key]['bytes']==x['bytes'],key
        for v in x.values():verify(v)
    elif isinstance(x,list):
        for v in x:verify(v)
def gzrows(p,header):
    with gzip.open(p,'rt')as f:
        assert next(f)==header+'\n'
        for line in f:
            assert line.endswith('\n');yield line[:-1].split('\t')

projection_path=BASE/'m10_r3_v2/projection_and_derivations_verified.json'
projection=read(projection_path);verify(projection)
assert projection['status']=='PASS_EXACT_FIFTY_FIVE_SOURCE_NINETEEN_PROJECTION_AND_GUARD_DERIVATIONS'
assert projection['full_source_classes']==157131 and projection['finite_source_classes']==55
oldpath=ROOT/'monoid/certificates/final_m10_projection_verified.json'
assert projection['old_complete_projection']==info(oldpath)
old=read(oldpath);verify(old)
assert old['status']=='PASS_EXACT_FORTY_FOUR_SOURCE_PROJECTION_AND_COMPLETE_PROOF_COMPLEMENT'
partition=dict(old['full_source_partition_counts'])
assert partition.pop('finite_projected_scope')==44
assert partition.pop('two_row_one_extra_at_most_five_states')==11
partition['finite_projected_fifty_five_sources']=55
assert partition==projection['source_class_partition']and sum(partition.values())==157131
assert projection['retained_old_finite_indices']==old['finite_original_source_indices']
assert projection['reopened_old_state_limited_indices']==old['new_gate_source_indices']['two_row_one_extra_at_most_five_states']
assert projection['finite_original_source_indices']==sorted(projection['retained_old_finite_indices']+projection['reopened_old_state_limited_indices'])
old_reviews=[ROOT/'outputs/final44_projection_root_review.json',
             ROOT/'converse/scope18/final_m10_projection_independent_audit.json']
for p in old_reviews:
    z=read(p);assert z['status'].startswith('PASS');verify(z)
source=Path(projection['source_projection']['path']);flags=Path(projection['zero_proof_flags']['path'])
full_lines=Path(projection['full_source_catalog']['path']).read_text().splitlines()
lines=source.read_text().splitlines();assert len(full_lines)==157131 and len(lines)==55
assert flags.read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(55))
band_ids={};shape_counts=Counter()
for i,(line,row)in enumerate(zip(lines,projection['local_to_full'])):
    z=line.split('\t');sid,m,r,c=map(int,z[:4]);original=projection['finite_original_source_indices'][i]
    assert sid==i==row['local_index']and row['full_source_index']==original and m==10
    assert z[1:]==full_lines[original].split('\t')[1:]
    shape_counts[r,c]+=1
    ids=[int(t.split()[0])for t in (INPUTS/f'band_r{r}_c{c}_s6.tsv').read_text().splitlines()]
    assert len(set(ids))==len(ids);band_ids[i]=set(ids)
assert dict(shape_counts)=={(3,2):44,(2,4):11}

finite=read(args.finite);verify(finite)
assert finite['status']=='PASS_M10_R3_FIFTY_FIVE_S6_FINITE_SCOPE'and finite['profile']==[10,3,6]
assert finite['program']==info(ROOT/'monoid/code/run_m10_r3_nineteen.py')
assert finite['projection']==info(projection_path)and finite['old44_exact_control']is None
pre=read(finite['prelaunch']['path']);verify(pre)
assert pre['status']=='PASS_M10_R3_FIFTY_FIVE_EXACT_PRELAUNCH'and pre['profile']==[10,3,6]
assert pre['program']==finite['program']and pre['projection']==finite['projection']
builds=read(finite['builds']['path']);verify(builds)
assert builds['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_M10_NINETEEN_BUILDS'
assert len(builds['builds'])==4
assert all(b['execution']['observed_exit_code']==0 for b in builds['builds'])
for i in [0,2]:assert builds['builds'][i]['binary']['sha256']==builds['builds'][i+1]['binary']['sha256']
assert any(resolve(str(p)).is_relative_to(ROOT/'outputs')for p in args.execution_review)
for p in args.execution_review:
    z=read(p);assert z['status'].startswith('PASS');verify(z)
    assert info(args.finite)['sha256']in json.dumps(z),'review must bind this closed finite receipt'
    assert finite['program']['sha256']in json.dumps(z),'review must bind the exact runner'

a=finite['producer'];b=finite['independent_checks']['scope']
lit=finite['independent_checks']['literal'];stream=finite['independent_checks']['stream_join']
assert a['status']=='COMPLETE'and b['status']==lit['status']==stream['status']=='PASS'
assert a['profile']==b['profile']==stream['profile']==[10,3,6]
assert a['source_monoids']==55 and a['all_target_monoids']==7 and a['nonprojective_targets_including_P5']==1
assert a['unexcluded']==lit['unexcluded_records']==0
assert b['analytically_omitted_left_records']==b['analytically_omitted_left_scopes']==b['omitted_reported_raw_weights']==0
assert b['analytically_omitted_reasons']=={}
for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
          'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
          'square_zero','positive_H3','analytic_scope_gates']:assert a[k]==b[k],k
assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==stream['retained_literal_categories_matched']
assert a['biset_state_orbits']==sum(a[k]for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert a['biset_state_orbits']==stream['action_orbits_read']==b['full_left_stream_records']
assert a['right_action_state_orbits']==stream['right_action_orbits_read']
for k in ['square_zero','positive_H3']:assert a[k]==lit[k]
assert not any(v for k,v in a['analytic_scope_gates'].items()if'whole_source'in k)
executions=finite['executions'];assert set(executions)=={'producer','scope','literal','stream_join'}
assert all(e['observed_exit_code']==0 for e in executions.values())
stem=Path(executions['producer']['command'][-2])
def p(suffix):return Path(str(stem)+suffix)
common=['10','3','6',str(source),str(INPUTS),projection['complete_target_catalog']['path'],str(stem),str(flags)]
assert executions['producer']['command']==[builds['builds'][0]['binary']['path']]+common
assert executions['scope']['command']==[builds['builds'][2]['binary']['path']]+common
for stage,embedded in [('producer',a),('scope',b),('literal',lit)]:
    assert read(executions[stage]['stdout']['path'])==embedded
for stage,execution in executions.items():assert read(p('.'+stage+'.exit.json'))==execution
assert read(p('.stream_join_verified.json'))==stream and p('.potentials.tsv').stat().st_size==0

expected={(i,j)for i,ids in band_ids.items()for j in ids};seen=set();right_sums=Counter()
for z in gzrows(p('.right_scopes.tsv.gz'),'source_index\tband_index\tactive_targets\traw_right_actions\tright_orbits\tweight_sum\tDFS_nodes'):
    assert len(z)==7;sid,bid,targets,raw,orbits,weight,nodes=map(int,z)
    assert (sid,bid)in expected-seen and targets==1 and raw==weight
    seen.add((sid,bid));right_sums.update(raw=raw,orbits=orbits,nodes=nodes)
assert seen==expected
assert (right_sums['raw'],right_sums['orbits'],right_sums['nodes'])==(a['raw_right_actions_over_band_forms'],a['right_action_state_orbits'],a['right_DFS_nodes'])
left_sums=Counter();last=(-1,-1);left_scopes=0
for z in gzrows(p('.left_scopes.tsv.gz'),'right_index\ttarget_index\tendomorphisms\traw_left_actions\tstate_orbits\tweight_sum\tretained\tsquare_zero\tpositive_H3\tunexcluded\tDFS_nodes\tproper_retracts'):
    assert len(z)==12;rid,tid,ends,raw,orbits,weight,retained,square,h3,unexcluded,nodes,retracts=map(int,z)
    assert (rid,tid)>last and raw==weight and unexcluded==0 and retained==square+h3
    last=(rid,tid);left_scopes+=1
    left_sums.update(raw=raw,orbits=orbits,retained=retained,square=square,h3=h3,nodes=nodes,retracts=retracts)
assert left_scopes==a['left_action_scopes']
for x,y in [('raw','raw_left_actions'),('orbits','biset_state_orbits'),('retained','retained'),
            ('square','square_zero'),('h3','positive_H3'),('nodes','left_DFS_nodes'),('retracts','proper_biset_retracts')]:assert left_sums[x]==a[y],(x,y)
right_count=0
for z in gzrows(p('.right_actions.tsv.gz'),'right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate'):
    assert len(z)==8 and int(z[0])==right_count and 0<=int(z[1])<55 and int(z[2])in band_ids[int(z[1])]
    right_count+=1
reason_counts=Counter();left_count=0;last_rid=-1
for z in gzrows(p('.left_actions.tsv.gz'),'right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code'):
    assert len(z)==8 and last_rid<=int(z[0])<right_count
    last_rid=int(z[0]);left_count+=1;reason_counts[int(z[4])]+=1
assert right_count==a['right_action_state_orbits']and left_count==a['biset_state_orbits']
assert set(reason_counts)<={-1,0,1,2,3}
for reason,key in [(-1,'proper_biset_retracts'),(0,'wrong_H1'),(1,'wrong_H2'),(2,'square_zero'),(3,'positive_H3')]:assert reason_counts[reason]==a[key]
cert_counts=Counter()
for z in gzrows(p('.certificates.tsv.gz'),'source\ttarget\tcomposition\treason\talpha\tprimitive'):
    assert len(z)==6 and int(z[3])in [2,3];cert_counts[int(z[3])]+=1
assert cert_counts==Counter({r:n for r,n in reason_counts.items()if r>=2})

# The new literal group supplement is all-state and independent of the oldS5 streams.
groups_path=ROOT/'monoid/certificates/m10_averaged_group_sources_verified.json'
groups=read(groups_path);verify(groups)
assert groups['status']=='PASS_ALL_FOURTEEN_ORDER10_AVERAGED_MINIMAL_GROUP_COMPARISONS'
assert groups['group_source_classes']==len(groups['source_rows'])==14
assert groups['program']==info(ROOT/'monoid/code/check_m10_averaged_group_sources.py')
group_peer=ROOT/'converse/scope19/m10_averaged_groups_independent_review.json'
z=read(group_peer);assert z['status'].startswith('PASS');verify(z)
assert info(groups_path)['sha256']in json.dumps(z)
catalog_path=Path(groups['complete_source_catalog']['path']);catalog=read(catalog_path);verify(catalog)
assert catalog['status']=='PASS_COMPLETE_ORDER10_POSITIVE_SOURCE_CATALOG'
assert (catalog['ordinary_positive_classes'],catalog['band_classes'],catalog['nontrivial_minimal_group_classes'])==(157145,157131,14)
assert catalog['derived_band_inputs']['path']==projection['full_source_catalog']['path']
assert catalog['derived_band_inputs']['sha256']==projection['full_source_catalog']['sha256']
target_path=Path(projection['complete_target_catalog']['path']);required=[]
for tid,line in enumerate(target_path.read_text().splitlines()[1:]):
    word=list(map(int,line.split('\t')[0]));T=[word[3*i:3*i+3]for i in range(3)]
    I=set.intersection(*[{T[T[u][x]][v]for u in range(3)for v in range(3)}for x in range(3)])
    if len({frozenset(T[u][x]for u in range(3))for x in I})>1:
        assert I=={1,2}and all(T[u][v]==v for u in I for v in I)
        required.append({'target_index':tid,'table':T})
assert tid+1==7 and len(required)==1
baseline=ROOT/'outputs/global_eighteen_complete_root_review.json'
assert read(baseline)['status'].startswith('PASS')
result={'status':'PASS_COMPLETE_NINETEEN_TEN_THREE_SIX_SOURCE_AND_FINITE_JOIN',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[10,3,6],
        'program':info(Path(__file__)),'positive_source_classes':157145,'band_source_classes':157131,
        'nontrivial_minimal_group_source_classes':14,'finite_source_classes':55,
        'source_class_partition':partition,'remaining_source_indices':[],
        'projection':info(projection_path),'old_complete_proof_partition':info(oldpath),
        'reopened_state_limited_source_indices':projection['reopened_old_state_limited_indices'],
        'finite_scope':info(args.finite),'producer':a,
        'finite_scope_row_counts':{'right':len(seen),'left':left_scopes},
        'finite_stream_counts':{'right_actions':right_count,'left_actions':left_count,'certificate_reasons':dict(cert_counts)},
        'nontrivial_group_all_state_comparison':info(groups_path),'nontrivial_group_independent_review':info(group_peer),
        'complete_source_catalog':info(catalog_path),'complete_target_catalog':info(target_path),
        'ordinary_target_classes':7,'required_R3_target':required[0],
        'previous_arrow_baseline':info(baseline),
        'reviews':[info(q)for q in old_reviews+args.execution_review],
        'distinct_file_bindings_rehashed':len(bound),'verified_bindings':list(bound.values()),
        'scope':'Complete jointly oriented19-arrow(10,3,6) budget. The exact full-band partition reopens all44 old finite and11 old state-limited rows; all55 have a fresh complete six-state check. All14 local-group sources use actual averaged-column comparison to unconditional two-by-two sources. Original-bounded algebraic gates remain on the original hypothetical CP2 collage; actual arrow reductions use the complete<=18 baseline. No old five-state finite stream is an exclusion premise.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');LINK.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'finite_counts':a,'group_sources':14,'bindings':len(bound)}),flush=True)
