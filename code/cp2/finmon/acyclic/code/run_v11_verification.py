"""Verify a closed v11 search without changing its literal outputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

p=argparse.ArgumentParser();p.add_argument('n',type=int);p.add_argument('stem');a=p.parse_args()
stem=Path(a.stem);status=Path(a.stem+'.verification_status.json')
summary=json.loads(Path(a.stem+'.summary.json').read_text())
assert summary['status']=='COMPLETE' and summary['arrows']==a.n
commands=[
 ('certify',['/tmp/finmon_cp2_certify_acyclic_cpp_v2',a.stem+'.tables.jsonl.gz',a.stem+'.certificates.tsv.gz'],'cpp_certify_summary.json'),
 ('verify',['/tmp/finmon_cp2_check_acyclic_cpp_v2',a.stem+'.certificates.tsv.gz'],'cpp_verify_summary.json'),
 ('join',['/tmp/finmon_cp2_link_acyclic_streams_v2',a.stem+'.tables.jsonl.gz',a.stem+'.certificates.tsv.gz'],'stream_join.json'),
 ('universal_verify',['python','FINMON_CP2/monoid/code/check_universal_short_prunes.py',a.stem+'.universal_prunes.jsonl.gz','--expected-arrows',str(a.n),'--out',a.stem+'.universal_prunes.verified.json','--records',a.stem+'.universal_prunes.verified.tsv.gz'],'universal_verify.stdout'),
 ('scope',['python','FINMON_CP2/acyclic/code/audit_scope_v11.py',a.stem,str(a.n)],'scope.stdout')]
state={'pid':os.getpid(),'arrows':a.n,'stem':a.stem,'started_unix':time.time(),'completed_stages':[]}
def save():
 tmp=Path(str(status)+'.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(status)
for name,cmd,out in commands:
 state.update(status='RUNNING',current_stage=name,current_command=cmd);save();start=time.monotonic()
 with open(a.stem+'.'+out,'w') as stdout,open(a.stem+'.'+name+'.stderr','w') as stderr:
  run=subprocess.run(cmd,stdout=stdout,stderr=stderr)
 if run.returncode:
  state.update(status='FAILED',returncode=run.returncode);save();raise SystemExit(run.returncode)
 state['completed_stages'].append({'stage':name,'seconds':time.monotonic()-start,
   'stdout_sha256':hashlib.sha256(Path(a.stem+'.'+out).read_bytes()).hexdigest()});save()
state.update(status='COMPLETE',current_stage=None,finished_unix=time.time());save()
