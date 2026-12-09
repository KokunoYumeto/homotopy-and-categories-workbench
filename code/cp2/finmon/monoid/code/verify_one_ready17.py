#!/usr/bin/env python3
"""Run the three independent checks of one complete general17 profile.

All stage outputs are separate and published atomically after PASS; this
can safely join a ready late profile without waiting for a queue of earlier
literal streams. It never treats an incomplete producer as a certificate.
"""
from pathlib import Path
import argparse,concurrent.futures,json,os,subprocess,time

ROOT=Path(__file__).resolve().parents[2]
RUN=Path('/tmp/FINMON_CP2_triangular17_runs');SEP=RUN/'tail_checks';SEP.mkdir(exist_ok=True)
parser=argparse.ArgumentParser();parser.add_argument('m',type=int);parser.add_argument('n',type=int);parser.add_argument('s',type=int);args=parser.parse_args()
m,n,s=args.m,args.n,args.s;stem=f'm{m}_n{n}_s{s}';prefix=RUN/stem
def read(p):
 try:return json.loads(p.read_text())
 except (OSError,ValueError):return None
t0=time.monotonic()
while True:
 producer=read(Path(str(prefix)+'.out'))
 if producer and producer.get('status')=='COMPLETE':break
 log=Path(str(prefix)+'.log')
 if log.exists() and 'what():' in log.read_text():raise RuntimeError('Incomplete guarded producer')
 time.sleep(2)
require=lambda b: None if b else (_ for _ in ()).throw(AssertionError(stem))
require(producer['unexcluded']==0)
band=Path('/tmp/FINMON_CP2_triangular_inputs');source=band/f'sources_{m}.tsv';target=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv'
jobs=[('scope',['/tmp/triangular17_scope_check',str(m),str(n),str(s),str(source),str(band),str(target),str(prefix)]),('literal',['/tmp/check_literal_bisets_stack',str(prefix)+'.certificates.tsv.gz']),('stream_join',['python',str(ROOT/'monoid/code/join_biset_streams.py'),'--m',str(m),'--n',str(n),'--s',str(s),'--sources',str(source),'--right-actions',str(prefix)+'.right_actions.tsv.gz','--target-catalog',str(target),'--left-actions',str(prefix)+'.left_actions.tsv.gz','--certificates',str(prefix)+'.certificates.tsv.gz','--out',str(SEP/(stem+'.stream_join_verified.json'))])]
def stage(job):
 name,command=job;dest=Path(str(prefix)+'.'+name+'_verified.json');old=read(dest)
 if old and old.get('status')=='PASS':return {'stage':name,'status':'PASS_EXISTING_COMPLETE_RECEIPT'}
 receipt=SEP/(stem+'.'+name+'_verified.json');stdout=receipt if name!='stream_join' else SEP/(stem+'.stream_join.out')
 with stdout.open('w') as f,(SEP/(stem+'.'+name+'.log')).open('w') as err:
  child=subprocess.run(command,cwd=ROOT,stdout=f,stderr=err)
 result=read(receipt);require(child.returncode==0 and result and result.get('status')=='PASS')
 if name=='literal':require(result['records']==producer['retained'] and result['unexcluded_records']==0)
 if name=='stream_join':require(result['retained_literal_categories_matched']==producer['retained'] and result['action_orbits_read']==producer['biset_state_orbits'])
 temporary=SEP/(stem+'.'+name+'.publish.json');temporary.write_text(json.dumps(result,indent=2)+'\n');os.replace(temporary,dest)
 print(json.dumps({'profile':[m,n,s],'stage':name,'status':'PASS'}),flush=True)
 return {'stage':name,'status':'PASS','command':command,'receipt':str(receipt)}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:events=list(pool.map(stage,jobs))
a=read(Path(str(prefix)+'.scope_verified.json'));b=read(Path(str(prefix)+'.literal_verified.json'));c=read(Path(str(prefix)+'.stream_join_verified.json'))
for key in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:require(producer[key]==a[key])
require(b['records']==c['retained_literal_categories_matched']==producer['retained'])
require(b['square_zero']==producer['square_zero'] and b['positive_H3']==producer['positive_H3'])
result={'status':'PASS_COMPLETE_INDEPENDENT_SCOPE_LITERAL_AND_EXACT_LINKAGE','profile':[m,n,s],'stages':events,'seconds':time.monotonic()-t0}
Path(str(prefix)+'.tail_verification_complete.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
