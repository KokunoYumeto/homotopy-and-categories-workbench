#!/usr/bin/env python3
"""Closed small controls, eight required positive-square controls and failures.

This does not run the complete101-hull, five-state frontier.  Pure-band
controls get an additional independent brute-force transformation census.
"""
from pathlib import Path
from datetime import datetime, timezone
import gzip,hashlib,itertools,json,resource,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
OUT=BASE/'controls';OUT.mkdir(exist_ok=False)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def check_ref(r):assert ref(r['path'])==r,r['path']
build=json.loads((BASE/'builds_verified.json').read_text());assert build['status']=='PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS'
for row in build['builds']:
 assert row['exit_code']==0
 for key in ('source','binary','stdout','stderr'):check_ref(row[key])
for key in ('program','derivations','inputs','header','linker'):check_ref(build[key])
inputs=json.loads((BASE/'inputs_verified.json').read_text())
for row in inputs['source_families']:
 check_ref(row['sources']);check_ref(row['zero_flags'])
for row in inputs['band_families']:check_ref(row['input'])
check_ref(inputs['positive_controls']['input']);check_ref(inputs['old_full_certificate_stream'])
TARGET=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
assert ref(TARGET)['sha256']=='b8ee5873bb4f54b1de3c4ae3397f829c64814e4dc5a4c1491c345b54acfd5071'
def binary(name):return build['binaries'][name][0]['path']
stages=[]
def run(tag,command,success=True):
 out=OUT/(tag+'.stdout');err=OUT/(tag+'.stderr');before=time.monotonic()
 with out.open('wb') as f,err.open('wb') as g:p=subprocess.run([str(x) for x in command],stdout=f,stderr=g)
 r={'tag':tag,'command':[str(x) for x in command],'exit_code':p.returncode,'seconds':time.monotonic()-before,'stdout':ref(out),'stderr':ref(err)}
 (OUT/(tag+'.observed.json')).write_text(json.dumps(r,indent=2)+'\n');stages.append(r)
 print(json.dumps({k:r[k] for k in ('tag','exit_code','seconds')}),flush=True)
 assert (p.returncode==0)==success,r
 return json.loads(out.read_text()) if success else r
header='source\ttarget\tcomposition\treason\talpha\tprimitive\n'
positive=Path(inputs['positive_controls']['input']['path'])
positive_new=OUT/'eight_positive_squares.reason4.tsv.gz'
positive_result=run('eight_positive_replay',[binary('replay_hull_square_controls.cpp'),positive,4,positive_new])
assert positive_result['records']==positive_result['positive_H3']==8 and positive_result['new_reason']==4
positive_literal=run('eight_positive_literal',[binary('check_literal_hull_squares.cpp'),positive_new])
assert positive_literal['records']==positive_literal['unexcluded_records']==8 and positive_literal['positive_H3']==0

zero_input=OUT/'sixteen_old_square_primitives.tsv.gz';zero_selection=[]
with gzip.open(inputs['old_full_certificate_stream']['path'],'rt') as f,gzip.open(zero_input,'wt') as g:
 assert next(f)==header;g.write(header)
 for i,line in enumerate(f):
  if line.split('\t')[3]=='2':
   g.write(line);zero_selection.append({'old_record_index':i,'sha256':hashlib.sha256(line.encode()).hexdigest()})
   if len(zero_selection)==16:break
