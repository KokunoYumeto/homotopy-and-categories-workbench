#!/usr/bin/env python3
"""Only replace the full-catalog cardinality guard in each frozen engine."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/final_m10_projection')
OLD='ck(sources.size()==size_t(M==5?1:M==6?5:M==7?43:M==8?510:M==9?8044:157131),"complete positive band-source count");'
NEW='ck(M==10&&N==3&&(S==4||S==5)&&sources.size()==44,"exact forty-four-source projection");'
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
rows=[]
for suffix in ['bisets','scope_check']:
    parent=ROOT/f'monoid/code/triangular18_refined_{suffix}.cpp'
    target=ROOT/f'monoid/code/triangular18_final44_{suffix}.cpp';assert not target.exists()
    text=parent.read_text();assert text.count(OLD)==1
    target.write_text(text.replace(OLD,NEW));assert target.read_text().replace(NEW,OLD)==text
    rows.append({'parent':info(parent),'new_source':info(target),'replacements':[{'old':OLD,'new':NEW}]})
d={'status':'PASS_EXACT_ONE_GUARD_REPLACEMENT_PER_ENGINE','source_derivations':rows,'deriver':info(Path(__file__)),
   'scope':'Only the source-catalog cardinality guard changes. The new guard restricts execution to M10,N3,S4or5 and exactly44 sources. Input projection completeness is a separate proof-bound premise. No parser, action, orbit, equation, DFS, bar, or certificate predicate changes.'}
p=OUT/'engine_derivations.json';assert not p.exists();p.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(info(p)))
