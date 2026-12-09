#!/usr/bin/env python3
"""Preserve a killed compiler attempt; retry identical source at lower optimization."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11/split_branches')
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
failed=BASE/'builds/faithful_eleven_actual_bisets_1.observed.json'
x=json.loads(failed.read_text());assert x['exit_code']==1
assert 'Killed signal terminated program cc1plus' in Path(x['stderr']['path']).read_text()
parent=CODE/'build_faithful_eleven_actual_engines.py';child=CODE/'build_faithful_eleven_actual_engines_o0.py'
changes=[("OUT=BASE/'builds';", "OUT=BASE/'builds_o0';"),
         ("'-std=c++17','-O1',", "'-std=c++17','-O0',"),
         ("p=BASE/'builds_verified.json';", "p=BASE/'builds_o0_verified.json';")]
text=parent.read_text()
for a,b in changes:assert text.count(a)==1;text=text.replace(a,b)
assert not child.exists();child.write_text(text)
back=text
for a,b in reversed(changes):assert back.count(b)==1;back=back.replace(b,a)
assert back==parent.read_text()
result={'status':'EXACT_STORAGE_AND_OPTIMIZATION_ONLY_RETRY_PREPARED',
        'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),
        'parent':ref(parent),'child':ref(child),'edits':[{'old':a,'new':b} for a,b in changes],
        'failed_observed_compile':ref(failed),'failed_compile_record':x,
        'observed_wrapper_exit':1,'observed_tool_chunk':'297beb',
        'scope':'Compiler optimization and fresh output names only; all engine source bytes and mathematical scope unchanged. Retry execution is separate.'}
p=BASE/'o0_build_retry_derivation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)))
