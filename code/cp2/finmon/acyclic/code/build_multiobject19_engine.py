#!/usr/bin/env python3
"""Two reproducible builds of each frozen nineteen-arrow producer/checker."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,time
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
DERIVATION=BASE/'scope19/engine_v1/engine_derivation_and_capacity.json'
OUT=BASE/'scope19/engine_v1/builds_001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def new(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:json.dump(obj,f,indent=2);f.write('\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def verify_ref(r):p=Path(r['path']);assert ref(p)==r;return p

def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 d=json.loads(DERIVATION.read_text());assert d['status']=='PASS_EXACT_MULTI19_GUARD_DERIVATION_AND_ALL_PROFILE_CAPACITIES'
 for item in d['derivatives']:
  parent=verify_ref(item['parent']);target=verify_ref(item['target']);text=parent.read_text()
  for x in item['edits']:assert text.count(x['before'])==1;text=text.replace(x['before'],x['after'],1)
  assert target.read_text()==text
 verify_ref(d['unchanged_support'])
 for p in d['profiles']:verify_ref(p['ledger'])
 flags=['-std=c++17','-O1','--param','ggc-min-expand=10','--param','ggc-min-heapsize=32768']
 version=subprocess.run(['g++','--version'],capture_output=True,text=True);assert version.returncode==0
 new(OUT/'launch.json',{'status':'STARTED','utc':utc(),'source':ref(Path(__file__)),'derivation':ref(DERIVATION),'compiler_version':version.stdout,'flags':flags,'assertions':'enabled; no NDEBUG flag'})
 builds=[]
 for name in ('multiobject19_bisets','check_four19','check_five19'):
  source=BASE/'code'/f'{name}.cpp';pair=[]
  for trial in (1,2):
   target=OUT/f'{name}_{trial}';stdout=OUT/f'{name}_{trial}.stdout';stderr=OUT/f'{name}_{trial}.stderr'
   command=['g++',*flags,str(source),'-o',str(target)]+(['-lz']if name.startswith('check_')else[])
   new(OUT/f'{name}_{trial}.launch.json',{'command':command,'utc':utc(),'source':ref(source)})
   start=time.monotonic()
   with stdout.open('xb')as out,stderr.open('xb')as err:rc=subprocess.run(command,stdout=out,stderr=err).returncode
   item={'name':name,'trial':trial,'returncode':rc,'elapsed_seconds':time.monotonic()-start,'command':command,'source':ref(source),'stdout':ref(stdout),'stderr':ref(stderr),'utc':utc()}
   if target.exists():item['binary']=ref(target)
   new(OUT/f'{name}_{trial}.exit.json',item);assert rc==0,(name,trial,rc)
   pair.append(item);print(json.dumps({'built':name,'trial':trial,'seconds':item['elapsed_seconds'],'returncode':rc}),flush=True)
  assert pair[0]['binary']['sha256']==pair[1]['binary']['sha256'];builds.extend(pair)
 for item in d['derivatives']:verify_ref(item['parent']);verify_ref(item['target'])
 verify_ref(d['unchanged_support'])
 result={'status':'PASS_SIX_ZERO_EXIT_REPRODUCIBLE_MULTI19_BUILDS','utc':utc(),'source':ref(Path(__file__)),'derivation':ref(DERIVATION),'launch':ref(OUT/'launch.json'),'builds':builds,'scope':'Build verification only; no nineteenth-arrow enumeration or exclusion.'}
 p=OUT/'builds_verified.json';new(p,result);logical=ROOT/'acyclic/outputs/multiobject19_builds_verified.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
