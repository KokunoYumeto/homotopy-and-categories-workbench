#!/usr/bin/env python3
"""Exact55-source19-arrow projection; reopens the old state-limited rows.

All44 former finite3x2 rows and all11 former<=5-state2x4 rows are retained.
No optional new local-syzygy gate is used. The frozen P9 engines receive
one profile/source-count guard edit each, preserving every search predicate.
"""
from pathlib import Path
from collections import Counter
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/m10_r3_v2')
BASE.mkdir(parents=True,exist_ok=False)
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(Path(p).read_text())
oldpath=ROOT/'monoid/certificates/final_m10_projection_verified.json';old=read(oldpath)
assert old['status']=='PASS_EXACT_FORTY_FOUR_SOURCE_PROJECTION_AND_COMPLETE_PROOF_COMPLEMENT'
source=Path(old['full_source_catalog']['path']);assert info(source)==old['full_source_catalog']
lines=source.read_text().splitlines();assert len(lines)==157131
finite44=old['finite_original_source_indices']
extra11=old['new_gate_source_indices']['two_row_one_extra_at_most_five_states']
assert len(finite44)==44 and len(extra11)==11 and not(set(finite44)&set(extra11))
indices=sorted(finite44+extra11);assert len(set(indices))==55
new_partition=dict(old['full_source_partition_counts'])
assert new_partition.pop('finite_projected_scope')==44
assert new_partition.pop('two_row_one_extra_at_most_five_states')==11
new_partition['finite_projected_fifty_five_sources']=55
assert sum(new_partition.values())==157131
projected=[];mapping=[];shapes=Counter();assoc=0
for local,original in enumerate(indices):
    raw=lines[original];z=raw.split('\t');assert len(z)==8
    assert int(z[0])==original and int(z[1])==10
    r,c=map(int,z[2:4]);assert(r,c)==((3,2)if original in finite44 else(2,4))
    shapes[r,c]+=1
    word=z[4];assert len(word)==100
    T=[[ord(x)-48 for x in word[10*i:10*i+10]]for i in range(10)]
    assert all(0<=x<10 for row in T for x in row)
    K=[ord(x)-48 for x in z[5]];assert len(K)==r*c and len(set(K))==r*c
    for a in range(10):
        assert T[0][a]==T[a][0]==a
        for b in range(10):
            for d in range(10):assert T[T[a][b]][d]==T[a][T[b][d]];assoc+=1
    for i in range(r):
        for j in range(c):
            for k in range(r):
                for l in range(c):assert T[K[c*i+j]][K[c*k+l]]==K[c*i+l]
    z[0]=str(local);new='\t'.join(z)+'\n';projected.append(new)
    mapping.append({'local_index':local,'full_source_index':original,'rows':r,'columns':c,
                    'old_scope':'finite44'if original in finite44 else'reopened_two_row_at_most_five',
                    'full_line_sha256':hashlib.sha256((raw+'\n').encode()).hexdigest(),
                    'projected_line_sha256':hashlib.sha256(new.encode()).hexdigest()})
