#!/usr/bin/env python3
"""Independent exact projective sections and complete retained-stream join.

The already independently checked action census remains a recorded premise.
This checker imports no producer, scope checker, or mixed-field join source.
"""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as Q
import collections,gzip,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
HULL=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
RUN=HULL/'split_branches/proper_reviewed_frontier1'
def ref(p):
 p=Path(p);h=hashlib.sha256();size=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 return {'path':str(p),'bytes':size,'sha256':h.hexdigest()}
checked={}
def verify(r):
 p=Path(r['path']);p=p if p.is_absolute()else ROOT/p
 if str(p)not in checked:checked[str(p)]=ref(p)
 x=checked[str(p)];assert x['sha256']==r['sha256'] and('bytes'not in r or x['bytes']==r['bytes'])
 return p
def bind(x):
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:verify(x)
  else:
   for v in x.values():bind(v)
 elif isinstance(x,list):
  for v in x:bind(v)
def read(p):return json.loads(Path(p).read_text())
join_path=HULL/'split_branches/proper51_complete_mixed_field_join.json';join=read(join_path)
assert join['status']=='PASS_COMPLETE51_PROPER_ACTOR_IMAGES_FOR_ORIGINAL_ELEVEN_THREE_FIVE';bind(join)
closed=read(verify(join['complete_finite_scope']));bind(closed)
assert closed['status']=='COMPLETE_PROPER_IMAGE51_WITH_SQUARE_FRONTIER'
assert closed['profiles']==[[m,3,s]for m in range(7,11)for s in range(2,6)]
assert len(closed['observed_stages'])==64 and all(x['observed_exit_code']==0 for x in closed['observed_stages'])
old=read(verify(join['old_section_data']));positive={}
equations=0;products=0
for witness in join['new_exact_projective_targets']:
 m=witness['order'];sid=witness['new_local_index'];oldid=witness['old_source_index']
 assert (m,sid,oldid)in ((9,15,8040),(10,26,156766))
 record=next(x for x in old['records']if(x['target_order'],x['target_index'])==(m,oldid))
 T=record['table'];K=record['minimal_band'];out=record['outside'];q=len(out);pos={a:i for i,a in enumerate(out)}
 assert len(T)==m and K==list(range(1,7)) and out==[i for i in range(m)if i not in K]
 assert all(T[a][b]==a for a in range(m)for b in [0]) and all(T[0][a]==a for a in range(m))
 assert all(T[T[a][b]][c]==T[a][T[b][c]]for a in range(m)for b in range(m)for c in range(m))
 for i in range(3):
  for j in range(2):
   for u in range(3):
    for v in range(2):assert T[K[2*i+j]][K[2*u+v]]==K[2*i+v]
 # Reconstruct the augmentation submodule in the three-dimensional column
 # span, and each regular multiplication directly from the literal table.
 column=K[::2];module={}
 for a in out:
  images=[column.index(T[a][e])for e in column]
  module[a]=[[int(images[j+1]==i+1)-int(images[0]==i+1)for j in range(2)]for i in range(2)]
 X=[[Q(v)for v in row]for row in witness['projectivity']['section']]
 assert X==[[Q(v)for v in row]for row in record['projective_section']]
 assert len(X)==2*q and all(len(row)==2 for row in X)
 for i in range(2):
  for j in range(2):
   value=sum(module[a][i][block]*X[block*q+pos[a]][j]for block in range(2)for a in out)
   assert value==int(i==j);equations+=1
 for a in out:
  for block in range(2):
   for c in out:
    for j in range(2):
     left=sum(X[block*q+pos[b]][j]for b in out if T[a][b]==c)
     right=sum(X[block*q+pos[c]][t]*module[a][t][j]for t in range(2))
     assert left==right;equations+=1
 source_lines=(HULL/f'sources_{m}.tsv').read_bytes().splitlines(keepends=True)
 line=source_lines[sid];assert hashlib.sha256(line).hexdigest()==witness['literal_source_line_sha256']
 z=line.decode().rstrip('\n').split('\t');assert int(z[0])==sid and(int(z[1]),int(z[2]),int(z[3]))==(m,3,2)
 newT=[[ord(x)-48 for x in z[4][i*m:(i+1)*m]]for i in range(m)]
 phi=witness['literal_isomorphism'];assert sorted(phi)==list(range(m)) and phi[0]==0
 assert {phi[ord(x)-48]for x in z[5]}==set(K)
 for a in range(m):
  for b in range(m):assert phi[newT[a][b]]==T[phi[a]][phi[b]];products+=1
 positive[m,sid]=oldid
