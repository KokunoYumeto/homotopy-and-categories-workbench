#!/usr/bin/env python3
"""Add the explicit positive-H2 qualifier without changing frozen v1 bytes."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];old=ROOT/'monoid/sections_remaining_faithful_hulls11.tex';new=ROOT/'monoid/sections_remaining_faithful_hulls11_v2.tex'
a='These $165$ literal tables cover the faithful images of every\nsource of order at most eleven in those two shapes.'
b='These $165$ literal tables cover the faithful images of every\nsource of order at most eleven in those two shapes having\npositive rational second homology.'
s=old.read_text();assert s.count(a)==1 and not new.exists();new.write_text(s.replace(a,b));assert new.read_text().replace(b,a)==s
def ref(p):
 x=p.read_bytes();return {'path':str(p),'bytes':len(x),'sha256':hashlib.sha256(x).hexdigest()}
result={'utc':datetime.now(timezone.utc).isoformat(),'program':ref(Path(__file__)),'parent':ref(old),'successor':ref(new),'exact_replacement':[a,b],
 'reason':'Peer full mathematical/source review requested explicit positive-rational-H2 scope in the second sentence; rank-zero hulls were deliberately excluded by both versions of the algorithm. No source/certificate/count changes.'}
p=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hulls11/proof_v2_derivation.json');assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)));print(json.dumps(ref(new)))