assert dict(shapes)=={(3,2):44,(2,4):11}and assoc==55000
projection=BASE/'sources_55.tsv';projection.write_text(''.join(projected))
flags=BASE/'proof_flags_55.tsv';flags.write_text('source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(55)))
oldguard='ck(M==9&&N==3&&(S==6||S==7)&&sources.size()==1&&sources[0].r==2&&sources[0].c==4,"exact pure P9 source projection");'
newguard='ck(M==10&&N==3&&(S==5||S==6)&&sources.size()==55,"exact fifty-five-source nineteen projection");'
derivations=[]
for tail in ['bisets.cpp','scope_check.cpp']:
    parent=ROOT/'monoid/code'/('p9_r3_nineteen_'+tail)
    new=ROOT/'monoid/code'/('m10_r3_nineteen_'+tail)
    text=parent.read_text();assert text.count(oldguard)==1
    result=text.replace(oldguard,newguard)
    if new.exists():assert new.read_text()==result
    else:new.write_text(result)
    assert result.replace(newguard,oldguard)==text
    derivations.append({'parent':info(parent),'new_source':info(new),
                        'replacements':[{'old':oldguard,'new':newguard}],
                        'inverse_reconstruction':True})
inputs=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
normalpath=inputs/'normal_forms_complete_manifest.json';normal=read(normalpath)
assert normal['status']=='PASS_COMPLETE_NO_FIXED_BAND_NORMAL_FORMS'
normal_inputs=[]
for r,c in [(3,2),(2,4)]:
    for s in [5,6]:
        family=next(x for x in normal['families']if(x['rows'],x['columns'],x['states'])==(r,c,s))
        tsv=inputs/f'band_r{r}_c{c}_s{s}.tsv';verified=inputs/f'band_r{r}_c{c}_s{s}.verified.json'
        full_family=read(verified)
        assert {k:full_family[k]for k in family}==family and info(tsv)['sha256']==family['tsv_sha256']
        assert len(tsv.read_text().splitlines())==family['normal_forms']
        normal_inputs.append({'rows':r,'columns':c,'states':s,'normal_forms':family['normal_forms'],
                              'input':info(tsv),'family_receipt':info(verified)})
dimensions=[]
for s in [5,6]:
    n1=9+2+s;n2=9**2+2**2+s*(9+2);n3=9**3+2**3+s*(9**2+9*2+2**2)
    assert n2<=256 and n3<=2048 and 13+s<32
    dimensions.append({'states':s,'arrows':13+s,'normalized_one_simplices':n1,
                       'normalized_pairs':n2,'normalized_triples':n3,
                       'literal_word_bits_required':13+s,'pair_capacity':256,'triple_capacity':2048})
reviews=[ROOT/'outputs/final44_projection_root_review.json',
         ROOT/'outputs/ten_three_five_complete_root_review.json',
         ROOT/'outputs/p9_r3_s7_execution_root_review.json']
assert all(read(p)['status'].startswith('PASS')for p in reviews)
proofs=[ROOT/'monoid/sections_averaged_minimal_group_bridge.tex',
        ROOT/'monoid/sections_projective_rows_actor_hulls.tex',
        ROOT/'converse/scope18/two_column_two_outside_graph.tex',
        ROOT/'acyclic/notes/larger_pure_band_right_zero.tex',
        ROOT/'monoid/sections_actor_quotient_compression.tex',
        ROOT/'converse/scope18/two_by_three_actor_quotients.tex']
result={'status':'PASS_EXACT_FIFTY_FIVE_SOURCE_NINETEEN_PROJECTION_AND_GUARD_DERIVATIONS',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
    'old_complete_projection':info(oldpath),'full_source_catalog':info(source),'full_source_classes':157131,
    'finite_source_classes':55,'finite_original_source_indices':indices,'local_to_full':mapping,
    'source_projection':info(projection),'zero_proof_flags':info(flags),'source_class_partition':new_partition,
    'reopened_old_state_limited_indices':extra11,'retained_old_finite_indices':finite44,
    'all_projected_associativity_equations':assoc,'source_derivations':derivations,
    'normal_forms_manifest':info(normalpath),'normal_form_inputs':normal_inputs,
    'complete_target_catalog':old['complete_target_catalog'],'dimension_controls':dimensions,
    'reviewed_predecessors':[info(p)for p in reviews],'proof_dependencies':[info(p)for p in proofs],
    'scope':'Exactly44 prior finite3x2 sources plus11 reopened2x4 sources. All remaining source gates are state-independent under the original bounded CP2 assumption or actual smaller-arrow reduction. S5 is a fresh control; S6 is the19-arrow frontier. No55-source finite computation is yet claimed. Fourteen local-group sources are removed separately by the new averaged-column theorem, not by oldS5 numerical receipts.'}
out=BASE/'projection_and_derivations_verified.json';out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':info(out),'source_classes':55,'reopened':extra11,'dimension_controls':dimensions}),flush=True)
