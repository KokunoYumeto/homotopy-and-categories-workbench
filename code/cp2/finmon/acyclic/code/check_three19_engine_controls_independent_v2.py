#!/usr/bin/env python3
"""Independent exact source/control join; imports no producer or driver."""
from pathlib import Path
import datetime,gzip,hashlib,json,subprocess,time

ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
PEER=ROOT/'converse/scope19'
RUNTIME=Path('/workspace/library-files/FINMON_CP2_work/three19/engine_001')
OUT=BASE/'three19_peer_controls_001'
CHECKED={}

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def ref(p):
 p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def bind(r):
 key=(r['path'],r['sha256'],r.get('bytes'))
 if key not in CHECKED:
  p=Path(r['path']);assert p.is_absolute()and sha(p)==r['sha256'],r
  assert 'bytes'not in r or p.stat().st_size==r['bytes'],r
  CHECKED[key]=True
 return Path(r['path'])
def tree(x):
 if isinstance(x,dict):
  if 'path'in x and 'sha256'in x:bind(x)
  for v in x.values():tree(v)
 elif isinstance(x,list):
  for v in x:tree(v)
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
 assert not p.exists(),p;p.write_text(json.dumps(x,indent=2)+'\n')
def footer(p):
 lines=Path(p).read_text().splitlines();assert len(lines)==1
 words=lines[0].split();assert words[0]in ['COMPLETE_PROFILE_RANGE','COMPLETE_ALL_PROFILES']
 return {k:int(v)for k,v in (s.split('=')for s in words[1:])}
def exact_bytes(a,b,raw):
 h=hashlib.sha256();total=lines=0
 with gzip.open(a,'rb')as f,gzip.open(b,'rb')as g,Path(raw).open('rb')as r:
  first=True
  while True:
   x=f.read(1<<20);assert x==g.read(1<<20)==r.read(1<<20)
   if not x:break
   if first:assert x.startswith(b'source\ttarget\tcomposition\treason\talpha\tprimitive\n');first=False
   h.update(x);total+=len(x);lines+=x.count(b'\n')
 return {'sha256':h.hexdigest(),'bytes':total,'records':lines-1}

