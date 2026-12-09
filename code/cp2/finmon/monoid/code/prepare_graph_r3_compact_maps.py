#!/usr/bin/env python3
"""Use byte-valued state maps while retaining integer parsing and equations."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/graph_source_r3/compact_maps')
OUT.mkdir(exist_ok=False)
def info(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
parent=ROOT/'monoid/code/triangular18_graph_r3_scope_check.cpp'
child=ROOT/'monoid/code/triangular18_graph_r3_compact_scope_check.cpp'
assert not child.exists();text=parent.read_text()
changes=[{'old':'using F=array<int,8>;','new':'using F=array<unsigned char,8>;'},
 {'old':'F f{};for(int x=0;x<S;++x)ck(bool(in>>f[x])&&f[x]>=0&&f[x]<S,"band map");',
  'new':'F f{};for(int x=0;x<S;++x){int y;ck(bool(in>>y)&&y>=0&&y<S,"band map");f[x]=static_cast<unsigned char>(y);}'}]
for change in changes:
 assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
child.write_text(text)
result={'status':'PASS_EXACT_TWO_EDIT_COMPACT_STATE_MAP_DERIVATION','parent':info(parent),
 'new_source':info(child),'replacements':changes,'program':info(Path(__file__)),
 'scope_note':'Only state-map storage changes. Every entry is an integer in [0,S), with S<=8. Input is still parsed as int before the checked conversion, avoiding character extraction. Unused array entries remain zero; encoding and all arithmetic promote values to int. The matrix, rank and record representations are unchanged.'}
(OUT/'derivation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(info(child)))
