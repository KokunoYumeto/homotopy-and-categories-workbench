#!/usr/bin/env python3
"""Fresh finite algebra/act verification accompanying a full proof review."""
from pathlib import Path
from fractions import Fraction
import datetime,hashlib,itertools,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
HERE=ROOT/'converse/scope19'
OUT=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs/three_state_five_middle_independent_review.json')
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def bind(r):assert ref(r['path'])==r
def rank(columns):
 if not columns:return 0
 piv={}
 for v in columns:
  v=list(map(Fraction,v))
  for p in sorted(piv):
   c=v[p]
   if c:v=[a-c*b for a,b in zip(v,piv[p])]
  p=next((i for i,x in enumerate(v)if x),None)
  if p is not None:
   c=v[p];piv[p]=[x/c for x in v]
 return len(piv)
def apply(columns,v):return [sum(v[j]*columns[j][i]for j in range(len(v)))for i in range(len(columns[0]))]

proof=HERE/'three_state_five_middle.tex'
assert ref(proof)['sha256']=='37f538b85c96ac18c736fd9f0fdf47d64e28645b9a6f153ce8379a7d5e6000b9'
lp=HERE/'three_state_five_middle_literal.json';j=json.loads(lp.read_text())
assert j['status']=='PASS_SMALL_MIDDLE_ACTS_AND_PROJECTIVE_RESOLUTIONS'
for r in [j['program'],j['proof'],*j['dependencies'],*j['catalogs']]:bind(r)
catalog=[];assoc=0;positive=[]
for dep in j['catalogs']:
 n=int(Path(dep['path']).stem.split('_')[1])
 for sid,line in enumerate(Path(dep['path']).read_text().splitlines()[1:]):
  word=line.split('\t')[0];T=[[ord(word[n*a+b])-48 for b in range(n)]for a in range(n)]
  assert all(T[0][a]==a==T[a][0]for a in range(n))
  for a,b,c in itertools.product(range(n),repeat=3):assert T[T[a][b]][c]==T[a][T[b][c]];assoc+=1
  principal=[{T[a][T[x][b]]for a,b in itertools.product(range(n),repeat=2)}for x in range(n)]
  K=set.intersection(*principal);assert K and K in principal
  e=min(x for x in K if T[x][x]==x)
  Me={T[a][e]for a in range(n)};eM={T[e][a]for a in range(n)};G={T[e][T[a][e]]for a in range(n)}
  nr,nc=len(Me)//len(G),len(eM)//len(G)
  row={'order':n,'index':sid,'minimal_ideal':sorted(K),'idempotent':e,'rows':nr,'columns':nc,'group_order':len(G)}
  if nr>1 and nc>1:
   assert n==5 and nr==nc==2 and len(G)==1
   labels=[0]+[T[a][b]for a in sorted(Me)for b in sorted(eM)]
   P=j['P5_table'];assert all(T[labels[a]][labels[b]]==labels[P[a][b]]for a,b in itertools.product(range(5),repeat=2))
   row['P5_basis_labels']=labels;positive.append(row)
  catalog.append(row)
assert catalog==j['catalog_rows'] and positive==j['unique_two_sided_minimal_band']
assert len(catalog)==273 and len(positive)==1 and assoc==j['source_associativity_equations']==30946

T=j['P5_table'];actions=[]
for n in (1,2,3):
 fs=list(itertools.product(range(n),repeat=n));one=tuple(range(n));accepted=[]
 # Partial homomorphisms are extended in fixed generator-label order, and
 # every available relation is checked after each newly assigned actor.
 def extend(chosen):
  k=len(chosen)
  if k==5:
   accepted.append(tuple(chosen));return
  for f in fs:
   maps=chosen+[f]
   if all(tuple(maps[a][maps[b][x]]for x in range(n))==maps[T[a][b]]
          for a,b in itertools.product(range(k+1),repeat=2)if T[a][b]<=k):
    extend(maps)
 extend([one]);nonfixed=[]
 for maps in sorted(accepted):
  if any(all(f[x]==x for f in maps)for x in range(n)):continue
  core=sorted({y for f in maps[1:]for y in f})
  assert len(core)==2 and maps[1]==maps[2] and maps[3]==maps[4]
  assert len(set(maps[1]))==len(set(maps[3]))==1 and maps[1]!=maps[3]
  nonfixed.append({'maps':[list(f)for f in maps],'core':core,'transient':sorted(set(range(n))-set(core))})
 old=j['left_actions'][n-1]
 assert len(accepted)==old['valid_left_actions'] and nonfixed==old['nonfixed_actions']
 actions.append({'states':n,'valid_actions':len(accepted),'nonfixed':len(nonfixed)})
