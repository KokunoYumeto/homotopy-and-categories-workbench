#!/usr/bin/env python3
"""Join the complete51 proper hull scopes with two unconditional Q gates.

No target H3, boundedness or proper-retract obstruction is used.  Rebuild
the two rational projective sections and explicit actor-table isomorphisms.
"""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
import collections,gzip,hashlib,itertools,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
RUN=BASE/'split_branches/proper_reviewed_frontier1'
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
verified={}
def verify(x):
 if isinstance(x,dict):
  if 'path' in x and 'sha256' in x:
   p=Path(x['path']);p=p if p.is_absolute() else ROOT/p
   if str(p) not in verified:verified[str(p)]=ref(p)
   assert verified[str(p)]['sha256']==x['sha256']
   if 'bytes' in x:assert verified[str(p)]['bytes']==x['bytes']
  for v in x.values():verify(v)
 elif isinstance(x,list):
  for v in x:verify(v)
closed_path=RUN/'complete_verified.json';closed=json.loads(closed_path.read_text());verify(closed)
assert ref(closed_path)['sha256']=='1f724eef573ec8554e80eb3b7285799b03db43a242963391ceabf4802b957cd5'
assert closed['status']=='COMPLETE_PROPER_IMAGE51_WITH_SQUARE_FRONTIER'
assert closed['profiles']==[[m,3,s] for m in range(7,11) for s in range(2,6)]
assert len(closed['observed_stages'])==64 and all(x['observed_exit_code']==0 for x in closed['observed_stages'])
inputs=json.loads((BASE/'inputs_verified.json').read_text());verify(inputs)
families={f['order']:f for f in inputs['source_families']}
old_path=ROOT/'monoid/certificates/three_by_two_projective_rows.json'
old=json.loads(old_path.read_text())
assert ref(old_path)['sha256']=='244d4ca96f17b0f82c89e02b207774202f4c859cf287baf5982c7fbfbca9c366'
projective_checked=ROOT/'monoid/certificates/three_by_two_projective_rows_verified.json'
assert ref(projective_checked)['sha256']=='13b355eeb6fc346e8d775fd6d4324c5e18341abdd0b8a69504d6d2477315e5d0'
root_review=ROOT/'outputs/projective_local_retraction_root_review.json'
assert ref(root_review)['sha256']=='4584b5ff7c211c3dd4bbcbb51ca435dd705ffb42cfd4ae43b87bed2e18092c61'
proof=ROOT/'monoid/sections_projective_rows_actor_hulls.tex'
assert ref(proof)['sha256']=='00d23f15a458de906ba55f87d86f953f83992ea175007c22c3cc48909a22ad5f'

def matrix(word,m):
 assert len(word)==m*m
 return [[ord(word[m*a+b])-48 for b in range(m)] for a in range(m)]
def actors(T,K):
 m=len(T);coordinates={k:divmod(i,2) for i,k in enumerate(K)};ans=[]
 for a in range(m):
  rows=tuple(coordinates[T[a][K[2*i]]][0] for i in range(3))
  cols=tuple(coordinates[T[K[j]][a]][1] for j in range(2))
  for i in range(3):
   for j in range(2):
    assert T[a][K[2*i+j]]==K[2*rows[i]+j]
    assert T[K[2*i+j]][a]==K[2*i+cols[j]]
  ans.append((rows,cols))
 assert len(set(ans))==m
 return ans
