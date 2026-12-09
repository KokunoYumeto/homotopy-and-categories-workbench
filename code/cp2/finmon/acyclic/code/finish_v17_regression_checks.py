#!/usr/bin/env python3
"""Complete independent v17 checks and exact closed-v16 regressions in order."""
from pathlib import Path
import datetime,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'acyclic/code';WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17');OLD=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v16')
def write(j):(WORK/'verification_job_status.json').write_text(json.dumps(j,indent=2)+'\n')
def run(n,label,argv):
 write({'status':'RUNNING_'+label.upper(),'arrows':n,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
 with (WORK/f'five_{n}_v17.{label}.stdout').open('wb')as out,(WORK/f'five_{n}_v17.{label}.stderr').open('wb')as err:
  rc=subprocess.run(argv,stdout=out,stderr=err).returncode
 assert rc==0,(n,label,rc)
for n in [27,28,29,30]:
 stem=WORK/f'five_{n}_v17';file=lambda s:Path(str(stem)+'.'+s)
 while not file('summary.json').exists()or file('summary.json').stat().st_size==0:
  write({'status':'WAITING_FOR_CLOSED_PRODUCER','arrows':n,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});time.sleep(5)
 summary=json.loads(file('summary.json').read_text());assert summary['status']=='COMPLETE'and summary['arrows']==n
 assert summary['retained']==0,'Remaining full tables require separate certificate production/checking before this driver can continue'
 run(n,'universal_check',['/tmp/check_universal_short_prunes_cpp',str(file('universal_prunes.jsonl.gz')),'--expected-arrows',str(n),'--out',str(file('universal_prunes.verified.json')),'--records',str(file('universal_prunes.verified.tsv.gz'))])
 run(n,'partial_check',['/tmp/check_partial_long_prunes_v16_cpp',str(file('partial_long_prunes.jsonl.gz')),'--expected-arrows',str(n),'--out',str(file('partial_long_prunes.verified.json')),'--records',str(file('partial_long_prunes.verified.tsv.gz'))])
 run(n,'subtree_regression',['python',str(CODE/'compare_v16_v17_profiles.py'),str(OLD/f'five_{n}_v16'),str(stem)])
 run(n,'scope_join',['python',str(CODE/'audit_scope_v17.py'),str(stem),str(n)])
 run(n,'provenance_join',['python',str(CODE/'bind_v17_complete_provenance.py'),str(stem),str(n)])
 print(json.dumps({'status':'COMPLETE_SCOPE_REGRESSION_AND_PROVENANCE','arrows':n,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}),flush=True)
write({'status':'ALL27_THROUGH30_V17_REGRESSIONS_AND_CHECKS_COMPLETE','arrows':[27,28,29,30],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
