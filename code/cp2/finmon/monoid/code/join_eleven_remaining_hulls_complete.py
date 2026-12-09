#!/usr/bin/env python3
"""Exact complete proper14 / actual151 partition and whole eleven-three-five join.

No producer import. Every retained typed category is reconstructed from the
literal source/right/left inputs. Every frontier is joined to a supplied
projective full-row section. No higher-homology hint is a premise.
"""
from pathlib import Path
from datetime import datetime,timezone
import collections,csv,gzip,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
BASE=WORK/'remaining_faithful_hull_square11'
HULLS=WORK/'remaining_faithful_hulls11'
OUT=BASE/'remaining_hulls_complete_mixed_field_join.json'
assert not OUT.exists()
def ref(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
bindings={}
def verify(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:
            p=Path(value['path']);p=p if p.is_absolute() else ROOT/p;k=str(p)
            if k not in bindings:bindings[k]=ref(p)
            r=bindings[k];assert r['sha256']==value['sha256'],k
            if 'bytes' in value:assert r['bytes']==value['bytes'],k
        for v in value.values():verify(v)
    elif isinstance(value,list):
        for v in value:verify(v)
def load(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    x=json.loads(p.read_text());verify(x);return x
def expect(p,sha):
    assert ref(p)['sha256']==sha;return load(p)

root_ready=ROOT/'outputs/remaining_hulls165_root_review.json'
ready=expect(root_ready,'53b9684037c5ab659fce52c8937094a145d1b5ed8bd3a3c15efcc3dd08a1079a')
root_projective=ROOT/'outputs/four_row_projectivity_root_review.json'
rp=expect(root_projective,'19846aae7311fbabcf793118e19bde8847a726f31689ee3c2cedf79eef701afd')
assert ready['status'].startswith('PASS') and rp['status'].startswith('PASS')
input_path=BASE/'inputs_verified.json';inputs=load(input_path)
assert inputs['source_classes']==165
hull_path=HULLS/'faithful_hulls.json';hull_data=load(hull_path)['records']
hulls={h['global_index']:h for h in hull_data};assert set(hulls)==set(range(165))
source_families={f['order']:f for f in inputs['source_families']}
source_tables={};source_indices={};source_lines=0
for m,family in source_families.items():
    lines=Path(family['sources']['path']).read_bytes().splitlines(keepends=True)
    assert len(lines)==family['source_classes']==len(family['local_to_hull'])
    source_tables[m]={};source_indices[m]={}
    for i,(line,link) in enumerate(zip(lines,family['local_to_hull'])):
        assert link['local_index']==i and hashlib.sha256(line).hexdigest()==link['line_sha256']
        h=hulls[link['hull_index']];z=line.decode().rstrip('\n').split('\t')
        assert list(map(int,z[:4]))==[i,m,*h['shape']]
        assert z[4]==''.join(chr(48+x) for row in h['table'] for x in row)
        assert [ord(c)-48 for c in z[5]]==h['minimal_band']
        assert z[6]==''.join(str(y) for a in h['actors'] for y in a['row'])
        assert z[7]==''.join(str(y) for a in h['actors'] for y in a['column'])
        source_tables[m][i]=h['table'];source_indices[m][i]=h['global_index'];source_lines+=1
    assert Path(family['zero_flags']['path']).read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(len(lines)))
assert source_lines==165

projective_path=HULLS/'four_row_projectivity_verified.json';projective=load(projective_path)
section_path=HULLS/'four_row_projectivity_sections.json';sections=load(section_path)
section_map={s['hull_index']:s for s in sections['records'] if s['projective_section_found']}
positive={h['hull_index'] for h in projective['projective_hulls']}
assert set(section_map)==positive and len(positive)==109
projective_join_path=HULLS/'four_row_projectivity_input_scope_join.json';pj=load(projective_join_path)
assert len(pj['rows'])==165 and len(pj['proper_image_remaining'])==3 and len(pj['actual_equal_order_remaining'])==53

target_path=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
targets=[]
with target_path.open() as f:
    next(f)
    for line in f:
        word=line.split()[0];assert len(word)==9
        targets.append([[ord(word[3*i+j])-48 for j in range(3)] for i in range(3)])
assert len(targets)==7
r3=[i for i,t in enumerate(targets) if all(t[a][b]==b for a in (1,2) for b in (1,2))]
assert r3==[3];target_index=r3[0]
def decode(code,s):
    out=[]
    for _ in range(s):out.append(code%s);code//=s
    assert code==0;return out
def literal_word(A,B,R,L,m,n,s):
    N=m+n+s
    domain=[0,1]+[0]*(m-1)+[1]*(n-1)+[0]*s
    codomain=[0,1]+[0]*(m-1)+[1]*(n-1)+[1]*s
    ma=[0]+list(range(2,m+1));na=[1]+list(range(m+1,m+n))
    T=[[-1]*N for _ in range(N)]
    for a in range(N):T[a][domain[a]]=a;T[codomain[a]][a]=a
    for a in range(m):
        for b in range(m):T[ma[a]][ma[b]]=ma[A[a][b]]
    for a in range(n):
        for b in range(n):T[na[a]][na[b]]=na[B[a][b]]
    for x in range(s):
        for a in range(1,m):T[m+n+x][ma[a]]=m+n+R[a][x]
        for a in range(1,n):T[na[a]][m+n+x]=m+n+L[a][x]
    return [''.join(map(str,domain)),''.join(map(str,codomain)),
            ''.join('.' if x<0 else chr(48+x) for row in T for x in row)]

branch_paths=[BASE/'proper_root_reviewed1/complete_verified.json',BASE/'actual_root_reviewed1/complete_verified.json']
expected_hashes=['2ffc0c0c8b67fbfd77014dae5515d422b898abdf33a718afaba275c79857c302',
                 '0c8707b59b1925ebafb62645ef6188ff2f5ac0f29bd705a9642bae622089a2a6']
all_frontiers=[];piece_results=[];totals=collections.Counter();stage_count=0
for branch_path,sha in zip(branch_paths,expected_hashes):
    branch=expect(branch_path,sha);proper=branch['mode']=='proper'
    expected_profiles=[[m,3,s] for m in (9,10) for s in range(2,6)] if proper else [[11,3,5]]
    assert branch['profiles']==expected_profiles and [p['profile'] for p in branch['pieces']]==expected_profiles
    assert branch['source_classes']==(14 if proper else 151)
    assert branch['inputs']==ref(input_path)
    assert branch['status']==('COMPLETE_PROPER14_REMAINING_HULL_SQUARE_SCOPE' if proper else 'COMPLETE_EQUAL_ORDER151_UNPRUNED_S5_SQUARE_SCOPE')
    pre=load(branch['prelaunch']['path']);assert pre['profiles']==expected_profiles
    assert ref(root_ready) in pre['reviews']
    branch_exits=[]
    for piece in branch['pieces']:
        m,n,s=piece['profile'];p,c,l,j=[piece[k] for k in ('producer','scope','literal','stream_join')]
        prefix=branch_path.parent/f'm{m}_n{n}_s{s}'
        assert piece['source_family']==source_families[m]
        assert p['status']=='COMPLETE' and c['status']==l['status']==j['status']=='PASS'
        assert p['scope_mode']==c['scope_mode']=='faithful_hull_square_only_no_higher_homology_or_retract_prunes'
        for k in ('profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
                  'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3',
                  'unexcluded','proper_biset_retracts','analytic_scope_gates'):
            assert p[k]==c[k],k
        assert p['analytic_scope_gates']=={} and p['positive_H3']==p['proper_biset_retracts']==0
        assert c['analytically_omitted_left_records']==c['analytically_omitted_left_scopes']==0
        for stage in ('producer','scope','literal','stream_join'):
            e=piece['executions'][stage];assert e['observed_exit_code']==0
            name='link' if stage=='stream_join' else stage
            assert load(Path(str(prefix)+'.'+name+'.exit.json'))==e
            branch_exits.append(e);stage_count+=1
        rights={};right_aggregate=collections.Counter()
        right_path=Path(str(prefix)+'.right_actions.tsv.gz')
        with gzip.open(right_path,'rt') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                rid=int(row['right_index']);sid=int(row['source_index']);band=int(row['band_index'])
                assert rid==len(rights) and sid in source_tables[m] and row['gate']=='enumerate'
                codes=list(map(int,row['maps_codes'].split(',')));assert len(codes)==m
                aut=int(row['right_aut']);band_aut=int(row['band_aut']);weight=int(row['orbit_weight'])
                assert aut>0 and band_aut%aut==0 and weight==band_aut//aut
                rights[rid]=(sid,[decode(a,s) for a in codes],aut)
                right_aggregate[sid,band,'orbits']+=1;right_aggregate[sid,band,'weight']+=weight
        assert len(rights)==p['right_action_state_orbits']==j['right_action_orbits_read']
        right_scopes=set();raw_right=0
        with gzip.open(Path(str(prefix)+'.right_scopes.tsv.gz'),'rt') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                sid=int(row['source_index']);band=int(row['band_index']);key=(sid,band)
                assert key not in right_scopes;right_scopes.add(key)
                assert int(row['active_targets'])==1
                assert int(row['right_orbits'])==right_aggregate[sid,band,'orbits']
                assert int(row['raw_right_actions'])==int(row['weight_sum'])==right_aggregate[sid,band,'weight']
                raw_right+=int(row['raw_right_actions'])
        band_counts={tuple(f['shape']):f['normal_forms'] for f in inputs['band_families'] if f['states']==s}
        assert right_scopes=={(sid,b) for sid,g in source_indices[m].items() for b in range(band_counts[tuple(hulls[g]['shape'])])}
        assert raw_right==p['raw_right_actions_over_band_forms']
        counts=collections.Counter();left_aggregate=collections.Counter();ordered=hashlib.sha256();frontier_lines=[]
        cert_path=Path(str(prefix)+'.certificates.tsv.gz');left_path=Path(str(prefix)+'.left_actions.tsv.gz')
        with gzip.open(cert_path,'rb') as certificates,gzip.open(left_path,'rt') as left:
            assert next(certificates)==b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
            last=-1
            for left_row in csv.DictReader(left,delimiter='\t'):
                rid=int(left_row['right_index']);target=int(left_row['target_index']);reason=int(left_row['reason'])
                assert rid>=last and rid in rights and target==target_index;last=rid
                assert reason in (0,1,2,4)
                sid,R,aut=rights[rid];stab=int(left_row['stabilizer']);assert stab>0 and aut%stab==0
                key=(rid,target)
                left_aggregate[*key,'orbits']+=1;left_aggregate[*key,'weight']+=aut//stab
                left_aggregate[*key,'reason'+str(reason)]+=1;counts['bisets']+=1
                if reason==0:assert int(left_row['H1'])!=0;counts['wrong_H1']+=1;continue
                if reason==1:assert int(left_row['H1'])==0 and int(left_row['H2'])!=1;counts['wrong_H2']+=1;continue
                assert int(left_row['H1'])==0 and int(left_row['H2'])==1
                line=next(certificates);assert line.endswith(b'\n');z=line.decode().rstrip('\n').split('\t');assert len(z)==6
                L=[list(range(s))]+[decode(int(a),s) for a in left_row['maps_codes'].split(',')]
                word=literal_word(source_tables[m][sid],targets[target],R,L,m,n,s)
                assert z[:4]==word+[str(reason)]
                assert int(z[4],16)>0
                ordered.update(('\t'.join(z[:4])+'\n').encode())
                ordinal=counts['retained'];counts['retained']+=1
                if reason==2:
                    int(z[5],16);counts['F2zero']+=1
                else:
                    assert not proper and z[5]=='-'
                    global_id=source_indices[m][sid];assert global_id in positive and hulls[global_id]['shape']==[4,2]
                    section=section_map[global_id]
                    table_sha=hashlib.sha256(json.dumps(source_tables[m][sid],separators=(',',':')).encode()).hexdigest()
                    assert section['literal_table_sha256']==table_sha and section['full_row_dimension']==3
                    all_frontiers.append({'profile':[m,n,s],'certificate_ordinal_zero_based':ordinal,
                        'certificate_line_sha256':hashlib.sha256(line).hexdigest(),'right_index':rid,
                        'source_local_index':sid,'source_global_hull_index':global_id,
                        'source_table_sha256':table_sha,'projective_section_hull_index':global_id,
                        'literal_prefix_sha256':hashlib.sha256(('\t'.join(z[:4])+'\n').encode()).hexdigest(),
                        'resolution':'unconditional_rational_projective_full_row_two_column_theorem'})
                    counts['Qzero']+=1;frontier_lines.append(line)
            assert next(certificates,None) is None
        assert Path(str(prefix)+'.potentials.tsv').read_bytes()==b''.join(frontier_lines)
        left_scopes=set();raw_left=0
        with gzip.open(Path(str(prefix)+'.left_scopes.tsv.gz'),'rt') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                key=(int(row['right_index']),int(row['target_index']));assert key not in left_scopes;left_scopes.add(key)
                assert int(row['state_orbits'])==left_aggregate[*key,'orbits']
                assert int(row['weight_sum'])==int(row['raw_left_actions'])==left_aggregate[*key,'weight']
                assert int(row['retained'])==left_aggregate[*key,'reason2']+left_aggregate[*key,'reason4']
                assert int(row['square_zero'])==left_aggregate[*key,'reason2']
                assert int(row['unexcluded'])==left_aggregate[*key,'reason4']
                assert int(row['positive_H3'])==int(row['proper_retracts'])==0
                raw_left+=int(row['raw_left_actions'])
        assert left_scopes=={(rid,target_index) for rid in rights}
        assert raw_left==p['raw_left_actions'] and len(left_scopes)==p['left_action_scopes']
        assert counts['bisets']==p['biset_state_orbits']==j['action_orbits_read']
        assert counts['retained']==p['retained']==l['records']==j['retained_literal_categories_matched']
        assert counts['F2zero']==p['square_zero']==l['square_zero']
        assert counts['Qzero']==p['unexcluded']==l['unexcluded_records']
        assert counts['wrong_H1']==p['wrong_H1'] and counts['wrong_H2']==p['wrong_H2']
        assert counts['retained']==counts['F2zero']+counts['Qzero']
        assert ordered.hexdigest()==j['ordered_literal_prefix_sha256']
        counts['rights']=len(rights);totals.update(counts)
        piece_results.append({'profile':[m,n,s],'counts':dict(counts),'retained_ordered_prefix_sha256':ordered.hexdigest(),
            'complete_record_partition':True,'right_and_left_scope_weights_match':True,
            'compressed_streams_consumed_through_EOF':True,'branch_receipt':ref(branch_path)})
    assert branch_exits==branch['observed_stages']

assert stage_count==36 and totals['F2zero']==21065 and totals['Qzero']==76 and totals['retained']==21141
assert totals['rights']==6375 and totals['bisets']==79218
frontier_counts=collections.Counter((r['source_local_index'],r['source_global_hull_index']) for r in all_frontiers)
assert frontier_counts=={(96,109):38,(127,140):38}
old_three_path=WORK/'faithful_hull_square11/split_branches/eleven_three_by_two_complete.json'
old_three=load(old_three_path)
old_three_root=ROOT/'outputs/eleven_three_by_two_complete_root_review.json'
old_root=expect(old_three_root,'908911ffc368207569c3b16dc6f0d9f088bb2d16d16bb79afb01a2afe8193522')
assert old_root['status'].startswith('PASS')
proofs=[ROOT/'monoid'/p for p in (
 'sections_oriented19_eleven_three_five.tex','sections_eleven_remaining_band_reduction.tex',
 'sections_remaining_faithful_hulls11_v2.tex','sections_remaining_hull_band_acts.tex',
 'sections_band_quotient_integral_low_degree.tex','sections_remaining_four_row_projective.tex',
 'sections_remaining_four_row_projective_scope.tex','sections_projective_rows_actor_hulls.tex',
 'sections_faithful_hull_fixed_states.tex','sections_two_row_five_state_actor_classes.tex',
 'sections_averaged_minimal_group_bridge.tex')]
proofs.append(ROOT/'converse/scope18/affine_act_gates.tex')
result={'status':'PASS_WHOLE_NINETEEN_ELEVEN_THREE_FIVE','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(Path(__file__)),'profile':[11,3,5],
 'finite_branch_receipts':[ref(p) for p in branch_paths],
 'root_engine_readiness':ref(root_ready),'root_projective_section_adoption':ref(root_projective),
 'inputs':ref(input_path),'complete_hull_data':ref(hull_path),
 'independent_section_certificate':ref(projective_path),'projective_input_join':ref(projective_join_path),
 'already_completed_three_by_two_family':ref(old_three_path),'three_by_two_root_review':ref(old_three_root),
 'proofs':[ref(p) for p in proofs],'observed_zero_stage_exits':stage_count,
 'wrapper_observations':[{'session':89579,'observed_exit_code':0,'tool_chunk':'cb193e'},
                         {'session':50580,'observed_exit_code':0,'tool_chunk':'4838ef'}],
 'pieces':piece_results,'totals':dict(totals),'frontier_records':all_frontiers,
 'frontier_counts':[{'source_local_index':a,'global_hull_index':b,'records':n} for (a,b),n in sorted(frontier_counts.items())],
 'proper_branch_frontiers':0,'actual_branch_frontiers_resolved_by_Q_projectivity':76,
 'higher_homology_adapter_executed':False,'higher_homology_hints_used_as_premises':False,
 'file_bindings':list(bindings.values()),
 'scope':'Complete one triangular two-object budget(11,3,5), using the stated algebraic source-shape and small-opposite reductions. The proper14 branch uses only low homology and F2 squares. The equal-order151 branch uses20357 F2 primitives plus76 unconditional rational projective-row obstructions. No original order11 census, other19 budget or global19 decision is claimed.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(ref(OUT)));print(json.dumps({'status':result['status'],'totals':dict(totals),'frontiers':result['frontier_counts']}),flush=True)
