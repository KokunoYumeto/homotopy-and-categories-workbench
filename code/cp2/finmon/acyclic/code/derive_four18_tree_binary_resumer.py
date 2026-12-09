#!/usr/bin/env python3
"""Separate585 resumer, preserving the reviewed906 scheduling machinery."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT/'acyclic/code'
OUT = ROOT/'acyclic/outputs'
parent = CODE/'resume_four18_after_conical_block.py'
old = parent.read_text()
assert hashlib.sha256(old.encode()).hexdigest() == '3b83b499f5b5fe4ac4ad05f2b4759c6d9482f6ec5e33b1997f62ff946704a946'
new = old
changes = []


def replace(before, after):
    global new
    assert new.count(before) == 1, before
    new = new.replace(before, after)
    changes.append({'before':before,'after':after})


replace('''"""Resume the unchanged V2 engine on exactly the still-required906 remainder.

Run only after the operator observed session53872 terminate with code1
following the explicitly requested interrupt. Record that literal code,
without normalizing it to the conventional shell interrupt code130.''',
'''"""Resume the unchanged V2 engine on exactly the still-required585 remainder.

Run only after the operator observed session49719 terminate with code130
following the explicitly requested interrupt. Record that literal observed
code and its tool chunk; no process outcome is inferred by this script.''')
replace('a=p.parse_args();assert a.observed_session==53872 and a.observed_exit==1',
        'a=p.parse_args();assert a.observed_session==49719 and a.observed_exit==130')
replace("runner=R/'code/run_four18_v2_bisets.py'",
        "runner=R/'code/run_four18_v2_bisets.py'\nassert a.finalizer.resolve()==(R/'converse/scope18/check_four18_tree_binary_join.py').resolve()\nassert sha(a.finalizer)=='a509d8da516d3254f9e50b42c2fa72b6a00da2e78e98c60510428ddae40a8685'")
replace("scope_path=R/'acyclic/outputs/four18_conical_block_supplement.json'",
        "scope_path=R/'acyclic/outputs/four18_tree_binary_supplement.json'")
replace("assert scope['status']=='PASS_EXACT_CONICAL_BLOCK_PROFILE_SUPPLEMENT_PENDING_INDEPENDENT_REVIEW'",
        "assert scope['status']=='EXACT_TREE_BINARY_AND_PENDANT_CIRCLE_SUPPLEMENT_PENDING_FULL_INDEPENDENT_REVIEW'")
replace("for k in ['source','original_ledger','previous_scope','previous_ledger','proof','two_block_and_small_corner_dependency','new_ledger']:\n d=scope[k];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']",
        "for k in ['source','original_ledger','previous_scope','previous_ledger','proof','new_ledger']:\n d=scope[k];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']\nfor d in scope['dependencies']:\n assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']")
replace("root_path=R/'outputs/four18_conical_root_review.json';root=read(root_path)",
        "root_path=R/'outputs/four18_tree_binary_root_review.json';root=read(root_path)")
replace("assert root['status']=='PASS_ROOT_CONICAL_BLOCK_FULL_PROOF_AND_ALL14820_PROFILE_TESTS'",
        "assert root['status']=='PASS_ROOT_FULL_TREE_BINARY_AND_CIRCLE_PROOFS_ALL5136_TESTS_EXACT585_REMAINDER'")
replace("peer_path=R/'converse/scope18/four18_conical_block_scope_independent.json'",
        "peer_path=R/'converse/scope18/four18_tree_binary_scope_independent.json'")
replace("assert sha(peer_path)=='b0b1bad3073ad63a9d0c2a605e46a2caf6f530f0133b1668084f386f8ff43036'",
        "assert sha(peer_path)=='94451044ee2e8e777246f1d3c1681b8a35905dd20707d77ff2177bf96cd00f56'")
replace("assert peer['status']=='PASS_INDEPENDENT_ALL14820_CONICAL_BLOCK_TESTS_329_WITNESSES_EXACT906_REMAINDER'",
        "assert peer['status']=='PASS_INDEPENDENT_ALL5136_TREE_BINARY_CIRCLE_TESTS_57_WITNESSES_EXACT585_REMAINDER'")
replace("assert (peer['finite_profiles'],peer['old_selected'],peer['v2_selected'])==(906,446,460)",
        "assert (peer['finite_profiles'],peer['old_selected'],peer['v2_selected'])==(585,306,279)")
replace("for field in ['source','proof','supplement','producer_source','previous_scope','original_ledger','previous_ledger','new_ledger','proof_dependency']:\n d=peer[field];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']",
        "for field in ['source','proof','supplement','producer_source','previous_scope','original_ledger','previous_ledger','new_ledger','prior_independent_scope']:\n d=peer[field];assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']\nfor d in peer['dependencies']:\n assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']")
replace("assert (root['old_selected'],root['v2_selected'],root['finite_profiles'])==(446,460,906)",
        "assert (root['old_selected'],root['v2_selected'],root['finite_profiles'])==(306,279,585)")
replace("required=set(scope['remaining_original_indices']);assert len(required)==906",
        "required=set(scope['remaining_original_indices']);assert len(required)==585")
replace("stop_path=R/'acyclic/outputs/four18_before_conical_block_intentionally_stopped.json'",
        "stop_path=R/'acyclic/outputs/four18_before_tree_binary_intentionally_stopped.json'")
replace("schedule_path=N/'conical_block_selected_schedule.json'",
        "schedule_path=N/'tree_binary_selected_schedule.json'")
replace("assert binding_result.get('finite_profiles',binding_result.get('required_profiles'))==906",
        "assert binding_result.get('finite_profiles',binding_result.get('required_profiles'))==585")
replace("assert len(required&oldindices)==446 and len(required-oldindices)==460",
        "assert len(required&oldindices)==306 and len(required-oldindices)==279")
replace("stop={'status':'INTENTIONALLY_STOPPED_REDUNDANT_V2_SCHEDULE_AFTER_CONICAL_BLOCK_PROOF',",
        "stop={'status':'INTENTIONALLY_STOPPED_REDUNDANT_V2_SCHEDULE_AFTER_TREE_BINARY_PROOFS',")
replace("'observed_tool_chunk':'81c357'", "'observed_tool_chunk':'e70308'")
replace("'manifest':info(N/'run_manifest.json'),'original807_schedule':info(N/'selected_schedule.json'),'prior1235_schedule':info(N/'singleton_extreme_selected_schedule.json'),",
        "'manifest':info(N/'run_manifest.json'),'original807_schedule':info(N/'selected_schedule.json'),'prior1235_schedule':info(N/'singleton_extreme_selected_schedule.json'),\n 'prior906_schedule':info(N/'conical_block_selected_schedule.json'),'prior906_stop':info(R/'acyclic/outputs/four18_before_conical_block_intentionally_stopped.json'),")
replace("schedule={'status':'EXACT_REMAINING906_GATE_FILTERED_V2_SCHEDULE','utc':utc(),",
        "schedule={'status':'EXACT_REMAINING585_GATE_FILTERED_V2_SCHEDULE','utc':utc(),")
replace("'all_required_profiles':906,'required_original_profiles':446,'required_V2_profiles':460,",
        "'all_required_profiles':585,'required_original_profiles':306,'required_V2_profiles':279,")
replace("write(N/'conical_block_selected_schedule_exit.json',{'observed_exit_code':result.returncode,'utc':utc(),'schedule':info(schedule_path)})",
        "write(N/'tree_binary_selected_schedule_exit.json',{'observed_exit_code':result.returncode,'utc':utc(),'schedule':info(schedule_path)})")
replace("write(N/'conical_block_selected_schedule_exit.json',{'observed_exit_code':0,'utc':utc(),'schedule':info(schedule_path),'note':'No unclosed required profiles remain; final full join is still required.'})",
        "write(N/'tree_binary_selected_schedule_exit.json',{'observed_exit_code':0,'utc':utc(),'schedule':info(schedule_path),'note':'No unclosed required profiles remain; final full join is still required.'})")
target = CODE/'resume_four18_after_tree_binary.py'
with target.open('x') as stream:
    stream.write(new)


def rec(path):
    data = path.read_bytes()
    return {'path':str(path),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}


receipt = {
    'status':'EXACT_SEPARATE585_RESUMER_DERIVED_FROM_REVIEWED906',
    'parent':rec(parent),'new_source':rec(target),'deriver':rec(Path(__file__).resolve()),
    'changes':changes,
    'finalizer':rec(ROOT/'converse/scope18/check_four18_tree_binary_join.py'),
    'root_scope_review':rec(ROOT/'outputs/four18_tree_binary_root_review.json'),
    'independent_scope_review':rec(ROOT/'converse/scope18/four18_tree_binary_scope_independent.json'),
    'observed_stop_report':{'session':49719,'exit_code':130,'tool_chunk':'e70308',
                            'source':'Parent root explicitly reported the actual write_stdin result; this deriver performs no process stop.'},
    'scope':'Identical frozen V2 runner, engine, manifest, attempt and finite-checker behavior. Only the new585 scope/proof bindings, literal observed stop and distinct schedule/publication names are substituted. No producer is launched by this deriver.'
}
path = OUT/'four18_tree_binary_resumer_derivation.json'
with path.open('x') as stream:
    stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'source':rec(target),'derivation':rec(path),'exact_changes':len(changes)}))
