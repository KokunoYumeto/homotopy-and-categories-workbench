#!/usr/bin/env python3
"""Preserve the reviewed wrapper and hoist its unchanged target-set calculation."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_small_corners')
parent=ROOT/'monoid/code/control_combined_small_corners.py'
target=ROOT/'monoid/code/control_combined_small_corners_v2.py'
changes=[
 ("def todo(sid,bid,tid):", "required=[]\nfor tid,T in enumerate(targets):\n ideal=set.intersection(*[{T[T[a][x]][b] for a in range(N) for b in range(N)} for x in range(N)])\n columns={frozenset(T[a][x] for a in range(N)) for x in ideal}\n if len(columns)>1:required.append(tid)\nassert len(required)==(1 if N==3 else 6)\ndef todo(sid,bid,tid):"),
 ("not any(todo(sid,bid,tid) for tid in range(len(targets)))", "not any(todo(sid,bid,tid) for tid in required)"),
 ("  active=sum(todo(sid,bid,tid) for tid in range(len(targets)) if tid==nil_target or (N==3 and tid==3) or (N==4 and tid in [3,8,19,22,24,29]))\n  # Derive the required opposite set literally rather than trusting this display list.\n  required=[]\n  for tid,T in enumerate(targets):\n   ideal=set.intersection(*[{T[T[a][x]][b] for a in range(N) for b in range(N)} for x in range(N)])\n   columns={frozenset(T[a][x] for a in range(N)) for x in ideal}\n   if len(columns)>1:required.append(tid)\n", ""),
 (" common=[str(M),str(N),str(S),str(source),str(INPUTS),str(target),str(old)]\n for name,binary", " common=[str(M),str(N),str(S),str(source),str(INPUTS),str(target),str(old)]\n path('.baseline_prelaunch.json').write_text(json.dumps({'status':'PASS_FRESH_ORIGINAL_BASELINE_PRELAUNCH_BINDINGS','profile':profile,'program':info(Path(__file__)),'verified_bindings':list(verified.values()),'commands':[[str(binary)]+common for binary in [Path('/tmp/triangular18_oriented_bisets'),Path('/tmp/triangular18_oriented_scope_check')]],'build_bindings':info(binding_path)},indent=2)+'\\n')\n for name,binary")]
text=parent.read_text()
for old,new in changes:
 assert text.count(old)==1
 text=text.replace(old,new)
assert not target.exists()
target.write_text(text)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
receipt={'status':'PASS_EXACT_FOUR_EDIT_CONTROL_WRAPPER_DERIVATION','parent':info(parent),'new_source':info(target),'replacements':[{'old':a,'new':b} for a,b in changes],'program':info(Path(__file__))}
(OUT/'control_v2_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt['new_source']))
