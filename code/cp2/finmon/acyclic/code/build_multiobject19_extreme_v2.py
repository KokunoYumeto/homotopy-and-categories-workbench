#!/usr/bin/env python3
"""Two observed reproducible builds of the frozen extreme-corner derivative."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,time
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
OUT=BASE/'scope19/engine_v2/builds_001'
D=BASE/'scope19/engine_v2/derivation_verified.json'
def ref(p):p=Path(p);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def verify(x):p=Path(x['path']);assert ref(p)==x;return p
def new(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def main():
 assert not OUT.exists();OUT.mkdir(parents=True);tmp=OUT/'compiler_tmp';tmp.mkdir()
 d=json.loads(D.read_text());assert d['status']=='PASS_EXACT_MULTI19_EXTREME_CORNER_V2_DUAL_DERIVATION'
 target=verify(d['target'])
 for parent,key in [('parent18','from18_edits'),('parent19','from19_edits')]:
  s=verify(d[parent]).read_text()
  for e in d[key]:assert s.count(e['before'])==1;s=s.replace(e['before'],e['after'],1)
  assert s==target.read_text()
 for x in d['dependencies']+[d['unchanged_support'],d['unchanged_cup_header']]+d['unchanged_checkers']:verify(x)
 flags=['-std=c++17','-O1','--param','ggc-min-expand=10','--param','ggc-min-heapsize=32768']
 version=subprocess.run(['g++','--version'],capture_output=True,text=True);assert version.returncode==0
 new(OUT/'launch.json',{'utc':utc(),'status':'STARTED','source':ref(Path(__file__)),'derivation':ref(D),'compiler_version':version.stdout,'flags':flags,'TMPDIR':str(tmp),'assertions':'enabled'})
 env=os.environ.copy();env['TMPDIR']=str(tmp);builds=[]
 for trial in (1,2):
  binary=OUT/f'multiobject19_v2_bisets_{trial}';stdout=OUT/f'build_{trial}.stdout';stderr=OUT/f'build_{trial}.stderr';cmd=['g++',*flags,str(target),'-o',str(binary)]
  new(OUT/f'build_{trial}.launch.json',{'utc':utc(),'command':cmd,'source':ref(target),'TMPDIR':str(tmp)})
  start=time.monotonic()
  with stdout.open('xb')as o,stderr.open('xb')as e:rc=subprocess.run(cmd,stdout=o,stderr=e,env=env).returncode
  record={'trial':trial,'utc':utc(),'returncode':rc,'seconds':time.monotonic()-start,'command':cmd,'source':ref(target),'stdout':ref(stdout),'stderr':ref(stderr),'TMPDIR':str(tmp)}
  if binary.exists():record['binary']=ref(binary)
  new(OUT/f'build_{trial}.exit.json',record);assert rc==0;builds.append(record);print(json.dumps({'trial':trial,'returncode':rc,'seconds':record['seconds']}),flush=True)
 assert builds[0]['binary']['sha256']==builds[1]['binary']['sha256']
 assert ref(target)==d['target']
 x={'status':'PASS_TWO_REPRODUCIBLE_MULTI19_EXTREME_V2_BUILDS','utc':utc(),'source':ref(Path(__file__)),'derivation':ref(D),'launch':ref(OUT/'launch.json'),'builds':builds,'unchanged_checkers':d['unchanged_checkers'],'scope':'Only new producer compiled; independently checked literal checker sources/binaries remain unchanged.'}
 p=OUT/'builds_verified.json';new(p,x);logical=ROOT/'acyclic/outputs/multiobject19_v2_builds_verified.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':x['status'],'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
