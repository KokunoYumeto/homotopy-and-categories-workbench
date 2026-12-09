#!/usr/bin/env python3
"""Lower compiler optimization under fresh names; retain all failed attempts."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_seven_quotient')
old=ROOT/'monoid/code/build_seven_quotient_engines.py';new=ROOT/'monoid/code/build_seven_quotient_engines_O1.py'
changes=[("binary=OUT/(source.stem+'_'+label)","binary=OUT/(source.stem+'_'+label+'_O1_retry2')"),("['g++','-O2','-std=c++17'","['g++','-O1','-std=c++17'")]
text=old.read_text()
for a,b in changes:assert text.count(a)==1;text=text.replace(a,b)
assert not new.exists();new.write_text(text)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
failures=[OUT/(stem+'.build.exit.json') for stem in ['triangular18_seven_quotient_bisets_binary','triangular18_seven_quotient_bisets_binary_retry1']]
assert all(json.loads(p.read_text())['observed_exit_code']==1 for p in failures)
receipt={'status':'PASS_EXACT_TWO_EDIT_O1_FRESH_BUILD_NAMES','parent':info(old),'new_source':info(new),'replacements':[{'old':a,'new':b} for a,b in changes],'preserved_actual_failures':[info(p) for p in failures],'program':info(Path(__file__))}
(OUT/'build_O1_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(info(new)))
