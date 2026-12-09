#!/usr/bin/env python3
"""Exact build/control wrapper derivatives; frozen predecessors remain intact."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_seven_quotient')
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
records=[]
def derive(parent_name,new_name,changes):
 parent=ROOT/'monoid/code'/parent_name;new=ROOT/'monoid/code'/new_name;assert not new.exists();text=parent.read_text()
 for old,replacement in changes:
  assert text.count(old)==1,(parent_name,old);text=text.replace(old,replacement)
 new.write_text(text);records.append({'parent':info(parent),'new_source':info(new),'replacements':[{'old':a,'new':b} for a,b in changes]})
derive('build_combined_small_corner_engines.py','build_seven_quotient_engines.py',[
 ("monoid_two18_oriented/combined_small_corners'", "monoid_two18_oriented/combined_seven_quotient'")])
canonical=json.loads((OUT/'engine_derivations.json').read_text())['canonical_table']
control_changes=[
 ("OUT=BASE/'combined_small_corners'", "OUT=BASE/'combined_seven_quotient'"),
 ('assert profile in [[7,3,7],[6,4,7],[9,4,4]]','assert profile==[7,3,7]'),
 (" source_gate[sid]=gate;source_witnesses[sid]=witness", " if sid==3:\n  assert T=="+repr(canonical)+"\n  assert not gate\n  gate='triangular_seven_graph_quotient_source_classes';witness={'a':5,'b':6,'e':1}\n source_gate[sid]=gate;source_witnesses[sid]=witness"),
 ("baseline_path=BASE/'graph_source_r3/control_m7_n3_s7.complete_verified.json'", "baseline_path=BASE/'combined_small_corners/control_m7_n3_s7.complete_verified.json'"),
 ("baseline['status']=='PASS_COMPLETE_R3_GRAPH_SOURCE_CONTROL_AND_EXACT_OLD_SUBSEQUENCES'", "baseline['status']=='PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'"),
 ("old=BASE/'graph_source_r3/control_m7_n3_s7'", "old=BASE/'combined_small_corners/control_m7_n3_s7'"),
 ("ROOT/'converse/scope18/nilpotent_four_idempotent_action_v2_hostile_review.json']", "ROOT/'converse/scope18/nilpotent_four_idempotent_action_v2_hostile_review.json',\n ROOT/'monoid/certificates/seven_source_three_graph_proof_hostile_review.json',\n ROOT/'acyclic/outputs/seven_source_three_reduction_independent_review.json']"),
 ("result={'status':'PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'", "result={'status':'PASS_SEVEN_QUOTIENT_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'")]
derive('control_combined_small_corners_v2.py','control_seven_quotient.py',control_changes)
receipt={'status':'PASS_EXACT_ONE_EDIT_BUILD_AND_EIGHT_EDIT_CONTROL_WRAPPERS','source_derivations':records,'program':info(Path(__file__))}
(OUT/'wrapper_derivations.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'new_sources':[x['new_source'] for x in records]}))
