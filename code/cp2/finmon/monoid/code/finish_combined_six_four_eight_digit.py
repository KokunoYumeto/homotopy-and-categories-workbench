#!/usr/bin/env python3
"""Preserve the completed producer and failed scope; close two fresh phases.

Phase literal-link makes no scope-completeness claim. Phase scope uses the
identical reviewed scope executable and requires an independent source-review
receipt binding this finisher. All old attempt files remain untouched.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_small_corners')
STEM=BASE/'m6_n4_s8_combined'
parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['literal-link','scope']);parser.add_argument('--review',type=Path,action='append',default=[]);args=parser.parse_args()
def path(suffix):return Path(str(STEM)+suffix)
def read(p):return json.loads(p.read_text())
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def resolve(value):
 p=Path(value)
 return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p)
verified={}
def verify(value):
 if isinstance(value,dict):
  if 'path' in value and 'sha256' in value:
   p=resolve(value['path'])
   if str(p) not in verified:verified[str(p)]=info(p)
   assert verified[str(p)]['sha256']==value['sha256'],str(p)
   if 'bytes' in value:assert verified[str(p)]['bytes']==value['bytes'],str(p)
  for v in value.values():verify(v)
 elif isinstance(value,list):
  for v in value:verify(v)
def observe(command,label):
 out,err=path('.resume1_'+label+'.stdout'),path('.resume1_'+label+'.stderr')
 assert not out.exists() and not err.exists();start=time.monotonic()
 with out.open('w') as f,err.open('w') as g:
  proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   time.sleep(.2)
 result={'command':command,'observed_exit_code':code,'wall_seconds':time.monotonic()-start,
  'max_rss_kib_wait4':usage.ru_maxrss,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
  'stdout':info(out),'stderr':info(err)}
 path('.resume1_'+label+'.exit.json').write_text(json.dumps(result,indent=2)+'\n');assert code==0,result
 print(json.dumps({'profile':[6,4,8],'stage':'resume1_'+label,'observed_exit_code':code,'seconds':result['wall_seconds']}),flush=True)
 return out,result

pre_path=path('.prelaunch_verified.json');pre=read(pre_path);verify(pre)
assert pre['status']=='PASS_REVIEWED_CONTROLLED_COMBINED_SMALL_CORNER_PROFILE_PRELAUNCH' and pre['profile']==[6,4,8]
producer_exit_path=path('.producer.exit.json');producer_exit=read(producer_exit_path);verify(producer_exit)
failed_scope_path=path('.scope.exit.json');failed_scope=read(failed_scope_path);verify(failed_scope)
assert producer_exit['observed_exit_code']==0 and failed_scope['observed_exit_code']==-9
command=producer_exit['command'];assert command[0]==pre['controlled_producer']['path'] and command[1:4]==['6','4','8'] and command[7]==str(STEM)
assert failed_scope['command']==[pre['controlled_scope']['path']]+command[1:]
prod=read(Path(producer_exit['stdout']['path']))
assert prod['status']=='COMPLETE' and prod['profile']==[6,4,8] and prod['unexcluded']==0
assert prod['biset_state_orbits']==70824 and prod['retained']==3676 and prod['square_zero']==3674 and prod['positive_H3']==2
streams=[info(path(s)) for s in ['.right_actions.tsv.gz','.left_actions.tsv.gz','.right_scopes.tsv.gz','.left_scopes.tsv.gz','.certificates.tsv.gz']]
literal=Path('/tmp/check_literal_bisets18_wide');linker=ROOT/'monoid/code/join_biset18_streaming.py'
for p in [literal,linker]:assert str(p) in verified and verified[str(p)]==info(p)

assert args.phase=='scope','This derivative only finishes the pending scope.'
digit_path=BASE.parent/'combined_digit_scope/retry_gc/complete_verified.json';digit=read(digit_path);verify(digit)
assert digit['status']=='PASS_DIGIT_ACCESSOR_ALL_INPUTS_AND_TWO_FULL_S7_SCOPE_CONTROLS'
assert digit['all_digits']['result']['comparisons']==141206368
assert digit['builds'][0]['binary']['sha256']==digit['builds'][1]['binary']['sha256']
assert all(b['execution']['observed_exit_code']==0 for b in digit['builds'])
assert all(r['execution']['observed_exit_code']==0 and r['all_counts_and_DFS_identical'] and r['per_source_stderr_bytes_identical'] for r in digit['regressions'])
digit_derivation=read(Path(digit['derivation']['path']));verify(digit_derivation)
text=Path(digit_derivation['parent']['path']).read_text()
for change in digit_derivation['replacements']:
 assert text.count(change['old'])==1;text=text.replace(change['old'],change['new'])
assert text.encode()==Path(digit_derivation['new_source']['path']).read_bytes()
digit_binary=Path(digit['builds'][0]['binary']['path'])
assert info(digit_binary)==digit['builds'][0]['binary']
second_failure_path=path('.resume1_scope.exit.json');second_failure=read(second_failure_path);verify(second_failure)
assert second_failure['observed_exit_code']==-9 and second_failure['command']==failed_scope['command']
dependencies=[info(p) for p in [pre_path,producer_exit_path,failed_scope_path,second_failure_path,digit_path,Path(__file__)]]
if args.phase=='literal-link':
 out=path('.resume1_literal_link_complete.json');assert not out.exists()
 first=path('.resume1_literal_link_prelaunch.json');assert not first.exists()
 first.write_text(json.dumps({'status':'PASS_CLOSED_PRODUCER_AND_FAILED_SCOPE_BINDINGS','profile':[6,4,8],
  'dependencies':dependencies,'streams':streams,'verified_bindings':list(verified.values()),'scope_still_pending':True},indent=2)+'\n')
 literal_out,literal_exit=observe([str(literal),str(path('.certificates.tsv.gz'))],'literal');lit=read(literal_out)
 _,link_exit=observe(['python',str(linker),'--m','6','--n','4','--s','8','--sources',command[4],
  '--right-actions',str(path('.right_actions.tsv.gz')),'--target-catalog',command[6],
  '--left-actions',str(path('.left_actions.tsv.gz')),'--certificates',str(path('.certificates.tsv.gz')),
  '--out',str(path('.resume1_stream_join_verified.json'))],'link')
 link=read(path('.resume1_stream_join_verified.json'))
 assert lit['status']==link['status']=='PASS' and lit['unexcluded_records']==0
 assert prod['retained']==lit['records']==link['retained_literal_categories_matched']
 assert prod['biset_state_orbits']==link['action_orbits_read'] and prod['right_action_state_orbits']==link['right_action_orbits_read']
 for key in ['square_zero','positive_H3']:assert prod[key]==lit[key]
 for ref in dependencies+streams:assert info(Path(ref['path']))==ref
 result={'status':'PASS_CLOSED_COMBINED_SIX_FOUR_EIGHT_LITERAL_LINK_SCOPE_PENDING','profile':[6,4,8],
  'prelaunch':info(first),'producer':prod,'independent_checks':{'literal':lit,'stream_join':link},
  'executions':{'producer':producer_exit,'literal':literal_exit,'stream_join':link_exit},'streams':streams,
  'program':info(Path(__file__)),'scope_still_pending':True}
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status']}),flush=True)
else:
 assert args.review,'A full independent review binding this exact finisher is required.'
 reviewed={}
 def collect(value):
  if isinstance(value,dict):
   if 'path' in value and 'sha256' in value:reviewed[str(resolve(value['path']))]=value['sha256']
   for v in value.values():collect(v)
  elif isinstance(value,list):
   for v in value:collect(v)
 for p in args.review:
  review=read(p);assert str(review['status']).startswith('PASS');verify(review);collect(review)
 assert reviewed.get(str(Path(__file__)))==info(Path(__file__))['sha256']
 first_path=path('.resume1_literal_link_complete.json');first=read(first_path);verify(first)
 assert first['status']=='PASS_CLOSED_COMBINED_SIX_FOUR_EIGHT_LITERAL_LINK_SCOPE_PENDING'
 assert first['producer']==prod and first['streams']==streams and first['program']==info(ROOT/'monoid/code/finish_combined_six_four_eight.py')
 fresh_pre=path('.digit_scope_prelaunch.json');assert not fresh_pre.exists()
 fresh_pre.write_text(json.dumps({'status':'PASS_REVIEWED_CONTROLLED_DIGIT_SCOPE_RETRY_PRELAUNCH','profile':[6,4,8],
  'literal_link':info(first_path),'dependencies':dependencies+[info(p) for p in args.review],
  'original_scope_binary':pre['controlled_scope'],'controlled_digit_scope_binary':info(digit_binary),'digit_control':info(digit_path),'streams':streams,'verified_bindings':list(verified.values())},indent=2)+'\n')
 scope_out,scope_exit=observe([str(digit_binary)]+failed_scope['command'][1:],'digit_scope');scope=read(scope_out)
 assert scope['status']=='PASS'
 assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==scope['omitted_reported_raw_weights']==0
 assert scope['analytically_omitted_reasons']=={}
 for key in ['profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions',
  'biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts','square_zero','positive_H3','analytic_scope_gates']:
  assert scope[key]==prod[key],key
 assert scope['full_left_stream_records']==prod['biset_state_orbits']
 for ref in dependencies+streams+[info(first_path)]:assert info(Path(ref['path']))==ref
 executions=dict(first['executions']);executions['scope']=scope_exit
 result={'status':'PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_COMBINED_SMALL_CORNER_PARTITION',
  'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[6,4,8],
  'source_class_partition':pre['source_class_partition'],'producer':prod,
  'independent_checks':dict(first['independent_checks'],scope=scope),'executions':executions,
  'prelaunch':info(fresh_pre),'original_prelaunch':info(pre_path),'digit_control':info(digit_path),'files':[info(p) for p in sorted(BASE.glob(STEM.name+'.*')) if p.is_file()],
  'separate_C2_source_classes_still_required_for_profile':0,'program':info(Path(__file__)),
  'scope_note':'Complete jointly oriented6/4/8 band piece. Exact controlled digit-accessor scope after two preserved actual−9 failures; original producer and closed literal/link bytes are bound exactly.'}
 final=path('.digit_complete_verified.json');assert not final.exists();final.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'status':result['status'],'profile':[6,4,8],'producer':prod}),flush=True)