def mul(A,B):
 return [[sum(A[i][k]*B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]
def projective_section(record):
 T=record['table'];K=record['minimal_band'];outside=[i for i in range(len(T)) if i not in K]
 assert outside==record['outside'] and record['projective']
 acts=actors(T,K);q=len(outside);pos={a:i for i,a in enumerate(outside)}
 regular=[];module=[]
 for a in outside:
  L=[[F(0) for _ in outside] for _ in outside]
  for j,b in enumerate(outside):
   if T[a][b] in pos:L[pos[T[a][b]]][j]+=1
  regular.append(L);V=[[F(0),F(0)] for _ in range(2)];sigma=acts[a][0]
  for j in range(2):
   if sigma[j+1]:V[sigma[j+1]-1][j]+=1
   if sigma[0]:V[sigma[0]-1][j]-=1
  module.append(V)
 P=[[module[a][i][j] for j in range(2) for a in range(q)] for i in range(2)]
 X=[[F(z) for z in row] for row in record['projective_section']]
 assert len(X)==2*q and all(len(row)==2 for row in X)
 assert mul(P,X)==[[1,0],[0,1]]
 equations=4
 for a,L in enumerate(regular):
  diagonal=[[F(0) for _ in range(2*q)] for _ in range(2*q)]
  for block in range(2):
   for i in range(q):
    for j in range(q):diagonal[block*q+i][block*q+j]=L[i][j]
  assert mul(diagonal,X)==mul(X,module[a]);equations+=4*q
 return {'outside':outside,'section':[[str(z) for z in row] for row in X],
         'coefficient_equations':equations,'reconstructed_free_cover':[[str(z) for z in row] for row in P]}

targets={};isomorphism_equations=0
for m,new_index,old_index in [(9,15,8040),(10,26,156766)]:
 record=next(x for x in old['records'] if (x['target_order'],x['target_index'])==(m,old_index))
 line=Path(families[m]['sources']['path']).read_text().splitlines()[new_index];z=line.split('\t')
 T=matrix(z[4],m);K=[ord(x)-48 for x in z[5]]
 newacts=actors(T,K);oldacts=actors(record['table'],record['minimal_band']);index={a:i for i,a in enumerate(oldacts)}
 isomorphism=None;relabelling=None
 for pr in itertools.permutations(range(3)):
  for pc in itertools.permutations(range(2)):
   transformed=[]
   for row,col in newacts:
    r=[0]*3;c=[0]*2
    for i in range(3):r[pr[i]]=pr[row[i]]
    for j in range(2):c[pc[j]]=pc[col[j]]
    transformed.append((tuple(r),tuple(c)))
   if all(a in index for a in transformed):
    isomorphism=[index[a] for a in transformed];relabelling=[list(pr),list(pc)];break
  if isomorphism is not None:break
 assert isomorphism is not None and sorted(isomorphism)==list(range(m)) and isomorphism[0]==0
 assert set(isomorphism[k] for k in K)==set(record['minimal_band'])
 for a in range(m):
  for b in range(m):
   assert isomorphism[T[a][b]]==record['table'][isomorphism[a]][isomorphism[b]];isomorphism_equations+=1
 targets[(m,new_index)]={'order':m,'new_local_index':new_index,'old_source_index':old_index,
  'literal_source_line_sha256':hashlib.sha256((line+'\n').encode()).hexdigest(),
  'row_column_relabelling':relabelling,'literal_isomorphism':isomorphism,
  'projectivity':projective_section(record)}

def gzrows(path):
 with gzip.open(path,'rt') as f:
  header=next(f).rstrip('\n').split('\t')
  for line in f:yield dict(zip(header,line.rstrip('\n').split('\t'))),line
summary=[];frontiers=[];totals=collections.Counter()
for piece in closed['pieces']:
 m,n,s=piece['profile'];prefix=RUN/f'm{m}_n{n}_s{s}';prod=piece['producer']
 assert prod['analytic_scope_gates']=={} and prod['proper_biset_retracts']==prod['positive_H3']==0
 rights={int(z['right_index']):z for z,_ in gzrows(str(prefix)+'.right_actions.tsv.gz')}
 assert len(rights)==prod['right_action_state_orbits']
 literals=iter(gzrows(str(prefix)+'.certificates.tsv.gz'));read_count=0;zero=0;frontier=0;ordered=hashlib.sha256()
 for action_index,(a,line) in enumerate(gzrows(str(prefix)+'.left_actions.tsv.gz')):
  reason=int(a['reason']);assert reason in (0,1,2,4)
  if reason<2:continue
  c,certificate_line=next(literals);assert int(c['reason'])==reason
  ordered.update(('\t'.join(c[k] for k in ('source','target','composition','reason'))+'\n').encode())
  if reason==2:assert c['primitive']!='-';zero+=1
  else:
   right=rights[int(a['right_index'])];sid=int(right['source_index']);assert (m,sid) in targets
   frontier+=1
   frontiers.append({'profile':[m,n,s],'certificate_index':read_count,'action_index':action_index,
    'source_local_index':sid,'old_source_index':targets[m,sid]['old_source_index'],
    'right_index':int(a['right_index']),'literal_record_sha256':hashlib.sha256(certificate_line.encode()).hexdigest(),
    'reason':'Unconditional rational product-zero from exact projective row section; no target H3 used.'})
  read_count+=1
 assert next(literals,None) is None
 assert read_count==prod['retained'] and zero==prod['square_zero'] and frontier==prod['unexcluded']
 assert ordered.hexdigest()==piece['stream_join']['ordered_literal_prefix_sha256']
 summary.append({'profile':[m,n,s],'retained':read_count,'literal_F2_square_zero':zero,'unconditional_Q_projective_row':frontier})
 totals.update(retained=read_count,literal_F2_square_zero=zero,unconditional_Q_projective_row=frontier)
assert len(frontiers)==closed['unexcluded_records']==206
assert collections.Counter((x['profile'][0],x['old_source_index']) for x in frontiers)=={(9,8040):43,(10,156766):163}
result={'status':'PASS_COMPLETE51_PROPER_ACTOR_IMAGES_FOR_ORIGINAL_ELEVEN_THREE_FIVE',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),
 'complete_finite_scope':ref(closed_path),'split':closed['split'],
 'projective_proof':ref(proof),'old_section_data':ref(old_path),'old_checked_sections':ref(projective_checked),
 'old_root_proof_and_section_review':ref(root_review),'verified_files':list(verified.values()),
 'new_exact_projective_targets':list(targets.values()),'isomorphism_equations':isomorphism_equations,
 'profiles':summary,'totals':dict(totals),'rational_frontier_records':frontiers,
 'scope':'Every proper faithful actor image of an original11-element source with minimal3x2 band is covered on all induced states1..5. Fixed states are unconditional. Nonfixed H1/H2 filters and literal F2 primitives handle all records except206, whose two source hulls have unconditional rational product-zero. No target higher-homology, boundedness or CP2-retract inference is used. The equal-order50 branch and other minimal-ideal shapes remain separate.'}
p=BASE/'split_branches/proper51_complete_mixed_field_join.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
