#!/usr/bin/env python3
"""Retain all failed builds; derive a runner using the closed square binaries."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11/split_branches')
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
parent=CODE/'run_eleven_faithful_image_branches.py';child=CODE/'run_eleven_actual_unpruned.py'
assert ref(parent)['sha256']=='c1d49444b04c62554505f5cf3ab3b49dc7bcc157e2f699a23c009118c1050816'
text=parent.read_text();edits=[]
def replace(a,b,why,count=1):
 global text
 assert text.count(a)==count,(why,text.count(a));text=text.replace(a,b)
 edits.append({'old':a,'new':b,'count':count,'reason':why})
replace('"""Exact separate executions of the proper-image and equal-order branches.\n\nProduction requires a root receipt binding this exact runner, its complete\ninput split, the selected builds, and the closed executable control.\nEvery frontier is still independently scoped and checked; no early success.\n"""',
        '"""Unpruned equal-order50 scope using already verified square-only binaries.\n\nEvery frontier remains visible. Actual positive-H3 obstructions require a\nseparate independently checked subset adapter and are not used in this run.\nProduction requires exact root source/input/build/control bindings.\n"""',
        'Explain the stronger retained scope and separate H3 supplement.')
replace("choices=['proper','actual-control','actual']","choices=['actual-control','actual']",
        'This successor runs only the equal-order source branch.')
replace("OUT=BRANCH/(args.mode+'_'+args.tag)","OUT=BRANCH/(args.mode+'_unpruned_'+args.tag)",
        'Use new immutable attempt directories; preserve every earlier attempt.')
replace("build_path=BASE/'builds_verified.json' if proper else BRANCH/'builds_o0_verified.json'",
        "build_path=BASE/'builds_verified.json'",'Use the existing successful square-only builds, not a failed new build.')
replace("assert build['status']==('PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS' if proper else 'PASS_REPRODUCIBLE_EQUAL_ORDER_ELEVEN_ACTUAL_BUILDS')",
        "assert build['status']=='PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS'",'Assert the precise existing build status.')
replace("names=['faithful_hull_square_bisets.cpp','faithful_hull_square_scope_check.cpp','check_literal_hull_squares.cpp'] if proper else ['faithful_eleven_actual_bisets.cpp','faithful_eleven_actual_scope_check.cpp','check_literal_faithful_actual.cpp']",
        "names=['faithful_hull_square_bisets.cpp','faithful_hull_square_scope_check.cpp','check_literal_hull_squares.cpp']",'Use only the three already controlled square-only binaries.')
replace("linker=CODE/('join_hull_square_streaming.py' if proper else 'join_faithful_actual_streaming.py')",
        "linker=CODE/'join_hull_square_streaming.py'",'Retain the exact existing square-only linker.')
replace('PASS_EQUAL_ORDER_ELEVEN_S4_COMPLETE_CONTROL','PASS_EQUAL_ORDER_ELEVEN_UNPRUNED_S4_COMPLETE_CONTROL',
        'Bind this exact no-pruning control, without confusing earlier actual-engine attempts.',2)
replace("'scope':'Proper-image branch uses no H3 or CP2-retraction omission. Equal-order branch is an actual original collage and may use those obstructions.'",
        "'scope':'Every source/action is enumerated with square-only binaries. H3 and proper-retract omissions are disabled; any actual H3 obstruction requires a separate literal subset certificate.'",'Describe the actual executed policy, not merely legal future obstructions.')
start=text.index('policy_controls=[]\nif args.mode==\'actual-control\':')
stop=text.index('pieces=[]\n',start)
replace(text[start:stop],'policy_controls=[]\n',
        'Remove old H3-policy controls because the reused square checker deliberately rejects reason3.')
replace("if proper:assert prod['analytic_scope_gates']=={} and prod['proper_biset_retracts']==prod['positive_H3']==0",
        "assert prod['analytic_scope_gates']=={} and prod['proper_biset_retracts']==prod['positive_H3']==0",
        'Require the no-pruning invariants on every equal-order control and production profile.')
replace("elif proper:status='PASS_PROPER_IMAGE51_SQUARE_ONLY_FINITE_SCOPE' if not frontier else 'COMPLETE_PROPER_IMAGE51_WITH_SQUARE_FRONTIER'\nelse:status='PASS_EQUAL_ORDER_ELEVEN_S5_CP2_FINITE_SCOPE' if not frontier else 'COMPLETE_EQUAL_ORDER_ELEVEN_S5_WITH_FRONTIER'",
        "else:status='COMPLETE_EQUAL_ORDER_ELEVEN_UNPRUNED_S5_SQUARE_SCOPE'",
        'Completion retains all frontiers and does not itself claim an actual CP2 exclusion.')
replace("'unexcluded_records':frontier,'source_classes':51 if proper else 50,",
        "'unexcluded_records':frontier,'source_classes':50,",'The successor always has fifty actual source classes.')
replace("'scope':'The branch is complete only in its displayed finite scope. Every nonzero-square frontier is retained; no whole(11,3,5) exclusion follows until all image branches and other minimal-ideal shapes are joined.'",
        "'scope':'Complete unpruned fifty-source square scope only. Every reason4 is preserved. Any positive-H3 conversion needs its separate independent literal check; the whole(11,3,5) budget also has other minimal-ideal shapes.'",
        'Make the retained frontier and remaining mathematical joins explicit.')
ast.parse(text);assert not child.exists();child.write_text(text)
back=text
for e in reversed(edits):
 assert back.count(e['new'])==e['count'],('inverse',e['reason']);back=back.replace(e['new'],e['old'])
assert back==parent.read_text()
failed=[]
for dirname in ('builds','builds_o0','builds_gc'):
 p=BASE/dirname/'faithful_eleven_actual_bisets_1.observed.json';x=json.loads(p.read_text())
 assert x['exit_code']==1 and 'Killed signal terminated program cc1plus' in Path(x['stderr']['path']).read_text()
 failed.append({'observation':ref(p),'record':x})
result={'status':'PASS_EXACT_UNPRUNED_RUNNER_DERIVATION_NO_NEW_BINARY',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),'parent':ref(parent),'child':ref(child),
 'edits':edits,'forward_and_inverse_exact':True,'failed_builds_preserved':failed,
 'observed_failed_wrapper_exits':[{'chunk':'297beb','exit_code':1},{'chunk':'6c9ad3','exit_code':1},{'chunk':'daf5bb','exit_code':1}],
 'used_existing_builds':ref(BASE.parent/'builds_verified.json'),
 'used_existing_controls':ref(BASE.parent/'controls_verified.json'),
 'scope':'Source and binary bytes are unchanged. Only the separately named driver routes the actual-source branch through the already controlled unpruned square engine. Production still requires a root binding and fresh S4 control.'}
p=BASE/'actual_unpruned_runner_derivation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)));print(json.dumps(ref(child)))
