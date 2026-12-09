#!/usr/bin/env python3
"""Separate reviewed row-independent refinement of the full mixed8 checker.

The old unpruned producer and checker remain unchanged. This checker reads
their entire closed action stream and explicitly accounts for every record
omitted by the proved row-independent-core theorem.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]; C=ROOT/'monoid/code'
oldpath=C/'p5_mixed_eighteen_check.cpp';old=oldpath.read_text();text=old;changes=[]
def rep(a,b):
 global text
 assert text.count(a)==1,(a[:120],text.count(a));text=text.replace(a,b);changes.append({'old':a,'new':b})
rep('// Independent mixed-five7/8-state scope checker.',
    '// Independent mixed-five8-state scope checker with the reviewed row-independent omission.')
rep('ck((S==7||S==8)&&N==5,"mixed-five profile")',
    'ck(S==8&&N==5,"mixed-eight profile")')
rep('Records take(int ri,int mi){',
    'uint64_t discard(int ri,int mi){\n   ck(ended||key>=make_pair(ri,mi),"unconsumed earlier omitted scope");\n   uint64_t n=0;while(matches(ri,mi)){++n;next();}return n;\n  }\n  Records take(int ri,int mi){')
rep('h3=0,scopes=0;map<string,uint64_t>gates;',
    'h3=0,scopes=0,analytically_omitted_records=0;map<string,uint64_t>gates;set<int>omitted_right_indices;')
rep('gate="full_regular_core_wedge";if(!gate.empty()){++gates[gate];ck(!reader.matches(ri,t.index),"pruned pair has records");}',
    'gate="full_regular_core_wedge";else if(fixed==0&&R[0]==R[2]&&R[1]==R[3])gate="row_independent_core";if(!gate.empty()){++gates[gate];if(gate=="row_independent_core"){omitted_right_indices.insert(ri);analytically_omitted_records+=reader.discard(ri,t.index);}else ck(!reader.matches(ri,t.index),"pruned pair has records");}')
rep('ck(reader.ended&&total_orbits==reader.record_count,"entire stream");',
    'ck(omitted_right_indices==set<int>({1,4,10,20,23}),"exact five reviewed omitted right forms");ck(scopes==24*42&&gates["row_independent_core"]==5*42,"exact refined finite scopes");ck(reader.ended&&total_orbits+analytically_omitted_records==reader.record_count,"entire stream including analytic omissions");')
rep('<<",\\\"independent_DFS_nodes\\\":"<<total_nodes',
    '<<",\\\"analytically_omitted_action_records\\\":"<<analytically_omitted_records<<",\\\"full_action_stream_records\\\":"<<reader.record_count<<",\\\"independent_DFS_nodes\\\":"<<total_nodes')
path=C/'p5_mixed_eighteen_row_scope_check.cpp';path.write_text(text)
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_p5')
receipt={'status':'SEPARATE_REVIEWED_ROW_INDEPENDENT_SCOPE_REFINEMENT',
 'old_path':str(oldpath),'old_sha256':hashlib.sha256(old.encode()).hexdigest(),
 'new_path':str(path),'new_sha256':hashlib.sha256(text.encode()).hexdigest(),
 'changes':changes,'proof':str(ROOT/'monoid/sections_p5_row_independent.tex'),
 'proof_sha256':hashlib.sha256((ROOT/'monoid/sections_p5_row_independent.tex').read_bytes()).hexdigest(),
 'scope_note':'All1218 original groups remain in the full producer/action/literal streams. This checker uses the proved five-form omission and exhausts the other1008 groups. No partial original checker receipt is a premise.'}
(out/'mixed8_row_scope_checker_derivation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'sha256':receipt['new_sha256']}))