assert len(zero_selection)==16
zero_new=OUT/'sixteen_zero_squares.replayed.tsv.gz'
zero_result=run('sixteen_zero_replay',[binary('replay_hull_square_controls.cpp'),zero_input,2,zero_new])
assert zero_result['records']==16 and zero_result['new_reason']==2
zero_literal=run('sixteen_zero_literal',[binary('check_literal_hull_squares.cpp'),zero_new])
assert zero_literal['records']==zero_literal['square_zero']==16 and zero_literal['unexcluded_records']==0
with gzip.open(positive_new,'rt') as f:assert next(f)==header;positive_line=next(f).rstrip('\n').split('\t')
with gzip.open(zero_new,'rt') as f:assert next(f)==header;zero_line=next(f).rstrip('\n').split('\t')
negative_records={}
x=positive_line.copy();x[3]='3';negative_records['forbidden_H3_reason']=x
x=positive_line.copy();x[3]='2';x[5]='0x0';negative_records['false_square_primitive']=x
x=positive_line.copy();x[4]='0x0';negative_records['boundary_generator']=x
x=zero_line.copy();x[3]='4';x[5]='-';negative_records['false_nonzero_square']=x
negative=[]
for name,row in negative_records.items():
 path=OUT/(name+'.tsv.gz')
 with gzip.open(path,'wt') as f:f.write(header+'\t'.join(row)+'\n')
 stage=run(name,[binary('check_literal_hull_squares.cpp'),path],False)
 negative.append({'name':name,'input':ref(path),'observed':stage})

def parse_gz(path):
 with gzip.open(path,'rt') as f:
  keys=next(f).rstrip('\n').split('\t')
  return [dict(zip(keys,line.rstrip('\n').split('\t'))) for line in f]