assert equations==108 and products==181 and len(positive)==2

def rows(path):
 with gzip.open(path,'rb')as f:
  header=next(f).decode().rstrip('\n').split('\t')
  for line in f:
   assert line.endswith(b'\n');z=line[:-1].decode().split('\t');assert len(z)==len(header)
   yield dict(zip(header,z)),line
def matrix(word,n):
 assert len(word)==n*n;v=[ord(x)-48 for x in word];assert all(0<=x<n for x in v)
 return [v[i*n:(i+1)*n]for i in range(n)]
target_path=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
targets=[matrix(l.split('\t')[0],3)for l in target_path.read_text().splitlines()[1:]]
frontiers=[];profile_results=[];totals=collections.Counter()
for piece in closed['pieces']:
 m,n,s=piece['profile'];prefix=RUN/f'm{m}_n3_s{s}';prod=piece['producer'];scope=piece['scope'];lit=piece['literal'];linked=piece['stream_join']
 assert prod['status']=='COMPLETE' and scope['status']==lit['status']==linked['status']=='PASS'
 for key in ('raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','proper_biset_retracts','unexcluded'):assert prod[key]==scope[key]
 assert prod['analytic_scope_gates']==scope['analytic_scope_gates']=={} and prod['positive_H3']==prod['proper_biset_retracts']==0
 for tag,data in [('producer',prod),('scope',scope),('literal',lit)]:
  e=piece['executions'][tag];assert e['observed_exit_code']==0 and read(verify(e['stdout']))==data
 assert piece['executions']['stream_join']['observed_exit_code']==0
 sources={int(z[0]):matrix(z[4],m)for z in(l.split('\t')for l in(HULL/f'sources_{m}.tsv').read_text().splitlines())}
 assert len(sources)=={7:1,8:5,9:16,10:29}[m]
 rights={int(x['right_index']):x for x,_ in rows(str(prefix)+'.right_actions.tsv.gz')}
 assert set(rights)==set(range(prod['right_action_state_orbits'])) and all(x['gate']=='enumerate'for x in rights.values())
 def decode(code):
  a=int(code);v=[]
  for _ in range(s):v.append(a%s);a//=s
  assert a==0;return v
 certificates=iter(rows(str(prefix)+'.certificates.tsv.gz'));count=zero=frontier=action_count=0;ordered=hashlib.sha256()
 N=m+n+s;src=[0,1]+[0]*(m-1)+[1]*(n-1)+[0]*s;dst=[0,1]+[0]*(m-1)+[1]*(n-1)+[1]*s
 ma=[0]+list(range(2,m+1));na=[1]+list(range(m+1,m+n));cross=m+n
 for action_index,(a,_)in enumerate(rows(str(prefix)+'.left_actions.tsv.gz')):
  action_count+=1;reason=int(a['reason']);assert reason in (0,1,2,4)
  if reason<2:continue
  c,line=next(certificates);assert int(c['reason'])==reason
  right=rights[int(a['right_index'])];sid=int(right['source_index']);A=sources[sid];B=targets[int(a['target_index'])]
  R=[decode(x)for x in right['maps_codes'].split(',')];L=[list(range(s))]+[decode(x)for x in a['maps_codes'].split(',')]
  assert len(R)==m and len(L)==n
  T=[[-1]*N for _ in range(N)]
  for x in range(N):T[x][src[x]]=x;T[dst[x]][x]=x
  for x in range(m):
   for y in range(m):T[ma[x]][ma[y]]=ma[A[x][y]]
  for x in range(n):
   for y in range(n):T[na[x]][na[y]]=na[B[x][y]]
  for x in range(s):
   for y in range(1,m):T[cross+x][ma[y]]=cross+R[y][x]
   for y in range(1,n):T[na[y]][cross+x]=cross+L[y][x]
  assert c['source']==''.join(map(str,src)) and c['target']==''.join(map(str,dst))
  assert c['composition']==''.join('.'if v<0 else chr(v+48)for row0 in T for v in row0)
  ordered.update(('\t'.join(c[k]for k in('source','target','composition','reason'))+'\n').encode())
  if reason==2:assert c['primitive']!='-';zero+=1
  else:
   assert(m,sid)in positive;frontier+=1
   frontiers.append({'profile':[m,n,s],'certificate_index':count,'action_index':action_index,'source_local_index':sid,'old_source_index':positive[m,sid],'right_index':int(a['right_index']),'literal_record_sha256':hashlib.sha256(line).hexdigest(),'reason':'Unconditional rational product-zero from exact projective row section; no target H3 used.'})
  count+=1
 assert next(certificates,None)is None and action_count==prod['biset_state_orbits']
 assert count==prod['retained']==lit['records'] and zero==prod['square_zero']==lit['square_zero'] and frontier==prod['unexcluded']==lit['unexcluded_records']
 assert ordered.hexdigest()==linked['ordered_literal_prefix_sha256']
 profile_results.append({'profile':[m,n,s],'retained':count,'literal_F2_square_zero':zero,'unconditional_Q_projective_row':frontier})
 totals.update(retained=count,literal_F2_square_zero=zero,unconditional_Q_projective_row=frontier)
