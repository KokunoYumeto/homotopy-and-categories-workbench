#!/usr/bin/env python3
"""Complete19-arrow(9,3,7) join; no18-arrow finite stream is reused.

The old source-bound8044-table classification is reused only for its six
all-state proof classes. The sole state-limited P9 row is replaced by the
fresh S7 census. Both nontrivial-group sources use the new actual averaging
bridge theorem, with their literal quotients checked here.
"""
from pathlib import Path
from collections import Counter
import argparse,datetime,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT=BASE/'nine_three_seven_complete.json'
ap=argparse.ArgumentParser();ap.add_argument('--averaging-review',type=Path,action='append',required=True)
args=ap.parse_args();assert not OUT.exists()
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(Path(p).read_text())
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
oldpath=ROOT/'monoid/certificates/nine_three_six_complete.json';old=read(oldpath)
assert old['status']=='PASS_COMPLETE_ORIENTED_NINE_THREE_SIX_ANALYTIC_BAND_AND_C2_JOIN'
verify(old)
oldroot=ROOT/'outputs/nine_three_six_complete_root_review.json'
oldpeer=ROOT/'converse/scope18/nine_three_six_whole_independent_audit.json'
for p in [oldroot,oldpeer]:
    z=read(p);assert z['status'].startswith('PASS');verify(z)
source=Path(old['source_catalog']['path']);assert info(source)==old['source_catalog']
lines=source.read_text().splitlines();assert len(lines)==8044
all_state_gates={'general_two_by_two_actor_quotient','general_two_by_three_actor_quotient',
    'projective_row_actor_image','original_local_three_dimensional_algebra',
    'source8038_all_states','pure_two_column_all_states'}
partition=Counter();changed=[]
for index,(line,record)in enumerate(zip(lines,old['source_rows'])):
    z=line.split('\t');sid,m,r,c=map(int,z[:4])
    assert sid==index==record['source_index']and m==9
    assert(r,c)==(record['rows'],record['columns'])
    if sid==8042:
        assert record['gate']=='pure_two_by_four_six_state_rank_one_top'and(r,c)==(2,4)
        changed.append({'source_index':sid,'previous_gate':record['gate'],
                        'new_gate':'fresh_pure_two_by_four_seven_state_finite_scope'})
        partition['fresh_pure_two_by_four_seven_state_finite_scope']+=1
    else:
        assert record['gate']in all_state_gates
        if record['gate']=='original_local_three_dimensional_algebra':
            assert sid in [7956,8034,8037]
        partition[record['gate']]+=1
assert len(changed)==1 and sum(partition.values())==8044
assert dict(partition)=={
    'general_two_by_two_actor_quotient':7784,'general_two_by_three_actor_quotient':129,
    'projective_row_actor_image':125,'original_local_three_dimensional_algebra':3,
    'source8038_all_states':1,'fresh_pure_two_by_four_seven_state_finite_scope':1,
    'pure_two_column_all_states':1}

p9base=BASE/'p9_r3';p9path=p9base/'m9_n3_s7_nineteen_frontier.complete_verified.json'
p9=read(p9path);verify(p9)
assert p9['status']=='PASS_P9_R3_S7_FINITE_FAMILY'and p9['profile']==[9,3,7]
assert all(e['observed_exit_code']==0 for e in p9['executions'].values())
assert p9['producer']['unexcluded']==0
deriv=read(p9['derivations']['path']);verify(deriv)
assert deriv['full_source_catalog']==info(source)and deriv['full_source_index']==8042
assert Path(deriv['source_projection']['path']).read_text().strip().split('\t')[1:]==lines[8042].split('\t')[1:]
prod=p9['producer'];scope=p9['independent_checks']['scope'];literal=p9['independent_checks']['literal'];link=p9['independent_checks']['stream_join']
assert prod['raw_right_actions_over_band_forms']==prod['right_action_state_orbits']==1079
assert prod['left_action_scopes']==995 and prod['raw_left_actions']==24667
assert prod['biset_state_orbits']==17752==13738+378+2634+1002
assert (prod['proper_biset_retracts'],prod['wrong_H1'],prod['wrong_H2'],prod['retained'])==(13738,378,2634,1002)
assert prod['square_zero']==literal['square_zero']==1002 and prod['positive_H3']==literal['positive_H3']==0
assert literal['records']==link['retained_literal_categories_matched']==1002 and literal['unexcluded_records']==0
assert scope['full_left_stream_records']==link['action_orbits_read']==17752
assert scope['analytically_omitted_left_records']==0
p9root=ROOT/'outputs/p9_r3_s7_execution_root_review.json'
z=read(p9root);assert z['status'].startswith('PASS');verify(z)

averaging=ROOT/'monoid/sections_averaged_minimal_group_bridge.tex'
proofhash=info(averaging)['sha256']
assert any(resolve(str(p)).is_relative_to(ROOT/'outputs')for p in args.averaging_review)
assert any(not resolve(str(p)).is_relative_to(ROOT/'outputs')for p in args.averaging_review)
review_refs=[]
for p in args.averaging_review:
    review=read(p);assert review['status'].startswith('PASS');verify(review)
    assert proofhash in json.dumps(review),'review must bind exact averaging proof'
    review_refs.append(info(p))
