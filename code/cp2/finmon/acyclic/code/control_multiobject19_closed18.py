#!/usr/bin/env python3
"""Exact complete-stream controls on three already closed eighteen profiles."""
from pathlib import Path
import datetime,gzip,hashlib,json,re,subprocess,time
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OLD=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
BUILD=BASE/'scope19/engine_v1/builds_001/builds_verified.json'
DERIVE=BASE/'scope19/engine_v1/engine_derivation_and_capacity.json'
OUT=BASE/'scope19/engine_v1/closed18_controls_001'
CASES=[(4,'four18_v2_run001',2428),(5,'five18_v3_run001',756),(5,'five18_v3_run001',918)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def verify(r):p=Path(r['path']);assert sha(p)==r['sha256'];assert 'bytes'not in r or p.stat().st_size==r['bytes'];return p
def new(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:json.dump(obj,f,indent=2);f.write('\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def footer(p):
 lines=p.read_text().splitlines();assert lines[-1].startswith('COMPLETE_PROFILE_RANGE ')
 return {k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',lines[-1])}
def run(command,prefix):
 out=prefix.with_suffix('.stdout');err=prefix.with_suffix('.stderr');start=time.monotonic()
 with out.open('xb')as a,err.open('xb')as b:rc=subprocess.run(command,stdout=a,stderr=b).returncode
 record={'command':command,'returncode':rc,'elapsed_seconds':time.monotonic()-start,'stdout':ref(out),'stderr':ref(err),'utc':utc()};new(prefix.with_suffix('.exit.json'),record);assert rc==0,record
 return record

def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 build=json.loads(BUILD.read_text());assert build['status']=='PASS_SIX_ZERO_EXIT_REPRODUCIBLE_MULTI19_BUILDS';verify(build['derivation']);assert build['derivation']['sha256']==sha(DERIVE)
 for b in build['builds']:
  assert b['returncode']==0
  for key in ('source','binary','stdout','stderr'):verify(b[key])
 binaries={b['name']:Path(b['binary']['path'])for b in build['builds']if b['trial']==1}
 for name,p in binaries.items():assert len({b['binary']['sha256']for b in build['builds']if b['name']==name})==1
 deriv=json.loads(DERIVE.read_text())
 for d in deriv['derivatives']:verify(d['parent']);verify(d['target'])
 verify(deriv['unchanged_support'])
 new(OUT/'launch.json',{'status':'STARTED','utc':utc(),'source':ref(Path(__file__)),'build':ref(BUILD),'derivation':ref(DERIVE),'cases':CASES})
 cases=[]
 for k,sub,index in CASES:
  case=OUT/f'objects{k}_profile{index:04d}';case.mkdir()
  oldpath=OLD/sub/f'profile_{index:04d}.complete.json';old=json.loads(oldpath.read_text());assert old['status']=='CHECKED_COMPLETE'and old['index']==index and old['checker']['unexcluded_records']==0
  manifest_path=Path(old['manifest_path']);assert sha(manifest_path)==old['manifest_sha256'];manifest=json.loads(manifest_path.read_text());binding=manifest['bindings']
  for rel,digest in old['source_sha256'].items():assert sha(ROOT/rel)==digest
  for rel,digest in binding['source_sha256'].items():assert sha(ROOT/rel)==digest
  assert binding['source_sha256']['code/multiobject18_bisets.cpp']==deriv['derivatives'][1]['parent']['sha256']
  oldmarker=verify(old['producer_marker']);producer=json.loads(oldmarker.read_text());assert producer['status']=='PRODUCER_CLOSED_EXIT_ZERO'
  assert producer['generator']==old['generator']and producer['profile']==old['profile']
  assert json.loads((oldmarker.parent/'generator_exit.json').read_text())['returncode']==0
  olderr=Path(producer['generator_stderr']);assert sha(olderr)==producer['generator_stderr_sha256']and footer(olderr)==old['generator']
  oldcert=Path(old['certificate_file']);assert sha(oldcert)==old['certificate_gzip_sha256']==producer['certificate_gzip_sha256']
  oldbytes=gzip.decompress(oldcert.read_bytes());assert hashlib.sha256(oldbytes).hexdigest()==old['uncompressed_sha256']and len(oldbytes)==old['uncompressed_bytes']
  oldstdout=verify(old['checker_stdout']);verify(old['checker_stderr']);assert json.loads(oldstdout.read_text())==old['checker']
  oldexit=oldstdout.parent/'exit.json';assert json.loads(oldexit.read_text())['returncode']==0
  ledger=verify(binding['profile_ledger']);rows=[list(map(int,x.split()))for x in ledger.read_text().splitlines()];assert rows[index]==old['profile']
  catalogs=binding['ordinary_catalog_files']
  for c in catalogs:verify(c)
  catalog_dir=Path(catalogs[0]['path']).parent
  target=case/'certificates.tsv'
  gen=run([str(binaries['multiobject19_bisets']),str(target),str(catalog_dir),str(ledger),str(index),str(index+1),'18',str(k)],case/'producer')
  assert target.read_bytes()==oldbytes,'Ordered old/new literal stream mismatch'
  freshcounts=footer(Path(gen['stderr']['path']));assert freshcounts==old['generator'],'Old/new footer count mismatch'
  cert=case/'certificates.tsv.gz'
  with cert.open('xb')as f:
   with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=3)as z:z.write(target.read_bytes())
  word={4:'four',5:'five'}[k];check=run([str(binaries[f'check_{word}19']),str(cert)],case/'checker')
  checked=json.loads(Path(check['stdout']['path']).read_text());assert checked==old['checker'],'Old/new independent literal check mismatch'
  inputs={'old_receipt':ref(oldpath),'old_manifest':ref(manifest_path),'old_producer_marker':ref(oldmarker),'old_producer_exit':ref(oldmarker.parent/'generator_exit.json'),'old_stderr':ref(olderr),'old_certificate':ref(oldcert),'old_checker_stdout':ref(oldstdout),'old_checker_exit':ref(oldexit),'ledger':ref(ledger),'catalogs':[ref(Path(c['path']))for c in catalogs]}
  result={'objects':k,'arrows':18,'index':index,'profile':old['profile'],'inputs':inputs,'generator':gen,'checker_run':check,'counts':freshcounts,'checker':checked,'ordered_uncompressed_stream_identical':True,'all_footer_counts_identical':True,'entire_checker_json_identical':True,'new_certificate':ref(cert),'new_uncompressed':ref(target),'uncompressed_sha256':hashlib.sha256(oldbytes).hexdigest()}
  new(case/'verified.json',result);cases.append(result);print(json.dumps({'objects':k,'index':index,'records':checked['records'],'square_zero':checked['square_zero'],'positive_H3':checked['positive_H3'],'status':'PASS_EXACT_CLOSED18_CONTROL'}),flush=True)
 assert all(c['checker']['square_zero']>0 for c in cases)and any(c['checker']['positive_H3']>0 for c in cases)
 assert max(cases[-1]['profile'][::6])==6
 for d in deriv['derivatives']:verify(d['parent']);verify(d['target'])
 result={'status':'PASS_EXACT_MULTI19_ENGINE_CLOSED18_CONTROLS','utc':utc(),'source':ref(Path(__file__)),'build':ref(BUILD),'derivation':ref(DERIVE),'scope_proof':ref(BASE/'notes/multiobject19_engine_scope.md'),'launch':ref(OUT/'launch.json'),'cases':cases,'records':sum(c['checker']['records']for c in cases),'scope':'Only the three named closed eighteen-arrow profiles were replayed. No nineteen-arrow execution, classification, or exclusion is asserted.'}
 p=OUT/'controls_verified.json';new(p,result);logical=ROOT/'acyclic/outputs/multiobject19_closed18_controls_verified.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'receipt':ref(p),'records':result['records']}),flush=True)
if __name__=='__main__':main()
