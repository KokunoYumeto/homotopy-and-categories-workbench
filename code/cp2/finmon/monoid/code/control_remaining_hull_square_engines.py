#!/usr/bin/env python3
"""Exact old S4 replay, fresh all-source S2 controls, and literal S2 oracle."""
from pathlib import Path
from datetime import datetime,timezone
from itertools import product,permutations
import argparse,collections,gzip,hashlib,json,resource,subprocess,time
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hull_square11')
OLD=BASE.parent/'faithful_hull_square11'
ap=argparse.ArgumentParser();ap.add_argument('--builds',required=True,type=Path);ap.add_argument('--tag',required=True);args=ap.parse_args()
assert args.tag and all(c.isalnum() or c in '_-' for c in args.tag)
OUT=BASE/('controls_'+args.tag);OUT.mkdir(exist_ok=False);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
bound={}
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);p=p if p.is_absolute() else ROOT/p;k=str(p)
   if k not in bound:bound[k]=ref(p)
   assert bound[k]['sha256']==x['sha256'],k
   if 'bytes' in x:assert bound[k]['bytes']==x['bytes'],k
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
def read(p):return json.loads(Path(p).read_text())
build=read(args.builds);verify(build);assert build['status']=='PASS_REPRODUCIBLE_REMAINING_HULL_GUARD_BUILDS'
assert len(build['builds'])==4 and all(b['exit_code']==0 for b in build['builds'])
for pair in build['binaries'].values():assert len(pair)==2 and pair[0]['sha256']==pair[1]['sha256']
producer=Path(build['binaries']['remaining_hull_square_bisets.cpp'][0]['path'])
checker=Path(build['binaries']['remaining_hull_square_scope_check.cpp'][0]['path'])
literal=Path(build['unchanged_literal_binaries'][0]['path']);linker=Path(build['linker']['path'])
inputs=read(BASE/'inputs_verified.json');verify(inputs);assert build['inputs']==ref(BASE/'inputs_verified.json')
assert [(f['order'],f['source_classes']) for f in inputs['source_families']]==[(9,1),(10,13),(11,151)]
old_path=OLD/'split_branches/actual-control_unpruned_fresh_s4_control/complete_verified.json'
old=read(old_path);verify(old);assert ref(old_path)['sha256']=='ac0c60fd37780bb15dc529178c1dfe7e47bedf1c83e11a74a785f02b25ecbfe3'
old_piece=old['pieces'][0];assert old_piece['profile']==[11,3,4]
TARGET=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv';assert ref(TARGET)['sha256']=='b8ee5873bb4f54b1de3c4ae3397f829c64814e4dc5a4c1491c345b54acfd5071'
stages=[]
def run(tag,command,success=True):
 stdout=OUT/(tag+'.stdout');stderr=OUT/(tag+'.stderr');start=time.monotonic()
 with stdout.open('wb') as f,stderr.open('wb') as g:proc=subprocess.run([str(v) for v in command],cwd=ROOT,stdout=f,stderr=g)
 obs={'command':[str(v) for v in command],'observed_exit_code':proc.returncode,'seconds':time.monotonic()-start,'stdout':ref(stdout),'stderr':ref(stderr)}
 (OUT/(tag+'.observed.json')).write_text(json.dumps(obs,indent=2)+'\n');stages.append(obs)
 print(json.dumps({'stage':tag,'exit_code':proc.returncode,'seconds':obs['seconds']}),flush=True)
 assert (proc.returncode==0)==success,obs
 return (read(stdout) if success else None),obs
def profile(m,s,data,tag):
 prefix=OUT/tag;source=data/f'sources_{m}.tsv';flags=data/f'proof_flags_{m}.tsv'
 common=[m,3,s,source,data/'band_inputs',TARGET,prefix,flags]
 p,po=run(tag+'_producer',[producer,*common]);c,co=run(tag+'_scope',[checker,*common])
 l,lo=run(tag+'_literal',[literal,str(prefix)+'.certificates.tsv.gz'])
 linked=Path(str(prefix)+'.stream_join_verified.json')
 _,jo=run(tag+'_link',['python',linker,'--m',m,'--n',3,'--s',s,'--sources',source,'--right-actions',str(prefix)+'.right_actions.tsv.gz',
    '--target-catalog',TARGET,'--left-actions',str(prefix)+'.left_actions.tsv.gz','--certificates',str(prefix)+'.certificates.tsv.gz','--out',linked])
 j=read(linked)
 for k in ('raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','unexcluded','proper_biset_retracts','analytic_scope_gates'):assert p[k]==c[k],k
 assert p['analytic_scope_gates']=={} and p['proper_biset_retracts']==p['positive_H3']==0
 assert c['analytically_omitted_left_records']==c['analytically_omitted_left_scopes']==0
 assert p['retained']==l['records']==j['retained_literal_categories_matched']==p['square_zero']+p['unexcluded']
 assert l['square_zero']==p['square_zero'] and l['unexcluded_records']==p['unexcluded']
 assert j['right_action_orbits_read']==p['right_action_state_orbits'] and j['action_orbits_read']==p['biset_state_orbits']
 return {'profile':[m,3,s],'producer':p,'scope':c,'literal':l,'stream_join':j,'executions':{'producer':po,'scope':co,'literal':lo,'stream_join':jo},
         'files':[ref(p) for p in sorted(OUT.glob(tag+'.*')) if p.is_file()]},prefix

