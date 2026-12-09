#!/usr/bin/env python3
"""Exact runner derivative binding the additional source-seven theorem/control."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_seven_quotient')
parent=ROOT/'monoid/code/run_combined_small_corner_profile.py';new=ROOT/'monoid/code/run_seven_quotient_profile.py'
changes=[
 ("BASE=RUNS/'combined_small_corners'","BASE=RUNS/'combined_seven_quotient'"),
 ("parser.add_argument('--tag',default='combined')","parser.add_argument('--tag',default='triangular_quotient')"),
 ('assert profile in [[6,4,8],[7,3,8],[8,3,7],[9,3,6],[10,3,5],[10,4,4]]','assert profile==[7,3,8]'),
 ("deriv['status']=='PASS_EXACT_COMBINED_SMALL_CORNER_ENGINE_DERIVATIONS'","deriv['status']=='PASS_EXACT_TWO_PLUS_TWO_SEVEN_QUOTIENT_ENGINE_DERIVATIONS'"),
 ("for m,n,s in [[7,3,7],[6,4,7],[9,4,4]]","for m,n,s in [[7,3,7]]"),
 ('for expected,p in zip([[7,3,7],[6,4,7],[9,4,4]],control_paths):','for expected,p in zip([[7,3,7]],control_paths):'),
 ("control['status']=='PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'","control['status']=='PASS_SEVEN_QUOTIENT_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'"),
 ("assert retained=={0,2,4}\npartition=","assert retained=={0,2,4}\nliteral_path=ROOT/'converse/scope18/seven_source_three_literal_binding.json';literal_model=read(literal_path);verify(literal_model)\nassert literal_model['source_catalog']==grow['source'] and literal_model['source_index']==3\nassert list(map(int,source.read_text().splitlines()[3].split('\\t')[4]))==sum(deriv['canonical_table'],[])\nassert 3 in retained\nretained.remove(3)\npartition="),
 ("'retained_source_indices':sorted(retained)}","'retained_source_indices':sorted(retained),'triangular_seven_graph_quotient':1}"),
 ("'integral_idempotent_pair_whole_source_classes':len(pair_ids)}","'integral_idempotent_pair_whole_source_classes':len(pair_ids),'triangular_seven_graph_quotient_source_classes':1}"),
 ("ROOT/'acyclic/outputs/combined_small_corner_sources_independent_review.json']","ROOT/'acyclic/outputs/combined_small_corner_sources_independent_review.json',\n ROOT/'outputs/seven_source_three_root_review.json',ROOT/'monoid/certificates/seven_source_three_graph_proof_hostile_review.json',\n ROOT/'converse/scope18/seven_quotient_derivatives_hostile_review.json']"),
 ("graph_path,inventory_path,binding_path,deriv_path,build_path,extreme_path,pair_path,Path(__file__)","graph_path,inventory_path,binding_path,deriv_path,build_path,extreme_path,pair_path,literal_path,Path(__file__)"),
 ("The full positive band-source catalog is partitioned by the proved graph, actual semicentral and integral-pair reductions.","The full positive band-source catalog is partitioned by the proved graph, actual semicentral, integral-pair and triangular-seven graph-quotient reductions."),
 ("Complete jointly oriented band-source piece. A whole budget additionally needs the separately listed C2 source pieces.","Complete jointly oriented7/3/8 band-source piece using the separately controlled triangular-seven quotient gate. This order has no additional C2 source pieces.")]
# The same source path occurs twice: in the control binding and review binding.
text=parent.read_text();records=[]
for a,b in changes:
 assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b);records.append({'old':a,'new':b,'count':1})
a="monoid/code/control_combined_small_corners_v2.py";b="monoid/code/control_seven_quotient.py"
assert text.count(a)==2;text=text.replace(a,b);records.append({'old':a,'new':b,'count':2})
assert not new.exists();new.write_text(text)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
receipt={'status':'PASS_EXACT_FIFTEEN_RULE_SEVEN_QUOTIENT_RUNNER_DERIVATION','parent':info(parent),'new_source':info(new),'replacements':records,'program':info(Path(__file__))}
(OUT/'runner_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(info(new)))
