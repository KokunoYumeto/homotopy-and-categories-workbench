#!/usr/bin/env python3
"""Exact scope-guard derivatives; no census, cochain, or pruning changes."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hull_square11')
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
old_guard='ck(sources.size()==size_t(vector<int>({1,5,16,29,50})[M-7]),"exact faithful hull source family");for(auto&A:sources)ck(A.r==3&&A.c==2,"faithful hull minimal band shape");'
new_guard='bool legacy_three_by_two=all_of(sources.begin(),sources.end(),[](const Source&A){return A.r==3&&A.c==2;});if(legacy_three_by_two){ck(sources.size()==size_t(vector<int>({1,5,16,29,50})[M-7]),"exact legacy faithful hull control family");}else{ck(M>=9&&M<=11,"remaining hull source orders");ck(sources.size()==size_t(vector<int>({1,13,151})[M-9]),"exact remaining faithful hull family");int four_two=0,three_three=0;for(auto&A:sources){ck((A.r==4&&A.c==2)||(A.r==3&&A.c==3),"remaining hull minimal shape");four_two+=A.r==4;three_three+=A.c==3;}ck(four_two==vector<int>({1,12,140})[M-9]&&three_three==vector<int>({0,1,11})[M-9],"exact remaining hull shape partition");}'
replacements=[(old_guard,new_guard),('faithful_three_by_two_hull_square_only_no_higher_homology_or_retract_prunes','faithful_hull_square_only_no_higher_homology_or_retract_prunes')]
derivatives=[]
for suffix in ['bisets.cpp','scope_check.cpp']:
 old=ROOT/'monoid/code'/('faithful_hull_square_'+suffix);new=ROOT/'monoid/code'/('remaining_hull_square_'+suffix)
 s=old.read_text()
 for a,b in replacements:assert s.count(a)==1,(old,a);s=s.replace(a,b)
 assert not new.exists();new.write_text(s);back=s
 for a,b in reversed(replacements):assert back.count(b)==1;back=back.replace(b,a)
 assert back==old.read_text()
 derivatives.append({'parent':ref(old),'successor':ref(new),'exact_replacements':replacements})
result={'status':'PASS_EXACT_TWO_EDITS_PER_ENGINE_SCOPE_AND_METADATA_ONLY','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(Path(__file__)),'input_manifest':ref(OUT/'inputs_verified.json'),'derivatives':derivatives,
 'unchanged_header':ref(ROOT/'monoid/code/cup19_hull_square_producer.hpp'),
 'unchanged_literal_checker':ref(ROOT/'monoid/code/check_literal_hull_squares.cpp'),
 'unchanged_linker':ref(ROOT/'monoid/code/join_hull_square_streaming.py'),
 'legacy_control_scope':'The complete old3x2 families remain admissible for exact before/after controls. Current new inputs are the separate165-hull cover; no mixture or unlisted shape is admitted.',
 'scope':'Source preparation only. No build or new finite execution is claimed. Algorithms, all-zero proof flags, state range2..5, arrow bound19 and all no-pruning predicates are unchanged.'}
p=OUT/'engine_derivations.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
