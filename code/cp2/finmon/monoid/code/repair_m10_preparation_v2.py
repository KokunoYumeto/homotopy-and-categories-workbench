#!/usr/bin/env python3
"""Preserve the metadata-only first preparation failure and derive a successor."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/m10_r3')
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
parent=ROOT/'monoid/code/prepare_m10_r3_nineteen.py'
new=ROOT/'monoid/code/prepare_m10_r3_nineteen_v2.py'
assert not new.exists()
edits=[
("two_object19/m10_r3')","two_object19/m10_r3_v2')"),
("assert not new.exists();text=parent.read_text();assert text.count(oldguard)==1",
 "text=parent.read_text();assert text.count(oldguard)==1"),
("result=text.replace(oldguard,newguard);new.write_text(result)",
 "result=text.replace(oldguard,newguard)\n    if new.exists():assert new.read_text()==result\n    else:new.write_text(result)"),
("assert read(verified)==family and info(tsv)['sha256']==family['tsv_sha256']",
 "full_family=read(verified)\n        assert {k:full_family[k]for k in family}==family and info(tsv)['sha256']==family['tsv_sha256']")
]
text=parent.read_text()
for a,b in edits:assert text.count(a)==1;text=text.replace(a,b)
new.write_text(text)
result={'status':'PRESERVED_OBSERVED_PREPARATION_FAILURE_AND_EXACT_METADATA_ONLY_SUCCESSOR',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'first_observed_exit_code':1,'first_tool_chunk':'94038b',
 'reason':'Family verified JSON also contains the independently checked strata, while the full manifest row is its scalar summary. All shared fields matched. The old equality stopped before a final receipt; no source/projection discrepancy.',
 'parent':info(parent),'new_program':info(new),
 'replacements':[{'old':a,'new':b}for a,b in edits],
 'preserved_partial_outputs':[info(p)for p in sorted(BASE.iterdir())if p.is_file()],
 'unchanged_generated_engines':[info(ROOT/'monoid/code'/('m10_r3_nineteen_'+s))for s in ['bisets.cpp','scope_check.cpp']],
 'scope':'No search or mathematical predicate changed. New output directory preserves the first attempt; already generated engine bytes are verified, not overwritten.'}
(BASE/'preparation_failure_and_v2_derivation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'new_program':info(new),'derivation':info(BASE/'preparation_failure_and_v2_derivation.json')}))
