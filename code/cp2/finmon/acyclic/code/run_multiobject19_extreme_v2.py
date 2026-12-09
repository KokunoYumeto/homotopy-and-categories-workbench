#!/usr/bin/env python3
"""Immutable four-object nineteen-arrow V2 census; no partial is a completion.

Bind-only is read-only except for a new frozen run manifest. Production requires
an exact source-bound root review and all closed scope/build/control gates.
Every child exit is observed; interruptions preserve attempts and partial gzip.
"""
from pathlib import Path
import argparse,concurrent.futures,datetime,fcntl,gzip,hashlib,json,os,re,signal,subprocess,threading,time,traceback,uuid
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
ENGINE=BASE/'scope19/engine_v2'
PARENT_ENGINE=BASE/'scope19/engine_v1'
DERIVE=ENGINE/'derivation_verified.json'
BUILD=ENGINE/'builds_001/builds_verified.json'
CONTROL=ENGINE/'controls_001/controls_verified.json'
AUDIT_BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/multiobject_scope_audit')
CATALOG=ROOT/'outputs/monoid_census'
EXPECTED={4:{'profiles':3672,'canonical':106561,'proved':102889,'audit_sha':'a6eee1e28b80ea7319d922a42c5d742dff0788a41aebcfb934712a521c0678cd'},5:{'profiles':944,'canonical':445562,'proved':444618,'audit_sha':'cc68f90fb374d1d96e2a98e5ecf1066af47c0b2fce25111ef645c092b904529b'}}
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
STOP=threading.Event();CHILDREN=set();CHILD_LOCK=threading.Lock();STOP_SIGNAL=0

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def ref(p):p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def verify(r):
 p=Path(r['path']);assert p.is_absolute(),r
 assert sha(p)==r['sha256'],str(p)
 assert 'bytes'not in r or p.stat().st_size==r['bytes'],str(p)
 return p
def verify_tree(x,seen=None):
 if seen is None:seen={}
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:
   key=(x['path'],x['sha256'],x.get('bytes'))
   if key not in seen:verify(x);seen[key]=True
  for y in x.values():verify_tree(y,seen)
 elif isinstance(x,list):
  for y in x:verify_tree(y,seen)
 return seen

