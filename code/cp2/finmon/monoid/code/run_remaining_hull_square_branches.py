#!/usr/bin/env python3
"""Reviewed unpruned proper14 / equal-order151 square scopes.

The actual branch preserves every frontier.  Any later positive-H3
partition is a separate check justified only for equal-order images.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,resource,subprocess,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hull_square11')
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['proper','actual']);ap.add_argument('--tag',required=True)
ap.add_argument('--builds',required=True,type=Path);ap.add_argument('--controls',required=True,type=Path)
ap.add_argument('--review',action='append',required=True,type=Path);args=ap.parse_args()
assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
OUT=BASE/(args.mode+'_'+args.tag);OUT.mkdir(exist_ok=False);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def resolve(p):
 p=Path(p);return p if p.is_absolute() else ROOT/p
def ref(p):
 p=resolve(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
verified={}
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=resolve(x['path']);k=str(p)
   if k not in verified:verified[k]=ref(p)
   assert verified[k]['sha256']==x['sha256'],k
   if 'bytes' in x:assert verified[k]['bytes']==x['bytes'],k
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
def read(p):return json.loads(resolve(p).read_text())
input_path=BASE/'inputs_verified.json';inputs=read(input_path);verify(inputs)
assert inputs['status']=='PASS_COMPLETE165_HULL_AND_SMALL_BAND_ACT_INPUTS'
families={f['order']:f for f in inputs['source_families']}
assert [(m,families[m]['source_classes']) for m in (9,10,11)]==[(9,1),(10,13),(11,151)]
seen=[]
for m,family in families.items():
 source=Path(family['sources']['path']).read_bytes().splitlines(keepends=True)
 assert len(source)==family['source_classes']==len(family['local_to_hull'])
 for i,(line,binding) in enumerate(zip(source,family['local_to_hull'])):
  assert binding['local_index']==i and hashlib.sha256(line).hexdigest()==binding['line_sha256']
  z=line.decode().rstrip('\n').split('\t');assert int(z[0])==i and int(z[1])==m and list(map(int,z[2:4]))==binding['shape']
  assert len(z[4])==m*m and all(0<=ord(c)-48<m for c in z[4]);seen.append(binding['hull_index'])
 assert Path(family['zero_flags']['path']).read_text()=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(len(source)))
assert sorted(seen)==list(range(165))
assert inputs['proper_image']['source_classes']==14 and inputs['equal_order']['source_classes']==151
assert inputs['proper_image']['profiles']==[[m,3,s] for m in (9,10) for s in range(2,6)]
assert inputs['equal_order']['profile']==[11,3,5]
deriv_path=BASE/'engine_derivations.json';deriv=read(deriv_path);verify(deriv)
assert deriv['input_manifest']==ref(input_path)
for d in deriv['derivatives']:
 text=Path(d['parent']['path']).read_text()
 for a,b in d['exact_replacements']:assert text.count(a)==1;text=text.replace(a,b)
 assert text==Path(d['successor']['path']).read_text()
build=read(args.builds);verify(build);assert build['status']=='PASS_REPRODUCIBLE_REMAINING_HULL_GUARD_BUILDS'
assert build['inputs']==ref(input_path) and build['derivations']==ref(deriv_path)
assert len(build['builds'])==4 and all(x['exit_code']==0 for x in build['builds'])
for pair in build['binaries'].values():assert len(pair)==2 and pair[0]['sha256']==pair[1]['sha256']
producer=Path(build['binaries']['remaining_hull_square_bisets.cpp'][0]['path'])
checker=Path(build['binaries']['remaining_hull_square_scope_check.cpp'][0]['path'])
literal=Path(build['unchanged_literal_binaries'][0]['path']);linker=Path(build['linker']['path'])
control=read(args.controls);verify(control)
assert control['status']=='PASS_REMAINING_HULL_LEGACY_REPLAY_AND_COMPLETE_TWO_STATE_CONTROLS'
assert control['builds']==ref(args.builds) and control['inputs']==ref(input_path) and control['derivations']==ref(deriv_path)
assert len(control['exact_legacy_streams'])==5 and control['legacy_control']['profile']==[11,3,4]
assert [p['profile'] for p in control['new_small_complete_controls']]==[[m,3,2] for m in (9,10,11)]
assert len(control['observed_stages'])==18 and sum(r['observed_exit_code']==0 for r in control['observed_stages'])==16
assert all(p['independent_two_state_oracle']['status']=='PASS_EXHAUSTIVE_TWO_STATE_MAP_ORACLE' for p in control['new_small_complete_controls'])
assert len(control['negative_controls'])==2 and all(p['execution']['observed_exit_code']!=0 for p in control['negative_controls'])
proofs=[ROOT/'monoid'/name for name in ['sections_remaining_faithful_hulls11_v2.tex','sections_remaining_hull_band_acts.tex','sections_band_quotient_integral_low_degree.tex','sections_faithful_hull_fixed_states.tex']]
required=[Path(__file__),input_path,deriv_path,resolve(args.builds),resolve(args.controls),*proofs]
reviewed={};reviews=[]
def collect(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:reviewed[str(resolve(x['path']))]=x['sha256']
  for v in x.values():collect(v)
 elif isinstance(x,list):
  for v in x:collect(v)
assert any(resolve(p).is_relative_to(ROOT/'outputs') for p in args.review)
for p in args.review:
 data=read(p);assert data['status'].startswith('PASS');verify(data);collect(data);reviews.append(ref(p))
for p in required:assert reviewed.get(str(p))==ref(p)['sha256'],('exact root reviewed binding missing',str(p))
profiles=inputs['proper_image']['profiles'] if args.mode=='proper' else [[11,3,5]]
for m,n,s in profiles:
 cap=next(x for x in build['capacities'] if x['profile']==[m,n,s]);assert cap['normalized_pairs']<=256 and cap['normalized_triples']<=2048
TARGET=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv';assert ref(TARGET)['sha256']=='b8ee5873bb4f54b1de3c4ae3397f829c64814e4dc5a4c1491c345b54acfd5071'
pre={'status':'PASS_EXACT_REMAINING_HULL_BRANCH_PRELAUNCH','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'mode':args.mode,'profiles':profiles,'inputs':ref(input_path),'builds':ref(args.builds),'controls':ref(args.controls),
 'derivations':ref(deriv_path),'proofs':[ref(p) for p in proofs],'reviews':reviews,'verified_bindings':list(verified.values()),
 'scope':'Unpruned square scopes only. Every reason4 is preserved; proper-image targets never use a higher-homology or CP2-retract omission.'}
(OUT/'prelaunch_verified.json').write_text(json.dumps(pre,indent=2)+'\n')
observations=[]
def run(prefix,stage,command):
 stdout=Path(str(prefix)+'.'+stage+'.stdout');stderr=Path(str(prefix)+'.'+stage+'.stderr');started=time.monotonic()
 with stdout.open('wb') as f,stderr.open('wb') as g:
  proc=subprocess.Popen([str(v) for v in command],cwd=ROOT,stdout=f,stderr=g)
  while True:
   done,status,usage=os.wait4(proc.pid,os.WNOHANG)
   if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
   time.sleep(.1)
 obs={'command':[str(v) for v in command],'observed_exit_code':code,'seconds':time.monotonic()-started,'max_rss_kib':usage.ru_maxrss,'stdout':ref(stdout),'stderr':ref(stderr)}
 Path(str(prefix)+'.'+stage+'.exit.json').write_text(json.dumps(obs,indent=2)+'\n');observations.append(obs)
 print(json.dumps({'profile':prefix.name,'stage':stage,'observed_exit_code':code,'seconds':obs['seconds']}),flush=True)
 assert code==0,obs;return read(stdout),obs
pieces=[]
for m,n,s in profiles:
 prefix=OUT/f'm{m}_n{n}_s{s}';family=families[m];source=Path(family['sources']['path']);flags=Path(family['zero_flags']['path'])
 common=[m,n,s,source,BASE/'band_inputs',TARGET,prefix,flags]
 p,po=run(prefix,'producer',[producer,*common]);c,co=run(prefix,'scope',[checker,*common]);l,lo=run(prefix,'literal',[literal,str(prefix)+'.certificates.tsv.gz'])
 linked=Path(str(prefix)+'.stream_join_verified.json')
 _,jo=run(prefix,'link',['python',linker,'--m',m,'--n',n,'--s',s,'--sources',source,'--right-actions',str(prefix)+'.right_actions.tsv.gz','--target-catalog',TARGET,'--left-actions',str(prefix)+'.left_actions.tsv.gz','--certificates',str(prefix)+'.certificates.tsv.gz','--out',linked])
 j=read(linked)
 for k in ('profile','raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','unexcluded','proper_biset_retracts','analytic_scope_gates'):assert p[k]==c[k],k
 assert p['status']=='COMPLETE' and c['status']==l['status']==j['status']=='PASS'
 assert p['source_monoids']==family['source_classes'] and p['all_target_monoids']==7 and p['nonprojective_targets_including_P5']==1
 assert p['analytic_scope_gates']=={} and p['proper_biset_retracts']==p['positive_H3']==0
 assert c['analytically_omitted_left_records']==c['analytically_omitted_left_scopes']==0
 assert p['biset_state_orbits']==sum(p[k] for k in ('wrong_H1','wrong_H2','retained'))==j['action_orbits_read']==c['full_left_stream_records']
 assert p['retained']==l['records']==j['retained_literal_categories_matched']==p['square_zero']+p['unexcluded']
 assert p['square_zero']==l['square_zero'] and p['unexcluded']==l['unexcluded_records']
 assert p['right_action_state_orbits']==j['right_action_orbits_read']
 with Path(str(prefix)+'.potentials.tsv').open() as f:assert sum(1 for _ in f)==p['unexcluded']
 pieces.append({'profile':[m,n,s],'source_family':family,'producer':p,'scope':c,'literal':l,'stream_join':j,
  'executions':{'producer':po,'scope':co,'literal':lo,'stream_join':jo},'files':[ref(q) for q in sorted(OUT.glob(prefix.name+'.*')) if q.is_file()]})
for r in pre['verified_bindings']:assert ref(r['path'])==r
result={'status':'COMPLETE_PROPER14_REMAINING_HULL_SQUARE_SCOPE' if args.mode=='proper' else 'COMPLETE_EQUAL_ORDER151_UNPRUNED_S5_SQUARE_SCOPE',
 'utc':datetime.now(timezone.utc).isoformat(),'mode':args.mode,'program':ref(__file__),'profiles':profiles,
 'inputs':ref(input_path),'builds':ref(args.builds),'controls':ref(args.controls),'prelaunch':ref(OUT/'prelaunch_verified.json'),
 'source_classes':14 if args.mode=='proper' else 151,'pieces':pieces,'observed_stages':observations,
 'unexcluded_records':sum(p['producer']['unexcluded'] for p in pieces),
 'scope':'Full square-only branch scope, with every frontier retained. Actual H3 adaptation needs a separate independent check. No whole(11,3,5) or global19 exclusion is inferred here.'}
out=OUT/'complete_verified.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)),flush=True)
