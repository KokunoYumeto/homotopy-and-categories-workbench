#!/usr/bin/env python3
"""Verify the already-completed P5 scopes independently of the waiting queue.
Use separate temporary receipts and publish only complete validated records.
This avoids concurrent writes if the general checker reaches the same job.
"""
from pathlib import Path
import concurrent.futures,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2];OUT=Path('/tmp/FINMON_CP2_p5_seventeen');STAGE=OUT/'separate_checks';STAGE.mkdir(exist_ok=True)
def run(job):
 n,s=job;stem=f'p5_n{n}_s{s}';p=OUT/stem;run=json.loads(Path(str(p)+'.out').read_text());assert run['status']=='COMPLETE' and not run['unexcluded'];start=time.monotonic()
 normal=ROOT/f'outputs/p5_bisets/right_acts_{s}.tsv';target=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv' if n!=8 else OUT/'all_two_sided_band_monoids_8.tsv'
 stages=[('scope',['/tmp/p5_seventeen_scope_check' if n!=8 else '/tmp/p5_eight_corner_check',str(s),str(n),str(normal),str(target),str(p)+'.actions.tsv.gz']),('literal',['/tmp/p5_literal_check_all_sizes',str(p)+'.certificates.tsv.gz']),('stream_join',['python',str(ROOT/'monoid/code/join_biset_streams.py'),'--m','5','--n',str(n),'--s',str(s),'--p5-band-input',str(normal),'--target-catalog',str(target),'--left-actions',str(p)+'.actions.tsv.gz','--certificates',str(p)+'.certificates.tsv.gz','--out',str(STAGE/(stem+'.stream_join_verified.json'))])]
 records=[]
 for name,cmd in stages:
  receipt=STAGE/(stem+'.'+name+'_verified.json');out=receipt if name!='stream_join' else STAGE/(stem+'.stream_join.out')
  with out.open('w') as f,(STAGE/(stem+'.'+name+'.log')).open('w') as g:z=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=g)
  assert not z.returncode;data=json.loads(receipt.read_text());assert data['status']=='PASS';records.append((name,data,cmd,receipt))
 assert records[0][1]['state_orbits']==run['state_orbits']==records[2][1]['action_orbits_read'];assert run['retained']==records[1][1]['records']==records[2][1]['retained_literal_categories_matched'];assert records[0][1]['retained_zero_square']==run['square_zero'];assert records[0][1]['retained_positive_H3']==run['positive_H3']
 for name,data,cmd,receipt in records:
  dest=Path(str(p)+'.'+name+'_verified.json');temp=Path(str(dest)+'.ready_atomic');temp.write_text(receipt.read_text());os.replace(temp,dest)
 record={'status':'PASS_COMPLETE_INDEPENDENT_SCOPE_LITERAL_AND_EXACT_LINKAGE','profile':[5,n,s],'producer':run,'stages':[{'name':name,'command':cmd,'receipt':str(receipt)} for name,_,cmd,receipt in records],'seconds':time.monotonic()-start};Path(str(p)+'.ready_verification_complete.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({'profile':record['profile'],'status':record['status'],'seconds':record['seconds']}),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(run,[(6,6),(7,5),(8,4)]))
