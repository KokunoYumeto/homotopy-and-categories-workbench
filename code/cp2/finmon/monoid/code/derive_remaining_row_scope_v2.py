#!/usr/bin/env python3
"""Preserve and repair one literal band-label parser in the scope linker."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hulls11')
old=CODE/'join_remaining_row_projectivity_scope.py';new=CODE/'join_remaining_row_projectivity_scope_v2.py'
before="assert list(map(int,z[5].split(',')))==h['minimal_band']"
after="assert [ord(c)-48 for c in z[5]]==h['minimal_band']"
s=old.read_text();assert s.count(before)==1;s=s.replace(before,after)
assert not new.exists();new.write_text(s);ast.parse(s);assert s.replace(after,before)==old.read_text()
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
r={'status':'PASS_EXACT_SINGLE_PARSER_REPAIR','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(Path(__file__)),'parent':ref(old),'successor':ref(new),'exact_replacements':[[before,after]],
 'preserved_failure':{'observed_exit_code':1,'tool_chunk':'6d8274','assertion':'Band labels are single-character ord-minus48 encodings, not comma-separated integer strings.'},
 'scope':'No source table, section, proof, input line or mathematical predicate changed; only field5 literal decoding is corrected.'}
p=BASE/'row_projectivity_scope_v2_derivation.json';assert not p.exists();p.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(ref(p)))
