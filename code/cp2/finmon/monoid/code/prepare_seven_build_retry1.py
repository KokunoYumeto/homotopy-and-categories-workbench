#!/usr/bin/env python3
"""Preserve the killed compiler attempt and use fresh binary/log names."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_seven_quotient')
old=ROOT/'monoid/code/build_seven_quotient_engines.py'
new=ROOT/'monoid/code/build_seven_quotient_engines_retry1.py'
a="binary=OUT/(source.stem+'_'+label)";b="binary=OUT/(source.stem+'_'+label+'_retry1')"
text=old.read_text();assert text.count(a)==1 and not new.exists();new.write_text(text.replace(a,b))
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
prior=OUT/'triangular18_seven_quotient_bisets_binary.build.exit.json'
d=json.loads(prior.read_text());assert d['observed_exit_code']==1
receipt={'status':'PASS_EXACT_ONE_EDIT_FRESH_BUILD_RETRY_NAMES','parent':info(old),'new_source':info(new),'replacements':[{'old':a,'new':b}],'prior_actual_failure':info(prior),'program':info(Path(__file__))}
(OUT/'build_retry1_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(info(new)))
