#!/usr/bin/env python3
"""Exact complete43-source analytic closure of the oriented(7,3,8) budget."""
from pathlib import Path
import collections,hashlib,itertools,json
ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=ROOT/'monoid/certificates/seven_three_eight_analytic_complete.json'
assert not OUT.exists()
def info(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
def resolve(s):
 p=Path(s)
 return p if p.is_absolute() else ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p
bound={}
def verify(value):
 if isinstance(value,dict):
  if 'path' in value and 'sha256' in value:
   p=resolve(value['path']);key=str(p)
   if key not in bound:bound[key]=info(p)
   assert bound[key]['sha256']==value['sha256'],p
   if 'bytes' in value:assert bound[key]['bytes']==value['bytes'],p
  for x in value.values():verify(x)
 elif isinstance(value,list):
  for x in value:verify(x)
reviews=[ROOT/'outputs/graph_source_r3_root_review.json',ROOT/'outputs/extreme_idempotent_sources_root_review.json',
 ROOT/'outputs/idempotent_pair_sources_root_review.json',ROOT/'outputs/integral_idempotent_reductions_root_review.json',
 ROOT/'outputs/stable_syzygy_sources_root_review.json',ROOT/'outputs/seven_triangular_family_root_review.json',
 ROOT/'outputs/post17_source_joins_root_review.json',ROOT/'outputs/seven_all_states_root_review.json',
 ROOT/'converse/scope18/two_by_three_all_states_hostile_review.json',ROOT/'monoid/certificates/two_by_three_all_states_hostile_review.json']
for p in reviews:
 d=read(p);assert str(d['status']).startswith('PASS');verify(d)
allstate=read(reviews[7]);assert allstate['status']=='PASS_ROOT_TWO_BY_THREE_ALL_STATES_AND_ROW_SYMMETRY_PROOFS'
assert allstate['source_index']==41 and allstate['remaining_order7_sources']==[]
graph_path=RUNS/'graph_source_r3/inputs_and_engine_derivations.json';graph=read(graph_path);verify(graph)
grow=next(x for x in graph['orders'] if x['order']==7)
source=Path(grow['source']['path']);assert grow['source']==allstate['source_catalog']
flags=Path(grow['flags']['path']);ids=set()
with flags.open() as f:
 assert next(f)=='source_index\tomit\n'
 for i,line in enumerate(f):
  a,b=map(int,line.split());assert a==i and b in [0,1]
  if b:ids.add(a)
 assert i+1==43
stable=read(reviews[4]);stableids=set(next(x for x in stable['orders'] if x['order']==7)['positive_source_indices']);assert stableids=={20}
family=read(reviews[5]);lit=read(Path(family['literal_binding']['path']));verify(lit)
familyids=set(lit['source_indices']);assert familyids=={3,15,19,28,34,39}
familytables={x['source_index']:x['table'] for x in lit['family']}
rows=[];assoc=0;canonical=set()
perms=[(0,)+p for p in itertools.permutations(range(1,7))]
for line in source.read_text().splitlines():
 z=line.split('\t');sid,m,r,c=map(int,z[:4]);assert sid==len(rows) and m==7
 w=list(map(int,z[4]));T=[w[7*j:7*j+7] for j in range(7)];K=list(map(int,z[5]));assert len(K)==r*c
 for a in range(7):
  assert T[0][a]==T[a][0]==a
  for b in range(7):
   for x in range(7):assert T[T[a][b]][x]==T[a][T[b][x]];assoc+=1
 ideal=set.intersection(*[{T[T[a][x]][b] for a in range(7) for b in range(7)} for x in range(7)])
 assert ideal==set(K)
 for i in range(r):
  for j in range(c):
   for k in range(r):
    for l in range(c):assert T[K[i*c+j]][K[k*c+l]]==K[i*c+l]
 best=None
 for p in perms:
  inv=[0]*7
  for a,b in enumerate(p):inv[b]=a
  word=''.join(str(p[T[inv[a]][inv[b]]]) for a in range(7) for b in range(7))
  if best is None or word<best:best=word
 assert best not in canonical;canonical.add(best)
 extreme=None
 for e in range(1,7):
  if T[e][e]==e and {T[x][e] for x in range(7)}=={T[T[e][x]][e] for x in range(7)}:extreme=e;break
 pair=None
 for a in range(7):
  for e in range(7):
   if a==e or T[a][a]!=a or T[e][e]!=e or T[a][e]!=e or T[e][a]!=e:continue
   ok=True
   for x in range(7):
    for u,v in [(T[a][x],T[e][x]),(T[x][a],T[x][e])]:
     if u!=v and {u,v}!={a,e}:ok=False
    coeff=collections.Counter([T[a][x],T[x][e]]);coeff.subtract([T[e][x],T[x][a]])
    if any(coeff.values()):ok=False
   if ok and pair is None:pair=[a,e]
 if sid in ids:gate='projective_or_local_graph';witness={'checked_flag':1}
 elif extreme is not None:gate='semicentral_retract';witness={'idempotent':extreme}
 elif pair is not None:gate='integral_idempotent_pair';witness={'pair':pair}
 elif sid in stableids:gate='stable_first_syzygy';witness={'source_index':sid}
 elif sid in familyids:
  assert familytables[sid]==T;gate='triangular_graph_quotient';witness={'source_index':sid}
 elif c==2 and r*c+1==7:gate='pure_two_column_band_graph';witness={'rows':r,'columns':c}
 elif (r,c)==(2,3) and r*c+1==7:gate='pure_two_by_three_all_states';witness={'rows':r,'columns':c}
 else:raise AssertionError(('uncovered source',sid))
 rows.append({'source_index':sid,'rows':r,'columns':c,'canonical_table':best,'gate':gate,'witness':witness})
assert len(rows)==43 and assoc==14749
canonical_path=ROOT/'outputs/positive_corners/checked_canonical.tsv';checked=set()
for line in canonical_path.read_text().splitlines()[1:]:
 z=line.split('\t')
 if int(z[0])==7 and int(z[3])>0:checked.add(z[4])
assert checked==canonical and len(checked)==43
census_review=ROOT/'outputs/positive_corners/independent_check.json';census=read(census_review)
assert census['status']=='PASS' and census['exact_positive_H2_Q_counts'][2]==43 and 7 in census['full_census_positive_set_equality_orders']
target_path=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv';required=[]
for tid,line in enumerate(target_path.read_text().splitlines()[1:]):
 w=list(map(int,line.split('\t')[0]));T=[w[3*j:3*j+3] for j in range(3)]
 I=set.intersection(*[{T[T[a][x]][b] for a in range(3) for b in range(3)} for x in range(3)])
 columns={frozenset(T[a][x] for a in range(3)) for x in I}
 if len(columns)>1:
  assert I=={1,2} and all(T[a][b]==b for a in I for b in I)
  required.append({'target_index':tid,'table':T,'minimal_ideal':sorted(I)})
assert tid+1==7 and len(required)==1
partition=collections.Counter(x['gate'] for x in rows)
assert dict(partition)=={'projective_or_local_graph':28,'integral_idempotent_pair':5,'triangular_graph_quotient':6,'stable_first_syzygy':1,'semicentral_retract':1,'pure_two_by_three_all_states':1,'pure_two_column_band_graph':1}
result={'status':'PASS_COMPLETE_ORIENTED_SEVEN_THREE_EIGHT_ANALYTIC_SOURCE_PARTITION','profile':[7,3,8],
 'source_catalog':info(source),'positive_source_classes':43,'all_source_associativity_equations':assoc,
 'canonical_positive_catalog':info(canonical_path),'canonical_positive_set_exact_equality':True,'positive_census_review':info(census_review),
 'nontrivial_minimal_group_source_classes':0,'complete_ordinary_target_catalog':info(target_path),'ordinary_target_classes':7,
 'required_opposite_classes':required,'source_class_partition':dict(partition),'source_rows':rows,'remaining_source_indices':[],
 'dependencies':[info(p) for p in reviews+[graph_path,Path(family['literal_binding']['path'])]],
 'distinct_file_bindings_rehashed':len(bound),'program':info(Path(__file__)),
 'scope_note':'Complete(7,3,8) piece of the proved joint orientation, using the verified<=17 baseline for the two actual arrow-reducing cuts. All other source cases have all-state bounded-homology or all-product obstructions. No finite action search, stopped run, or partial certificate is used.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'receipt':info(OUT),'partition':dict(partition),'remaining':[]}))
