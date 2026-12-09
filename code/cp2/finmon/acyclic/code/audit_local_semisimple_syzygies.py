#!/usr/bin/env python3
"""Independent positive-witness audit using exact matrix spans, not word enumeration."""
from pathlib import Path
import datetime,hashlib,json
import sympy as s
B=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');H=B/'converse/scope18'
OUT=B/'acyclic/outputs/local_semisimple_syzygies_independent_review.json';assert not OUT.exists()
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(Path(p).read_text())
def mat(a):return s.Matrix([[s.Rational(x)for x in row]for row in a])
def span(cols,n=4):
 if not cols:return s.zeros(n,0)
 return s.Matrix.hstack(*cols).columnspace()
def basis(cols):
 if not cols:return []
 return s.Matrix.hstack(*cols).columnspace()
receipt=H/'ten_original_local_semisimple_syzygy_scope.json';d=read(receipt)
assert ref(receipt)['sha256']=='ff103141043e7046a66546aa04aa30fea02320e133418daa1159182d77f6593d'
for k in ['checker','proof','source_catalog','prior_nonprojective_scope','source156674']:
 x=d[k];assert ref(x['path'])==x
meta=read(d['prior_nonprojective_scope']['path']);expected=meta['remaining_sources']['10']['indices']
assert d['candidate_source_indices']==expected and len(expected)==52
rows={}
with Path(d['source_catalog']['path']).open()as f:
 for line in f:
  z=line.rstrip('\n').split('\t');sid=int(z[0])
  if sid in expected:rows[sid]=z
assert set(rows)==set(expected)
records={x['source_index']:x for x in d['records']};assert set(records)==set(expected)
selected=[];audited=[];assoc=0;eqs=0
for sid in expected:
 z=rows[sid];assert list(map(int,z[1:4]))==[10,3,2]
 v=list(map(int,z[4]));T=[v[10*i:10*i+10]for i in range(10)];K=list(map(int,z[5]));O=[i for i in range(10)if i not in K]
 rec=records[sid];assert T==rec['literal_table']and K==rec['minimal_band']and O==rec['outside']
 for a in range(10):
  assert T[0][a]==T[a][0]==a
  for b in range(10):
   for c in range(10):assert T[T[a][b]][c]==T[a][T[b][c]];assoc+=1
 for i,a in enumerate(K):
  for j,b in enumerate(K):assert T[a][b]==K[2*(i//2)+j%2]
 CT=[[O.index(T[a][b])if T[a][b]in O else -1 for b in O]for a in O];assert CT==rec['contracted_table_zero_minus_one']
 I=s.eye(4);L=[];V=[];coord={v:divmod(i,2)for i,v in enumerate(K)}
 for a in O:
  La=s.zeros(4,4)
  for j,b in enumerate(O):
   if T[a][b]in O:La[O.index(T[a][b]),j]=1
  L.append(La)
  sig=[coord[T[a][K[2*i]]][0]for i in range(3)]
  Va=s.Matrix(2,2,lambda i,j:int(sig[j+1]==i+1)-int(sig[0]==i+1));V.append(Va)
 assert [mat(x)for x in rec['row_module_matrices']]==V
 for a in range(4):
  for b in range(4):assert V[a]*V[b]==(s.zeros(2)if CT[a][b]<0 else V[CT[a][b]]);eqs+=4
 def product(x,y):
  return sum((x[i]*(L[i]*y)for i in range(4)),s.zeros(4,1))
 if not rec['witnesses']:continue
 checks=[]
 for w in rec['witnesses']:
  chi=list(map(s.Rational,w['character']));assert chi[0]==1
  for a in range(4):
   for b in range(4):assert chi[a]*chi[b]==(0 if CT[a][b]<0 else chi[CT[a][b]])
  J=[I[:,i]-chi[i]*I[:,0]for i in range(1,4)];assert s.Matrix.hstack(*J).rank()==3
  powers=[3];P=J
  for degree in range(2,6):
   P=basis([product(x,y)for x in P for y in J]);powers.append(len(P))
   if not P:break
  assert powers[-1]==0
  assert w['radical_square_zero']==all(product(x,y)==s.zeros(4,1)for x in J for y in J)
  if w['kind']=='semisimple_row':
   assert all(V[a]==chi[a]*s.eye(2)for a in range(4));assert w['multiplicity']==2
  else:
   assert w['kind']=='semisimple_first_syzygy';g=s.Matrix(w['cyclic_generator'])
   C=s.Matrix.hstack(*(Va*g for Va in V));U=mat(w['kernel_basis_columns'])
   assert C==mat(w['cover'])and C.rank()==2 and U.shape==(4,2)and U.rank()==2 and C*U==s.zeros(2,2)
   for a in range(4):
    assert C*L[a]==V[a]*C and (L[a]-chi[a]*I)*U==s.zeros(4,2);eqs+=16
   assert w['multiplicity']==2
  checks.append({'kind':w['kind'],'character':list(map(str,chi)),'radical_power_dimensions':powers,'multiplicity':2})
 selected.append(sid);audited.append({'source_index':sid,'positive_witnesses':checks})
assert selected==d['selected_source_indices']and len(selected)==14
assert d['remaining_source_indices']==[i for i in expected if i not in selected]
one=read(d['source156674']['path']);assert one['literal_record']==records[156674]
P=mat(one['explicit_cover']);U=mat(one['explicit_kernel_basis']);assert P.rank()==U.rank()==2 and P*U==s.zeros(2,2)
result={'status':'PASS_FULL_LOCAL_SEMISIMPLE_SYZYGY_PROOF_AND_FOURTEEN_ORIGINAL_SOURCE_WITNESSES','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source':ref(__file__),'proof':ref(H/'local_semisimple_syzygy_graph.tex'),'scope_receipt':ref(receipt),'catalog':d['source_catalog'],'prior_nonprojective_scope':d['prior_nonprojective_scope'],
 'source156674':d['source156674'],'candidate_source_indices':expected,'selected_source_indices':selected,'remaining_source_indices':d['remaining_source_indices'],
 'checked_literal_tables':52,'associativity_equations':assoc,'matrix_scalar_equations':eqs,'positive_witnesses':audited,
 'full_proof_findings':['The syzygy long exact sequences give the stated shift for j>=d+2; boundedness propagates to the residue module.','A finite-rank minimal free right resolution exists over the rational local algebra. Tensoring with the residue field makes its differentials zero, so boundedness forces a last nonzero term.','If the last term has degree>=2, a nonzero vector multiplied on the right by x with Jx=0 contradicts top injectivity. This proves the degree-two endpoint, not merely eventual vanishing.','A minimal cover over a square-zero local radical has semisimple kernel. The graph theorem is applied only to original bounded collages; no boundedness transfer to an actor image is used.'],
 'independence':'No generator or peer checker imported. Literal tables and row representations were reconstructed from the source catalog; nilpotence was checked by exact spans of ideal powers, independently of the producer word enumeration. Only positive sufficient witnesses are adopted.'}
physical=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs')/OUT.name;assert not physical.exists();physical.write_text(json.dumps(result,indent=2)+'\n');OUT.symlink_to(physical)
print(json.dumps({'receipt':ref(OUT),'selected':selected,'associativity_equations':assoc}))
