#!/usr/bin/env python3
"""Join the exact refined finite scope to the preserved full mixed8 streams."""
from pathlib import Path
import collections,gzip,hashlib,json,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_p5')
stem=OUT/'p5_mixed_s8';path=lambda s:Path(str(stem)+s)
def read(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
started=time.monotonic()
prod=read(path('.producer.json'));scope=read(path('.row_scope_verified.json'))
literal=read(path('.literal_verified.json'));link=read(path('.stream_join_verified.json'))
assert prod['status']=='COMPLETE' and scope['status']==literal['status']==link['status']=='PASS'
assert prod['profile']==scope['profile']==link['profile']==[5,5,8]
assert prod['unexcluded']==literal['unexcluded_records']==0
normal=ROOT/'monoid/certificates/p5_small_targets/right_acts_8.tsv'
rights=[]
for line in normal.read_text().splitlines():
 z=list(map(int,line.split()));assert len(z)==32;rights.append([z[8*k:8*(k+1)] for k in range(4)])
assert len(rights)==1212
omitted={i for i in range(1,30) if rights[i][0]==rights[i][2] and rights[i][1]==rights[i][3]}
assert omitted=={1,4,10,20,23}
for i in omitted:
 assert not any(all(R[x]==x for R in rights[i]) for x in range(8))
target=ROOT/'outputs/monoid_census/monoids_5_ordinary.tsv';targets=[]
for i,line in enumerate(target.read_text().splitlines()[1:]):
 w=line.split('\t')[0];T=[[int(c) for c in w[5*j:5*(j+1)]] for j in range(5)]
 K=set(range(5))
 for x in range(5):K.intersection_update(T[T[a][x]][b] for a in range(5) for b in range(5))
 r=len({tuple(sorted(set(T[x]))) for x in K});c=len({tuple(sorted({T[y][x] for y in range(5)})) for x in K})
 g=len(K)//(r*c)
 if c>1 and (r,c,g)!=(2,2,1):targets.append(i)
assert i==227 and len(targets)==42
rows={}
for text in path('.scope.jsonl').read_text().splitlines():
 r=json.loads(text);key=(r['right_index'],r['monoid_index']);assert key not in rows;rows[key]=r
assert set(rows)=={(i,n) for i in range(1,30) for n in targets}
required={k:r for k,r in rows.items() if k[0] not in omitted}
analytic={k:r for k,r in rows.items() if k[0] in omitted}
assert len(required)==1008 and len(analytic)==210
for k in ['raw_actions','state_orbits','retained','square_zero','positive_H3','unexcluded','DFS_nodes']:
 assert sum(r[k] for r in rows.values())==prod[k],k
for k in ['raw_actions','state_orbits']:
 assert sum(r[k] for r in required.values())==scope[k],k
assert sum(r['square_zero'] for r in required.values())==scope['retained_zero_square']
assert sum(r['positive_H3'] for r in required.values())==scope['retained_positive_H3']
assert scope['enumerated_scopes']==1008
assert scope['analytic_scope_gates']['row_independent_core']==210
for k,v in prod['analytic_scope_gates'].items():assert scope['analytic_scope_gates'][k]==v
assert set(scope['analytic_scope_gates'])==set(prod['analytic_scope_gates'])|{'row_independent_core'}

counts={k:collections.Counter() for k in rows};previous=(-1,-1);full_records=0
with gzip.open(path('.actions.tsv.gz'),'rt') as f:
 assert next(f)=='right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n'
 for line in f:
  assert line.endswith('\n');z=line.rstrip('\n').split('\t');assert len(z)==8
  key=(int(z[0]),int(z[1]));assert key in rows and previous<=key;previous=key
  reason=int(z[4]);assert reason in [0,1,2,3]
  counts[key][reason]+=1;full_records+=1
for k,r in rows.items():
 assert sum(counts[k].values())==r['state_orbits'],k
 assert counts[k][2]==r['square_zero'] and counts[k][3]==r['positive_H3'],k
finite_counts=sum((counts[k] for k in required),collections.Counter())
omitted_counts=sum((counts[k] for k in analytic),collections.Counter())
assert scope['wrong_H1']==finite_counts[0] and scope['wrong_H2']==finite_counts[1]
assert scope['retained_zero_square']==finite_counts[2] and scope['retained_positive_H3']==finite_counts[3]
assert scope['analytically_omitted_action_records']==sum(omitted_counts.values())
assert scope['full_action_stream_records']==full_records==prod['state_orbits']==link['action_orbits_read']
assert scope['state_orbits']+scope['analytically_omitted_action_records']==full_records
assert literal['records']==prod['retained']==link['retained_literal_categories_matched']
assert literal['square_zero']==prod['square_zero'] and literal['positive_H3']==prod['positive_H3']
assert link['reasons']=={'2':prod['square_zero'],'3':prod['positive_H3']}
for d in link['inputs'].values():assert sha(Path(d['path']))==d['sha256'],d['path']

deriv=read(OUT/'mixed8_row_scope_checker_derivation.json')
text=Path(deriv['old_path']).read_text();assert hashlib.sha256(text.encode()).hexdigest()==deriv['old_sha256']
for c in deriv['changes']:
 assert text.count(c['old'])==1;text=text.replace(c['old'],c['new'])
assert text==Path(deriv['new_path']).read_text() and hashlib.sha256(text.encode()).hexdigest()==deriv['new_sha256']
assert sha(Path(deriv['proof']))==deriv['proof_sha256']
control=read(OUT/'p5_mixed_s7.complete_verified.json')
assert control['status']=='PASS_COMPLETE_MIXED_FIVE_SCOPE_AT_SPECIFIED_STATES'
assert control['seven_state_control']['status']=='PASS_EXACT_ALL504_PRIOR_COMPLETE_SCOPES'
sources=[ROOT/'monoid/code'/x for x in ['p5_mixed_eighteen.cpp',
 'p5_mixed_eighteen_check.cpp','p5_mixed_eighteen_row_scope_check.cpp',
 'check_literal_p5_double18.cpp','join_biset_streams18.py','join_mixed8_row_scope.py']]
sources += [ROOT/'monoid/sections_p5_row_independent.tex',ROOT/'monoid/sections_p5_mixed_eighteen_scope.tex',
 ROOT/'converse/scope18/cup18_producer.hpp']
files=[path(x) for x in ['.producer.json','.scope.jsonl','.actions.tsv.gz','.certificates.tsv.gz',
 '.literal_verified.json','.stream_join_verified.json','.row_scope_verified.json',
 '.unpruned_scope_interruption.json']]
files += [OUT/'mixed8_row_scope_checker_derivation.json',OUT/'p5_mixed_s7.complete_verified.json',normal,target]
result={'status':'PASS_COMPLETE_MIXED_FIVE_EIGHT_STATE_SCOPE_WITH_PROVED_ROW_OMISSIONS',
 'profile':[5,5,8],'required_finite_scopes':1008,'analytic_row_independent_scopes':210,
 'analytic_right_indices':sorted(omitted),
 'independently_exhausted_finite_counts':{
  'raw_actions':scope['raw_actions'],'state_orbits':scope['state_orbits'],
  'wrong_H1':scope['wrong_H1'],'wrong_H2':scope['wrong_H2'],
  'retained':scope['retained_zero_square']+scope['retained_positive_H3'],
  'square_zero':scope['retained_zero_square'],'positive_H3':scope['retained_positive_H3']},
 'preserved_full_producer_counts':prod,
 'full_stream_record_accounting':{'total':full_records,'finite_checked':scope['state_orbits'],
  'analytically_omitted':scope['analytically_omitted_action_records'],
  'omitted_retained_also_literally_checked':omitted_counts[2]+omitted_counts[3]},
 'independent_scope':scope,'independent_literal':literal,'independent_exact_link':link,
 'bound_files':[info(p) for p in files],'bound_sources':[info(p) for p in sources],
 'bound_checker_binary':info(Path('/tmp/p5_mixed_eighteen_row_scope_check')),
 'scope_note':'The full old producer counts are preserved but are not equated to the refined finite census. The210 omitted groups are covered by the proved row-independent theorem; the original interrupted scope checker is not a premise. P5/P5 is a separately complete piece.',
 'seconds':time.monotonic()-started}
path('.row_complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'finite':result['independently_exhausted_finite_counts'],
 'analytic_scopes':210,'full_records_bound':full_records}),flush=True)
