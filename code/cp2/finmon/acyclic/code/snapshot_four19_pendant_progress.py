#!/usr/bin/env python3
"""Read-only state snapshot; no certificate or whole-scope adoption."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
RUN = BASE/'scope19/engine_v2/objects4_production_001'
def ref(p):
    p=Path(p); data=p.read_bytes()
    return {'path':str(p),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
schedule_path=ROOT/'acyclic/outputs/four19_v2_selected_schedule.json'
supplement_path=ROOT/'acyclic/outputs/pendant_arbitrary_stalk_nineteen_scope.json'
schedule=json.loads(schedule_path.read_text()); supplement=json.loads(supplement_path.read_text())
old=set(schedule['old_complete_indices']); selected=set(schedule['selected_indices'])
assert not old & selected and len(old|selected)==3672
rows=[]
for p in sorted(RUN.glob('profile_*.complete.json')):
    j=json.loads(p.read_text())
    rows.append({'index':j['index'],'status':j['status'],'receipt':ref(p),'records':j['stream_info']['records']})
new={x['index'] for x in rows}
assert len(new)==len(rows) and new<=selected
four=next(x for x in supplement['supports'] if x['support']=='four')
proof={x['previous_index'] for x in four['proved_rows']}
assert len(proof)==744
missing=selected-new
counts={'total_profiles':3672,'old_closed':len(old),'v2_selected':len(selected),
        'v2_closed_receipts_present':len(new),'v2_missing_receipts':len(missing),
        'pendant_proof_profiles':len(proof),'proof_old_closed':len(proof&old),
        'proof_v2_closed':len(proof&new),'proof_v2_missing':len(proof&missing),
        'nonproof_missing':len(missing-proof),'v2_records_reported':sum(x['records'] for x in rows)}
out=BASE/'scope19/pendant_arbitrary_stalk_001/progress_snapshot_001.json'
assert not out.exists()
result={'status':'READ_ONLY_PARTIAL_PROGRESS_SNAPSHOT_NO_SCOPE_CLOSURE',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),
 'schedule':ref(schedule_path),'supplement':ref(supplement_path),'run_directory':str(RUN),
 'counts':counts,'closed_v2_receipts':rows,'missing_v2_indices':sorted(missing),
 'proof_missing_v2_indices':sorted(proof&missing),'nonproof_missing_indices':sorted(missing-proof),
 'scope':'Presence and parsed metadata only. Complete literal streams are not rechecked here. The live run is unchanged.'}
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'output':ref(out),'counts':counts}))