def new(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists(),str(path)
 temp=path.with_name(path.name+'.pending_'+uuid.uuid4().hex)
 with temp.open('x')as f:json.dump(obj,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.link(temp,path);temp.unlink()
def signal_stop(sig,frame):
 global STOP_SIGNAL
 STOP_SIGNAL=sig;STOP.set()
 with CHILD_LOCK:
  for p in list(CHILDREN):
   if p.poll()is None:
    try:p.send_signal(sig)
    except ProcessLookupError:pass

def spawn(command,stdout,stderr):
 with CHILD_LOCK:
  if STOP.is_set():raise InterruptedError('Stopping before child launch')
  p=subprocess.Popen(command,stdout=stdout,stderr=stderr,start_new_session=True)
  CHILDREN.add(p)
 return p

def observed_wait(p):
 rc=p.wait()
 with CHILD_LOCK:CHILDREN.discard(p)
 return rc

def footer(path,index,k,total):
 lines=path.read_text().splitlines();assert lines and lines[-1].startswith('COMPLETE_PROFILE_RANGE ')
 c={a:int(b)for a,b in re.findall(r'(\w+)=(\d+)',lines[-1])}
 assert c['first']==index and c['last']==index+1 and c['source_profiles']==total
 assert c['arrows']==19 and c['objects']==k and c['distributions']==1 and c['proved_corner_choices']>=0
 assert c['hom_orbit_candidates_written']==c['square_zero']+c['third_positive']+c['surviving']
 return c

def stream_info(path,profile,k):
 digest=hashlib.sha256();size=records=0;reasons={2:0,3:0,4:0}
 with gzip.open(path,'rb')as f:
  header=f.readline();assert header==HEADER;digest.update(header);size+=len(header)
  for line in f:
   assert line.endswith(b'\n');z=line.rstrip(b'\n').split(b'\t');assert len(z)==6 and len(z[0])==len(z[1])==19 and len(z[2])==361
   h=[0]*(k*k)
   for a,b in zip(z[0],z[1]):
    i,j=a-48,b-48;assert 0<=i<k and 0<=j<k;h[k*i+j]+=1
   assert h==profile,'Literal category differs from frozen hom profile'
   reason=int(z[3]);assert reason in reasons;reasons[reason]+=1
   digest.update(line);size+=len(line);records+=1
 return {'uncompressed_sha256':digest.hexdigest(),'uncompressed_bytes':size,'records':records,'reason_counts':{str(a):b for a,b in reasons.items()}}

def bind(k):
 expected=EXPECTED[k];audit_path=AUDIT_BASE/f'objects{k}_independent_verified.json';assert sha(audit_path)==expected['audit_sha']
 audit=json.loads(audit_path.read_text());assert audit['status']=='PASS_INDEPENDENT_COMPLETE_NINETEEN_PROFILE_SCOPE_AND_GRAPH_SUPPLEMENT'
 assert audit['objects']==k and audit['arrows']==19 and audit['canonical_profiles']==expected['canonical']and audit['proved_profiles']==expected['proved']and audit['residual_profiles']==expected['profiles']
 verify_tree(audit);ledger=verify(audit['new_ledger'])
 rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()];assert len(rows)==expected['profiles']and len({tuple(h)for h in rows})==len(rows)
 deriv=json.loads(DERIVE.read_text());assert deriv['status']=='PASS_EXACT_MULTI19_EXTREME_CORNER_V2_DUAL_DERIVATION';verify_tree(deriv)
 assert next(p for p in deriv['unchanged_profiles_and_capacities']if p['objects']==k)['ledger']==ref(ledger)
 for parent,key in [('parent18','from18_edits'),('parent19','from19_edits')]:
  text=Path(deriv[parent]['path']).read_text()
  for edit in deriv[key]:assert text.count(edit['before'])==1;text=text.replace(edit['before'],edit['after'],1)
  assert text==Path(deriv['target']['path']).read_text()
 parent_derivation=json.loads(verify(deriv['nineteen_v1_derivation']).read_text());verify_tree(parent_derivation)
 assert parent_derivation['status']=='PASS_EXACT_MULTI19_GUARD_DERIVATION_AND_ALL_PROFILE_CAPACITIES'
 build=json.loads(BUILD.read_text());assert build['status']=='PASS_TWO_REPRODUCIBLE_MULTI19_EXTREME_V2_BUILDS'and build['derivation']==ref(DERIVE);verify_tree(build)
 assert len(build['builds'])==2 and all(b['returncode']==0 for b in build['builds'])
 assert build['builds'][0]['binary']['sha256']==build['builds'][1]['binary']['sha256']
 parent_build_path=PARENT_ENGINE/'builds_001/builds_verified.json';parent_build=json.loads(parent_build_path.read_text());verify_tree(parent_build)
 assert parent_build['status']=='PASS_SIX_ZERO_EXIT_REPRODUCIBLE_MULTI19_BUILDS'and parent_build['derivation']==deriv['nineteen_v1_derivation']
 assert len(parent_build['builds'])==6 and all(b['returncode']==0 for b in parent_build['builds'])
 for name in ('multiobject19_bisets','check_four19','check_five19'):
  pair=[b for b in parent_build['builds']if b['name']==name];assert len(pair)==2 and pair[0]['binary']['sha256']==pair[1]['binary']['sha256']
 control=json.loads(CONTROL.read_text());assert control['status']=='PASS_MULTI19_EXTREME_V2_EXACT18_AND_LITERAL_FILTERED19_CONTROLS'and control['builds']==ref(BUILD)and control['derivation']==ref(DERIVE);verify_tree(control)
 assert control['unchanged_checker_builds']==ref(parent_build_path)
 assert [(c['arrows'],c['index'])for c in control['cases']]==[(18,179),(18,196),(19,3651),(19,3534)]
 assert all(c['ordered_stream_equal_to_expected']and c['producer_execution']['returncode']==c['checker_execution']['returncode']==0 and c['generator']['proved_corner_choices']>0 and c['generator']['surviving']==c['checker']['unexcluded_records']==0 for c in control['cases'])
 assert all(c['all_old_counts_identical']for c in control['cases']if c['arrows']==18)
 assert [(c['old_records'],c['removed'],c['retained'])for c in control['cases']if c['arrows']==19]==[(726,638,88),(444,194,250)]
 graph_path=ROOT/'outputs/nineteen_graph_supplement_root_review.json';assert sha(graph_path)=='5fd6449a5189049b4b2744e00a4d6a03eb407ca76fdf57eddc5af19f9cb6b699'
 graph=json.loads(graph_path.read_text());assert graph['status']=='PASS_ROOT_INDEPENDENT_NINETEEN_GRAPH_SUPPLEMENT';verify_tree(graph)
 assert graph['supplement']==audit['graph_supplement']
 complete_path=CATALOG/'complete.json';checked_path=CATALOG/'independent_check.json';complete=json.loads(complete_path.read_text());checked=json.loads(checked_path.read_text())
 assert complete['status']=='COMPLETE'and checked['status']=='PASS'and complete['source_sha256']==sha(ROOT/'code/monoid_census.cpp')
 cats=[]
 for q in range(1,8):
  p=CATALOG/f'monoids_{q}_ordinary.tsv';a=next(z for z in complete['catalogs']if z['order']==q);b=next(z for z in checked['reports']if z['order']==q)
  assert sha(p)==a['sha256']and b['status']=='PASS'and a['ordinary_classes']==b['ordinary_classes']and a['labelled_tables']==b['labelled_tables'];cats.append(ref(p))
 word={4:'four',5:'five'}[k]
 producer=Path(build['builds'][0]['binary']['path'])
 checker=Path(next(b['binary']['path']for b in parent_build['builds']if b['name']==f'check_{word}19'and b['trial']==1))
 bindings={'runner_source':ref(Path(__file__)),'ledger':ref(ledger),'full_scope_audit':ref(audit_path),'full_scope_sources_and_proofs':[audit['program'],audit['producer'],audit['proof_bindings'],*audit['dependencies'],*audit['graph_supplement_dependencies']],'root_graph_audit':ref(graph_path),'engine_derivation':ref(DERIVE),'builds':ref(BUILD),'closed18_controls':ref(CONTROL),'engine_sources':[deriv['target'],deriv['unchanged_support'],deriv['unchanged_cup_header'],*deriv['unchanged_checkers']],'parent_engine_derivation':deriv['nineteen_v1_derivation'],'parent_builds':ref(parent_build_path),'extreme_corner_proof':ref(BASE/'notes/nineteen_extreme_corner_engine.tex'),'engine_derivation_source':deriv['source'],'build_source':build['source'],'control_source':control['source'],'producer_binary':ref(producer),'checker_binary':ref(checker),'engine_scope_proof':ref(BASE/'notes/multiobject19_engine_scope.md'),'parent_engine_scope_proof':ref(ROOT/'code/multiobject18_engine_scope.md'),'catalog_complete':ref(complete_path),'catalog_independent':ref(checked_path),'catalog_producer':ref(ROOT/'code/monoid_census.cpp'),'catalogs':cats}
 out=ENGINE/f'objects{k}_production_001';manifest_path=out/'run_manifest.json'
 if manifest_path.exists():manifest=json.loads(manifest_path.read_text());assert manifest['bindings']==bindings
 else:
  manifest={'status':'FROZEN_MULTI19_EXTREME_V2_ACYCLIC_RUN_SCOPE','utc':utc(),'objects':k,'arrows':19,'profiles':len(rows),'bindings':bindings,'scope':'Every residual is pending until a closed independently checked receipt. Mathematical scope and numerical completion are separate.'};new(manifest_path,manifest)
 return out,rows,ledger,producer,checker,bindings,manifest_path

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--objects',type=int,choices=[4],required=True);ap.add_argument('--workers',type=int,default=2);ap.add_argument('--indices');ap.add_argument('--review',type=Path);ap.add_argument('--bind-only',action='store_true');args=ap.parse_args();assert 1<=args.workers<=4
 k=args.objects;out,rows,ledger,binary,checker,bindings,manifest=bind(k);manifest_sha=sha(manifest);total=len(rows)
 if args.bind_only:print(json.dumps({'status':'PASS_FROZEN_MULTI19_BINDINGS_ONLY','manifest':ref(manifest),'profiles':total}));return
 assert args.review and args.review.is_relative_to(ROOT/'outputs'),'Production requires the exact root review'
 review=json.loads(args.review.read_text());assert review['status'].startswith('PASS');verify_tree(review)
 for key,p in [('runner_source',Path(__file__)),('engine_derivation',DERIVE),('builds',BUILD),('controls',CONTROL)]:assert review[key]==ref(p),(key,p)
 lock=(out/'active.lock').open('a');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 signal.signal(signal.SIGINT,signal_stop);signal.signal(signal.SIGTERM,signal_stop)
 indices=[int(x)for x in args.indices.split(',')]if args.indices else sorted(range(total),key=lambda i:(max(rows[i][::k+1]),max(rows[i]),i))
 assert len(set(indices))==len(indices)and all(0<=i<total for i in indices)
 invocation=uuid.uuid4().hex;new(out/f'invocation_{invocation}.json',{'status':'STARTED','utc':utc(),'indices':indices,'workers':args.workers,'manifest':ref(manifest),'root_review':ref(args.review),'runner_source':ref(Path(__file__))})
 def closed(marker,index):
  x=json.loads(marker.read_text());assert x['status']=='PRODUCER_CLOSED_EXIT_ZERO'and x['index']==index and x['profile']==rows[index]and x['manifest_sha256']==manifest_sha
  exit_path=verify(x['exit']);assert json.loads(exit_path.read_text())['returncode']==0
  stderr=verify(x['stderr']);cert=verify(x['certificate']);assert footer(stderr,index,k,total)==x['generator']
  info=stream_info(cert,rows[index],k);assert info==x['stream_info']and info['records']==x['generator']['hom_orbit_candidates_written']
  for reason,name in [('2','square_zero'),('3','third_positive'),('4','surviving')]:assert info['reason_counts'][reason]==x['generator'][name]
  return x
 def one(index):
  if STOP.is_set():return {'status':'NOT_STARTED_INTERRUPTED','index':index}
  start=time.monotonic();final=out/f'profile_{index:04d}.complete.json'
  if final.exists():
   done=json.loads(final.read_text());assert done['status']=='CHECKED_COMPLETE'and done['index']==index and done['profile']==rows[index]and done['manifest_sha256']==manifest_sha
   marker=verify(done['producer_marker']);p=closed(marker,index);assert done['generator']==p['generator']and done['certificate']==p['certificate']
   checkexit=verify(done['checker_exit']);assert json.loads(checkexit.read_text())['returncode']==0
   sout=verify(done['checker_stdout']);verify(done['checker_stderr']);assert json.loads(sout.read_text())==done['checker']
   assert done['checker']['status']=='PASS'and done['checker']['records']==p['generator']['hom_orbit_candidates_written']
   for a,b in [('square_zero','square_zero'),('positive_H3','third_positive'),('unexcluded_records','surviving')]:assert done['checker'][a]==p['generator'][b]
   return done
  attempts=out/'attempts';attempts.mkdir(exist_ok=True);previous=sorted(attempts.glob(f'profile_{index:04d}_attempt_*'))
  usable=[p/'producer_complete.json'for p in previous if(p/'producer_complete.json').is_file()]
  recovered=bool(usable)
  if recovered:marker=usable[-1];p=closed(marker,index);attempt=marker.parent
  else:
   attempt=attempts/f'profile_{index:04d}_attempt_{len(previous)+1:03d}';attempt.mkdir();partial=attempt/'certificates.partial.tsv.gz';cert=attempt/'certificates.tsv.gz';stderr=attempt/'generator.stderr';exit_path=attempt/'generator_exit.json'
   command=[str(binary),'/dev/stdout',str(CATALOG),str(ledger),str(index),str(index+1),'19',str(k)]
   new(attempt/'launch.json',{'status':'STARTING','utc':utc(),'index':index,'profile':rows[index],'manifest_sha256':manifest_sha,'command':command,'prior_attempts':[str(x)for x in previous]})
   process=None;error=None
   try:
    with stderr.open('xb')as err,partial.open('xb')as raw:
     process=spawn(command,subprocess.PIPE,err)
     with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=3)as zipped:
      for block in iter(lambda:process.stdout.read(1<<20),b''):zipped.write(block)
     process.stdout.close()
   except BaseException as e:
    error=repr(e)
    if process is not None and process.poll()is None:process.terminate()
   if process is None:raise InterruptedError(error or'No child launched')
   rc=observed_wait(process);new(exit_path,{'returncode':rc,'utc':utc(),'stream_error':error,'stop_requested':STOP.is_set()});assert rc==0 and error is None,('producer incomplete',rc,error)
   counts=footer(stderr,index,k,total);info=stream_info(partial,rows[index],k);assert info['records']==counts['hom_orbit_candidates_written']
   for reason,name in [('2','square_zero'),('3','third_positive'),('4','surviving')]:assert info['reason_counts'][reason]==counts[name]
   partial.rename(cert);p={'status':'PRODUCER_CLOSED_EXIT_ZERO','utc':utc(),'index':index,'profile':rows[index],'manifest_sha256':manifest_sha,'generator':counts,'certificate':ref(cert),'stderr':ref(stderr),'exit':ref(exit_path),'stream_info':info};marker=attempt/'producer_complete.json';new(marker,p)
  checks=attempt/'checks';checks.mkdir(exist_ok=True);checkdir=checks/f'check_{len(list(checks.iterdir()))+1:03d}';checkdir.mkdir();sout=checkdir/'checker.stdout';serr=checkdir/'checker.stderr';cexit=checkdir/'exit.json'
  command=[str(checker),p['certificate']['path']]
  with sout.open('xb')as a,serr.open('xb')as b:process=spawn(command,a,b);rc=observed_wait(process)
  new(cexit,{'returncode':rc,'utc':utc(),'command':command,'input':p['certificate'],'checker_binary':ref(checker)});assert rc==0,('checker incomplete',rc)
  checked=json.loads(sout.read_text());assert checked['status']=='PASS'and checked['records']==p['generator']['hom_orbit_candidates_written']
  for a,b in [('square_zero','square_zero'),('positive_H3','third_positive'),('unexcluded_records','surviving')]:assert checked[a]==p['generator'][b]
  verify(p['certificate'])
  done={'status':'CHECKED_COMPLETE','utc':utc(),'index':index,'objects':k,'arrows':19,'profile':rows[index],'manifest':ref(manifest),'manifest_sha256':manifest_sha,'producer_marker':ref(marker),'generator':p['generator'],'checker':checked,'checker_exit':ref(cexit),'checker_stdout':ref(sout),'checker_stderr':ref(serr),'certificate':p['certificate'],'stream_info':p['stream_info'],'recovered_closed_producer':recovered,'elapsed_seconds':time.monotonic()-start,'scope':'A completely enumerated profile with every retained literal checked. Any nonzero unexcluded_records remains a candidate and prevents an exclusion join.'}
  new(final,done);print(json.dumps({'objects':k,'complete':index,'weighted_tables':p['generator']['corner_representative_tables'],'records':checked['records'],'unexcluded':checked['unexcluded_records']}),flush=True);return done
 def guarded(index):
  try:return one(index)
  except BaseException as e:
   x={'status':'FAILED_NOT_COMPLETE','index':index,'utc':utc(),'manifest_sha256':manifest_sha,'error':repr(e),'traceback':traceback.format_exc(),'stop_requested':STOP.is_set()};new(out/'failures'/f'profile_{index:04d}_{uuid.uuid4().hex}.json',x);print(json.dumps({'objects':k,'failed':index,'error':repr(e),'stop':STOP.is_set()}),flush=True);return x
 start=time.monotonic();results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers)as pool:
  futures=[pool.submit(guarded,i)for i in indices]
  for f in concurrent.futures.as_completed(futures):results.append(f.result())
 complete=[x for x in results if x['status']=='CHECKED_COMPLETE'];missing=[x['index']for x in results if x['status']!='CHECKED_COMPLETE'];unexcluded=sum(x['checker']['unexcluded_records']for x in complete)
 status='INTENTIONALLY_STOPPED_INCOMPLETE'if STOP.is_set()else'INCOMPLETE'if missing else'COMPLETE_REQUESTED_WITH_UNEXCLUDED'if unexcluded else'COMPLETE_REQUESTED_PROFILES'
 summary={'status':status,'utc':utc(),'objects':k,'arrows':19,'invocation':invocation,'requested':len(indices),'checked':len(complete),'not_completed':missing,'unexcluded_records':unexcluded,'records':sum(x['checker']['records']for x in complete),'manifest':ref(manifest),'root_review':ref(args.review),'stop_signal':STOP_SIGNAL,'seconds':time.monotonic()-start,'scope':'Only the explicitly requested indices; a whole-cardinality theorem requires a separately reviewed final scope join.'};new(out/f'summary_{invocation}.json',summary);print(json.dumps(summary),flush=True)
 if STOP_SIGNAL:raise SystemExit(128+STOP_SIGNAL)
 if missing or unexcluded:raise SystemExit(1)
if __name__=='__main__':main()
