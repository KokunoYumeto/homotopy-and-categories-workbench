#!/usr/bin/env python3
"""Exact separate executions of the proper-image and equal-order branches.

Production requires a root receipt binding this exact runner, its complete
input split, the selected builds, and the closed executable control.
Every frontier is still independently scoped and checked; no early success.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,resource,subprocess,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
BRANCH=BASE/'split_branches'
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['proper','actual-control','actual'])
ap.add_argument('--tag',required=True);ap.add_argument('--review',action='append',type=Path,default=[])
ap.add_argument('--actual-control',type=Path)
args=ap.parse_args();assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
OUT=BRANCH/(args.mode+'_'+args.tag);OUT.mkdir(exist_ok=False)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
verified={}
def resolve(p):
 p=Path(p)
 return p if p.is_absolute() else ROOT/p
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=resolve(x['path']);key=str(p)
   if key not in verified:verified[key]=ref(p)
   assert verified[key]['sha256']==x['sha256'],key
   if 'bytes' in x:assert verified[key]['bytes']==x['bytes'],key
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
def read(p):return json.loads(Path(p).read_text())
split_path=BRANCH/'split_and_derivations_verified.json';split=read(split_path);verify(split)
assert split['status']=='PASS_EXACT51_PLUS50_IMAGE_SPLIT_AND_SEPARATE_ACTUAL_ENGINE_DERIVATIONS'
assert split['proper_image']['source_classes']==51 and split['equal_order']['source_classes']==50
assert split['proper_image']['finite_profiles']==[[m,3,s] for m in range(7,11) for s in range(2,6)]
assert split['equal_order']['production_profile']==[11,3,5]
for deriv in split['source_derivations']:
 text=Path(deriv['parent']['path']).read_text()
 for edit in deriv['edits']:
  assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
 assert text==Path(deriv['child']['path']).read_text()
input_path=BASE/'inputs_verified.json';inputs=read(input_path);verify(inputs)
assert split['input_manifest']==ref(input_path)
families={x['order']:x for x in inputs['source_families']}
assert [families[m]['source_classes'] for m in range(7,12)]==[1,5,16,29,50]
for m,f in families.items():
 assert Path(f['zero_flags']['path']).read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(f['source_classes']))
 source=Path(f['sources']['path']).read_text().splitlines();assert len(source)==f['source_classes']
 for i,(line,binding) in enumerate(zip(source,f['local_to_hull'])):
  z=line.split('\t');assert int(z[0])==i==binding['local_index'] and int(z[1])==m and z[2:4]==['3','2']
  assert hashlib.sha256((line+'\n').encode()).hexdigest()==binding['line_sha256']
  assert len(z[4])==m*m and all(0<=ord(x)-48<m for x in z[4])
TARGET=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
assert ref(TARGET)['sha256']=='b8ee5873bb4f54b1de3c4ae3397f829c64814e4dc5a4c1491c345b54acfd5071'
proper=args.mode=='proper'
build_path=BASE/'builds_verified.json' if proper else BRANCH/'builds_o0_verified.json'
build=read(build_path);verify(build)
assert build['status']==('PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS' if proper else 'PASS_REPRODUCIBLE_EQUAL_ORDER_ELEVEN_ACTUAL_BUILDS')
names=['faithful_hull_square_bisets.cpp','faithful_hull_square_scope_check.cpp','check_literal_hull_squares.cpp'] if proper else ['faithful_eleven_actual_bisets.cpp','faithful_eleven_actual_scope_check.cpp','check_literal_faithful_actual.cpp']
producer,checker,literal=[Path(build['binaries'][name][0]['path']) for name in names]
for name in names:
 pair=build['binaries'][name];assert len(pair)==2 and pair[0]['sha256']==pair[1]['sha256']
 for b in pair:
  row=next(x for x in build['builds'] if x.get('binary')==b)
  assert row['exit_code']==0 and row['source']==ref(CODE/name)
linker=CODE/('join_hull_square_streaming.py' if proper else 'join_faithful_actual_streaming.py')
assert build['linker']==ref(linker)
square_control=BASE/'controls_verified.json';square=read(square_control);verify(square)
assert square['status']=='PASS_SQUARE_ONLY_EIGHT_POSITIVE_CONTROLS_AND_COMPLETE_SMALL_SCOPES'
assert square['positive_controls']['producer']['records']==square['positive_controls']['literal']['unexcluded_records']==8
assert square['builds']==ref(BASE/'builds_verified.json')
reviews=[];reviewed={}
def collect(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:reviewed[str(resolve(x['path']))]=x['sha256']
  for v in x.values():collect(v)
 elif isinstance(x,list):
  for v in x:collect(v)
for p in args.review:
 p=resolve(p);r=read(p);assert r['status'].startswith('PASS');verify(r);collect(r);reviews.append(ref(p))
actual_control=None
required=[Path(__file__),split_path,input_path,build_path,square_control]
if args.mode=='actual':
 assert args.actual_control
 actual_control=read(args.actual_control);verify(actual_control)
 assert actual_control['status']=='PASS_EQUAL_ORDER_ELEVEN_S4_COMPLETE_CONTROL'
 assert actual_control['program']==ref(__file__) and actual_control['builds']==ref(build_path)
 assert actual_control['split']==ref(split_path) and actual_control['profiles']==[[11,3,4]]
 required.append(args.actual_control)
else:assert args.actual_control is None
if args.mode!='actual-control':
 assert reviews and any(resolve(p).is_relative_to(ROOT/'outputs') for p in args.review)
 for p in required:assert reviewed.get(str(p))==ref(p)['sha256'],('exact root production binding missing',str(p))
profiles=split['proper_image']['finite_profiles'] if proper else [[11,3,4 if args.mode=='actual-control' else 5]]
for m,n,s in profiles:
 band=next(x for x in inputs['band_families'] if x['states']==s)
 assert band['normal_forms']=={2:1,3:1,4:2,5:5}[s]
 dimension=next(x for x in split['dimension_controls'] if x['profile']==[m,n,s])
 assert dimension['normalized_pairs']<=256 and dimension['normalized_triples']<=2048 and sum([m,n,s])<32
pre={'status':'PASS_EXACT_SPLIT_BRANCH_PRELAUNCH','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'mode':args.mode,'profiles':profiles,'split':ref(split_path),'builds':ref(build_path),
 'square_controls':ref(square_control),'actual_control':ref(args.actual_control) if args.actual_control else None,
 'reviews':reviews,'verified_bindings':list(verified.values()),
 'scope':'Proper-image branch uses no H3 or CP2-retraction omission. Equal-order branch is an actual original collage and may use those obstructions.'}
(OUT/'prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')
observations=[]
def run(prefix,tag,command):
 stdout=Path(str(prefix)+'.'+tag+'.stdout');stderr=Path(str(prefix)+'.'+tag+'.stderr');start=time.monotonic()
 with stdout.open('wb') as f,stderr.open('wb') as g:
  proc=subprocess.Popen([str(x) for x in command],cwd=ROOT,stdout=f,stderr=g)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   time.sleep(.1)
 observed={'command':[str(x) for x in command],'observed_exit_code':code,'seconds':time.monotonic()-start,
  'max_rss_kib':usage.ru_maxrss,'stdout':ref(stdout),'stderr':ref(stderr)}
 Path(str(prefix)+'.'+tag+'.exit.json').write_text(json.dumps(observed,indent=2)+'\n');observations.append(observed)
 print(json.dumps({'profile':prefix.name,'stage':tag,'observed_exit_code':code,'seconds':observed['seconds']}),flush=True)
 assert code==0,observed
 return read(stdout),observed

policy_controls=[]
if args.mode=='actual-control':
 for tag,p in [('actual_accepts_H3',BASE/'eight_positive_H3_square_controls.tsv.gz'),('actual_retains_frontier',BASE/'controls/eight_positive_squares.reason4.tsv.gz')]:
  z,obs=run(OUT/'policy',tag,[literal,p]);assert z['records']==8
  if tag=='actual_accepts_H3':assert z['positive_H3']==8 and z['unexcluded_records']==0
  else:assert z['positive_H3']==0 and z['unexcluded_records']==8
  policy_controls.append({'input':ref(p),'literal':z,'observed':obs})
pieces=[]
for m,n,s in profiles:
 prefix=OUT/f'm{m}_n{n}_s{s}';f=families[m];source=Path(f['sources']['path']);flags=Path(f['zero_flags']['path'])
 common=[m,n,s,source,BASE/'band_inputs',TARGET,prefix,flags]
 prod,pobs=run(prefix,'producer',[producer,*common]);assert prod['status']=='COMPLETE' and prod['profile']==[m,n,s]
 scope,sobs=run(prefix,'scope',[checker,*common]);assert scope['status']=='PASS'
 lit,lobs=run(prefix,'literal',[literal,str(prefix)+'.certificates.tsv.gz'])
 joined=Path(str(prefix)+'.stream_join_verified.json')
 _,jobs=run(prefix,'link',['python',linker,'--m',m,'--n',n,'--s',s,'--sources',source,
  '--right-actions',str(prefix)+'.right_actions.tsv.gz','--target-catalog',TARGET,
  '--left-actions',str(prefix)+'.left_actions.tsv.gz','--certificates',str(prefix)+'.certificates.tsv.gz','--out',joined])
 link=read(joined)
 for k in ('profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','proper_biset_retracts','square_zero','positive_H3','unexcluded','analytic_scope_gates'):
  assert prod[k]==scope[k],(k,prod[k],scope[k])
 assert prod['source_monoids']==f['source_classes'] and prod['all_target_monoids']==7 and prod['nonprojective_targets_including_P5']==1
 assert scope['analytically_omitted_left_records']==scope['analytically_omitted_left_scopes']==0
 assert prod['retained']==prod['square_zero']+prod['positive_H3']+prod['unexcluded']==lit['records']==link['retained_literal_categories_matched']
 assert prod['biset_state_orbits']==sum(prod[k] for k in ('proper_biset_retracts','wrong_H1','wrong_H2','retained'))
 assert prod['biset_state_orbits']==scope['full_left_stream_records']==link['action_orbits_read']
 assert prod['right_action_state_orbits']==link['right_action_orbits_read']
 assert prod['square_zero']==lit['square_zero'] and prod['positive_H3']==lit['positive_H3'] and prod['unexcluded']==lit['unexcluded_records']
 if proper:assert prod['analytic_scope_gates']=={} and prod['proper_biset_retracts']==prod['positive_H3']==0
 with Path(str(prefix)+'.potentials.tsv').open() as potential:assert sum(1 for _ in potential)==prod['unexcluded']
 pieces.append({'profile':[m,n,s],'source_family':f,'producer':prod,'scope':scope,'literal':lit,'stream_join':link,
  'executions':{'producer':pobs,'scope':sobs,'literal':lobs,'stream_join':jobs},
  'files':[ref(p) for p in sorted(OUT.glob(prefix.name+'.*')) if p.is_file()]})
for r in pre['verified_bindings']:assert ref(r['path'])==r
frontier=sum(p['producer']['unexcluded'] for p in pieces)
if args.mode=='actual-control':status='PASS_EQUAL_ORDER_ELEVEN_S4_COMPLETE_CONTROL'
elif proper:status='PASS_PROPER_IMAGE51_SQUARE_ONLY_FINITE_SCOPE' if not frontier else 'COMPLETE_PROPER_IMAGE51_WITH_SQUARE_FRONTIER'
else:status='PASS_EQUAL_ORDER_ELEVEN_S5_CP2_FINITE_SCOPE' if not frontier else 'COMPLETE_EQUAL_ORDER_ELEVEN_S5_WITH_FRONTIER'
result={'status':status,'utc':datetime.now(timezone.utc).isoformat(),'mode':args.mode,'program':ref(__file__),
 'profiles':profiles,'split':ref(split_path),'builds':ref(build_path),'prelaunch':ref(OUT/'prelaunch_verified.json'),
 'square_controls':ref(square_control),'policy_controls':policy_controls,'pieces':pieces,'observed_stages':observations,
 'unexcluded_records':frontier,'source_classes':51 if proper else 50,
 'scope':'The branch is complete only in its displayed finite scope. Every nonzero-square frontier is retained; no whole(11,3,5) exclusion follows until all image branches and other minimal-ideal shapes are joined.'}
p=OUT/'complete_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
