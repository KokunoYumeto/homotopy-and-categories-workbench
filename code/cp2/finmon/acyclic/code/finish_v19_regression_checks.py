#!/usr/bin/env python3
"""Verify actual27--30 v19 outputs and exact v18 subtree coverage, then bind scope."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
OLD=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
CPP=WORK/'check_partial_restrictions_v19';FAST=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17/check_prefix_stream_cover_v2')
FULL=Path('/tmp/check_universal_short_prunes_cpp')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,x):
 assert not p.exists(),p;p.write_text(json.dumps(x,indent=2)+'\n')
def run(stem,label,argv):
 pre=Path(str(stem)+'.check_'+label)
 write(Path(str(pre)+'.launch.json'),{'argv':list(map(str,argv)),'cwd':str(ROOT),'utc':datetime.now(timezone.utc).isoformat(),
       'driver_source_sha256':sha(Path(__file__)),'executable_sha256':sha(Path(argv[0]))})
 with Path(str(pre)+'.stdout').open('xb')as out,Path(str(pre)+'.stderr').open('xb')as err:
  rc=subprocess.run(list(map(str,argv)),cwd=ROOT,stdout=out,stderr=err).returncode
 write(Path(str(pre)+'.exit.json'),{'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()})
 assert rc==0,(label,rc)

reg=WORK/'prefix_checker_regression/verified.json'
assert json.loads(reg.read_text())['status']=='PASS_FULL_V19_CPP_PYTHON_AND_FROZEN_V18_PREFIX_REGRESSION'
start=time.monotonic();results=[]
for n in [27,28,29,30]:
 stem=WORK/f'five_{n}_v19';old=OLD/f'five_{n}_v18'
 f=lambda s:Path(str(stem)+'.'+s);o=lambda s:Path(str(old)+'.'+s)
 summary=json.loads(f('summary.json').read_text());assert summary['status']=='COMPLETE'and summary['retained']==0
 (WORK/'verification_job_status.json').write_text(json.dumps({'status':'CHECKING_CLOSED_PRODUCER','arrows':n,'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
 run(stem,'full',[FULL,f('universal_prunes.jsonl.gz'),'--expected-arrows',str(n),'--out',f('universal_prunes.verified.json')])
 if n!=30:
  run(stem,'partial',[CPP,f('partial_long_prunes.jsonl.gz'),'--expected-arrows',str(n),'--out',f('partial_long_prunes.verified.json')])
 else:
  existing=json.loads(f('partial_long_prunes.verified.json').read_text())
  assert existing['inputs'][0]['sha256']==sha(f('partial_long_prunes.jsonl.gz'))
  write(f('check_partial.existing_independent_receipt.json'),{'status':'REUSED_EXACT_FULL_CPP_PYTHON_REGRESSION_INPUT','receipt':bind(f('partial_long_prunes.verified.json')),'regression':bind(reg)})
 run(stem,'disjoint',[FAST,'disjoint',f('partial_long_prunes.jsonl.gz'),f('universal_prunes.jsonl.gz'),f('tables.jsonl.gz'),f('prefix_disjoint.verified.json')])
 run(stem,'subtree',[FAST,'regression',o('partial_long_prunes.jsonl.gz'),f('partial_long_prunes.jsonl.gz'),o('universal_prunes.jsonl.gz'),f('universal_prunes.jsonl.gz'),o('tables.jsonl.gz'),f('tables.jsonl.gz'),f('v18_subtree.verified.json')])
 comparison=json.loads(f('v18_subtree.verified.json').read_text())
 assert comparison['status']=='PASS_FAST_EXACT_PARTIAL_CYLINDER_AND_FULL_RECORD_REGRESSION'
 oldscope=json.loads(o('scope.json').read_text());oldprov=json.loads(o('provenance.json').read_text())
 assert oldscope['status']=='PASS'and oldprov['status']=='PASS_COMPLETE_V18_SCOPE_AND_PROVENANCE'
 oldsummary=json.loads(o('summary.json').read_text())
 assert oldscope['search_summary']==oldsummary
 oldrows=[json.loads(x)for x in o('profiles.jsonl').read_text().splitlines()]
 newrows=[json.loads(x)for x in f('profiles.jsonl').read_text().splitlines()]
 assert [r['profile']for r in oldrows]==[r['profile']for r in newrows]
 for a,b in zip(oldrows,newrows,strict=True):
  assert a['f_vector']==b['f_vector']
  assert {k:v for k,v in a.items()if k.endswith('_skip')}=={k:v for k,v in b.items()if k.endswith('_skip')}
 assert comparison['old_partial_prefixes']==oldsummary['partial_long03_pruned']+oldsummary['partial_long14_pruned']
 assert comparison['new_partial_prefixes']==summary['partial_long03_pruned']+summary['partial_long14_pruned']
 assert comparison['identical_partial_prefixes']+comparison['old_partial_prefixes_inside_strict_new_ancestor']==comparison['old_partial_prefixes']
 for field,key in [('universal_records','universal'),('tables','tables')]:
  c=comparison[field];assert c['old']==c['covered']+c['identical_remaining']
  if field=='universal_records':
   assert c['old']==sum(oldsummary[k]for k in ['universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned'])
   assert c['identical_remaining']==sum(summary[k]for k in ['universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned'])
  else:assert c['old']==oldsummary['retained']and c['identical_remaining']==summary['retained']
 actual_inputs=[o('partial_long_prunes.jsonl.gz'),f('partial_long_prunes.jsonl.gz'),o('universal_prunes.jsonl.gz'),f('universal_prunes.jsonl.gz'),o('tables.jsonl.gz'),f('tables.jsonl.gz')]
 for item,path in zip(comparison['inputs'],actual_inputs,strict=True):assert Path(item['path']).resolve()==path.resolve()and item['sha256']==sha(path)
 write(f('v18_regression_join.json'),{'status':'PASS_COMPLETE_V18_V19_PROFILE_AND_SUBTREE_REGRESSION','arrows':n,
       'old_scope':bind(o('scope.json')),'old_provenance':bind(o('provenance.json')),'old_summary':bind(o('summary.json')),
       'old_profiles':bind(o('profiles.jsonl')),'new_summary':bind(f('summary.json')),'new_profiles':bind(f('profiles.jsonl')),
       'subtree':bind(f('v18_subtree.verified.json')),'driver_source':bind(Path(__file__))})
 run(stem,'scope',[sys.executable,OWN/'code/audit_scope_v19.py',stem,str(n)])
 run(stem,'provenance',[sys.executable,OWN/'code/bind_v19_complete_provenance.py',stem,str(n)])
 prov=json.loads(f('provenance.json').read_text());assert prov['status']=='PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE'
 results.append({'arrows':n,'scope':bind(f('scope.json')),'provenance':bind(f('provenance.json')),'regression':bind(f('v18_regression_join.json')),
                 'restrictions':summary['short_restriction03_pruned']+summary['short_restriction14_pruned']})
 print(json.dumps({'arrows':n,'status':'COMPLETE_REGRESSION_SCOPE_PROVENANCE_PASS','new_restriction_records':results[-1]['restrictions'],'elapsed':time.monotonic()-start}),flush=True)
write(WORK/'regressions27_30_verified.json',{'status':'PASS_ALL27_THROUGH30_V19_INDEPENDENT_CHECKS_SCOPES_AND_V18_SUBTREE_REGRESSIONS',
      'utc':datetime.now(timezone.utc).isoformat(),'results':results,'prefix_checker_regression':bind(reg),'driver_source':bind(Path(__file__))})
(WORK/'verification_job_status.json').write_text(json.dumps({'status':'ALL27_THROUGH30_V19_COMPLETE_PASS','elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
