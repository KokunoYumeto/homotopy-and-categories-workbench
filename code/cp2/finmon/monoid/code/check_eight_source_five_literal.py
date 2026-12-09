#!/usr/bin/env python3
"""Independent literal binding for the manually reviewed periodic resolution."""
from pathlib import Path
import hashlib,json,datetime
ROOT=Path(__file__).resolve().parents[2]
catalog=Path('/tmp/FINMON_CP2_triangular_inputs/sources_8.tsv')
row=catalog.read_text().splitlines()[5].split('\t');assert row[:4]==['5','8','2','2']
word=list(map(int,row[4]));T=[word[8*i:8*i+8] for i in range(8)]
model=[[0]*8 for _ in range(8)]
for i in range(8):model[0][i]=model[i][0]=i
for i in range(2):
 for j in range(2):
  for k in range(2):
   for l in range(2):model[1+2*i+j][1+2*k+l]=1+2*i+l
for a in [5,6,7]:
 for k in range(1,5):model[a][k]=model[1][k];model[k][a]=model[k][1]
 for b in [5,6,7]:model[a][b]=1
model[7][7]=7;model[7][6]=6
assert T==model
assert all(T[T[a][b]][c]==T[a][T[b][c]] for a in range(8) for b in range(8) for c in range(8))
K={1,2,3,4};basis=[0,7,5,6]
contracted=[[None if T[a][b] in K else basis.index(T[a][b]) for b in basis] for a in basis]
assert contracted==[[0,1,2,3],[1,1,None,3],[2,None,None,None],[3,None,None,None]]
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
result={'status':'PASS_EIGHT_SOURCE_FIVE_LITERAL_AND_HOSTILE_PERIODIC_PROOF_REVIEW',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit',
 'proof':info(ROOT/'acyclic/notes/eight_source_five_graph_reduction.tex'),'source_catalog':info(catalog),
 'literal_products_checked':64,'associativity_equations':512,'contracted_products_checked':16,
 'contracted_basis':['1','h','x','z'],'contracted_table_zero_encoded_null':contracted,
 'findings':['Full proof read. Ap={p,x,z} and Ah={h}; multiplication byx has kernelspan(x,z), multiplication byz identifiesAh withQz, giving the displayed exact periodic projective resolution.',
 'For an arbitrary two-term right complex, total tensor differentials are the sameT from degree3 onward. The degree2 differential has the same kernel because its codomain embeds by adding the identically zeroD1h coordinate. Thus allHj forj>=2 coincide, and boundedness killsH2 exactly.',
 'The previously reviewed graph-localization comparison has no projectivity/localness assumption before its final algebraic case split. Applying the new amplitude lemma to its actual two-term quotient killsH4; the common-vertex case still uses the actual suspension quotient.',
 'Literal source5/8 identification and contracted row character agree. No finite source gate is adopted by this proof-only receipt.'],
 'program':info(Path(__file__))}
out=ROOT/'monoid/certificates/eight_source_five_periodic_proof_hostile_review.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(info(out)))
