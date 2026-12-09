#!/usr/bin/env python3
"""Separate exact controlled wrappers for the frozen five-edit broad engines."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners')
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def derive(parent,child,changes):
 assert not child.exists();s=parent.read_text()
 for c in changes:
  assert s.count(c['old'])==1,c['old'];s=s.replace(c['old'],c['new'])
 child.write_text(s);return {'parent':info(parent),'new_source':info(child),'replacements':changes}
records=[]
records.append(derive(ROOT/'monoid/code/build_seven_quotient_engines_O1.py',ROOT/'monoid/code/build_refined_small_corner_engines.py',[
 {'old':"monoid_two18_oriented/combined_seven_quotient",'new':"monoid_two18_oriented/refined_small_corners"},
 {'old':"'_O1_retry2'",'new':"'_O1_GC'"},
 {'old':"command=['g++','-O1','-std=c++17'",'new':"command=['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096','-std=c++17'"}]))
parent=ROOT/'monoid/code/control_seven_quotient.py';s=parent.read_text()
old_start=s.index('baseline_exec={};baseline_receipt=None');old_end=s.index('def oldpath(suffix)',old_start)
old_baseline=s[old_start:old_end]
new_baseline='''baseline_path=BASE/f'combined_small_corners/control_m{M}_n{N}_s{S}.complete_verified.json'
baseline=read(baseline_path);verify(baseline)
assert baseline['status']=='PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'
assert baseline['profile']==profile and all(x['observed_exit_code']==0 for x in baseline['executions'].values())
old=BASE/f'combined_small_corners/control_m{M}_n{N}_s{S}'
oldprod=baseline['producer'];baseline_receipt=info(baseline_path)
'''
start=s.index(' if sid==3:');end=s.index(' source_gate[sid]=gate;',start);old_seven=s[start:end]
new_seven=''' if not gate and (proof_masks[sid]&2) and (N==3 or S<=4):
  gate='stable_syzygy_graph_whole_source_classes';witness={'proof_mask':proof_masks[sid]}
 if not gate and (proof_masks[sid]&4) and N==3:
  gate='triangular_family_graph_whole_source_classes';witness={'proof_mask':proof_masks[sid]}
 if not gate and N==3 and row['shape'][1]==2 and M==row['shape'][0]*row['shape'][1]+1:
  gate='two_column_pure_band_graph_whole_source_classes';witness={'literal_pure_band_shape':row['shape']}
'''
old_reviews=s[s.index('review_paths=['):s.index('for p in review_paths:')]
new_reviews='''review_paths=[ROOT/'outputs/integral_idempotent_reductions_root_review.json',
 ROOT/'outputs/extreme_idempotent_sources_root_review.json',
 ROOT/'outputs/nilpotent_four_small_states_root_review.json',
 ROOT/'converse/scope18/idempotent_pair_sources_independent_audit.json',
 ROOT/'converse/scope18/nilpotent_four_idempotent_action_v2_hostile_review.json',
 ROOT/'outputs/stable_syzygy_sources_root_review.json',
 ROOT/'outputs/seven_triangular_family_root_review.json',
 ROOT/'outputs/post17_source_joins_root_review.json',
 ROOT/'outputs/digit_scope_controls_finisher_root_review.json',
 ROOT/'acyclic/outputs/refined_small_corner_sources_independent_review.json']
'''
changes=[
 {'old':"OUT=BASE/'combined_seven_quotient'",'new':"OUT=BASE/'refined_small_corners'"},
 {'old':'assert profile==[7,3,7]','new':'assert profile in [[7,3,7],[9,4,4]]'},
 {'old':"source=Path(grow['source']['path']);flags=Path(grow['flags']['path'])",'new':"source=Path(grow['source']['path'])\nflag_manifest_path=OUT/'proof_flags_verified.json';flag_manifest=read(flag_manifest_path);verify(flag_manifest)\nassert flag_manifest['status']=='PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS'\nflag_order=next(x for x in flag_manifest['orders'] if x['order']==M)\nassert flag_order['source']==grow['source']\nflags=Path(flag_order['proof_flags']['path'])"},
 {'old':old_reviews,'new':new_reviews},
 {'old':'tables={};bands={};graph_flags={}','new':'tables={};bands={};graph_flags={};proof_masks={}'},
 {'old':" assert next(f)=='source_index\\tomit\\n'\n for line in f:\n  i,v=map(int,line.split());assert i==len(graph_flags) and v in [0,1];graph_flags[i]=v",'new':" assert next(f)=='source_index\\tproof_mask\\n'\n for line in f:\n  i,v=map(int,line.split());assert i==len(graph_flags) and 0<=v<8;graph_flags[i]=v&1;proof_masks[i]=v"},
 {'old':old_seven,'new':new_seven},
 {'old':" row=tables[sid];maps=bands[row['shape']][bid]\n if sid in unit_sources",'new':" row=tables[sid];maps=bands[row['shape']][bid]\n r,c=row['shape']\n if N==3 and r==2 and M==r*c+1 and all(maps[j]==maps[c+j] for j in range(c)):return False\n if sid in unit_sources"},
 {'old':old_baseline,'new':new_baseline},
 {'old':'[build_path,deriv_path,graph_path,binding_path,Path(__file__)]+review_paths','new':'[build_path,deriv_path,graph_path,flag_manifest_path,binding_path,Path(__file__)]+review_paths'},
 {'old':'PASS_COMBINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS','new':'PASS_REFINED_CONTROL_INPUT_AND_CLOSED_BASELINE_BINDINGS'},
 {'old':'PASS_SEVEN_QUOTIENT_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS','new':'PASS_REFINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS'}]
records.append(derive(parent,ROOT/'monoid/code/control_refined_small_corners.py',changes))
receipt={'status':'PASS_EXACT_THREE_BUILD_AND_TWELVE_CONTROL_WRAPPER_EDITS','derivations':records,
 'engine_derivation':info(BASE/'engine_derivations.json'),'program':info(Path(__file__)),
 'scope':'No compilation or control execution is asserted by this source derivation. Complete7/3/7 and9/4/4 closed combined controls supply exact old-stream baselines; all surviving bytes, orbit weights, scope DFS counts and actual exits are rechecked.'}
path=BASE/'wrapper_derivations.json';assert not path.exists();path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'receipt':info(path),'sources':[x['new_source'] for x in records]}))
