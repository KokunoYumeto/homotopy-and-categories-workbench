#!/usr/bin/env python3
from pathlib import Path
import concurrent.futures,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2];OUT=Path('/tmp/FINMON_CP2_positive_nine')
def run(job):
 b,n,s=job;p=OUT/f'c2_rees_{b}_n{n}_s{s}';right=OUT/f'c2_rees_{b}_s{s}.rights.tsv';table=OUT/f'c2_rees_{b}.table.tsv';target=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv';start=time.monotonic()
 stages=[('producer',['/tmp/rees_c2_bisets',str(s),str(n),str(right),str(target),str(table),str(p)]),('scope',['/tmp/rees_c2_biset_check',str(s),str(n),str(right),str(target),str(table),str(p)+'.actions.tsv.gz']),('literal',['/tmp/p5_literal_check_all_sizes',str(p)+'.certificates.tsv.gz']),('stream_join',['python',str(ROOT/'monoid/code/join_rees_c2_streams.py'),'--source-word',str(table),'--right-input',str(right),'--target-catalog',str(target),'--states',str(s),'--target-order',str(n),'--prefix',str(p)])]
 rec={'sandwich_bit':b,'profile':[9,n,s],'stages':[]}
 for name,cmd in stages:
  output=str(p)+('.out' if name=='producer' else '.stream_join.out' if name=='stream_join' else '.'+name+'_verified.json')
  with open(output,'w') as f,open(str(p)+'.'+name+'.log','w') as g:z=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=g)
  assert z.returncode==0,(job,name,z.returncode)
  receipt=str(p)+'.stream_join_verified.json' if name=='stream_join' else output;data=json.loads(Path(receipt).read_text());assert data['status']==('COMPLETE' if name=='producer' else 'PASS');rec['stages'].append({'stage':name,'receipt':receipt,'command':cmd})
 rec.update(status='PASS_COMPLETE',seconds=time.monotonic()-start);Path(str(p)+'.verification_complete.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec),flush=True);return rec
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:r=list(pool.map(run,[(b,n,s) for b in [0,1] for n,s in [(4,4),(3,5)]]))
(OUT/'c2_rees_bisets_complete.json').write_text(json.dumps({'status':'PASS_COMPLETE','families':r},indent=2)+'\n')