assert profile_results==join['profiles'] and dict(totals)==join['totals']=={'retained':17365,'literal_F2_square_zero':17159,'unconditional_Q_projective_row':206}
assert frontiers==join['rational_frontier_records']
assert collections.Counter((x['profile'][0],x['old_source_index'])for x in frontiers)=={(9,8040):43,(10,156766):163}
out=BASE/'proper51_mixed_field_independent_001.json';assert not out.exists()
result={'status':'PASS_INDEPENDENT_PROPER51_MIXED_FIELD_PROOF_SOURCE_AND_STREAM_JOIN','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(__file__),'joined_receipt':ref(join_path),'full_census':ref(RUN/'complete_verified.json'),
 'proof':ref(ROOT/'monoid/sections_eleven_proper_images_complete.tex'),'projective_theorem':ref(ROOT/'monoid/sections_projective_rows_actor_hulls.tex'),
 'source_full_read':ref(ROOT/'monoid/code/join_proper_faithful_hull_squares.py'),
 'prior_square_engine_full_review':ref(ROOT/'acyclic/outputs/hull_square_engine_controls_independent_review.json'),
 'fresh_bindings':list(checked.values()),'profiles':profile_results,'totals':dict(totals),'projective_scalar_equations':equations,'literal_isomorphism_equations':products,
 'frontier_records':frontiers,'proof_review':['Integral H1/H2 comparison gives F2 and rational degree-two surjectivity for actual induced quotients.','The17159 checked F2 primitives contradict a hypothetical CP2 square by naturality.','The206 remaining frontiers stay nonzero over F2; the two exact projective row sections invoke unconditional rational product-zero instead.','Neither target H3 nor target boundedness nor a CP2 proper-retraction shortcut is used.','All sixteen profiles and sixty-four recorded zero-exit stages are bound; every retained literal table and source label is independently reconstructed.'],
 'scope':'The proper51-image branch only. Equal-order50 and other minimal-ideal shapes remain separate.'}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)))
