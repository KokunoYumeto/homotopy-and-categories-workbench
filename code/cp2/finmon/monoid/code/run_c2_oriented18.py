#!/usr/bin/env python3
"""Observed builds, four exact old controls, then every required C2-source18 piece."""
from pathlib import Path
import concurrent.futures,gzip,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2')
assert not (OUT/'bisets_run_prelaunch.json').exists(),'Preserve an earlier run; do not overwrite its outputs.'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
acts_path=OUT/'full_source_acts_independent_verified.json';acts=read(acts_path)
assert acts['status']=='PASS_ALL34_C2_FULL_SOURCE_RIGHT_ACT_INPUTS'
families={(x['order'],x['source_index'],x['states']):x for x in acts['families']}
assert len(families)==34
for x in families.values():
 assert sha(Path(x['receipt']['path']))==x['receipt']['sha256']
 for name in ['source_word','ideal_input','right_input','records']:
  d=x['producer_family'][name];assert sha(Path(d['path']))==d['sha256']
initial=read(OUT/'inputs_complete_verified.json')
deriv_path=OUT/'engine_source_derivations.json';deriv=read(deriv_path)
for d in deriv['derivations']:
 text=Path(d['old_path']).read_text();assert hashlib.sha256(text.encode()).hexdigest()==d['old_sha256']
 for z in d['changes']:
  assert text.count(z['old'])==z['occurrences'];text=text.replace(z['old'],z['new'])
 assert text==Path(d['new_path']).read_text() and hashlib.sha256(text.encode()).hexdigest()==d['new_sha256']