def pure_band_oracle(prefix,s):
 # Independently iterate every literal state map, not the C++ closure/domain algorithms.
 funcs=list(itertools.product(range(s),repeat=s));one=tuple(range(s))
 def code(v):return sum(x*s**i for i,x in enumerate(v))
 def decode(z):return tuple((z//s**i)%s for i in range(s))
 def mul(f,g):return tuple(f[g[x]] for x in range(s))
 def rename(f,p):
  z=[0]*s
  for x in range(s):z[p[x]]=p[f[x]]
  return tuple(z)
 permutations=list(itertools.permutations(range(s)))
 band=[]
 for line in (BASE/f'band_inputs/band_r3_c2_s{s}.tsv').read_text().splitlines():
  z=list(map(int,line.split()));bid,core,fixed=z[:3];maps=[tuple(z[3+s*j:3+s*(j+1)]) for j in range(6)];band.append((bid,maps))
 source_line=(BASE/'sources_7.tsv').read_text().strip().split('\t')
 assert source_line[5]=='123456'
 target_words=[line.split()[0] for line in TARGET.read_text().splitlines()[1:]]
 target_candidates=[]
 for tid,w in enumerate(target_words):
  T=[[ord(w[3*a+b])-48 for b in range(3)] for a in range(3)]
  if all(T[a][b]==b for a in (1,2) for b in (1,2)):target_candidates.append((tid,T))
 assert len(target_candidates)==1
 tid,T=target_candidates[0]
 rights=parse_gz(str(prefix)+'.right_actions.tsv.gz');lefts=parse_gz(str(prefix)+'.left_actions.tsv.gz')
 assert len(rights)==len(band)
 expected_keys={};equations=0;raw_total=0
 for bid,maps in band:
  R=[one]+maps
  found=[x for x in rights if int(x['band_index'])==bid]
  assert len(found)==1;right=found[0];rid=int(right['right_index'])
  assert right['gate']=='enumerate' and list(map(int,right['maps_codes'].split(',')))==[code(f) for f in R]
  ends=[f for f in funcs if all(mul(f,g)==mul(g,f) for g in R)]
  autos=[p for p in permutations if all(mul(p,g)==mul(g,p) for g in R)]
  assert int(right['band_aut'])==int(right['right_aut'])==len(autos) and int(right['orbit_weight'])==1
  canonical={};raw=0
  for f in ends:
   for g in ends:
    L=[one,f,g]
    if not all(mul(L[a],L[b])==L[T[a][b]] for a in range(3) for b in range(3)):continue
    raw+=1;equations+=9*s
    key=(code(f),code(g))
    orbit=[tuple(code(rename(h,p)) for h in (f,g)) for p in autos]
    if key!=min(orbit):continue
    canonical[key]=sum(k==key for k in orbit)
  rows=[x for x in lefts if int(x['right_index'])==rid]
  assert len(rows)==len(canonical)
  for row in rows:
   assert int(row['target_index'])==tid
   key=tuple(map(int,row['maps_codes'].split(',')))
   assert canonical.pop(key)==int(row['stabilizer'])
   assert int(row['reason']) in (0,1,2,4)
  assert not canonical
  expected_keys[rid]={'endomorphisms':len(ends),'automorphisms':len(autos),'raw':raw,'orbits':len(rows)}
  raw_total+=raw
 assert len(lefts)==sum(x['orbits'] for x in expected_keys.values())
 return {'status':'PASS','profile':[7,3,s],'right_forms':len(rights),'raw_left':raw_total,'biset_orbits':len(lefts),'literal_action_equations':equations,'groups':expected_keys}

small=[]
for m,s in ((7,2),(7,4),(11,3)):
 prefix=OUT/f'm{m}_n3_s{s}_control'
 args=[m,3,s,BASE/f'sources_{m}.tsv',BASE/'band_inputs',TARGET,prefix,BASE/f'proof_flags_{m}.tsv']
 prod=run(prefix.name+'_produce',[binary('faithful_hull_square_bisets.cpp'),*args])
 scope=run(prefix.name+'_scope',[binary('faithful_hull_square_scope_check.cpp'),*args])
 lit=run(prefix.name+'_literal',[binary('check_literal_hull_squares.cpp'),str(prefix)+'.certificates.tsv.gz'])
 link_path=Path(str(prefix)+'.linked.json')
 run(prefix.name+'_link',['python',CODE/'join_hull_square_streaming.py','--m',m,'--n',3,'--s',s,'--sources',BASE/f'sources_{m}.tsv','--right-actions',str(prefix)+'.right_actions.tsv.gz','--target-catalog',TARGET,'--left-actions',str(prefix)+'.left_actions.tsv.gz','--certificates',str(prefix)+'.certificates.tsv.gz','--out',link_path])
 link=json.loads(link_path.read_text())
 for key in ('raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','proper_biset_retracts','unexcluded'):
  assert prod[key]==scope[key],(key,prod[key],scope[key])
 assert prod['analytic_scope_gates']==scope['analytic_scope_gates']=={}
 assert prod['proper_biset_retracts']==prod['positive_H3']==0
 assert prod['retained']==lit['records']==link['retained_literal_categories_matched']
 assert prod['square_zero']==lit['square_zero'] and prod['unexcluded']==lit['unexcluded_records']
 assert prod['biset_state_orbits']==link['action_orbits_read'] and prod['right_action_state_orbits']==link['right_action_orbits_read']
 oracle=pure_band_oracle(prefix,s) if m==7 else None
 if oracle:assert oracle['raw_left']==prod['raw_left_actions'] and oracle['biset_orbits']==prod['biset_state_orbits']
 outputs=[ref(p) for p in sorted(OUT.glob(prefix.name+'*')) if p.is_file()]
 small.append({'profile':[m,3,s],'producer':prod,'scope':scope,'literal':lit,'link':link,'independent_python_oracle':oracle,'outputs':outputs})

result={'status':'PASS_SQUARE_ONLY_EIGHT_POSITIVE_CONTROLS_AND_COMPLETE_SMALL_SCOPES',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),
 'builds':ref(BASE/'builds_verified.json'),'engine_derivations':ref(BASE/'engine_derivations.json'),
 'input_manifest':ref(BASE/'inputs_verified.json'),'target_catalog':ref(TARGET),
 'positive_controls':{'old':ref(positive),'new':ref(positive_new),'producer':positive_result,'literal':positive_literal},
 'zero_controls':{'old':ref(zero_input),'new':ref(zero_new),'source':inputs['old_full_certificate_stream'],'selection':zero_selection,'producer':zero_result,'literal':zero_literal},
 'negative_controls':negative,'small_complete_controls':small,'observed_stages':stages,
 'frontier_scope':'The complete101-hull scope through5 states has not been run; no new exclusion follows from these controls alone.'}
p=BASE/'controls_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(ref(p)),flush=True)
