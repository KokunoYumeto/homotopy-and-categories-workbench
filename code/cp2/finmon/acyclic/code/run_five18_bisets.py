#!/usr/bin/env python3
"""Fresh five18 census with immutable attempts and independently checked receipts.

Each failed or interrupted attempt remains at its own path. Only a closed
producer marker with exact footer, full stream and manifest bindings may be
reused for checking. No inherited process monkeypatching or output rewriting.
"""
from pathlib import Path
import argparse,concurrent.futures,datetime,fcntl,gzip,hashlib,json,os,re,subprocess,time,traceback,uuid
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
BASE=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
OUT=BASE/'five18_v3_run001';LEDGER=Path('/workspace/library-files/FINMON_CP2_work/five18_scope/residual_profiles_v3.tsv')
LEDGER_SHA='5511493236cad56045d94c8348f1302aa54ab40b52dcd98ee153724537318f40'
BINARY=BASE/'multiobject18_bisets';CHECKER=BASE/'check_five18';CATALOG=ROOT/'outputs/monoid_census'
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bound(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write_new(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists(),f'Immutable output already exists: {path}'
 temporary=path.with_name(path.name+'.pending_'+uuid.uuid4().hex)
 with temporary.open('x')as f:f.write(json.dumps(obj,indent=2)+'\n');f.flush();os.fsync(f.fileno())
 os.link(temporary,path);temporary.unlink()
def read_footer(path,index):
 lines=path.read_text().splitlines();assert lines and lines[-1].startswith('COMPLETE_PROFILE_RANGE ')
 counts={k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',lines[-1])}
 assert counts['first']==index and counts['last']==index+1 and counts['source_profiles']==962
 assert counts['arrows']==18 and counts['objects']==5 and counts['distributions']==1
 assert counts['proved_corner_choices']==0
 assert counts['hom_orbit_candidates_written']==counts['square_zero']+counts['third_positive']+counts['surviving']
 return counts
def stream_info(path,profile):
 digest=hashlib.sha256();size=records=0
 with gzip.open(path,'rb')as f:
  header=f.readline();assert header==HEADER;digest.update(header);size+=len(header)
  for line in f:
   assert line.endswith(b'\n');parts=line.split(b'\t',2);assert len(parts)==3 and len(parts[0])==len(parts[1])==18
   h=[0]*25
   for a,b in zip(parts[0],parts[1]):
    x,y=a-48,b-48;assert 0<=x<5 and 0<=y<5;h[5*x+y]+=1
   assert h==profile,'Literal table belongs to a different profile'
   digest.update(line);size+=len(line);records+=1
 return {'uncompressed_sha256':digest.hexdigest(),'uncompressed_bytes':size,'records':records}
def bind_run():
 assert sha(LEDGER)==LEDGER_SHA
 rows=[list(map(int,l.split()))for l in LEDGER.read_text().splitlines()]
 assert len(rows)==962 and len({tuple(h)for h in rows})==962
 for h in rows:
  assert len(h)==25 and sum(h)==18 and all(1<=h[6*i]<=6 for i in range(5))
  assert all(h[5*i+j]==0 for i in range(5)for j in range(i))
  assert all(not(h[5*i+j]and h[5*j+k])or h[5*i+k]for i in range(5)for j in range(5)for k in range(5))
  reach={0}
  while True:
   new=reach|{j for i in reach for j in range(5)if h[5*i+j]or h[5*j+i]}
   if new==reach:break
   reach=new
  assert len(reach)==5
 source_names=['code/multiobject18_bisets.cpp','code/check_five18.cpp','code/linear17_elementary_prunes.hpp','converse/scope18/cup18_producer.hpp','code/derive_multiobject18_engine.py']
 source_sha={name:sha(ROOT/name)for name in source_names}
 derivation_path=ROOT/'outputs/multiobject18_engine_derivation.json';derivation=json.loads(derivation_path.read_text())
 assert derivation['producer_sha256']==source_sha['code/multiobject18_bisets.cpp']
 assert derivation['checker_sha256']==source_sha['code/check_five18.cpp']
 regression_path=BASE/'regression_four17_verified.json';regression=json.loads(regression_path.read_text())
 assert regression['status']=='PASS_EXACT_DYNAMIC_ENGINE_FOUR17_REGRESSION'
 assert regression['source_sha256']==source_sha['code/multiobject18_bisets.cpp']and regression['binary_sha256']==sha(BINARY)
 assert [x['index']for x in regression['profiles']]==[11,312]
 assert all(x['all_footer_counts_identical']and x['ordered_stream_identical']and x['checker']['status']=='PASS'for x in regression['profiles'])
 audit_path=ROOT/'converse/scope18/five18_scope_independent_audit.json';audit=json.loads(audit_path.read_text())
 assert audit['status']=='PASS_INDEPENDENT_FULL_SCOPE_PREDICATES_AND_TREE_SUPPLEMENT'
 for name,expected in audit['source_and_proof_sha256'].items():assert sha(ROOT/name)==expected
 for name,expected in audit['frozen_inputs_sha256'].items():assert sha(LEDGER.parent/name)==expected
 pendant_path=ROOT/'converse/scope18/pendant18_supplements_independent.json';pendant=json.loads(pendant_path.read_text())
 assert pendant['status']=='PASS_EXACT_BOTH_PENDANT_SUPPLEMENTS'and pendant['five18_previous_full_audit_sha256']==sha(audit_path)
 assert pendant['checker_source_sha256']==sha(ROOT/'converse/scope18/check_pendant18_supplements.py')
 assert pendant['producer_source_sha256']==sha(ROOT/'code/pendant18_scope_supplements.py')
 assert pendant['proof_sha256']==sha(ROOT/'sections/pendant_small_corner_trees.tex')
 part=next(x for x in pendant['records']if x['objects']==5)
 assert part['full_previous_scope_independent_audit']is True and part['new_ledger_sha256']==LEDGER_SHA and part['residual_profiles']==962
 supplement_path=LEDGER.parent/'pendant_supplement.json';assert part['supplement_receipt_sha256']==sha(supplement_path)
 supplement=json.loads(supplement_path.read_text());assert supplement['new_ledger_sha256']==LEDGER_SHA
 assert supplement['source_sha256']==pendant['producer_source_sha256']and supplement['proof_sha256']==pendant['proof_sha256']
 catalog_complete_path=CATALOG/'complete.json';catalog_check_path=CATALOG/'independent_check.json'
 catalog_complete=json.loads(catalog_complete_path.read_text());catalog_check=json.loads(catalog_check_path.read_text())
 assert catalog_complete['status']=='COMPLETE'and catalog_check['status']=='PASS'
 assert catalog_complete['source_sha256']==sha(ROOT/'code/monoid_census.cpp')
 catalog_files=[]
 for order in range(1,7):
  path=CATALOG/f'monoids_{order}_ordinary.tsv';item=next(x for x in catalog_complete['catalogs']if x['order']==order);checked=next(x for x in catalog_check['reports']if x['order']==order)
  assert sha(path)==item['sha256']and checked['status']=='PASS'and item['ordinary_classes']==checked['ordinary_classes']and item['labelled_tables']==checked['labelled_tables']
  catalog_files.append(bound(path))
 proof_path=ROOT/'code/multiobject18_engine_scope.md'
 bindings={'profile_ledger':bound(LEDGER),'source_sha256':source_sha,'producer_binary':bound(BINARY),'checker_binary':bound(CHECKER),'scope_proof':bound(proof_path),'engine_derivation':bound(derivation_path),'exact_four17_regression':bound(regression_path),'full_five18_scope_audit':bound(audit_path),'pendant_audit':bound(pendant_path),'pendant_supplement':bound(supplement_path),'catalog_complete':bound(catalog_complete_path),'catalog_independent_check':bound(catalog_check_path),'ordinary_catalog_files':catalog_files,'runner_source':bound(Path(__file__)),'pendant_source':bound(ROOT/'code/pendant18_scope_supplements.py'),'pendant_checker':bound(ROOT/'converse/scope18/check_pendant18_supplements.py'),'pendant_proof':bound(ROOT/'sections/pendant_small_corner_trees.tex'),'catalog_producer':bound(ROOT/'code/monoid_census.cpp'),'full_scope_checker':bound(ROOT/'converse/scope18/check_five18_scope.py')}
 manifest_path=OUT/'run_manifest.json'
 if manifest_path.exists():
  manifest=json.loads(manifest_path.read_text());assert manifest['bindings']==bindings
 else:
  OUT.mkdir(parents=True,exist_ok=True);manifest={'status':'FROZEN_FIVE18_V3_RUN_SCOPE','utc':utc(),'arrows':18,'objects':5,'profiles':962,'bindings':bindings,'scope':'All962 proved residual profiles; independent completion receipts required for every adopted row. Every attempt and failure is immutable.'};write_new(manifest_path,manifest)
 return rows,bindings,manifest_path

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=2);parser.add_argument('--indices');parser.add_argument('--bind-only',action='store_true');args=parser.parse_args();assert 1<=args.workers<=8
 rows,bindings,manifest_path=bind_run();manifest_sha=sha(manifest_path)
 if args.bind_only:print(json.dumps({'status':'FROZEN_BINDINGS_PASS','manifest':str(manifest_path),'sha256':manifest_sha}));return
 lock=(OUT/'active_run.lock').open('a');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 indices=[int(x)for x in args.indices.split(',')]if args.indices else sorted(range(962),key=lambda i:(max(rows[i][::6]),i))
 assert len(indices)==len(set(indices))and all(0<=i<962 for i in indices)
 invocation=uuid.uuid4().hex;write_new(OUT/f'invocation_{invocation}.json',{'status':'STARTED','utc':utc(),'indices':indices,'workers':args.workers,'run_manifest_sha256':manifest_sha})
 def check_closed(marker,index):
  rec=json.loads(marker.read_text());assert rec['status']=='PRODUCER_CLOSED_EXIT_ZERO'and rec['index']==index and rec['profile']==rows[index]and rec['manifest_sha256']==manifest_sha
  cert=Path(rec['certificate_file']);assert sha(cert)==rec['certificate_gzip_sha256']
  assert sha(Path(rec['generator_stderr']))==rec['generator_stderr_sha256']
  assert read_footer(Path(rec['generator_stderr']),index)==rec['generator']
  info=stream_info(cert,rows[index]);assert info==rec['stream_info']and info['records']==rec['generator']['hom_orbit_candidates_written']
  return rec
 def one(index):
  start=time.monotonic();final=OUT/f'profile_{index:04d}.complete.json'
  if final.exists():
   done=json.loads(final.read_text());assert done['status']=='CHECKED_COMPLETE'and done['index']==index and done['profile']==rows[index]and done['manifest_sha256']==manifest_sha
   producer=check_closed(Path(done['producer_marker']['path']),index);assert sha(Path(done['producer_marker']['path']))==done['producer_marker']['sha256']
   assert done['generator']==producer['generator']and done['certificate_gzip_sha256']==producer['certificate_gzip_sha256']
   for field in ['checker_stdout','checker_stderr']:assert sha(Path(done[field]['path']))==done[field]['sha256']
   assert json.loads(Path(done['checker_stdout']['path']).read_text())==done['checker']
   assert done['checker']['status']=='PASS'and done['checker']['records']==producer['generator']['hom_orbit_candidates_written']
   for a,b in [('square_zero','square_zero'),('positive_H3','third_positive'),('unexcluded_records','surviving')]:assert done['checker'][a]==producer['generator'][b]
   assert done['source_sha256']==bindings['source_sha256']and done['binary_sha256']==bindings['producer_binary']['sha256']and done['checker_binary_sha256']==bindings['checker_binary']['sha256']and done['proof_sha256']==bindings['scope_proof']['sha256']
   return done
  attempts=OUT/'attempts';attempts.mkdir(exist_ok=True)
  existing=sorted(attempts.glob(f'profile_{index:04d}_attempt_*'))
  closed=[p/'producer_complete.json'for p in existing if(p/'producer_complete.json').is_file()]
  recovered=bool(closed)
  if recovered:
   marker=closed[-1];producer=check_closed(marker,index);attempt=marker.parent
  else:
   attempt=attempts/f'profile_{index:04d}_attempt_{len(existing)+1:03d}';attempt.mkdir();partial=attempt/'certificates.partial.tsv.gz';cert=attempt/'certificates.tsv.gz';stderr=attempt/'generator.stderr'
   command=[str(BINARY),'/dev/stdout',str(CATALOG),str(LEDGER),str(index),str(index+1),'18','5']
   write_new(attempt/'launch.json',{'status':'GENERATOR_STARTING','utc':utc(),'index':index,'profile':rows[index],'manifest_sha256':manifest_sha,'command':command,'prior_attempts_preserved':[str(p)for p in existing]})
   with stderr.open('xb')as err,partial.open('xb')as raw:
    process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=err)
    with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=3)as zipped:
     for chunk in iter(lambda:process.stdout.read(1<<20),b''):zipped.write(chunk)
    process.stdout.close();rc=process.wait()
   write_new(attempt/'generator_exit.json',{'returncode':rc,'utc':utc()})
   assert rc==0,('generator failed',index,rc)
   counts=read_footer(stderr,index);info=stream_info(partial,rows[index]);assert info['records']==counts['hom_orbit_candidates_written']
   partial.rename(cert)
   producer={'status':'PRODUCER_CLOSED_EXIT_ZERO','index':index,'profile':rows[index],'manifest_sha256':manifest_sha,'generator':counts,'generator_stderr':str(stderr),'generator_stderr_sha256':sha(stderr),'certificate_file':str(cert),'certificate_gzip_sha256':sha(cert),'stream_info':info,'utc':utc()}
   marker=attempt/'producer_complete.json';write_new(marker,producer)
  cert=Path(producer['certificate_file']);checks=attempt/'checks';checks.mkdir(exist_ok=True);checkdir=checks/f'check_{len(list(checks.iterdir()))+1:03d}';checkdir.mkdir()
  sout=checkdir/'checker.stdout';serr=checkdir/'checker.stderr'
  with sout.open('xb')as out,serr.open('xb')as err:rc=subprocess.run([str(CHECKER),str(cert)],stdout=out,stderr=err).returncode
  write_new(checkdir/'exit.json',{'returncode':rc,'utc':utc(),'input_sha256':sha(cert),'checker_binary_sha256':bindings['checker_binary']['sha256']})
  assert rc==0,('independent checker failed',index,rc)
  checked=json.loads(sout.read_text());counts=producer['generator'];assert checked['status']=='PASS'and checked['records']==counts['hom_orbit_candidates_written']
  for a,b in [('square_zero','square_zero'),('positive_H3','third_positive'),('unexcluded_records','surviving')]:assert checked[a]==counts[b]
  assert sha(cert)==producer['certificate_gzip_sha256']
  done={'status':'CHECKED_COMPLETE','index':index,'profile':rows[index],'manifest_path':str(manifest_path),'manifest_sha256':manifest_sha,'profile_ledger_sha256':LEDGER_SHA,'source_sha256':bindings['source_sha256'],'binary_sha256':bindings['producer_binary']['sha256'],'checker_binary_sha256':bindings['checker_binary']['sha256'],'proof_sha256':bindings['scope_proof']['sha256'],'producer_marker':bound(marker),'generator':counts,'checker':checked,'checker_stdout':bound(sout),'checker_stderr':bound(serr),'certificate_file':str(cert),'certificate_gzip_sha256':producer['certificate_gzip_sha256'],**producer['stream_info'],'recovered_closed_producer':recovered,'elapsed_seconds':time.monotonic()-start,'utc':utc(),'scope':'Every independent biset action choice and compatible strict composition; exact weighted corner-representative counts. Every emitted literal table independently checked. Unexcluded records, if any, remain explicit and prevent exclusion.'}
  write_new(final,done);print(json.dumps({'complete':index,'weighted_tables':counts['corner_representative_tables'],'literal_records':checked['records'],'unexcluded':checked['unexcluded_records'],'seconds':done['elapsed_seconds']}),flush=True);return done
 def guarded(index):
  try:return one(index)
  except Exception as error:
   failure={'status':'FAILED_NOT_COMPLETE','index':index,'utc':utc(),'manifest_sha256':manifest_sha,'error':repr(error),'traceback':traceback.format_exc()}
   write_new(OUT/'failures'/f'profile_{index:04d}_{uuid.uuid4().hex}.json',failure);print(json.dumps(failure),flush=True);return failure
 start=time.monotonic();done=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers)as pool:
  futures=[pool.submit(guarded,index)for index in indices]
  for future in concurrent.futures.as_completed(futures):done.append(future.result())
 checked=[x for x in done if x['status']=='CHECKED_COMPLETE'];failed=[x['index']for x in done if x['status']!='CHECKED_COMPLETE']
 summary={'status':'COMPLETE_REQUESTED_PROFILES'if not failed else'INCOMPLETE','invocation':invocation,'requested_profiles':len(indices),'checked_profiles':len(checked),'failed_profiles':failed,'literal_records':sum(x['checker']['records']for x in checked),'weighted_tables':sum(x['generator']['corner_representative_tables']for x in checked),'unexcluded_records':sum(x['checker']['unexcluded_records']for x in checked),'elapsed_seconds':time.monotonic()-start,'manifest_sha256':manifest_sha,'utc':utc()}
 write_new(OUT/f'summary_{invocation}.json',summary);print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
