#!/usr/bin/env python3
"""Derive a separately named906-row resumer from the reviewed1235 wrapper."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
R=Path(__file__).resolve().parents[2]
parent=R/'code/resume_four18_after_proof.py'
target=R/'acyclic/code/resume_four18_after_conical_block.py'
def rec(p):
    b=p.read_bytes()
    return dict(path=str(p),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))
assert rec(parent)['sha256']=='909840ba3b6a44a658bce28ef1fac2c81b745f9a34257cef6df3ab789dc7291c'
text=parent.read_text();edits=[]
def change(before,after,count=1):
    global text
    assert text.count(before)==count,(before,text.count(before),count)
    text=text.replace(before,after)
    edits.append(dict(before=before,after=after,count=count))
change('exactly the still-required1235 remainder.','exactly the still-required906 remainder.')
change('observed session2252 terminate with code1','observed session53872 terminate with code1')
change('R=Path(__file__).resolve().parents[1]','R=Path(__file__).resolve().parents[2]')
change('a.observed_session==2252','a.observed_session==53872')
change("scope_path=R/'acyclic/outputs/four18_singleton_extreme_independent_audit.json'",
       "scope_path=R/'acyclic/outputs/four18_conical_block_supplement.json'")
change("assert scope['status']=='PASS_INDEPENDENT_ALL1426_SINGLETON_EXTREME_PREDICATES_AND_EXACT1235_REMAINDER'",
       "assert scope['status']=='PASS_EXACT_CONICAL_BLOCK_PROFILE_SUPPLEMENT_PENDING_INDEPENDENT_REVIEW'")
change("for k in ['source','original_ledger','previous_supplement','previous_independent_audit','proof','trivial_cut_H2_dependency','global17_dependency','new_ledger']:",
       "for k in ['source','original_ledger','previous_scope','previous_ledger','proof','two_block_and_small_corner_dependency','new_ledger']:")
change("root_path=R/'outputs/four18_singleton_extreme_root_review.json';root=read(root_path)",
       "root_path=R/'outputs/four18_conical_root_review.json';root=read(root_path)")
change("assert root['status']=='PASS_ROOT_FULL_EXTREME_PROOF_AND_EXACT191_PROFILE_WITNESSES'",
       "assert root['status']=='PASS_ROOT_CONICAL_BLOCK_FULL_PROOF_AND_ALL14820_PROFILE_TESTS'")
change("assert root['independent_audit']['sha256']==sha(scope_path)",
       "assert root['supplement']['sha256']==sha(scope_path)\npeer_path=R/'converse/scope18/four18_conical_block_scope_independent.json'\nassert sha(peer_path)=='b0b1bad3073ad63a9d0c2a605e46a2caf6f530f0133b1668084f386f8ff43036'\npeer=read(peer_path)\nassert peer['status']=='PASS_INDEPENDENT_ALL14820_CONICAL_BLOCK_TESTS_329_WITNESSES_EXACT906_REMAINDER'\nassert peer['supplement']['sha256']==sha(scope_path)\nassert (peer['finite_profiles'],peer['old_selected'],peer['v2_selected'])==(906,446,460)\nfor field in ['source','proof','supplement','producer_source','previous_scope','original_ledger','previous_ledger','new_ledger','proof_dependency']:\n d=peer[field];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']")
change("(root['old_selected'],root['v2_selected'],root['finite_profiles'])==(643,592,1235)",
       "(root['old_selected'],root['v2_selected'],root['finite_profiles'])==(446,460,906)")
change('assert len(required)==1235','assert len(required)==906')
change("stop_path=R/'outputs/four18_v2_before_singleton_extreme_intentionally_stopped.json'",
       "stop_path=R/'acyclic/outputs/four18_before_conical_block_intentionally_stopped.json'")
change("schedule_path=N/'singleton_extreme_selected_schedule.json'",
       "schedule_path=N/'conical_block_selected_schedule.json'")
change("binding_result.get('required_profiles'))==1235","binding_result.get('required_profiles'))==906")
change('len(required&oldindices)==643 and len(required-oldindices)==592',
       'len(required&oldindices)==446 and len(required-oldindices)==460')
change("'INTENTIONALLY_STOPPED_REDUNDANT_V2_SCHEDULE_AFTER_NEW_PROFILE_PROOFS'",
       "'INTENTIONALLY_STOPPED_REDUNDANT_V2_SCHEDULE_AFTER_CONICAL_BLOCK_PROOF'")
change("'observed_exit_code':a.observed_exit,",
       "'observed_exit_code':a.observed_exit,'observed_tool_chunk':'81c357',")
change("'original807_schedule':info(N/'selected_schedule.json'),",
       "'original807_schedule':info(N/'selected_schedule.json'),'prior1235_schedule':info(N/'singleton_extreme_selected_schedule.json'),")
change("'EXACT_REMAINING1235_GATE_FILTERED_V2_SCHEDULE'",
       "'EXACT_REMAINING906_GATE_FILTERED_V2_SCHEDULE'")
change("'scope':info(scope_path),'root_scope_review':info(root_path),'stop':info(stop_path),",
       "'scope':info(scope_path),'root_scope_review':info(root_path),'independent_scope_review':info(peer_path),'stop':info(stop_path),")
change("'all_required_profiles':1235,'required_original_profiles':643,'required_V2_profiles':592,",
       "'all_required_profiles':906,'required_original_profiles':446,'required_V2_profiles':460,")
change("N/'singleton_extreme_selected_schedule_exit.json'",
       "N/'conical_block_selected_schedule_exit.json'",2)
with target.open('x')as f:f.write(text)
result=dict(status='EXACT_REVIEWED_PARENT_DERIVATION_NEW906_RESUMER_NOT_YET_LAUNCHED',
    utc=datetime.now(timezone.utc).isoformat(),parent=rec(parent),target=rec(target),
    deriver=rec(Path(__file__).resolve()),edits=edits,
    observed_stop=dict(session=53872,exit_code=1,tool_chunk='81c357',
      reported_by='root message after explicit Ctrl-C at approximately15:50UTC'),
    scope='Same frozen engine, runner, manifest, closed-only recovery and immutable attempts. New329-profile theorem supplement and two independent scope reviews select only the remaining906 gate. New stop, schedule and exit artifacts; no original bytes changed.')
out=R/'acyclic/outputs/four18_conical_resumer_derivation.json'
with out.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(source=result['target'],derivation=rec(out),edits=len(edits))))