legacy,legacy_prefix=profile(11,4,OLD,'legacy_m11_s4')
for field in ('producer','scope','literal'):
 clean=lambda d:{k:v for k,v in d.items() if k not in ('seconds','scope_mode')}
 assert clean(legacy[field])==clean(old_piece[field]),field
for k,v in old_piece['stream_join'].items():
 if k not in ('inputs','seconds'):assert legacy['stream_join'][k]==v,k
old_prefix=Path(old_piece['executions']['producer']['command'][-2]);exact_streams=[]
for suffix in ('.right_actions.tsv.gz','.left_actions.tsv.gz','.right_scopes.tsv.gz','.left_scopes.tsv.gz','.certificates.tsv.gz'):
 a=Path(str(old_prefix)+suffix);b=Path(str(legacy_prefix)+suffix);digest=hashlib.sha256();lines=0
 with gzip.open(a,'rb') as f,gzip.open(b,'rb') as g:
  for x in f:assert next(g,None)==x;digest.update(x);lines+=1
  assert next(g,None) is None
 exact_streams.append({'old':ref(a),'new':ref(b),'decompressed_sha256':digest.hexdigest(),'lines_including_header':lines})
for stage in ('producer','scope'):
 assert Path(legacy['executions'][stage]['stderr']['path']).read_bytes()==Path(old_piece['executions'][stage]['stderr']['path']).read_bytes()
assert Path(str(legacy_prefix)+'.potentials.tsv').read_bytes()==Path(str(old_prefix)+'.potentials.tsv').read_bytes()

def read_rows(path):
 with gzip.open(path,'rt') as f:
  names=next(f).rstrip('\n').split('\t')
  for line in f:yield dict(zip(names,line.rstrip('\n').split('\t')))