assert [(x['valid_actions'],x['nonfixed'])for x in actions]==[(1,0),(5,2),(28,6)]

def e(i):return [int(i==k)for k in range(5)]
def left(a,v):
 z=[0]*5
 for i,x in enumerate(v):z[T[a][i]]+=x
 return z
small=j['three_state_resolution'];I=small['injection_columns'];Q=small['quotient_columns'];E=small['ideal_basis']
assert rank(I)==rank(E)==2 and rank(Q)==3
assert all(apply(Q,v)==[0,0,0]for v in I)
assert left(1,e(1))==e(1)
eqs=0
for a in range(5):
 for k,v in enumerate(E):
  target=E.index(left(a,v));assert left(a,I[k])==I[target];eqs+=1
 f=([0,1,2]if a==0 else [0,0,0]if a in (1,2)else [1,1,1])
 for k,v in enumerate(Q):
  z=[0]*3
  for i,x in enumerate(v):z[f[i]]+=x
  assert Q[T[a][k]]==z;eqs+=1
tr=j['trivial_resolution'];d1=tr['d1_columns'];d2=tr['d2_columns']
assert rank(d1)==1 and rank(d2)==4 and all(apply(d1,v)==[0]*5 for v in d2)
assert all(sum(v)==0 for v in d1)
assert all(v[0]==v[2]==v[4]==0 for v in d1)
for a in range(5):
 for k in range(5):assert left(a,d1[k])==d1[T[a][k]];eqs+=1
 for k,v in enumerate(d2):
  column,row=divmod(k,2);target=column*2+[1,3].index(T[a][[1,3][row]])
  assert left(a,v)==d2[target];eqs+=1
assert eqs==j['module_equations']==80
result={'status':'PASS_FULL_THREE_STATE_FIVE_MIDDLE_PROOF_AND_LITERAL_REVIEW',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'reviewer':'GPT-6 Astra Pro; effort not exposed; acyclic_models',
 'source':ref(Path(__file__)),'proof':ref(proof),'literal_data':ref(lp),'dependencies':j['dependencies'],'catalogs':j['catalogs'],
 'catalog_monoids':273,'source_associativity_equations':assoc,'left_action_counts':actions,'module_equations':eqs,
 'full_proof_review':[
  'The complete singleton-long theorem was reread: its actual compatible bar diagram retains the middle bar direction; replacing acyclic vertices/long edge gives an actual rational ring comparison to a suspension.',
  'Non-P5 corners through5 use that suspension comparison, not an unsupported twisted-homology dimension bound.',
  'A fixed left-act state defines the stated natural cut idempotent; its image has an initial object. The full accepted cut-retract theorem excludes CP2 without a cardinality bound on T.',
  'With no fixed state, the left band core is one regular2-point orbit. All four band maps are constant to the appropriate row, and the3-state module has the displayed exact length1 projective resolution.',
  'The full P5 trivial-module resolution was reread and checked on both sides via opposition, giving projective dimension at most2.',
  'The actual triangular face is QT tensor_R^L QS, not a product of edge bars. Its degree bound is1 from the left-act resolution; all vertex/edge/face filtration terms have total degree at most3.',
  'The finite strict-object-change filtration therefore has zero H4 over Q. The opposite orientation and original137 corollary follow.'
 ],'scope':'Full proof and literal data review only. A separate exact profile supplement is still required to alter a finite scope; live numerical ledgers remain unchanged.'}
assert not OUT.exists();OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(OUT)),flush=True)
