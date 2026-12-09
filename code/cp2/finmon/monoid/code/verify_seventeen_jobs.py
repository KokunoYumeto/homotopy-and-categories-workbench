#!/usr/bin/env python3
"""Run complete independent checks only after each fresh producer finishes.
The producer's exact completion footer is required. Missing/failed scopes
are never promoted by this orchestration script.
"""
from pathlib import Path
import concurrent.futures,json,subprocess,time,hashlib
ROOT=Path(__file__).resolve().parents[2]
GEN=Path('/tmp/FINMON_CP2_triangular17_runs');P5=Path('/tmp/FINMON_CP2_p5_seventeen')
BAND=Path('/tmp/FINMON_CP2_triangular_inputs');EXTRA=Path('/tmp/FINMON_CP2_triangular17_inputs')
jobs=[]
for m,n,s in [(6,7,4),(6,6,5),(6,5,6),(6,4,7),(7,6,4),(7,5,5),(7,4,6),(7,3,7),(8,5,4),(8,4,5),(8,3,6)]:
 retract=s==7;stem=f'm{m}_n{n}_s{s}'+('_retract' if retract else '');prefix=GEN/stem
 source=BAND/f'sources_{m}.tsv';normal=EXTRA if m==7 and s==7 else BAND;target=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv'
 scope=['/tmp/triangular17_retract_scope_check' if retract else '/tmp/triangular17_scope_check',str(m),str(n),str(s),str(source),str(normal),str(target),str(prefix)]
 linker=['--sources',str(source),'--right-actions',str(prefix)+'.right_actions.tsv.gz']
 jobs.append((m,n,s,prefix,scope,linker,target,str(prefix)+'.left_actions.tsv.gz'))
for n,s in [(4,8),(6,6),(7,5),(8,4)]:
 prefix=P5/f'p5_n{n}_s{s}';normal=ROOT/f'outputs/p5_bisets/right_acts_{s}.tsv' if s!=8 else ROOT/'monoid/certificates/p5_small_targets/right_acts_8.tsv'
 target=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv' if n!=8 else P5/'all_two_sided_band_monoids_8.tsv'
 scope=['/tmp/p5_seventeen_scope_check' if n!=8 else '/tmp/p5_eight_corner_check',str(s),str(n),str(normal),str(target),str(prefix)+'.actions.tsv.gz']
 jobs.append((5,n,s,prefix,scope,['--p5-band-input',str(normal)],target,str(prefix)+'.actions.tsv.gz'))
def read_json(p):
 try:return json.loads(p.read_text())
 except (OSError,ValueError):return None
def run(job):
 m,n,s,p,scope,linker,target,actions=job;started=time.monotonic();record={'profile':[m,n,s],'prefix':str(p),'stages':[]}
 while True:
  producer=read_json(Path(str(p)+'.out'))
  if producer and producer.get('status')=='COMPLETE':break
  log=Path(str(p)+'.log')
  if log.exists() and 'what():' in log.read_text():
   record.update(status='PRODUCER_STOPPED_NOT_CERTIFIED',reason=log.read_text()[-1000:]);return record
  time.sleep(2)
 stages=[('scope',scope),('literal',['/tmp/p5_literal_check_all_sizes',str(p)+'.certificates.tsv.gz']),('stream_join',['python',str(ROOT/'monoid/code/join_biset_streams.py'),'--m',str(m),'--n',str(n),'--s',str(s),*linker,'--target-catalog',str(target),'--left-actions',actions,'--certificates',str(p)+'.certificates.tsv.gz','--out',str(p)+'.stream_join_verified.json'])]
 for name,cmd in stages:
  receipt=Path(str(p)+'.'+name+'_verified.json');old=read_json(receipt)
  if old and old.get('status')=='PASS':record['stages'].append({'name':name,'status':'PASS_EXISTING_COMPLETE_RECEIPT'});continue
  out=receipt if name!='stream_join' else Path(str(p)+'.stream_join.out')
  with out.open('w') as f,Path(str(p)+'.'+name+'_check.log').open('w') as err:
   completed=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=err)
  result=read_json(receipt)
  record['stages'].append({'name':name,'command':cmd,'exit_code':completed.returncode,'receipt':str(receipt)})
  if completed.returncode or not result or result.get('status')!='PASS':
   record['status']='CHECK_FAILED_NOT_CERTIFIED';break
 else:
  a=read_json(Path(str(p)+'.scope_verified.json'));b=read_json(Path(str(p)+'.literal_verified.json'));c=read_json(Path(str(p)+'.stream_join_verified.json'))
  retained=producer['retained'];assert b['records']==c['retained_literal_categories_matched']==retained
  orbit=producer.get('biset_state_orbits',producer.get('state_orbits'));assert c['action_orbits_read']==orbit
  assert producer['unexcluded']==0;record['status']='PASS_COMPLETE_INDEPENDENT_SCOPE_LITERAL_AND_EXACT_LINKAGE';record['producer']=producer
 record['seconds']=time.monotonic()-started
 Path(str(p)+'.verification_complete.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps({'profile':record['profile'],'status':record['status'],'seconds':record['seconds']}),flush=True)
 return record
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 results=list(pool.map(run,jobs))
(GEN/'verification_jobs_complete.json').write_text(json.dumps({'status':'PASS' if all(r['status'].startswith('PASS_COMPLETE') for r in results) else 'INCOMPLETE_OR_FAILED','jobs':results},indent=2)+'\n')
