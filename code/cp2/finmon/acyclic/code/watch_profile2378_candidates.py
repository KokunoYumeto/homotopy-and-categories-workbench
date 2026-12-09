#!/usr/bin/env python3
"""Capture flushed literal candidates and independently check square certificates.

The observed stream is an incomplete one-profile probe until its own exit
marker closes. Every extracted record is a standalone literal input; it
never certifies whole-profile or whole-census coverage.
"""
from pathlib import Path
from datetime import datetime,timezone
import gzip,hashlib,json,subprocess,time,zlib
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20/profile2378_probe')
OUT=WORK/'candidate_checks';OUT.mkdir()
def info(p):
 b=p.read_bytes();return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,indent=2)+'\n')
def now():return datetime.now(timezone.utc).isoformat()
binaries={}
for name in ['certify_acyclic_cpp_v2','check_acyclic_cpp_v2']:
 source=OWN/'code'/f'{name}.cpp';binary=OUT/name
 argv=['g++','-std=c++17','-O2',str(source),'-lz','-o',str(binary)]
 with (OUT/(name+'.build.stdout')).open('xb')as out,(OUT/(name+'.build.stderr')).open('xb')as err:
  rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
 write(OUT/(name+'.build.json'),{'argv':argv,'returncode':rc,'source':info(source),
       'support':info(OWN/'code/acyclic_cup_producer_v2.hpp')if name.startswith('certify')else None,
       'binary':info(binary)if rc==0 else None})
 assert rc==0;binaries[name]=binary

def check_one(raw,index):
 table=json.loads(raw);assert table['profile']==[2,3,2,1,4,4,2,4,3,2]
 assert len(table['products'])==89 and all(type(v)is int for v in table['products'])
 stem=OUT/f'candidate_{index:04d}'
 literal=Path(str(stem)+'.json');write(literal,{'arrows':32,'table':table,
  'scope':'Standalone literal record from the one-profile V20 regeneration. Not a global coverage claim.'})
 stream=Path(str(stem)+'.jsonl.gz')
 with stream.open('xb')as disk:
  with gzip.GzipFile(filename='',mode='wb',fileobj=disk,mtime=0)as zipped:zipped.write(raw+b'\n')
 certificate=Path(str(stem)+'.certificates.tsv.gz');summaries={};runs=[]
 for name,argv in [('producer',[str(binaries['certify_acyclic_cpp_v2']),str(stream),str(certificate)]),
                   ('checker',[str(binaries['check_acyclic_cpp_v2']),str(certificate)])]:
  with Path(str(stem)+'.'+name+'.stdout').open('xb')as out,Path(str(stem)+'.'+name+'.stderr').open('xb')as err:
   rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
  run={'argv':argv,'returncode':rc,'stdout':info(Path(str(stem)+'.'+name+'.stdout')),
       'stderr':info(Path(str(stem)+'.'+name+'.stderr'))}
  runs.append(run);assert rc==0,(index,name,rc)
  summaries[name]=json.loads(Path(run['stdout']['path']).read_text())
 a,b=summaries['producer'],summaries['checker'];assert a['status']=='COMPLETE'and b['status']=='PASS'
 assert a['records']==b['records']==1 and a['square_zero']==b['square_zero']
 assert a['unexcluded']==b['positive_H3']+b['unexcluded_records']
 for field in ['associativity_equations','cocycle_equations','primitive_equations']:assert a[field]==b[field]
 result={'status':'CHECKED_LITERAL_SQUARE_ZERO'if b['square_zero']else'REQUIRES_INDEPENDENT_INTEGRAL_CUP_CHECK',
  'index':index,'utc':now(),'literal':info(literal),'raw_record_sha256':hashlib.sha256(raw+b'\n').hexdigest(),
  'closed_single_record_stream':info(stream),'certificate':info(certificate),'runs':runs,
  'producer_summary':a,'independent_checker_summary':b,'watcher':info(Path(__file__)),
  'scope':'Only this literal table. Square-zero status includes an independently checked nonboundary H2 generator and primitive of its square. A nonzero-survivor status is a request for further integral checks, not a projective-plane claim.'}
 write(Path(str(stem)+'.verified.json'),result)
 print(json.dumps({'status':result['status'],'index':index,'candidate':str(literal),'checker':b}),flush=True)
 return result

source=WORK/'profile2378.tables.jsonl.gz';offset=0;pending=b'';inflater=zlib.decompressobj(31);records=[]
while True:
 if source.exists():
  with source.open('rb')as f:f.seek(offset);compressed=f.read()
  if compressed:
   offset+=len(compressed);pending+=inflater.decompress(compressed)
   while b'\n'in pending:
    raw,pending=pending.split(b'\n',1);assert raw
    records.append(check_one(raw,len(records)+1))
 exit_path=WORK/'exit.json'
 if exit_path.exists():
  ex=json.loads(exit_path.read_text());assert ex['returncode']==0
  # Re-open the complete source with the standard gzip reader, checking its
  # CRC/footer and every complete literal byte against the captured records.
  with gzip.open(source,'rb')as f:lines=f.readlines()
  assert len(lines)==len(records)and inflater.eof and not pending
  for line,record in zip(lines,records,strict=True):assert hashlib.sha256(line).hexdigest()==record['raw_record_sha256']
  summary=json.loads((WORK/'summary.json').read_text());assert summary['retained']==len(records)
  result={'status':'COMPLETE_ONE_PROFILE_RETAINED_LITERAL_CHECKS_ONLY','utc':now(),
   'records':len(records),'square_zero':sum(r['status']=='CHECKED_LITERAL_SQUARE_ZERO'for r in records),
   'further_integral_checks':sum(r['status']!='CHECKED_LITERAL_SQUARE_ZERO'for r in records),
   'producer_summary':info(WORK/'summary.json'),'producer_exit':info(exit_path),'closed_stream':info(source),
   'watcher':info(Path(__file__)),'record_receipts':[info(OUT/f'candidate_{i:04d}.verified.json')for i in range(1,len(records)+1)],
   'scope':'One profile and its complete retained stream only. Full per-prune, proof-scope and provenance checks remain separate; no global32 exclusion is asserted.'}
  write(OUT/'complete.json',result);print(json.dumps({k:result[k]for k in ['status','records','square_zero','further_integral_checks']}),flush=True);break
 time.sleep(2)
