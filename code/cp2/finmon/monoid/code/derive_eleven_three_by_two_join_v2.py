#!/usr/bin/env python3
"""Preserve the first receipt-schema failure and make two exact key repairs."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
old=ROOT/'monoid/code/join_eleven_three_by_two_complete.py'
new=ROOT/'monoid/code/join_eleven_three_by_two_complete_v2.py'
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11/split_branches')
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
replacements=[("for k in ('producer','scope','literal','link')", "for k in ('producer','scope','literal','stream_join')"),
 ("adapter['independent_H3_execution']['observed_exit_code']", "adapter['independent_H3_execution']['exit_code']")]
s=old.read_text()
for a,b in replacements:assert s.count(a)==1;s=s.replace(a,b)
assert not new.exists();new.write_text(s)
back=s
for a,b in reversed(replacements):assert back.count(b)==1;back=back.replace(b,a)
assert back==old.read_text()
result={'utc':datetime.now(timezone.utc).isoformat(),'program':ref(Path(__file__)),'parent':ref(old),'successor':ref(new),
 'exact_replacements':replacements,'preserved_first_attempt':{'observed_exit_code':1,'tool_chunk':'4e9063',
 'exception':"KeyError: 'link'",'explanation':'The frozen execution mapping names its fourth stage stream_join, and the adapter execution names its integer exit field exit_code. No mathematical/source/input/certificate bytes changed.'}}
p=out/'three_by_two_complete_join_v2_derivation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)))
