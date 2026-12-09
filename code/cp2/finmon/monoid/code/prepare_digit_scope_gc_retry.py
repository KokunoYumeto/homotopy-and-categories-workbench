#!/usr/bin/env python3
"""Fresh control attempt with compiler garbage collection tuned for low memory."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_digit_scope')
old=ROOT/'monoid/code/control_digit_scope.py';new=ROOT/'monoid/code/control_digit_scope_gc.py'
changes=[("OUT=BASE/'combined_digit_scope'","OUT=BASE/'combined_digit_scope/retry_gc'\nOUT.mkdir(exist_ok=False)"),
 ("deriv_path=OUT/'derivation.json'","deriv_path=OUT.parent/'derivation.json'"),
 ("['g++','-O1','-std=c++17'","['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096','-std=c++17'")]
text=old.read_text();records=[]
for i,(a,b) in enumerate(changes):
 count=2 if i==2 else 1;assert text.count(a)==count;text=text.replace(a,b);records.append({'old':a,'new':b,'count':count})
assert not new.exists();new.write_text(text)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
failure=OUT/'scope_digit_binary_build.exit.json';assert json.loads(failure.read_text())['observed_exit_code']==1
receipt={'status':'PASS_EXACT_THREE_RULE_FRESH_GCC_GC_CONTROL_RETRY','parent':info(old),'new_source':info(new),'replacements':records,
 'preserved_actual_failure':info(failure),'program':info(Path(__file__)),
 'scope':'Only output paths and compiler garbage-collection thresholds change. Engine source, optimization level, exhaustive digit check and full scope regressions are unchanged.'}
(OUT/'gc_retry_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(info(new)))
