#!/usr/bin/env python3
"""Exhaust all encoded digits and compare two entire closed S7 scope runs."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=BASE/'combined_digit_scope/retry_gc'
OUT.mkdir(exist_ok=False)
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
verified={}
def resolve(value):
 p=Path(value);return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
def verify(value):
 if isinstance(value,dict):
  if 'path' in value and 'sha256' in value:
   p=resolve(value['path'])
   if str(p) not in verified:verified[str(p)]=info(p)
   assert verified[str(p)]['sha256']==value['sha256']
   if 'bytes' in value:assert verified[str(p)]['bytes']==value['bytes']
  for v in value.values():verify(v)
 elif isinstance(value,list):
  for v in value:verify(v)
def observe(command,label):
 out,err=OUT/(label+'.stdout'),OUT/(label+'.stderr');assert not out.exists() and not err.exists();start=time.monotonic()
 with out.open('w') as f,err.open('w') as g:
  proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   time.sleep(.15)
 rec={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,'max_rss_kib_wait4':usage.ru_maxrss,
  'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,'stdout':info(out),'stderr':info(err)}
 (OUT/(label+'.exit.json')).write_text(json.dumps(rec,indent=2)+'\n');assert code==0,rec
 print(json.dumps({'stage':label,'observed_exit_code':code,'seconds':rec['wall_seconds'],'max_rss_kib':usage.ru_maxrss}),flush=True)
 return out,rec
deriv_path=OUT.parent/'derivation.json';deriv=read(deriv_path);verify(deriv)
assert deriv['status']=='PASS_EXACT_TWO_EDIT_BASE_DIGIT_ACCESSOR_DERIVATION'
source=Path(deriv['new_source']['path']);text=Path(deriv['parent']['path']).read_text()
for change in deriv['replacements']:
 assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
assert text.encode()==source.read_bytes()
old_builds_path=BASE/'combined_small_corners/builds_verified.json';old_builds=read(old_builds_path);verify(old_builds)
assert old_builds['builds'][2]['source']==deriv['parent']
control_paths=[BASE/f'combined_small_corners/control_m{m}_n{n}_s7.complete_verified.json' for m,n in [(6,4),(7,3)]]
old_controls=[]
for p in control_paths:
 d=read(p);verify(d);assert d['status']=='PASS_COMBINED_SMALL_CORNER_FULL_CONTROL_AND_EXACT_FILTERED_STREAMS';old_controls.append(d)
pre_path=OUT/'prelaunch_verified.json';assert not pre_path.exists()
pre_path.write_text(json.dumps({'status':'PASS_EXACT_DIGIT_DERIVATION_AND_CLOSED_CONTROL_BINDINGS','derivation':info(deriv_path),
 'old_builds':info(old_builds_path),'old_controls':[info(p) for p in control_paths],'verified_bindings':list(verified.values()),'program':info(Path(__file__))},indent=2)+'\n')
builds=[]
for name in ['scope_digit_binary','scope_digit_independent_rebuild']:
 binary=OUT/name;assert not binary.exists()
 _,execution=observe(['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096','-std=c++17',str(source),'-lz','-o',str(binary)],name+'_build')
 builds.append({'source':info(source),'binary':info(binary),'execution':execution})
assert builds[0]['binary']['sha256']==builds[1]['binary']['sha256']

# Extract the actual accessor declaration; compare with the old repeated-
# division initialization, without allocating any full transformation table.
declaration=deriv['extracted_actual_declaration'];assert text.count(declaration)==1
digit_source=OUT/'all_digits.cpp';assert not digit_source.exists()
digit_source.write_text('#include <vector>\n#include <iostream>\n#include <cstdint>\nusing namespace std;\n'+declaration+r'''
int main(){
 uint64_t count=0;
 for(S=4;S<=8;++S){
  pw={1};for(int i=0;i<S;++i)pw.push_back(pw.back()*S);
  for(int f=0;f<pw[S];++f){
   int old=f;
   for(int x=0;x<8;++x){
    int expected=x<S?old%S:0;if(x<S)old/=S;
    if(fn[f][x]!=expected){cerr<<"mismatch "<<S<<' '<<f<<' '<<x<<'\n';return 1;}
    ++count;
   }
   if(old!=0)return 2;
  }
 }
 cout<<"{\"status\":\"PASS_ALL_ENCODED_DIGITS_AND_TRAILING_ZEROS\",\"comparisons\":"<<count<<"}\n";
}
''')
digit_binary=OUT/'all_digits_binary'
_,digit_build=observe(['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096','-std=c++17',str(digit_source),'-o',str(digit_binary)],'all_digits_build')
digit_output,digit_run=observe([str(digit_binary)],'all_digits_run');digits=read(digit_output)
assert digits['status']=='PASS_ALL_ENCODED_DIGITS_AND_TRAILING_ZEROS'
assert digits['comparisons']==8*sum(s**s for s in range(4,9))
regressions=[]
for old in old_controls:
 m,n,s=old['profile'];assert s==7
 execution=old['executions']['scope'];assert execution['observed_exit_code']==0
 command=[builds[0]['binary']['path']]+execution['command'][1:]
 out,new_execution=observe(command,f'control_m{m}_n{n}_s{s}');new=read(out)
 previous=old['independent_checks']['scope']
 assert {k:v for k,v in new.items() if k!='seconds'}=={k:v for k,v in previous.items() if k!='seconds'}
 olderr=Path(execution['stderr']['path']);newerr=Path(new_execution['stderr']['path'])
 assert olderr.read_bytes()==newerr.read_bytes()
 regressions.append({'profile':[m,n,s],'execution':new_execution,'old_execution':execution,'scope':new,
  'all_counts_and_DFS_identical':True,'per_source_stderr_bytes_identical':True})
for ref in list(verified.values())+[info(deriv_path)]:assert info(Path(ref['path']))==ref
result={'status':'PASS_DIGIT_ACCESSOR_ALL_INPUTS_AND_TWO_FULL_S7_SCOPE_CONTROLS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'prelaunch':info(pre_path),'derivation':info(deriv_path),'builds':builds,'all_digits':{'source':info(digit_source),
  'binary':info(digit_binary),'build':digit_build,'execution':digit_run,'result':digits},'regressions':regressions,
 'removed_S8_lookup_bytes':8*8**8,'program':info(Path(__file__)),
 'scope_note':'Only encoded-function storage changed. Mathematical gates, orbit selection, action equations, scalar/bar equations and all DFS trees are identical.'}
final=OUT/'complete_verified.json';assert not final.exists();final.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'comparisons':digits['comparisons'],'source':info(source)}),flush=True)