def two_state_oracle(piece,prefix,m):
 funcs=list(product(range(2),repeat=2));one=(0,1);perms=list(permutations(range(2)))
 def mul(f,g):return tuple(f[g[x]] for x in range(2))
 def code(f):return f[0]+2*f[1]
 def rename(f,p):
  z=[0]*2
  for x in range(2):z[p[x]]=p[f[x]]
  return tuple(z)
 def canonical(maps):return min(tuple(code(rename(f,p)) for f in maps) for p in perms)
 band_sets={};band_inputs={};band_equations=0
 for r,c in [(4,2),(3,3)]:
  idempotents=[f for f in funcs if mul(f,f)==f];full=set()
  for maps in product(idempotents,repeat=r*c):
   if any(all(f[x]==x for f in maps) for x in range(2)):continue
   if not all(mul(maps[c*k+l],maps[c*i+j])==maps[c*i+l] for i in range(r) for j in range(c) for k in range(r) for l in range(c)):continue
   full.add(canonical(maps))
  rows=[]
  for line in (BASE/'band_inputs'/f'band_r{r}_c{c}_s2.tsv').read_text().splitlines():
   v=list(map(int,line.split()));maps=[tuple(v[3+2*a:5+2*a]) for a in range(r*c)];rows.append((v[0],maps))
  assert len(rows)==len(full) and {canonical(x[1]) for x in rows}==full
  band_sets[f'{r}x{c}']=len(full);band_inputs[r,c]=rows
 rights=list(read_rows(str(prefix)+'.right_actions.tsv.gz'));lefts=list(read_rows(str(prefix)+'.left_actions.tsv.gz'))
 rights_by_key={};left_by_id=collections.defaultdict(dict)
 for row in rights:
  key=(int(row['source_index']),int(row['band_index']),tuple(map(int,row['maps_codes'].split(','))))
  assert key not in rights_by_key;rights_by_key[key]=row
 for row in lefts:
  rid=int(row['right_index']);key=tuple(map(int,row['maps_codes'].split(',')))
  assert key not in left_by_id[rid];left_by_id[rid][key]=row
 targets=[]
 for index,line in enumerate(TARGET.read_text().splitlines()[1:]):
  word=line.split()[0];T=[[ord(word[3*a+b])-48 for b in range(3)] for a in range(3)]
  if all(T[a][b]==b for a in (1,2) for b in (1,2)):targets.append((index,T))
 assert len(targets)==1;tid,NT=targets[0];nright=nleft=raw_right=raw_left=0
 for line in (BASE/f'sources_{m}.tsv').read_text().splitlines():
  z=line.split('\t');sid=int(z[0]);r,c=map(int,z[2:4]);T=[[ord(z[4][m*a+b])-48 for b in range(m)] for a in range(m)]
  K=[ord(x)-48 for x in z[5]];extra=[a for a in range(1,m) if a not in K]
  for bid,B in band_inputs[r,c]:
   band_aut=[p for p in perms if all(rename(f,p)==f for f in B)]
   for values in product(funcs,repeat=len(extra)):
    R=[None]*m;R[0]=one
    for a,f in zip(K,B):R[a]=f
    for a,f in zip(extra,values):R[a]=f
    if not all(mul(R[b],R[a])==R[T[a][b]] for a in range(m) for b in range(m)):continue
    raw_right+=1;key=tuple(code(f) for f in R);images=[tuple(code(rename(f,p)) for f in R) for p in band_aut]
    if key!=min(images):continue
    row=rights_by_key.pop((sid,bid,key));rid=int(row['right_index']);autos=[p for p in band_aut if all(rename(f,p)==f for f in R)]
    assert row['gate']=='enumerate' and int(row['band_aut'])==len(band_aut) and int(row['right_aut'])==len(autos)
    assert int(row['orbit_weight'])==len(band_aut)//len(autos);nright+=1
    ends=[f for f in funcs if all(mul(f,g)==mul(g,f) for g in R)]
    for f,g in product(ends,repeat=2):
     L=[one,f,g]
     if not all(mul(L[a],L[b])==L[NT[a][b]] for a in range(3) for b in range(3)):continue
     raw_left+=1;lkey=(code(f),code(g));images=[tuple(code(rename(h,p)) for h in (f,g)) for p in autos]
     if lkey!=min(images):continue
     lrow=left_by_id[rid].pop(lkey);assert int(lrow['target_index'])==tid and int(lrow['stabilizer'])==images.count(lkey)
     assert int(lrow['reason']) in (0,1,2,4);nleft+=1
 assert not rights_by_key and all(not d for d in left_by_id.values())
 assert nright==piece['producer']['right_action_state_orbits'] and nleft==piece['producer']['biset_state_orbits']
 assert raw_right==piece['producer']['raw_right_actions_over_band_forms'] and raw_left==piece['producer']['raw_left_actions']
 return {'status':'PASS_EXHAUSTIVE_TWO_STATE_MAP_ORACLE','profile':[m,3,2],'band_forms_by_shape':band_sets,
         'right_orbits':nright,'biset_orbits':nleft,'raw_right':raw_right,'raw_left':raw_left}

fresh=[]
for m in (9,10,11):
 piece,prefix=profile(m,2,BASE,f'new_m{m}_s2');piece['independent_two_state_oracle']=two_state_oracle(piece,prefix,m);fresh.append(piece)
negative=[]
bad=OUT/'wrong_source_count.tsv';rows=(BASE/'sources_11.tsv').read_text().splitlines(keepends=True);bad.write_text(''.join(rows[:-1]))
_,obs=run('reject_wrong_source_count',[producer,11,3,2,bad,BASE/'band_inputs',TARGET,OUT/'negative_count',BASE/'proof_flags_11.tsv'],False);negative.append({'input':ref(bad),'execution':obs})
bad=OUT/'nonzero_flag.tsv';bad.write_text('source_index\tproof_mask\n0\t1\n')
_,obs=run('reject_nonzero_flag',[producer,9,3,2,BASE/'sources_9.tsv',BASE/'band_inputs',TARGET,OUT/'negative_flag',bad],False);negative.append({'input':ref(bad),'execution':obs})
result={'status':'PASS_REMAINING_HULL_LEGACY_REPLAY_AND_COMPLETE_TWO_STATE_CONTROLS','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'builds':ref(args.builds),'inputs':ref(BASE/'inputs_verified.json'),'derivations':ref(BASE/'engine_derivations.json'),
 'old_closed_control':ref(old_path),'legacy_control':legacy,'exact_legacy_streams':exact_streams,
 'new_small_complete_controls':fresh,'negative_controls':negative,'observed_stages':stages,'verified_files':list(bound.values()),
 'scope':'Controls only. Old fullM11S4 arrays/counts/DFS/streams agree, and all165 source maps on2states are checked independently. Proper images on3..5 and equal-order151 onactual5 remain unexecuted.'}
p=OUT/'complete_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
