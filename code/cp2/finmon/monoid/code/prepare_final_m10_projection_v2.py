#!/usr/bin/env python3
"""Exact44-source finite remainder, with a bijection into the complete catalog."""
from pathlib import Path
import collections,datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=RUNS/'final_m10_projection/retry_verified_inputs';OUT.mkdir(exist_ok=False)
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
proof_reviews=[ROOT/'outputs/refined_engine_sources_root_review.json',
 ROOT/'outputs/actor_quotient_compression_root_review.json',
 ROOT/'outputs/general_two_by_three_root_review.json',
 ROOT/'outputs/projective_local_retraction_root_review.json',
 ROOT/'outputs/eight_residual_families_root_review.json',
 ROOT/'outputs/two_by_four_root_review.json',
 ROOT/'outputs/eight_quotient_pure_bands_root_review.json']
for p in proof_reviews:
    # The full2x2 review has a large literal quotient list. Its exact root digest
    # is sufficient here; the source table predicate is independently rebuilt.
    if p.name=='actor_quotient_compression_root_review.json':
        assert info(p)['sha256']=='e03079919bc07321ff16f34c91fc77d937fdf5daf0177328fbc1abe842624ed1';continue
    d=read(p);assert str(d['status']).startswith('PASS');verify(d)
flags_path=RUNS/'refined_small_corners/proof_flags_verified.json';flags=read(flags_path);verify(flags)
old=next(x for x in flags['orders'] if x['order']==10)
assert old['source_rows']==157131 and old['after_stable_and_family']==29975
retained=set(old['remaining_indices_before_other_theorems']);assert len(retained)==29975
source=Path(old['source']['path']);assert info(source)==old['source']
proj_path=ROOT/'monoid/certificates/three_by_two_projective_rows_verified.json';proj=read(proj_path);verify(proj)
projective=set(proj['covered_sources']['10']['indices']);assert len(projective)==1372
remaining52=set(proj['remaining_sources']['10']['indices']);assert len(remaining52)==52
hull_path=ROOT/'monoid/certificates/three_by_two_actor_hulls_complete.json';hull=read(hull_path);verify(hull)
special={sid for group in hull['target_groups'] if (group['target_order'],group['target_index'])==(9,8038)
         for m,sid in group['sources'] if m==10}
assert len(special)==8 and special<=remaining52
required=remaining52-special;assert len(required)==44

groups=collections.defaultdict(list);projected=[];mapping=[];literal_equations=0
for line in source.read_text().splitlines():
    z=line.split('\t');sid,m,r,c=map(int,z[:4]);assert m==10
    if sid not in retained:gate='previous_complete_refined_source_proofs'
    elif (r,c)==(2,2):gate='general_two_by_two_all_states'
    elif (r,c)==(2,3):gate='general_two_by_three_all_states'
    elif sid in projective:
        assert (r,c)==(3,2);gate='projective_row_actor_image'
    elif sid in special:
        assert (r,c)==(3,2);gate='source8038_actor_image'
    elif (r,c)==(2,4):
        assert r*c+2==10;gate='two_row_one_extra_at_most_five_states'
    elif (r,c)==(4,2):
        assert r*c+2==10;gate='two_column_two_outside_bounded_graph'
    elif (r,c)==(3,3):
        assert r*c+1==10;gate='pure_band_fourth_betti_multiple_two'
    else:
        assert (r,c)==(3,2) and sid in required
        gate='finite_projected_scope';local_id=len(projected)
        w=list(map(int,z[4]));T=[w[10*i:10*i+10] for i in range(10)]
        for a in range(10):
            assert T[0][a]==T[a][0]==a
            for b in range(10):
                for d in range(10):assert T[T[a][b]][d]==T[a][T[b][d]];literal_equations+=1
        changed=[str(local_id)]+z[1:];projected.append('\t'.join(changed)+'\n')
        mapping.append({'local_index':local_id,'full_catalog_index':sid,'source_order':10,'minimal_shape':[3,2],
                        'original_line_sha256':hashlib.sha256((line+'\n').encode()).hexdigest(),
                        'projected_line_sha256':hashlib.sha256(projected[-1].encode()).hexdigest()})
    groups[gate].append(sid)
assert sid+1==157131 and set(groups['finite_projected_scope'])==required and len(projected)==44
counts={k:len(v) for k,v in groups.items()}
assert counts=={'previous_complete_refined_source_proofs':127156,'general_two_by_two_all_states':27437,
 'general_two_by_three_all_states':1088,'projective_row_actor_image':1372,'source8038_actor_image':8,
 'finite_projected_scope':44,'two_row_one_extra_at_most_five_states':11,
 'two_column_two_outside_bounded_graph':14,'pure_band_fourth_betti_multiple_two':1}
assert sum(counts.values())==157131 and literal_equations==44000
source44=OUT/'sources_44.tsv';source44.write_text(''.join(projected))
zero_flags=OUT/'proof_flags_44.tsv';zero_flags.write_text('source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(44)))
target=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
inputs=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
normal_manifest=inputs/'normal_forms_complete_manifest.json';normal=read(normal_manifest);verify(normal)
filtered_binding=RUNS/'input_build_bindings_verified.json';verify(read(filtered_binding))
normal_inputs=[]
for s in [4,5]:
    p=inputs/f'band_r3_c2_s{s}.tsv'
    assert str(p) in bound and bound[str(p)]==info(p)
    normal_inputs.append(info(p))
result={'status':'PASS_EXACT_FORTY_FOUR_SOURCE_PROJECTION_AND_COMPLETE_PROOF_COMPLEMENT',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
 'full_source_catalog':info(source),'full_source_classes':157131,'previous_source_scope':info(flags_path),
 'previous_remaining_source_classes':29975,'full_source_partition_counts':counts,
 'new_gate_source_indices':{k:v for k,v in groups.items() if k!='previous_complete_refined_source_proofs'},
 'projective_source_scope':info(proj_path),'actor_hull_scope':info(hull_path),
 'removed_source8038_preimages':sorted(special),'finite_original_source_indices':sorted(required),
 'finite_source_count':44,'projection':info(source44),'zero_proof_flags':info(zero_flags),'local_to_full':mapping,
 'all_projected_associativity_equations':literal_equations,'complete_target_catalog':info(target),
 'normal_forms_manifest':info(normal_manifest),'normal_form_inputs':normal_inputs,'filtered_input_binding':info(filtered_binding),
 'reviewed_dependencies':[info(p) for p in proof_reviews],'verified_bindings':list(bound.values()),
 'scope':'The source projection changes only each row index. All multiplication tables, minimal-band coordinates and actor fields are unchanged. Its44 local indices map bijectively to the exact unexcluded complement. S4 is a closed control and S5 is the final18-arrow target. The14 nontrivial-minimal-group sources remain separately closed. No action DFS or equation is changed.'}
p=OUT/'projection_verified.json';p.write_text(json.dumps(result,indent=2)+'\n')
logical=ROOT/'monoid/certificates/final_m10_projection_verified.json';assert not logical.exists();logical.symlink_to(p)
print(json.dumps({'receipt':info(p),'partition':counts,'removed8038':sorted(special),'finite':sorted(required)}))
