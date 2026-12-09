#!/usr/bin/env python3
"""Reuse closed six/eight streams; substitute only the controlled digit checker."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_digit_scope')
old=ROOT/'monoid/code/finish_combined_six_four_eight.py';new=ROOT/'monoid/code/finish_combined_six_four_eight_digit.py'
extra="""
assert args.phase=='scope','This derivative only finishes the pending scope.'
digit_path=BASE.parent/'combined_digit_scope/retry_gc/complete_verified.json';digit=read(digit_path);verify(digit)
assert digit['status']=='PASS_DIGIT_ACCESSOR_ALL_INPUTS_AND_TWO_FULL_S7_SCOPE_CONTROLS'
assert digit['all_digits']['result']['comparisons']==141206368
assert digit['builds'][0]['binary']['sha256']==digit['builds'][1]['binary']['sha256']
assert all(b['execution']['observed_exit_code']==0 for b in digit['builds'])
assert all(r['execution']['observed_exit_code']==0 and r['all_counts_and_DFS_identical'] and r['per_source_stderr_bytes_identical'] for r in digit['regressions'])
digit_derivation=read(Path(digit['derivation']['path']));verify(digit_derivation)
text=Path(digit_derivation['parent']['path']).read_text()
for change in digit_derivation['replacements']:
 assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
assert text.encode()==Path(digit_derivation['new_source']['path']).read_bytes()
digit_binary=Path(digit['builds'][0]['binary']['path'])
assert info(digit_binary)==digit['builds'][0]['binary']
second_failure_path=path('.resume1_scope.exit.json');second_failure=read(second_failure_path);verify(second_failure)
assert second_failure['observed_exit_code']==-9 and second_failure['command']==failed_scope['command']
"""
changes=[
 ("dependencies=[info(p) for p in [pre_path,producer_exit_path,failed_scope_path,Path(__file__)]]",extra+"dependencies=[info(p) for p in [pre_path,producer_exit_path,failed_scope_path,second_failure_path,digit_path,Path(__file__)]]"),
 ("first['program']==info(Path(__file__))","first['program']==info(ROOT/'monoid/code/finish_combined_six_four_eight.py')"),
 ("fresh_pre=path('.resume1_scope_prelaunch.json')","fresh_pre=path('.digit_scope_prelaunch.json')"),
 ("'PASS_REVIEWED_IDENTICAL_SCOPE_RETRY_PRELAUNCH'","'PASS_REVIEWED_CONTROLLED_DIGIT_SCOPE_RETRY_PRELAUNCH'"),
 ("'unchanged_scope_binary':pre['controlled_scope']","'original_scope_binary':pre['controlled_scope'],'controlled_digit_scope_binary':info(digit_binary),'digit_control':info(digit_path)"),
 ("scope_out,scope_exit=observe(failed_scope['command'],'scope')","scope_out,scope_exit=observe([str(digit_binary)]+failed_scope['command'][1:],'digit_scope')"),
 ("'prelaunch':info(fresh_pre),'original_prelaunch':info(pre_path)","'prelaunch':info(fresh_pre),'original_prelaunch':info(pre_path),'digit_control':info(digit_path)"),
 ("Identical reviewed scope executable rerun after a preserved actual−9 failure; original producer and newly closed literal/link bytes are bound exactly.","Exact controlled digit-accessor scope after two preserved actual−9 failures; original producer and closed literal/link bytes are bound exactly."),
 ("final=path('.resume1_complete_verified.json')","final=path('.digit_complete_verified.json')")]
text=old.read_text()
for a,b in changes:assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b)
assert not new.exists();new.write_text(text)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
receipt={'status':'PASS_EXACT_NINE_EDIT_CONTROLLED_DIGIT_SIX_FINISHER','parent':info(old),'new_source':info(new),'replacements':[{'old':a,'new':b} for a,b in changes],'program':info(Path(__file__))}
(OUT/'six_finisher_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(info(new)))