manifest_path=Path(old['complete_source_census']['path']);manifest=read(manifest_path)
assert manifest['additional_C2_Rees_sources']==2 and manifest['total_positive_ordinary_sources']==8046
files={r['file']:r for r in manifest['files']};c2rows=[];c2_assoc=c2_quot=c2_average=0
for bit in [0,1]:
    path=manifest_path.parent/f'c2_rees_{bit}.table.tsv';ref=info(path)
    assert ref['bytes']==files[path.name]['bytes']and ref['sha256']==files[path.name]['sha256']
    word=path.read_text().strip();assert len(word)==81
    T=[[ord(x)-48 for x in word[9*i:9*i+9]]for i in range(9)]
    for a in range(9):
        assert T[0][a]==T[a][0]==a
        for b in range(9):
            for c in range(9):assert T[T[a][b]][c]==T[a][T[b][c]];c2_assoc+=1
    def elt(i,g,j):return 1+4*i+2*g+j
    for i in range(2):
        for g in range(2):
            for j in range(2):
                for k in range(2):
                    for h in range(2):
                        for l in range(2):
                            assert T[elt(i,g,j)][elt(k,h,l)]==elt(i,(g+h+bit*j*k)%2,l)
    H=[[0]*5 for _ in range(5)]
    for a in range(5):
        H[0][a]=H[a][0]=a
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2):H[1+2*i+j][1+2*k+l]=1+2*i+l
    rho=[0]+[1+2*((a-1)//4)+(a-1)%2 for a in range(1,9)]
    for a in range(9):
        for b in range(9):assert rho[T[a][b]]==H[rho[a]][rho[b]];c2_quot+=1
    # Work with twice the averaging basis, avoiding rational rounding.
    columns=[(1,3),(5,7)]
    for a in range(9):
        for i,pair in enumerate(columns):
            image=Counter(T[a][g]for g in pair)
            desired=H[rho[a]][1+2*i];row=(desired-1)//2
            assert image==Counter(columns[row]);c2_average+=1
    assert Counter(T[a][b]for a in [1,3]for b in [1,3])==Counter({1:2,3:2})
    c2rows.append({'sandwich_bit':bit,'source_table':ref,'literal_table':T,
                   'collapsed_table':H,'actual_quotient_map':rho,
                   'twice_averaged_column_basis':columns,'gate':'minimal_group_collapse_to_P5_all_states'})

target=Path(old['complete_ordinary_target_catalog']['path']);assert info(target)==old['complete_ordinary_target_catalog']
required=[]
for tid,line in enumerate(target.read_text().splitlines()[1:]):
    w=list(map(int,line.split('\t')[0]));T=[w[3*i:3*i+3]for i in range(3)]
    ideal=set.intersection(*[{T[T[a][x]][b]for a in range(3)for b in range(3)}for x in range(3)])
    columns={frozenset(T[a][x]for a in range(3))for x in ideal}
    if len(columns)>1:
        assert ideal=={1,2}and all(T[a][b]==b for a in ideal for b in ideal)
        required.append({'target_index':tid,'table':T})
assert tid+1==7 and len(required)==1
proofs=[ROOT/'monoid/sections_two_object19_scope.tex',averaging,
        ROOT/'monoid/sections_projective_rows_actor_hulls.tex',
        ROOT/'converse/scope18/three_dimensional_local_row_graph.tex',
        ROOT/'converse/scope18/nine_source8038_all_states.tex',
        ROOT/'converse/scope18/two_column_band_graph_source_v2.tex',
        ROOT/'converse/scope18/two_row_band_row_independent.tex',
        ROOT/'converse/scope18/affine_act_gates.tex']
result={'status':'PASS_COMPLETE_NINETEEN_NINE_THREE_SEVEN_SOURCE_AND_FINITE_JOIN',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[9,3,7],
    'program':info(Path(__file__)),'source_catalog':info(source),'source_census':info(manifest_path),
    'positive_band_source_classes':8044,'nontrivial_minimal_group_source_classes':2,'total_positive_source_classes':8046,
    'complete_old_band_classification':info(oldpath),'old_classification_root_review':info(oldroot),
    'old_classification_independent_review':info(oldpeer),'unchanged_all_state_band_rows':8043,
    'source_class_partition':dict(partition),'changed_band_rows':changed,
    'fresh_P9_finite_scope':info(p9path),'fresh_P9_root_review':info(p9root),
    'P9_finite_counts':prod,'nontrivial_group_source_rows':c2rows,
    'C2_associativity_equations':c2_assoc,'C2_quotient_product_equations':c2_quot,
    'C2_averaged_column_equations':c2_average,'averaging_proof_reviews':review_refs,
    'complete_target_catalog':info(target),'ordinary_target_classes':7,'required_R3_target':required[0],
    'dependencies':[info(p)for p in proofs],'verified_bindings':list(bound.values()),
    'scope':'All8046 positive source classes in the jointly oriented19-arrow(9,3,7) budget. Only all-state original-band proofs are reused; the three local cases require boundedness of the original hypothetical CP2 collage. P9 has a fresh S7 census, and both C2 sources use an unconditional actual H2 comparison to P5. No18-arrow finite action stream is an exclusion premise.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
logical=ROOT/'monoid/certificates/nine_three_seven_complete.json';assert not logical.exists();logical.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'band_partition':dict(partition),'positive_sources':8046,'fresh_retained':1002}),flush=True)
