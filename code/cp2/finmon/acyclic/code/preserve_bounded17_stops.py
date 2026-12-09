#!/usr/bin/env python3
"""Record intentional stop of redundant bounded17 jobs; preserve every byte."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic';WORK=Path('/workspace/library-files/FINMON_CP2_work/four17_bounded')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
records=[]
for name,session,indices in [('past_failures_001',45121,[195,210,231,244,247]),('remaining_finite_001',94727,[5,187,236,237,238,239,241,255,257,591,592])]:
 folder=WORK/name;closed=[]
 for q in sorted(folder.glob('*.complete.json')):
  j=json.loads(q.read_text());assert j['status']=='CHECKED_COMPLETE';closed.append(j['index'])
  canonical=Path('/tmp/finmon_four17_bisets')/q.name;assert canonical.read_bytes()==q.read_bytes()
 files=[{'path':str(q),'bytes':q.stat().st_size,'sha256':sha(q)}for q in sorted(folder.rglob('*'))if q.is_file()]
 records.append({'directory':str(folder),'session':session,'observed_interrupt_exit_code':130,'requested_profiles':indices,'closed_independently_checked_profiles':closed,'incomplete_profiles':[i for i in indices if i not in closed],'preserved_files':files})
summary=ROOT/'converse/scope17/four17_checked_scope_summary.json';join=json.loads(summary.read_text());assert join['status']=='PASS_COMPLETE_FOUR_OBJECT_SEVENTEEN'
out={'status':'INTENTIONALLY_STOPPED_REDUNDANT_AFTER_COMPLETE_GLOBAL17_GATE','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root_authorization':'Stop both remaining bounded17 producers45121/94727 intentionally; complete global17 gate requires no additional numerical work.','batches':records,'independent_complete_global17_summary':{'path':str(summary),'sha256':sha(summary)},'source_sha256':sha(Path(__file__)),'scope':'Both session interrupts returned130. Only closed independently checked195/210 receipts are additional numerical evidence. Partial streams, possible incomplete gzip footers, logs and every earlier failure remain preserved and are not claimed as complete. The proved global17 gate is independently finalized without requiring these unfinished jobs.'}
q=OWN/'outputs/four17_bounded_intentional_stops.json';assert not q.exists();q.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'closed':{r['directory']:r['closed_independently_checked_profiles']for r in records},'receipt':str(q),'sha256':sha(q)},indent=2))
