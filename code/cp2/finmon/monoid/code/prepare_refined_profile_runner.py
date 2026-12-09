#!/usr/bin/env python3
"""Exact successor of the reviewed complete-stage profile runner."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners')
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
parent=ROOT/'monoid/code/run_combined_small_corner_profile.py';child=ROOT/'monoid/code/run_refined_small_corner_profile.py';assert not child.exists()
s=parent.read_text();start=s.index('all_ids=set(range(');end=s.index('\n# Numerical controls',start)
old_partition=s[start:end]
new_partition='''all_ids=set(range(grow['source_rows']));graph_ids=set();stable_ids=set();family_ids=set()
with flags.open() as f:
 assert next(f)=='source_index\\tproof_mask\\n'
 for i,line in enumerate(f):
  sid,value=map(int,line.split());assert sid==i and 0<=value<8
  if value&1 and (N==3 or S<=4):graph_ids.add(sid)
  if value&2 and (N==3 or S<=4):stable_ids.add(sid)
  if value&4 and N==3:family_ids.add(sid)
 assert i+1==grow['source_rows']
extreme_ids=set(erow['source_reducible_indices'])-graph_ids
pair_ids=set(prow['pair_reducible_indices'])-graph_ids-extreme_ids
retained=all_ids-graph_ids-extreme_ids-pair_ids
assert sorted(retained)==prow['r3_remaining_indices']
assert stable_ids<=retained;retained-=stable_ids
assert family_ids<=retained;retained-=family_ids
assert sorted(retained)==flag_order['remaining_indices_before_other_theorems']
pure_two_column_ids=set()
for line in source.read_text().splitlines():
 z=line.split('\\t');sid,m,r,c=map(int,z[:4]);assert m==M
 if sid in retained and N==3 and c==2 and M==r*c+1:pure_two_column_ids.add(sid)
retained-=pure_two_column_ids
assert len(retained)=={8:69,9:1503,10:29975}[M]
assert graph_ids|extreme_ids|pair_ids|stable_ids|family_ids|pure_two_column_ids|retained==all_ids
partition={'all':len(all_ids),'graph_whole_source':len(graph_ids),'semicentral_after_graph':len(extreme_ids),
 'integral_pair_after_previous':len(pair_ids),'stable_syzygy_after_previous':len(stable_ids),
 'triangular_family_after_previous':len(family_ids),'pure_two_column_band_after_previous':len(pure_two_column_ids),
 'finite_source_classes':len(retained),'retained_source_indices':sorted(retained)}
expected_gates={'projective_or_local_graph_whole_source_classes':len(graph_ids),
 'semicentral_retract_whole_source_classes':len(extreme_ids),
 'integral_idempotent_pair_whole_source_classes':len(pair_ids),
 'stable_syzygy_graph_whole_source_classes':len(stable_ids),
 'triangular_family_graph_whole_source_classes':len(family_ids),
 'two_column_pure_band_graph_whole_source_classes':len(pure_two_column_ids)}
'''
changes=[
 ("BASE=RUNS/'combined_small_corners'","BASE=RUNS/'refined_small_corners'"),
 ("parser.add_argument('--tag',default='combined')","parser.add_argument('--tag',default='refined_proofs')"),
 ('assert profile in [[6,4,8],[7,3,8],[8,3,7],[9,3,6],[10,3,5],[10,4,4]]','assert profile in [[8,3,7],[9,3,6],[10,3,5]]'),
 ("source,flags=Path(grow['source']['path']),Path(grow['flags']['path'])","source=Path(grow['source']['path'])\nflag_manifest_path=BASE/'proof_flags_verified.json';flag_manifest=read(flag_manifest_path);verify(flag_manifest)\nassert flag_manifest['status']=='PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS'\nflag_order=next(x for x in flag_manifest['orders'] if x['order']==M)\nassert flag_order['source']==grow['source']\nflags=Path(flag_order['proof_flags']['path'])"),
 ('PASS_EXACT_COMBINED_SMALL_CORNER_ENGINE_DERIVATIONS','PASS_EXACT_FIVE_PLUS_FIVE_REFINED_SMALL_CORNER_ENGINE_DERIVATIONS'),
 ("control_paths=[BASE/f'control_m{m}_n{n}_s{s}.complete_verified.json' for m,n,s in [[7,3,7],[6,4,7],[9,4,4]]]","control_paths=[BASE/f'control_m{m}_n{n}_s{s}.complete_verified.json' for m,n,s in [[7,3,7],[9,4,4]]]"),
 ('for expected,p in zip([[7,3,7],[6,4,7],[9,4,4]],control_paths):','for expected,p in zip([[7,3,7],[9,4,4]],control_paths):'),
 ('PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS','PASS_REFINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'),
 ('PASS_COMBINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS','PASS_REFINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS'),
 ("assert control['program']['sha256']==info(ROOT/'monoid/code/control_combined_small_corners_v2.py')['sha256']","assert control['program']['sha256']==info(ROOT/'monoid/code/control_refined_small_corners.py')['sha256']"),
 (old_partition,new_partition),
 (" ROOT/'acyclic/outputs/combined_small_corner_sources_independent_review.json']"," ROOT/'acyclic/outputs/combined_small_corner_sources_independent_review.json',\n ROOT/'outputs/stable_syzygy_sources_root_review.json',ROOT/'outputs/seven_triangular_family_root_review.json',\n ROOT/'outputs/post17_source_joins_root_review.json',ROOT/'outputs/seven_all_states_root_review.json',\n ROOT/'outputs/refined_engine_sources_root_review.json',ROOT/'acyclic/outputs/refined_small_corner_sources_independent_review.json',\n ROOT/'converse/scope18/refined_wrappers_hostile_review.json',ROOT/'converse/scope18/refined_control_data_independent_audit.json']"),
 ("for ref in [build['builds'][0]['source'],build['builds'][2]['source'],info(ROOT/'monoid/code/control_combined_small_corners_v2.py'),info(Path(__file__)),info(extreme_path),info(pair_path)]:","for ref in [build['builds'][0]['source'],build['builds'][2]['source'],info(ROOT/'monoid/code/control_refined_small_corners.py'),info(Path(__file__)),info(extreme_path),info(pair_path),info(flag_manifest_path)]:"),
 ('[graph_path,inventory_path,binding_path,deriv_path,build_path,extreme_path,pair_path,Path(__file__)]+control_paths+fixed_reviews+args.review','[graph_path,flag_manifest_path,inventory_path,binding_path,deriv_path,build_path,extreme_path,pair_path,Path(__file__)]+control_paths+fixed_reviews+args.review'),
 ('The full positive band-source catalog is partitioned by the proved graph, actual semicentral and integral-pair reductions.','The full positive band-source catalog is partitioned by the proved graph, actual semicentral, integral-pair, stable-syzygy, triangular-family and pure-two-column-band reductions.'),
 ("print(json.dumps({'status':result['status'],'profile':profile,'partition':partition,'producer':prod}),flush=True)","print(json.dumps({'status':result['status'],'profile':profile,'partition':{k:v for k,v in partition.items() if k!='retained_source_indices'},'producer':prod}),flush=True)")]
for old,new in changes:assert s.count(old)==1,old;s=s.replace(old,new)
child.write_text(s)
result={'status':'PASS_EXACT_SIXTEEN_EDIT_REFINED_PROFILE_RUNNER_DERIVATION','parent':info(parent),'new_source':info(child),
 'replacements':[{'old':a,'new':b} for a,b in changes],'program':info(Path(__file__)),
 'scope':'Only the three still-open orientedN3budgets. Both complete controls and all current source/flag/proof/root/peer hashes must match before launch; no old partial computation is consumed. No production has been launched by this derivation.'}
p=BASE/'runner_derivation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'source':info(child),'derivation':info(p)}))
