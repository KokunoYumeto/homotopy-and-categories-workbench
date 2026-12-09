#!/usr/bin/env python3
"""Full order-nine source proof union, with the closed two-source C2 supplement."""
from pathlib import Path
import collections,datetime,gzip,hashlib,itertools,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work')
NINE=Path('/tmp/FINMON_CP2_positive_nine')
OUT=BASE/'monoid_two18_oriented/actor_hull_reductions/nine_three_six_complete.json'
assert not OUT.exists()
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
bound={}
def verify(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x:
            p=Path(x['path'])
            if not p.is_absolute():p=ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p
            if str(p) not in bound:bound[str(p)]=info(p)
            assert bound[str(p)]['sha256']==x['sha256'],p
            if 'bytes' in x:assert bound[str(p)]['bytes']==x['bytes'],p
        for v in x.values():verify(v)
    elif isinstance(x,list):
        for v in x:verify(v)
def actors(T,K,r,c):
    look={x:divmod(i,c) for i,x in enumerate(K)};out=[]
    for a in range(len(T)):
        sig=tuple(look[T[a][K[i*c]]][0] for i in range(r))
        tau=tuple(look[T[K[j]][a]][1] for j in range(c))
        for i in range(r):
            for j in range(c):
                assert T[a][K[i*c+j]]==K[sig[i]*c+j]
                assert T[K[i*c+j]][a]==K[i*c+tau[j]]
        out.append(sig+tau)
    return out
perms=list(itertools.product(itertools.permutations(range(3)),itertools.permutations(range(2))))
def canon(A):
    best=None;chosen=None
    for rp,cp in perms:
        ri=[rp.index(i) for i in range(3)];ci=[cp.index(j) for j in range(2)]
        maps=[tuple(rp[a[ri[i]]] for i in range(3))+tuple(cp[a[3+ci[j]]] for j in range(2)) for a in A]
        key=tuple(sorted(set(maps)))
        if best is None or key<best:best=key;chosen=maps
    return best,chosen

reviews=[ROOT/'outputs/projective_local_retraction_root_review.json',
         ROOT/'outputs/general_two_by_three_root_review.json',
         ROOT/'outputs/eight_quotient_pure_bands_root_review.json',
         ROOT/'outputs/post17_source_joins_root_review.json',
         ROOT/'acyclic/outputs/nine_source8038_independent_review.json',
         ROOT/'monoid/certificates/general_two_by_three_actor_quotients_hostile_review.json',
         ROOT/'monoid/certificates/local_three_row_graph_hostile_review.json']
for p in reviews:
    d=read(p);assert str(d['status']).startswith('PASS');verify(d)
root_modules=read(reviews[0]);assert root_modules['remaining_of_eighty_M9']==[]
source=NINE/'sources_9.tsv';manifest_path=NINE/'manifest.json';manifest=read(manifest_path)
assert manifest['status']=='PASS_COMPLETE_ORDER9_POSITIVE_SOURCE_CATALOG_AND_GROUP_BISET_PORTIONS'
assert (manifest['positive_band_tables'],manifest['additional_C2_Rees_sources'],manifest['total_positive_ordinary_sources'])==(8044,2,8046)
family_bindings=[]
for rec in manifest['files']:
    if rec['file']=='sources_9.tsv' or ('_n9.' in rec['file'] and any(rec['file'].endswith(s) for s in ['.all.tsv','.positive.tsv','.independent_verified.json','.out'])):
        p=NINE/rec['file'];x=info(p);assert x['sha256']==rec['sha256'] and x['bytes']==rec['bytes'];family_bindings.append(x)
assert any(x==info(source) for x in family_bindings)
for fam in manifest['band_families']:
    assert fam['producer']['status']=='COMPLETE' and fam['independent_check']['status']=='PASS'
    assert fam['producer']['positive_H2_mod_65521']==fam['independent_check']['exact_positive_H2_Q']

projective_path=ROOT/'monoid/certificates/three_by_two_projective_rows_verified.json'
projective=read(projective_path);assert projective['status']=='PASS_EXACT_PROJECTIVE_ROW_SECTIONS_AND_BAND_QUOTIENT_SCOPE';verify(projective)
cert=read(Path(projective['producer_certificate']['path']));verify(cert['hull_scope'])
targets={};target_by_key={}
for rec in cert['records']:
    m,sid=rec['target_order'],rec['target_index']
    if m>9:continue
    T,K=rec['table'],rec['minimal_band'];A=actors(T,K,3,2);assert len(set(A))==m
    key,maps=canon(A);assert key not in targets
    targets[key]=(m,sid,T,K,maps);target_by_key[m,sid]=rec
accepted={tuple(x) for x in projective['projective_targets']}
general_path=ROOT/'converse/scope18/general_two_by_three_source_scope.json';general=read(general_path);verify(general)
general9=next(x for x in general['orders'] if x['order']==9)
assert general9['source_catalog']==info(source) and general9['total_qualifying']==129
two_by_three={}
with gzip.open(general['full_witnesses']['path'],'rt') as f:
    for line in f:
        rec=json.loads(line)
        if rec['order']==9:two_by_three[rec['source_index']]=rec
assert sorted(two_by_three)==general9['qualifying_source_indices']
local_path=ROOT/'converse/scope18/local_three_row_source_scope_verified.json';local=read(local_path);verify(local)
local_rows={x['source_index']:x for x in local['records']}
special_path=ROOT/'converse/scope18/nine_source8038_literal_binding.json';special=read(special_path);verify(special)

rows=[];shapes=collections.Counter();equations=0;associativity=0
for line in source.read_text().splitlines():
    z=line.split('\t');sid,m,r,c=map(int,z[:4]);assert sid==len(rows) and m==9
    word=list(map(int,z[4]));T=[word[9*i:9*i+9] for i in range(9)];K=list(map(int,z[5]));assert len(K)==r*c
    shapes[r,c]+=1
    for a in range(9):
        assert T[0][a]==T[a][0]==a
        for b in range(9):
            for d in range(9):assert T[T[a][b]][d]==T[a][T[b][d]];associativity+=1
    for i in range(r):
        for j in range(c):
            for k in range(r):
                for l in range(c):assert T[K[c*i+j]][K[c*k+l]]==K[c*i+l]
    A=actors(T,K,r,c)
    if (r,c)==(2,2):
        base=[(0,1,0,1)]+[(i,i,j,j) for i in range(2) for j in range(2)]
        if (1,0,1,0) in A:base.append((1,0,1,0))
        assert set(A)==set(base)
        H=[[base.index(tuple(a[b[i]] for i in range(2))+tuple(b[2+a[2+j]] for j in range(2))) for b in base] for a in base]
        rho=[base.index(a) for a in A];gate='general_two_by_two_actor_quotient';witness={'target_order':len(base),'quotient_map':rho}
    elif (r,c)==(2,3):
        rec=two_by_three[sid];assert rec['literal_table_sha256']==hashlib.sha256(bytes(word)).hexdigest()
        assert rec['band']==K and rec['row_actors']==[list(a[:2]) for a in A] and rec['column_actors']==[list(a[2:]) for a in A]
        H=rec['target_table'];rho=rec['actual_monoid_quotient'];gate='general_two_by_three_actor_quotient'
        witness={'target_name':rec['target_name'],'target_order':len(H),'quotient_map':rho}
    elif (r,c)==(3,2):
        key,maps=canon(A);h,tid,H,HK,hmaps=targets[key];inv={a:i for i,a in enumerate(hmaps)}
        rho=[inv[a] for a in maps]
        assert {rho[x] for x in K}==set(HK) and len({rho[x] for x in K})==6
        if (h,tid) in accepted:
            gate='projective_row_actor_image';witness={'target_order':h,'target_index':tid,'quotient_map':rho}
        else:
            assert h==9 and sid==tid and sid in [7956,8034,8037,8038]
            if sid in [7956,8034,8037]:
                assert local_rows[sid]['literal_table']==T
                assert all(T[a][b] in K for a in [7,8] for b in [7,8])
                gate='original_local_three_dimensional_algebra';witness={'character':[1,0,0],'radical_square_zero':True}
            else:
                assert sid==8038
                for i in range(3):
                    for j in range(2):
                        assert T[7][K[2*i+j]]==T[8][K[2*i+j]]==K[2*([0,0,2][i])+j]
                        assert T[K[2*i+j]][7]==K[2*i] and T[K[2*i+j]][8]==K[2*i+1]
                assert T[7][7]==T[8][7]==7 and T[7][8]==T[8][8]==8
                gate='source8038_all_states';witness={'source_index':sid}
    elif (r,c)==(2,4):
        assert sid==8042 and set(range(9))-set(K)=={0}
        gate='pure_two_by_four_six_state_rank_one_top';witness={'states':6,'required_fourth_betti_number':1};H=None;rho=None
    elif (r,c)==(4,2):
        assert sid==8043 and set(range(9))-set(K)=={0}
        gate='pure_two_column_all_states';witness={'rows':4,'columns':2};H=None;rho=None
    else:raise AssertionError((sid,r,c))
    if rho is not None:
        assert len(rho)==9 and rho[0]==0 and set(rho)==set(range(len(H)))
        for a in range(9):
            for b in range(9):assert rho[T[a][b]]==H[rho[a]][rho[b]];equations+=1
        e=K[0]
        assert {rho[T[a][e]] for a in range(9)}=={H[a][rho[e]] for a in range(len(H))}
        assert len({rho[T[a][e]] for a in range(9)})==r
    rows.append({'source_index':sid,'rows':r,'columns':c,'gate':gate,'witness':witness})
assert len(rows)==8044 and dict(shapes)=={(2,2):7784,(2,3):129,(3,2):129,(2,4):1,(4,2):1}
partition=dict(collections.Counter(x['gate'] for x in rows))
expected={'general_two_by_two_actor_quotient':7784,'general_two_by_three_actor_quotient':129,
 'projective_row_actor_image':125,'original_local_three_dimensional_algebra':3,'source8038_all_states':1,
 'pure_two_by_four_six_state_rank_one_top':1,'pure_two_column_all_states':1}
assert partition==expected and associativity==8044*729 and equations==8042*81

c2path=BASE/'monoid_two18_c2/complete_scope_independent_review_bindings.json';c2=read(c2path);verify(c2)
assert c2['status']=='PASS_C2_SOURCE18_COMPLETE_JOIN_AND_INDEPENDENT_REFEREE_BINDINGS'
c2full=read(Path(c2['own_complete_scope']['path']));verify(c2full)
c2row=next(x for x in c2full['profiles'] if x['profile']==[9,3,6])
assert c2row=={'profile':[9,3,6],'source_classes':2,'raw_actions':13229,'state_orbits':1913,'retained':546,'square_zero':406,'positive_H3':140,'wrong_H1':563,'wrong_H2':804}
target_path=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv';required=[]
for tid,line in enumerate(target_path.read_text().splitlines()[1:]):
    w=list(map(int,line.split('\t')[0]));T=[w[3*i:3*i+3] for i in range(3)]
    I=set.intersection(*[{T[T[a][x]][b] for a in range(3) for b in range(3)} for x in range(3)])
    if len({frozenset(T[a][x] for a in range(3)) for x in I})>1:
        assert I=={1,2} and all(T[a][b]==b for a in I for b in I);required.append({'target_index':tid,'table':T})
assert tid+1==7 and len(required)==1
proofs=[ROOT/'monoid/sections_positive_nine.tex',ROOT/'monoid/sections_projective_rows_actor_hulls.tex',
 ROOT/'converse/scope18/three_dimensional_local_row_graph.tex',ROOT/'converse/scope18/nine_source8038_all_states.tex',
 ROOT/'acyclic/notes/larger_pure_band_right_zero.tex',ROOT/'converse/scope18/two_column_band_graph_source_v2.tex']
result={'status':'PASS_COMPLETE_ORIENTED_NINE_THREE_SIX_ANALYTIC_BAND_AND_C2_JOIN',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[9,3,6],'program':info(Path(__file__)),
 'source_catalog':info(source),'positive_band_source_classes':8044,'nontrivial_minimal_group_source_classes':2,
 'total_positive_source_classes':8046,'complete_source_census':info(manifest_path),'census_family_file_bindings':family_bindings,
 'source_class_partition':partition,'source_rows':rows,'remaining_band_source_indices':[],
 'all_source_associativity_equations':associativity,'actual_quotient_multiplication_equations':equations,
 'projective_section_receipt':info(projective_path),'general_two_by_three_scope':info(general_path),
 'local_original_source_scope':info(local_path),'source8038_literal':info(special_path),
 'complete_C2_scope':info(c2path),'C2_profile_counts':c2row,
 'complete_ordinary_target_catalog':info(target_path),'ordinary_target_classes':7,'required_opposite_classes':required,
 'dependencies':[info(p) for p in reviews+proofs],'distinct_file_bindings_rehashed':len(bound),
 'scope_note':'Full8046-source(9,3,6) piece of the proved joint orientation. The three local cases are original source tables, so boundedness is used only for the actual hypothetical CP2 collage. Every actor-image transfer uses an unconditional all-state product theorem. The pure2x4 case uses the required b4=1 and6-state bound. The two nontrivial-group sources are supplied by the already complete independent finite census. No partial live stream is a premise.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
link=ROOT/'monoid/certificates/nine_three_six_complete.json';assert not link.exists();link.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'partition':partition,'C2_counts':c2row,'bindings':len(bound)}))
