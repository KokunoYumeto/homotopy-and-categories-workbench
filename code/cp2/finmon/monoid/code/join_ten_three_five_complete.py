#!/usr/bin/env python3
"""Join the exact44 finite remainder, its proof complement and all14 C2 pieces.

This writes no completion receipt until every closed stream and independent
check has been rehashed and its counts joined.  Earlier live attempts are not
premises.  The original positive catalog and all ordinary opposite monoids
remain explicitly bound.
"""
from pathlib import Path
import argparse,collections,datetime,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work')
OUT=BASE/'monoid_two18_oriented/final_m10_projection/ten_three_five_complete.json'
LINK=ROOT/'monoid/certificates/ten_three_five_complete.json'
ap=argparse.ArgumentParser();ap.add_argument('--finite',type=Path,required=True)
ap.add_argument('--review',type=Path,action='append',default=[]);args=ap.parse_args()
assert not OUT.exists() and not LINK.exists()
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
def resolve(value):
    p=Path(value)
    return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
bound={}
def verify(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x:
            p=resolve(x['path'])
            if str(p) not in bound:bound[str(p)]=info(p)
            assert bound[str(p)]['sha256']==x['sha256'],p
            if 'bytes' in x:assert bound[str(p)]['bytes']==x['bytes'],p
        for v in x.values():verify(v)
    elif isinstance(x,list):
        for v in x:verify(v)
def gzrows(p,expected_header):
    with gzip.open(p,'rt') as f:
        assert next(f)==expected_header+'\n'
        for line in f:
            assert line.endswith('\n');yield line[:-1].split('\t')

projection_path=ROOT/'monoid/certificates/final_m10_projection_verified.json'
projection=read(projection_path);verify(projection)
assert projection['status']=='PASS_EXACT_FORTY_FOUR_SOURCE_PROJECTION_AND_COMPLETE_PROOF_COMPLEMENT'
assert projection['full_source_classes']==157131 and projection['finite_source_count']==44
partition=projection['full_source_partition_counts']
assert sum(partition.values())==157131 and partition['finite_projected_scope']==44
root_projection_path=ROOT/'outputs/final44_projection_root_review.json'
peer_projection_path=ROOT/'converse/scope18/final_m10_projection_independent_audit.json'
for p in [root_projection_path,peer_projection_path]+args.review:
    d=read(p);assert d['status'].startswith('PASS');verify(d)
root_projection=read(root_projection_path)
assert root_projection['producer_projection']==info(projection_path)
assert root_projection['partition']==partition
assert root_projection['finite_full_indices']==projection['finite_original_source_indices']

finite=read(args.finite);verify(finite)
assert finite['status']=='PASS_FINAL44_S5_FINITE_SCOPE' and finite['profile']==[10,3,5]
assert finite['program']==info(ROOT/'monoid/code/run_final_m10_projection.py')
assert finite['projection']==info(projection_path)
pre=read(Path(finite['prelaunch']['path']));verify(pre)
assert pre['status']=='PASS_FINAL44_EXACT_INPUT_BUILD_AND_REVIEW_PRELAUNCH' and pre['profile']==[10,3,5]
assert pre['program']==finite['program'] and pre['projection']==finite['projection']
assert pre['full_source_partition_counts']==partition and pre['local_to_full']==projection['local_to_full']
builds=read(Path(finite['builds']['path']));verify(builds)
assert builds['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_FINAL44_ENGINE_BUILDS'
assert all(b['execution']['observed_exit_code']==0 for b in builds['builds'])
for i in [0,2]:assert builds['builds'][i]['binary']['sha256']==builds['builds'][i+1]['binary']['sha256']
a=finite['producer'];b=finite['independent_checks']['scope']
lit=finite['independent_checks']['literal'];stream=finite['independent_checks']['stream_join']
assert a['status']=='COMPLETE' and b['status']==lit['status']==stream['status']=='PASS'
assert a['profile']==b['profile']==stream['profile']==[10,3,5]
assert a['source_monoids']==44 and a['all_target_monoids']==7 and a['nonprojective_targets_including_P5']==1
assert a['unexcluded']==lit['unexcluded_records']==0
assert b['analytically_omitted_left_records']==b['analytically_omitted_left_scopes']==b['omitted_reported_raw_weights']==0
assert b['analytically_omitted_reasons']=={}
for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
          'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts',
          'square_zero','positive_H3','analytic_scope_gates']:
    assert a[k]==b[k],k
assert a['retained']==a['square_zero']+a['positive_H3']==lit['records']==stream['retained_literal_categories_matched']
assert a['biset_state_orbits']==sum(a[k] for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert a['biset_state_orbits']==stream['action_orbits_read']==b['full_left_stream_records']
assert a['right_action_state_orbits']==stream['right_action_orbits_read']
for k in ['square_zero','positive_H3']:assert a[k]==lit[k]
assert not any(v for k,v in a['analytic_scope_gates'].items() if 'whole_source' in k)
executions=finite['executions'];assert set(executions)=={'producer','scope','literal','stream_join'}
assert all(e['observed_exit_code']==0 for e in executions.values())
stem=Path(executions['producer']['command'][-2])
def p(suffix):return Path(str(stem)+suffix)
common=['10','3','5',projection['projection']['path'],str(BASE/'monoid_two18_inputs'),
        projection['complete_target_catalog']['path'],str(stem),projection['zero_proof_flags']['path']]
assert executions['producer']['command']==[builds['builds'][0]['binary']['path']]+common
assert executions['scope']['command']==[builds['builds'][2]['binary']['path']]+common
for stage,embedded in [('producer',a),('scope',b),('literal',lit)]:
    assert read(Path(executions[stage]['stdout']['path']))==embedded
for stage,execution in executions.items():assert read(p('.'+stage+'.exit.json'))==execution
assert read(p('.stream_join_verified.json'))==stream and p('.potentials.tsv').stat().st_size==0

# Rebuild exact scope-row coverage, all orbit weights, and closed stream counts.
band_path=BASE/'monoid_two18_inputs/band_r3_c2_s5.tsv'
band_ids=[int(line.split()[0]) for line in band_path.read_text().splitlines()]
assert len(set(band_ids))==len(band_ids)
expected={(i,j) for i in range(44) for j in band_ids};seen=set();right_sums=collections.Counter()
for z in gzrows(p('.right_scopes.tsv.gz'),'source_index\tband_index\tactive_targets\traw_right_actions\tright_orbits\tweight_sum\tDFS_nodes'):
    assert len(z)==7;sid,bid,targets,raw,orbits,weight,nodes=map(int,z)
    assert (sid,bid) in expected-seen and targets==1 and raw==weight
    seen.add((sid,bid));right_sums.update(raw=raw,orbits=orbits,nodes=nodes)
assert seen==expected
assert (right_sums['raw'],right_sums['orbits'],right_sums['nodes'])==(a['raw_right_actions_over_band_forms'],a['right_action_state_orbits'],a['right_DFS_nodes'])
left_sums=collections.Counter();last=(-1,-1);left_scopes=0
for z in gzrows(p('.left_scopes.tsv.gz'),'right_index\ttarget_index\tendomorphisms\traw_left_actions\tstate_orbits\tweight_sum\tretained\tsquare_zero\tpositive_H3\tunexcluded\tDFS_nodes\tproper_retracts'):
    assert len(z)==12;rid,tid,ends,raw,orbits,weight,retained,square,h3,unexcluded,nodes,retracts=map(int,z)
    assert (rid,tid)>last and raw==weight and unexcluded==0 and retained==square+h3
    last=(rid,tid);left_scopes+=1
    left_sums.update(raw=raw,orbits=orbits,retained=retained,square=square,h3=h3,nodes=nodes,retracts=retracts)
assert left_scopes==a['left_action_scopes']
for x,y in [('raw','raw_left_actions'),('orbits','biset_state_orbits'),('retained','retained'),
            ('square','square_zero'),('h3','positive_H3'),('nodes','left_DFS_nodes'),('retracts','proper_biset_retracts')]:
    assert left_sums[x]==a[y],(x,y)
right_count=0
for z in gzrows(p('.right_actions.tsv.gz'),'right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate'):
    assert len(z)==8 and int(z[0])==right_count and 0<=int(z[1])<44 and int(z[2]) in band_ids
    right_count+=1
reason_counts=collections.Counter();left_count=0;last_rid=-1
for z in gzrows(p('.left_actions.tsv.gz'),'right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code'):
    assert len(z)==8 and last_rid<=int(z[0])<right_count
    last_rid=int(z[0]);left_count+=1;reason_counts[int(z[4])]+=1
assert right_count==a['right_action_state_orbits'] and left_count==a['biset_state_orbits']
assert set(reason_counts)<={-1,0,1,2,3}
for reason,key in [(-1,'proper_biset_retracts'),(0,'wrong_H1'),(1,'wrong_H2'),(2,'square_zero'),(3,'positive_H3')]:
    assert reason_counts[reason]==a[key]
cert_counts=collections.Counter()
for z in gzrows(p('.certificates.tsv.gz'),'source\ttarget\tcomposition\treason\talpha\tprimitive'):
    assert len(z)==6 and int(z[3]) in [2,3];cert_counts[int(z[3])]+=1
assert cert_counts==collections.Counter({r:n for r,n in reason_counts.items() if r>=2})

# All14 nontrivial-local-group sources are a separately complete finite scope.
c2path=BASE/'monoid_two18_c2/complete_scope_independent_review_bindings.json'
c2=read(c2path);verify(c2)
assert c2['status']=='PASS_C2_SOURCE18_COMPLETE_JOIN_AND_INDEPENDENT_REFEREE_BINDINGS'
c2full=read(Path(c2['own_complete_scope']['path']));verify(c2full)
assert c2full['status']=='PASS_COMPLETE_REQUIRED_C2_SOURCE18_SCOPE_AND_INPUT_JOIN'
c2row=next(x for x in c2full['profiles'] if x['profile']==[10,3,5])
expected_c2={'profile':[10,3,5],'source_classes':14,'raw_actions':9587,'state_orbits':4324,
             'retained':1563,'square_zero':1241,'positive_H3':322,'wrong_H1':1123,'wrong_H2':1638}
assert c2row==expected_c2
c2pieces=[];c2sums=collections.Counter()
for i in range(14):
    q=BASE/f'monoid_two18_c2/m10_i{i}_n3_s5.complete_verified.json';ref=info(q)
    assert ref in c2full['piece_receipts'];piece=read(q);verify(piece)
    assert piece['status']=='PASS_COMPLETE_C2_SOURCE_BISET_PIECE' and piece['profile']==[10,3,5] and piece['source_index']==i
    x=piece['producer'];y=piece['independent_checks']['scope'];z=piece['independent_checks']['literal'];j=piece['independent_checks']['stream_join']
    assert x['status']=='COMPLETE' and y['status']==z['status']==j['status']=='PASS'
    assert x['unexcluded']==z['unexcluded_records']==0
    for k in ['raw_actions','state_orbits','wrong_H1','wrong_H2']:assert x[k]==y[k]
    assert x['retained']==x['square_zero']+x['positive_H3']==z['records']==j['retained_literal_categories_matched']
    assert x['square_zero']==y['retained_zero_square']==z['square_zero']
    assert x['positive_H3']==y['retained_positive_H3']==z['positive_H3']
    assert x['state_orbits']==j['action_orbits_read']
    for k in ['raw_actions','state_orbits','retained','square_zero','positive_H3','wrong_H1','wrong_H2']:c2sums[k]+=x[k]
    c2pieces.append(ref)
assert all(c2sums[k]==c2row[k] for k in c2sums)
catalog_path=Path(c2full['complete_source10_catalog']['path']);catalog=read(catalog_path);verify(catalog)
assert catalog['status']=='PASS_COMPLETE_ORDER10_POSITIVE_SOURCE_CATALOG'
assert (catalog['ordinary_positive_classes'],catalog['band_classes'],catalog['nontrivial_minimal_group_classes'])==(157145,157131,14)
assert catalog['derived_band_inputs']['path']==projection['full_source_catalog']['path']
assert catalog['derived_band_inputs']['sha256']==projection['full_source_catalog']['sha256']
target_path=Path(projection['complete_target_catalog']['path']);required=[]
for tid,line in enumerate(target_path.read_text().splitlines()[1:]):
    word=list(map(int,line.split('\t')[0]));T=[word[3*i:3*i+3] for i in range(3)]
    I=set.intersection(*[{T[T[u][x]][v] for u in range(3) for v in range(3)} for x in range(3)])
    if len({frozenset(T[u][x] for u in range(3)) for x in I})>1:
        assert I=={1,2} and all(T[u][v]==v for u in I for v in I)
        required.append({'target_index':tid,'table':T})
assert tid+1==7 and len(required)==1
result={'status':'PASS_COMPLETE_ORIENTED_TEN_THREE_FIVE_BUDGET','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'profile':[10,3,5],'program':info(Path(__file__)),'source_classes':157145,'band_source_classes':157131,
        'nontrivial_minimal_group_source_classes':14,'finite_source_classes':44,'remaining_source_indices':[],
        'source_class_partition':partition,'projection':info(projection_path),'finite_scope':info(args.finite),
        'producer':a,'finite_scope_row_counts':{'right':len(seen),'left':left_scopes},
        'finite_stream_counts':{'right_actions':right_count,'left_actions':left_count,'certificate_reasons':dict(cert_counts)},
        'c2_scope':info(c2path),'C2_profile_counts':c2row,'C2_piece_receipts':c2pieces,
        'complete_source_catalog':info(catalog_path),'complete_target_catalog':info(target_path),
        'ordinary_target_classes':7,'required_opposite_classes':required,
        'reviews':[info(q) for q in [root_projection_path,peer_projection_path]+args.review],
        'distinct_file_bindings_rehashed':len(bound),'verified_bindings':list(bound.values()),
        'scope_note':'Complete jointly oriented(10,3,5) budget: every157131 band source is either in the exact proved complement or one of44 fully checked finite sources, and all14 nontrivial-minimal-group pieces are joined. Actual arrow reductions use the already proved<=17 baseline. No historical incomplete stream is a premise.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');LINK.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'band_finite_counts':a,'C2_counts':c2row,'bindings':len(bound)}),flush=True)
