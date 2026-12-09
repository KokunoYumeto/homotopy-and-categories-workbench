"""Run recorded finite stages with atomic status, suitable for a detached group.
The parent records the process group for explicit termination on task stop.
"""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('n',type=int);p.add_argument('stem');p.add_argument('--version',type=int,default=9);p.add_argument('--skip-search',action='store_true');a=p.parse_args();stem=Path(a.stem);status=Path(a.stem+'.job_status.json')
commands=[]
if not a.skip_search:commands.append(('search',[f'/tmp/finmon_cp2_search_five_v{a.version}',str(a.n),a.stem],'summary.json'))
commands.extend([('certify',['/tmp/finmon_cp2_certify_acyclic_cpp_v2',a.stem+'.tables.jsonl.gz',a.stem+'.certificates.tsv.gz'],'cpp_certify_summary.json'),('verify',['/tmp/finmon_cp2_check_acyclic_cpp_v2',a.stem+'.certificates.tsv.gz'],'cpp_verify_summary.json'),('join',['/tmp/finmon_cp2_link_acyclic_streams_v2',a.stem+'.tables.jsonl.gz',a.stem+'.certificates.tsv.gz'],'stream_join.json'),('scope',['python',f'FINMON_CP2/acyclic/code/audit_scope_v{a.version}.py',a.stem,str(a.n)],'scope.stdout')])
state={'pid':os.getpid(),'pgid':os.getpgrp(),'arrows':a.n,'stem':a.stem,'version':a.version,'started_unix':time.time(),'completed_stages':[]}
def save():
 tmp=Path(str(status)+'.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(status)
for name,cmd,out in commands:
 state.update(status='RUNNING',current_stage=name,current_command=cmd);save();started=time.monotonic()
 with open(a.stem+'.'+out,'w') as stdout,open(a.stem+'.'+name+'.stderr','w') as stderr:run=subprocess.run(cmd,stdout=stdout,stderr=stderr)
 if run.returncode:
  state.update(status='FAILED',returncode=run.returncode);save();raise SystemExit(run.returncode)
 state['completed_stages'].append({'stage':name,'seconds':time.monotonic()-started,'stdout_sha256':hashlib.sha256(Path(a.stem+'.'+out).read_bytes()).hexdigest()});save()
state.update(status='COMPLETE',current_stage=None,finished_unix=time.time());save()