def main():
 OUT.mkdir(exist_ok=False)
 derivpath=PEER/'three_object19_engine_derivations.json';d=read(derivpath);tree(d)
 assert d['status']=='FROZEN_SEPARATE_THREE19_SOURCE_DERIVATIVES_CONTROLS_PENDING'
 assert [len(r['edits'])for r in d['derivations']]==[8,3,2]
 for row in d['derivations']:
  original=bind(row['parent']).read_bytes();current=original.decode()
  for e in row['edits']:
   assert current.count(e['old'])==e['occurrences'];current=current.replace(e['old'],e['new'])
  assert current.encode()==bind(row['derived']).read_bytes()
  for e in reversed(row['edits']):
   assert current.count(e['new'])==e['occurrences'];current=current.replace(e['new'],e['old'])
  assert current.encode()==original
 old=(ROOT/'converse/scope18/cup18_producer.hpp').read_text()
 old=old.replace('Through18-arrow specialization','Through19-arrow specialization').replace('assert(n<=18&&k>=2&&k<=n)','assert(n<=19&&k>=2&&k<=n)')
 assert old==(ROOT/'acyclic/code/cup19_multiobject_producer.hpp').read_text()
 cap=BASE/'outputs/three_object19_capacity_independent.json';capacity=read(cap);tree(capacity)
 assert capacity['status']=='PASS_INDEPENDENT_LITERAL_THREE_OBJECT_NINETEEN_CAPACITY_PARTITION'
 assert [(a['pending_profiles'],a['engine_profiles'],a['capacity_frontier'],a['large_corners'])for a in capacity['parts']]==[(633,617,2,14),(77,71,0,6)]
 buildpath=RUNTIME/'builds_001/builds_verified.json';build=read(buildpath);tree(build)
 assert build['status']=='PASS_THREE19_SEQUENTIAL_BUILDS'
 assert build['frozen']['derivation']=={'path':str(derivpath),'bytes':derivpath.stat().st_size,'sha256':sha(derivpath)}
 binaries={}
 for b in build['builds']:
  e=read(bind(b['execution']));tree(e);assert e['exit_code']==0
  assert e['command'][0:3]==['g++','-O2','-std=c++17']
  assert e['command'][3]==b['source']['path']and e['command'][4:6]==['-o',b['binary']['path']]
  name=Path(b['source']['path']).stem;binaries[name]=b['binary']
 assert set(binaries)=={'linear19_bisets','star19_bisets','check_three19'}
 cp=RUNTIME/'controls_001/controls_verified.json';control=read(cp);tree(control)
 assert control['status']=='PASS_ALL_THREE19_EXACT18_CLOSED_CONTROLS'and control['builds']=={'path':str(buildpath),'bytes':buildpath.stat().st_size,'sha256':sha(buildpath)}
 assert [(c['kind'],c['index'])for c in control['cases']]==[('linear',178),('linear',204),('linear',315),('star',2),('star',46)]
 checked=[]
 for c in control['cases']:
  old=read(bind(c['old_receipt']));tree(old)
  assert c['matrix']==old['profile_matrix']and sum(c['matrix'])==18
  assert c['matrix']==list(map(int,bind(c['ledger']).read_text().splitlines()[c['index']].split()))
  assert c['old_certificate']['sha256']==old['certificate_gzip_sha256']
  stream=exact_bytes(bind(c['new_certificate']),bind(c['old_certificate']),bind(c['new_raw']))
  assert stream==c['new_stream']==c['old_stream']
  assert stream=={'sha256':old['uncompressed_sha256'],'bytes':old['uncompressed_bytes'],'records':old['checker']['records']}
  producer=read(bind(c['producer_exit']));checker=read(bind(c['checker_exit']));tree(producer);tree(checker)
  assert producer['exit_code']==checker['exit_code']==0
  assert producer['command']==[binaries[c['kind']+'19_bisets']['path'],c['new_raw']['path'],str(ROOT/'outputs/monoid_census'),c['ledger']['path'],str(c['index']),str(c['index']+1),'18']
  assert checker['command']==[binaries['check_three19']['path'],c['new_certificate']['path']]
  g=footer(bind(c['producer_stdout']));assert g==c['generator']==old['generator']
  assert (g['first'],g['last'],g['arrows'],g['objects'],g['surviving'])==(c['index'],c['index']+1,18,3,0)
  assert read(bind(c['checker_stdout']))==c['checker']==old['checker']
  assert c['checker']['records']==stream['records']and c['checker']['unexcluded_records']==0
  pre=OUT/f"{c['kind']}_{c['index']:04d}";out=Path(str(pre)+'.stdout');err=Path(str(pre)+'.stderr')
  command=[binaries['check_three19']['path'],c['new_certificate']['path']];start=time.monotonic()
  with out.open('xb')as f,err.open('xb')as g:r=subprocess.run(command,stdout=f,stderr=g)
  execution={'command':command,'returncode':r.returncode,'seconds':time.monotonic()-start,'stdout':ref(out),'stderr':ref(err),'input':c['new_certificate'],'checker_binary':binaries['check_three19']}
  xp=Path(str(pre)+'.execution.json');save(xp,execution);assert r.returncode==0
  actual=read(out);assert actual==c['checker']
  checked.append({'kind':c['kind'],'index':c['index'],'old_receipt':c['old_receipt'],'old_certificate':c['old_certificate'],'new_certificate':c['new_certificate'],'ordered_stream':stream,'generator':c['generator'],'checker':actual,'fresh_checker_execution':ref(xp)})
  print(json.dumps({'checked':c['kind'],'index':c['index'],'records':actual['records']}),flush=True)
 assert sum(c['checker']['records']for c in checked)==control['records']==47804
 result={'status':'PASS_FULL_THREE19_SOURCE_PREDICATE_CAPACITY_AND_CLOSED18_CONTROL_REVIEW','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'derivation':ref(derivpath),'scope_proof':ref(PEER/'three_object19_engine_scope.md'),'strict_reduction_corollary':ref(PEER/'three_object_engine_reductions.tex'),'independent_capacity':ref(cap),'builds':ref(buildpath),'controls':ref(cp),'control_driver':ref(PEER/'control_three_object19_engines.py'),'cases':checked,'bindings_checked':len(CHECKED),'records':47804,'positive_H3_records':sum(c['checker']['positive_H3']for c in checked),'source_read':'Full complete linear/star producers, independent literal checker, exact deriver, scope note and control driver read. All eight/three/two edit lists forward and inverse reconstructed. The linear six action metadata/predicate guards extend to19 with separately proved strict-arrow reductions; unchanged general cuts were checked against their actual hypotheses. New overflow guards fail closed only at19. Star cuts have no total-arrow hypothesis. Dead typed DFS is not invoked. Canonical action/propagation/stabilizer/balanced map enumeration remains unchanged.','mathematical_checks':['Exact minimal-group source/sink corner reduction gives a strict <=18 actual model.','The new trivial-extreme action corollary uses the already complete <=18 exclusion; all incident stalks are covered.','Literal binary adjacent-edge H2 zero implies rational H2 zero; fixed-arrow directions match the target left/source right actions.','All semisimple-pair, singleton-long and projective-singleton cuts retain their proved corner bounds and actual boundedness transfers.','Star source/leaf orbit quotients and the three two-block H2 tests retain their general statements.','Explicit literal capacity replay covers every eligible pair/triple/quadruple; k3 checker connectedness and H1 rank formula are correct.','Full exact ordered old/new/raw streams and every footer field and checker equation total agree, followed by five fresh independent literal-checker executions.'],'scope':'617 linear and71 star eligible19 profiles only; this source/control review is not a completed19 enumeration. All20 large-corner and2 stalk-capacity obligations remain separately pending.'}
 p=BASE/'outputs/three_object19_engines_independent_review.json';save(p,result)
 q=ROOT/'acyclic/outputs'/p.name;assert not q.exists();q.symlink_to(p)
 source_link=ROOT/'acyclic/code'/Path(__file__).name
 if not source_link.exists():source_link.symlink_to(Path(__file__))
 print(json.dumps({'status':result['status'],'receipt':ref(p)}),flush=True)

if __name__=='__main__':main()
