#!/usr/bin/env python3
"""Continue ready large scopes with the allocation-free literal checker.

Separate output files are atomically published only after a complete PASS.
The earlier verifier remains valid and its output is never treated as done
until the independent receipt is valid JSON and all counts match.
"""
from pathlib import Path
import concurrent.futures,hashlib,json,os,subprocess,time

ROOT=Path(__file__).resolve().parents[2]
RUN=Path('/tmp/FINMON_CP2_triangular17_runs')
SEP=RUN/'ready_checks';SEP.mkdir(exist_ok=True)
BAND=Path('/tmp/FINMON_CP2_triangular_inputs')
def read(p):
 try:return json.loads(p.read_text())
 except (OSError,ValueError):return None
def run(profile):
 m,n,s=profile;stem=f'm{m}_n{n}_s{s}';p=RUN/stem;t0=time.monotonic()
 while True:
  producer=read(Path(str(p)+'.out'))
  if producer and producer.get('status')=='COMPLETE':break
  log=Path(str(p)+'.log')
  if log.exists() and 'what():' in log.read_text():
   raise RuntimeError((stem,'producer guard/failure, no completed scope'))
  time.sleep(2)
 source=BAND/f'sources_{m}.tsv'
 target=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv'
 stages=[('scope',['/tmp/triangular17_scope_check',str(m),str(n),str(s),str(source),str(BAND),str(target),str(p)]),
 ('literal',['/tmp/check_literal_bisets_stack',str(p)+'.certificates.tsv.gz']),
 ('stream_join',['python',str(ROOT/'monoid/code/join_biset_streams.py'),'--m',str(m),'--n',str(n),'--s',str(s),'--sources',str(source),'--right-actions',str(p)+'.right_actions.tsv.gz','--target-catalog',str(target),'--left-actions',str(p)+'.left_actions.tsv.gz','--certificates',str(p)+'.certificates.tsv.gz','--out',str(SEP/(stem+'.stream_join_verified.json'))])]
 events=[]
 for name,command in stages:
  dest=Path(str(p)+'.'+name+'_verified.json');old=read(dest)
  if old and old.get('status')=='PASS':
   events.append({'stage':name,'status':'PASS_EXISTING_COMPLETE_RECEIPT'});continue
  receipt=SEP/(stem+'.'+name+'_verified.json')
  stdout=receipt if name!='stream_join' else SEP/(stem+'.stream_join.out')
  with stdout.open('w') as f,(SEP/(stem+'.'+name+'.log')).open('w') as err:
   a=subprocess.run(command,cwd=ROOT,stdout=f,stderr=err)
  checked=read(receipt)
  assert a.returncode==0 and checked and checked.get('status')=='PASS',(stem,name,a.returncode)
  if name=='literal':assert checked['records']==producer['retained'] and checked['unexcluded_records']==0
  if name=='stream_join':assert checked['retained_literal_categories_matched']==producer['retained'] and checked['action_orbits_read']==producer['biset_state_orbits']
  temporary=SEP/(stem+'.'+name+'.publish.json');temporary.write_text(json.dumps(checked,indent=2)+'\n');os.replace(temporary,dest)
  events.append({'stage':name,'command':command,'status':'PASS','receipt':str(receipt)})
 a=read(Path(str(p)+'.scope_verified.json'));b=read(Path(str(p)+'.literal_verified.json'));c=read(Path(str(p)+'.stream_join_verified.json'))
 for key in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:
  assert producer[key]==a[key],(stem,key)
 assert b['records']==c['retained_literal_categories_matched']==producer['retained']
 assert b['square_zero']==producer['square_zero'] and b['positive_H3']==producer['positive_H3']
 assert producer['unexcluded']==b['unexcluded_records']==0
 result={'status':'PASS_COMPLETE_INDEPENDENT_SCOPE_LITERAL_AND_EXACT_LINKAGE','profile':profile,'stages':events,'seconds':time.monotonic()-t0}
 Path(str(p)+'.ready_verification_complete.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ['status','profile','seconds']}),flush=True)
 return result

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 results=list(pool.map(run,[(7,4,6),(8,3,6),(8,4,5),(8,5,4)]))
(RUN/'ready_verification_jobs_complete.json').write_text(json.dumps({'status':'PASS','jobs':results},indent=2)+'\n')