upstream_path=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/input_build_bindings_verified.json')
upstream=read(upstream_path);verified={x['path']:x['sha256'] for x in upstream['inputs']}
targets={n:ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv' for n in [3,4,5]}
for p in targets.values():assert sha(p)==verified[str(p)]
literal=Path('/tmp/check_literal_bisets18_wide')
assert any(x['binary']['path']==str(literal) and x['binary']['sha256']==sha(literal) for x in upstream['builds'])
buildroot=OUT/'engine_builds';buildroot.mkdir(exist_ok=True);builds=[]
for name in ['c2_oriented18_bisets','c2_oriented18_scope_check']:
 source=ROOT/'monoid/code'/(name+'.cpp');binary=buildroot/name;live=Path('/tmp')/name
 command=['c++','-std=c++17','-O2',str(source.relative_to(ROOT.parent)),'-lz','-o',str(binary)]
 before=info(source);z=subprocess.run(command,cwd=ROOT.parent,capture_output=True,text=True)
 assert z.returncode==0,(command,z.stderr);assert info(source)==before and sha(binary)==sha(live)
 builds.append({'command':command,'observed_exit_code':z.returncode,'source':before,
  'independent_binary':info(binary),'live_binary':info(live)})
source_paths=[ROOT/'monoid/code'/x for x in ['c2_oriented18_inputs.py','c2_full_source_acts.py',
 'check_c2_full_source_acts.py','prepare_c2_oriented18_engines.py','c2_oriented18_bisets.cpp',
 'c2_oriented18_scope_check.cpp','join_c2_oriented18_streams.py','run_c2_oriented18.py',
 'check_literal_bisets18_wide.cpp']]+[ROOT/'converse/scope18/cup18_producer.hpp']
frozen=[info(p) for p in source_paths]+[info(acts_path),info(deriv_path),info(upstream_path),
 info(OUT/'inputs_complete_verified.json')]+[info(p) for p in targets.values()]
prelaunch={'status':'PASS_COMPLETE_C2_INPUT_BINDINGS_AND_OBSERVED_REPRODUCIBLE_BUILDS',
 'frozen_dependencies':frozen,'builds':builds,'literal_binary':info(literal),
 'required_eighteen_pieces':34,'separate_seventeen_controls':4}
(OUT/'bisets_run_prelaunch.json').write_text(json.dumps(prelaunch,indent=2)+'\n')

def execute(command,out,err):
 assert not out.exists()
 start=time.monotonic()
 with out.open('w') as f,err.open('w') as g:z=subprocess.run(command,cwd=ROOT,stdout=f,stderr=g)
 Path(str(out)+'.exit.json').write_text(json.dumps({'command':command,'observed_exit_code':z.returncode,
  'seconds':time.monotonic()-start},indent=2)+'\n')
 assert z.returncode==0,(command,z.returncode)
 return read(out)

def job(spec):
 m,sid,n,s,control=spec;start=time.monotonic();family=families[m,sid,s]['producer_family']
 source=Path(family['source_word']['path']);right=Path(family['right_input']['path']);target=targets[n]
 stem=OUT/(('control_' if control else '')+f'm{m}_i{sid}_n{n}_s{s}');path=lambda suf:Path(str(stem)+suf)
 assert not any(OUT.glob(stem.name+'.*'))
 for d in [family['source_word'],family['right_input']]:assert sha(Path(d['path']))==d['sha256']
 args=[str(s),str(n),str(right),str(target),str(source)]
 commands={'producer':['/tmp/c2_oriented18_bisets']+args+[str(stem)],
  'scope':['/tmp/c2_oriented18_scope_check']+args+[str(path('.actions.tsv.gz'))],
  'literal':[str(literal),str(path('.certificates.tsv.gz'))],
  'stream_join':['python',str(ROOT/'monoid/code/join_c2_oriented18_streams.py'),
   '--source-word',str(source),'--right-input',str(right),'--target-catalog',str(target),
   '--states',str(s),'--target-order',str(n),'--prefix',str(stem)]}
 prod=execute(commands['producer'],path('.producer.json'),path('.producer.stderr'))
 assert prod['status']=='COMPLETE'
 print(json.dumps({'profile':[m,n,s],'source_index':sid,'stage':'producer','orbits':prod['state_orbits'],'unexcluded':prod['unexcluded']}),flush=True)
 if prod['unexcluded']:
  path('.potential_status.json').write_text(json.dumps({'status':'POTENTIAL_REQUIRES_INDEPENDENT_CHECK','producer':prod},indent=2)+'\n')
  raise RuntimeError(('Potential18-arrow C2-source witness',spec))
 def check(name):
  out=path('.'+name+'_verified.json') if name!='stream_join' else path('.stream_join.stdout.json')
  z=execute(commands[name],out,path('.'+name+'.stderr'))
  if name=='stream_join':z=read(path('.stream_join_verified.json'))
  assert z['status']=='PASS';return name,z
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:checks=dict(pool.map(check,['scope','literal','stream_join']))
 scope,lit,link=(checks[k] for k in ['scope','literal','stream_join'])
 for k in ['profile','raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:assert prod[k]==scope[k],k
 assert prod['right_normal_forms']==family['state_isomorphism_classes']
 assert not prod['analytic_scope_gates']
 assert prod['retained']==lit['records']==link['retained_literal_categories_matched']
 assert prod['state_orbits']==link['action_orbits_read']
 assert prod['square_zero']==scope['retained_zero_square']==lit['square_zero']
 assert prod['positive_H3']==scope['retained_positive_H3']==lit['positive_H3']
 assert lit['unexcluded_records']==0
 old_control=None
 if control:
  old=Path(f'/tmp/FINMON_CP2_positive_nine/c2_rees_{sid}_n{n}_s{s}')
  oldprod=read(Path(str(old)+'.out'))
  for k in ['raw_actions','state_orbits','retained','square_zero','positive_H3','wrong_H1','wrong_H2']:assert oldprod[k]==prod[k],k
  assert read(Path(str(old)+'.literal_verified.json'))==lit
  with gzip.open(Path(str(old)+'.certificates.tsv.gz'),'rb') as f,gzip.open(path('.certificates.tsv.gz'),'rb') as g:
   while True:
    a=f.read(1<<20);b=g.read(1<<20);assert a==b
    if not a:break
  ideal_receipt=next(x for x in initial['families'] if x['sandwich_bit']==sid and x['states']==s)
  remap=dict(ideal_receipt['old_subset_control']['old_to_new_indices'])
  with gzip.open(Path(str(old)+'.actions.tsv.gz'),'rt') as f,gzip.open(path('.actions.tsv.gz'),'rt') as g:
   assert next(f)==next(g)
   for line in f:
    z=line.rstrip('\n').split('\t');z[0]=str(remap[int(z[0])]);assert '\t'.join(z)+'\n'==next(g)
   assert next(g,None) is None
  old_control={'status':'PASS_EXACT_OLD_COUNTS_CERTIFICATE_BYTES_AND_REINDEXED_ACTION_STREAM',
   'old_producer':info(Path(str(old)+'.out')),'old_actions':info(Path(str(old)+'.actions.tsv.gz')),
   'old_certificates':info(Path(str(old)+'.certificates.tsv.gz')),'old_to_new_right_indices':sorted(remap.items())}
 for d in frozen:assert sha(Path(d['path']))==d['sha256'],d['path']
 receipt={'status':'PASS_COMPLETE_C2_SOURCE_BISET_PIECE','profile':[m,n,s],'source_index':sid,
  'source_isomorphism_class':family,'producer':prod,'independent_checks':checks,
  'exact_old_control':old_control,'prelaunch_binding':info(OUT/'bisets_run_prelaunch.json'),
  'commands':commands,'files':[info(p) for p in sorted(OUT.glob(stem.name+'.*')) if p.is_file()],
  'seconds':time.monotonic()-start,'scope_note':'Only this explicit source isomorphism class and the jointly oriented no-fixed right-act piece. Combine all2/14 sources with the separate band-source profile and the full22-profile join.'}
 path('.complete_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps({'profile':[m,n,s],'source_index':sid,'status':receipt['status'],'seconds':receipt['seconds']}),flush=True)
 return info(path('.complete_verified.json'))

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 controls=list(pool.map(job,[(9,i,n,s,True) for i in [0,1] for n,s in [(3,5),(4,4)]]))
(OUT/'four_controls_complete_verified.json').write_text(json.dumps({'status':'PASS_ALL_FOUR_EXACT_OLD_C2_CONTROLS','controls':controls,'prelaunch':info(OUT/'bisets_run_prelaunch.json')},indent=2)+'\n')
specs=[(9,i,n,s,False) for i in [0,1] for n,s in [(3,6),(4,5),(5,4)]]
specs += [(10,i,n,s,False) for i in range(14) for n,s in [(3,5),(4,4)]]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:pieces=list(pool.map(job,specs))
result={'status':'PASS_ALL34_REQUIRED_EIGHTEEN_C2_SOURCE_PIECES','pieces':pieces,
 'control_receipt':info(OUT/'four_controls_complete_verified.json'),'prelaunch':info(OUT/'bisets_run_prelaunch.json'),
 'scope_note':'Complete nontrivial-minimal-group source pieces only. The five corresponding rectangular-band profiles remain separate obligations.'}
(OUT/'bisets_all_complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'pieces':len(pieces)}),flush=True)
