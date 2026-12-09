#!/usr/bin/env python3
"""Derive a separate eighteen-arrow streaming linker; preserve frozen17 code."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]; C=ROOT/'monoid/code'
oldpath=C/'join_biset_streaming.py'; old=oldpath.read_text(); text=old; changes=[]
def replace(a,b):
 global text
 assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b);changes.append({'old':a,'new':b})
replace('assert N in [16,17]','assert N in [17,18]')
replace('sources[sid]=matrix(z[4],m)',
 'assert len(z[4])==m*m and all(0<=ord(x)-48<m for x in z[4])\n  sources[sid]=z[4]')
replace('current_source=None;current_maps=None','current_source=None;current_maps=None;current_table=None')
replace('global current_id,current_source,current_maps,right_read',
 'global current_id,current_source,current_maps,current_table,right_read')
replace('right_read+=1;current_id=rid;current_source=int(z[1]);assert current_source in sources',
 'right_read+=1;current_id=rid;new_source=int(z[1]);assert new_source in sources\n  if new_source!=current_source:current_table=matrix(sources[new_source],m)\n  current_source=new_source')
replace('A=sources[current_source];B=targets[target];R=current_maps',
 'A=current_table;B=targets[target];R=current_maps')
path=C/'join_biset18_streaming.py';path.write_text(text)
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
receipt={'status':'SEPARATE_EIGHTEEN_STREAM_LINKER_DERIVATION',
 'old_path':str(oldpath),'old_sha256':hashlib.sha256(old.encode()).hexdigest(),
 'new_path':str(path),'new_sha256':hashlib.sha256(text.encode()).hexdigest(),
 'changes':changes,'scope_note':'Exact category reconstruction unchanged; stores source table words and only one decoded source table.'}
(out/'stream_linker_source_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'sha256':receipt['new_sha256']}))
