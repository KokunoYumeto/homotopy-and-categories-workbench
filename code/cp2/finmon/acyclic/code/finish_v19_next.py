#!/usr/bin/env python3
"""Independently check a fresh completed31/32/33 v19 census and bind its scope."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'acyclic/code'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
FAST_WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def read(p):return json.loads(p.read_text())
def checked(x):assert sha(Path(x['path']))==x['sha256']
def write(p,j):
 with p.open('x')as f:f.write(json.dumps(j,indent=2)+'\n')
def now():return datetime.now(timezone.utc).isoformat()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('arrows',type=int,choices=[31,32,33]);args=parser.parse_args()
 stem=WORK/f'five_{args.arrows}_v19';file=lambda s:Path(str(stem)+'.'+s)
 status=file('verification_status.json');assert not status.exists()
 def update(value):status.write_text(json.dumps({'status':value,'arrows':args.arrows,'utc':now()},indent=2)+'\n')
 controls_path=WORK/'regressions27_30_verified.json';controls=read(controls_path)
 assert controls['status']=='PASS_ALL27_THROUGH30_V19_INDEPENDENT_CHECKS_SCOPES_AND_V18_SUBTREE_REGRESSIONS'
 assert [r['arrows']for r in controls['results']]==[27,28,29,30]
 for row in controls['results']:
  for key in ['scope','provenance','regression']:checked(row[key])
 checker_reg_path=WORK/'prefix_checker_regression/verified.json';checker_reg=read(checker_reg_path)
 assert checker_reg['status']=='PASS_FULL_V19_CPP_PYTHON_AND_FROZEN_V18_PREFIX_REGRESSION'
 for key in ['python_source','cpp_source','cpp_binary','support','regression_source','checker_derivation','frozen_old_receipt','controls']:checked(checker_reg[key])
 high_path=WORK/'high_bit_controls/verified.json';high=read(high_path)
 assert high['status']=='PASS_V19_HIGH_BIT_FILLINGS_AND_KNOWN38_GUARD'
 for key in ['python_source','cpp_source','cpp_binary','control_source','known38_literal','producer_guard_source','producer_source','producer_guard_binary','producer_guard_stdout']:checked(high[key])
 fast_reg_path=FAST_WORK/'fast_prefix_regressions_v2/regression_verified.json';fast_reg=read(fast_reg_path)
 assert fast_reg['status']=='PASS_CPP_PYTHON_EXACT_PREFIX_JOIN_REGRESSION27_THROUGH31'
 for key in ['cpp_source','independent_infrastructure','binary','regression_source']:checked(fast_reg[key])
 write(file('verification_launch.json'),{'status':'WAITING_FOR_CLOSED_PRODUCER','utc':now(),'driver':bind(Path(__file__)),
       'controls':bind(controls_path),'partial_checker_regression':bind(checker_reg_path),'fast_regression':bind(fast_reg_path),
       'high_bit_and_known38_controls':bind(high_path)})
 while not file('exit.json').exists():
  if file('interrupted.json').exists():
   update('PRODUCER_INTERRUPTED_INCOMPLETE');raise RuntimeError('Producer interrupted; no completion inferred')
  update('WAITING_FOR_CLOSED_PRODUCER');time.sleep(5)
 exit_record=read(file('exit.json'));assert exit_record['returncode']==0
 summary=read(file('summary.json'))
 assert summary['status']=='COMPLETE'and summary['skipped_profiles']==0 and summary['arrows']==args.arrows
 if summary['retained']:
  update('RETAINED_TABLES_REQUIRE_SEPARATE_LITERAL_CERTIFICATION')
  raise RuntimeError('Retained tables require separate integral/cup treatment; scope not closed')
 launch=read(file('launch.json'));build=read(WORK/'build_manifest.json')
 assert launch['binary_sha256']==sha(Path(build['binary']))==build['binary_sha256']
 assert launch['source_manifest_sha256']==sha(WORK/'source_manifest.json')
 def run(label,argv):
  argv=list(map(str,argv));update('RUNNING_'+label.upper())
  p=file(label+'.launch.json')
  write(p,{'status':'LAUNCHED','argv':argv,'cwd':str(ROOT),'utc':now(),'driver':bind(Path(__file__)),
           'executable':bind(Path(argv[0])),'producer_exit':bind(file('exit.json')),'summary':bind(file('summary.json')),
           'partial_regression':bind(checker_reg_path),'fast_regression':bind(fast_reg_path)})
  with file(label+'.stdout').open('xb')as out,file(label+'.stderr').open('xb')as err:
   rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
  write(file(label+'.exit.json'),{'status':'EXIT_ZERO'if rc==0 else'FAILED_INCOMPLETE','returncode':rc,'utc':now(),
        'launch':bind(p),'stdout':bind(file(label+'.stdout')),'stderr':bind(file(label+'.stderr'))})
  assert rc==0,(label,rc)
 run('universal_check',[Path('/tmp/check_universal_short_prunes_cpp'),file('universal_prunes.jsonl.gz'),'--expected-arrows',args.arrows,'--out',file('universal_prunes.verified.json'),'--records',file('universal_prunes.verified.tsv.gz')])
 run('partial_check',[Path(checker_reg['cpp_binary']['path']),file('partial_long_prunes.jsonl.gz'),'--expected-arrows',args.arrows,'--out',file('partial_long_prunes.verified.json'),'--records',file('partial_long_prunes.verified.tsv.gz')])
 run('prefix_disjoint',[Path(fast_reg['binary']['path']),'disjoint',file('partial_long_prunes.jsonl.gz'),file('universal_prunes.jsonl.gz'),file('tables.jsonl.gz'),file('prefix_disjoint.verified.json')])
 run('scope_join',[Path(sys.executable),CODE/'audit_scope_v19.py',stem,args.arrows])
 run('provenance_join',[Path(sys.executable),CODE/'bind_v19_complete_provenance.py',stem,args.arrows])
 assert read(file('provenance.json'))['status']=='PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE'
 stages=['universal_check','partial_check','prefix_disjoint','scope_join','provenance_join']
 for label in stages:assert read(file(label+'.exit.json'))['returncode']==0
 write(file('verification_complete.json'),{'status':'COMPLETE_INDEPENDENT_CERTIFICATES_SCOPE_AND_PROVENANCE','arrows':args.arrows,'utc':now(),
       'driver':bind(Path(__file__)),'producer_launch':bind(file('launch.json')),'producer_exit':bind(file('exit.json')),
       'verification_launch':bind(file('verification_launch.json')),
       'stages':[{'stage':label,'launch':bind(file(label+'.launch.json')),'exit':bind(file(label+'.exit.json'))}for label in stages],
       'scope':bind(file('scope.json')),'provenance':bind(file('provenance.json'))})
 update('COMPLETE_INDEPENDENT_CERTIFICATES_SCOPE_AND_PROVENANCE')
 print(json.dumps({'status':'COMPLETE_INDEPENDENT_CERTIFICATES_SCOPE_AND_PROVENANCE','arrows':args.arrows,'profiles':summary['profiles'],'retained':summary['retained']}),flush=True)
if __name__=='__main__':main()
