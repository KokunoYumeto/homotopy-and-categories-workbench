#!/usr/bin/env python3
"""Preserve a killed scope compiler; reuse the two completed producer builds."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hull_square11')
old=ROOT/'monoid/code/build_remaining_hull_square_engines.py';new=ROOT/'monoid/code/resume_remaining_hull_scope_build.py'
a="env=dict(os.environ);env['TMPDIR']=str(BUILD/'tmp');stages=[];binaries={}"
b="""env=dict(os.environ);env['TMPDIR']=str(BUILD/'tmp');stages=[];binaries={}
prior_pair=[]
for repeat in (1,2):
 observed=BASE/'builds_first'/('remaining_hull_square_bisets_'+str(repeat)+'.observed.json')
 row=json.loads(observed.read_text());assert row['exit_code']==0
 for key in ('source','stdout','stderr','binary'):assert ref(row[key]['path'])==row[key]
 assert row['source']==ref(CODE/'remaining_hull_square_bisets.cpp')
 assert row['command'][-2:]==['-o',row['binary']['path']]
 stages.append(row);prior_pair.append(row['binary'])
assert prior_pair[0]['sha256']==prior_pair[1]['sha256']
binaries['remaining_hull_square_bisets.cpp']=prior_pair
failure=json.loads((BASE/'builds_first/remaining_hull_square_scope_check_1.observed.json').read_text())
assert failure['exit_code']==1
for key in ('source','stdout','stderr'):assert ref(failure[key]['path'])==failure[key]
assert failure['source']==ref(CODE/'remaining_hull_square_scope_check.cpp')
"""
c="for name in ['remaining_hull_square_bisets.cpp','remaining_hull_square_scope_check.cpp']:"
d="for name in ['remaining_hull_square_scope_check.cpp']:"
s=old.read_text();edits=[(a,b),(c,d)]
for x,y in edits:assert s.count(x)==1;s=s.replace(x,y)
assert not new.exists();new.write_text(s);back=s
for x,y in reversed(edits):assert back.count(y)==1;back=back.replace(y,x)
assert back==old.read_text()
def ref(p):
 v=p.read_bytes();return {'path':str(p),'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()}
result={'utc':datetime.now(timezone.utc).isoformat(),'program':ref(Path(__file__)),'parent':ref(old),'successor':ref(new),'exact_replacements':edits,
 'preserved_first_wrapper':{'observed_exit_code':1,'tool_chunk':'590c3e'},
 'preserved_stages':[ref(BASE/'builds_first'/f'{name}.observed.json') for name in ['remaining_hull_square_bisets_1','remaining_hull_square_bisets_2','remaining_hull_square_scope_check_1']],
 'scope':'Only the incomplete independent scope double-build is retried; source/flags/algorithms unchanged. The closed producer pair is rehashed and reused.'}
p=BASE/'scope_build_resume_derivation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
