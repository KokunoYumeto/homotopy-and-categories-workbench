#!/usr/bin/env python3
"""Recover exact prior failure bytes from retained stdout; never replace a receipt."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OWN=ROOT/'acyclic'
TAIL=Path('/home/agent/FINMON_CP2_work/four17_tail')
LOG=TAIL.parent/'four17_tail_launch.stdout'
CANONICAL=Path('/tmp/finmon_four17_bisets')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
indices={290,310,389,390}
records={}
for line_number,line in enumerate(LOG.read_text().splitlines(),1):
 record=json.loads(line)
 if record.get('index') in indices:
  index=record['index'];assert index not in records;records[index]=(line_number,record)
assert set(records)==indices
out=[]
for index in sorted(indices):
 line_number,record=records[index]
 assert record['status']=='FAILED_NOT_COMPLETE'
 assert 'invalid literal for int()' in record['error']
 original=TAIL/f'profile_{index:04d}.failure.json'
 private=TAIL/f'profile_{index:04d}.complete.json'
 public=CANONICAL/private.name
 receipt=json.loads(private.read_text())
 assert public.read_bytes()==private.read_bytes()
 old=receipt['preserved_launcher_failure']
 assert old['path']==str(original)
 # Exactly the serialization of frozen run_four17_bisets.py:write.
 recovered_bytes=(json.dumps(record,indent=2)+'\n').encode()
 assert hashlib.sha256(recovered_bytes).hexdigest()==old['sha256']
 recovered=TAIL/f'profile_{index:04d}.launcher_dispatch_failure.recovered.json'
 assert not recovered.exists()
 recovered.write_bytes(recovered_bytes)
 assert sha(recovered)==old['sha256']
 later=json.loads(original.read_text())
 assert later['status']=='FAILED_NOT_COMPLETE' and later['index']==index
 assert "No space left on device" in later['error']
 assert 'temporary.write_bytes' in later['traceback']
 matching=[]
 recovery_log=TAIL.parent/'four17_tail_recovery_002.stdout'
 for no,line in enumerate(recovery_log.read_text().splitlines(),1):
  j=json.loads(line)
  if j.get('index')==index:
   assert j==later;matching.append(no)
 assert len(matching)==1
 out.append({'index':index,'original_historical_path':str(original),'historical_sha256':old['sha256'],'exact_recovered_path':str(recovered),'exact_recovered_sha256':sha(recovered),'original_log_path':str(LOG),'original_log_sha256':sha(LOG),'original_log_line':line_number,'later_publication_failure_path':str(original),'later_publication_failure_sha256':sha(original),'later_failure_log_path':str(recovery_log),'later_failure_log_sha256':sha(recovery_log),'later_failure_log_line':matching[0],'unchanged_private_receipt_path':str(private),'unchanged_canonical_receipt_path':str(public),'unchanged_receipt_sha256':sha(private)})
report={'status':'PASS_EXACT_HISTORICAL_FAILURE_RECOVERY','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':out,'recovery_source_sha256':sha(Path(__file__)),'frozen_json_writer_path':str(OWN/'code/run_four17_bisets.py'),'frozen_json_writer_sha256':sha(OWN/'code/run_four17_bisets.py'),'cause':'The verification-only recovery driver bound the original launch-dispatch failure in its private receipt. A subsequent no-space publication exception passed through the inherited guarded runner, which reused the failure filename and replaced that earlier failure JSON. The launch stdout retained the full original error object.','scope':'Every original failure object is restored to a distinct path with exactly the historically bound SHA256. Both original and later failure events remain explicit. No complete receipt, current failure file, source, or mathematical stream is edited. The separate finalizer must explicitly resolve these four historical path/digest pairs via this supplement.'}
q=OWN/'outputs/four17_tail_failure_history_recovered.json';assert not q.exists();q.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'indices':sorted(indices),'receipt':str(q),'sha256':sha(q)},indent=2))
