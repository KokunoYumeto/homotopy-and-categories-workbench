#!/usr/bin/env python3
"""Independent full normalized integral chains through degree3 on21 frontiers."""
from pathlib import Path
from datetime import datetime,timezone
import flint,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
old=BASE/'small_control_frontier_low_homology.json'
assert ref(old)['sha256']=='a858ee8c79d6449f16ce2bf1768d9810f72a4ab89f9d88db5e3c7000dd6f51fe'
data=json.loads(old.read_text());assert len(data['records'])==21
chain_path=BASE/'small_control_frontier_integral_chains.jsonl.gz';assert not chain_path.exists()
records=[]
with gzip.open(chain_path,'wt') as out:
 for item in data['records']:
  literal=item['literal'];n=len(literal['source']);s=list(map(int,literal['source']));t=list(map(int,literal['target']))
  T=[[(-1 if z=='.' else ord(z)-48) for z in literal['composition'][n*i:n*(i+1)]] for i in range(n)]
  chains=[[(0,),(1,)],[(a,) for a in range(2,n)]]
  for degree in (2,3):chains.append([x+(b,) for x in chains[-1] for b in range(2,n) if t[x[-1]]==s[b]])
  boundaries=[];triples=[];ranks=[];diagonals=[]
  for degree in (1,2,3):
   indices={c:i for i,c in enumerate(chains[degree-1])};B=flint.fmpz_mat(len(indices),len(chains[degree]));entries=[]
   for col,c in enumerate(chains[degree]):
    if degree==1:faces=[((t[c[0]],),1),((s[c[0]],),-1)]
    else:
     faces=[(c[1:],1),(c[:-1],(-1)**degree)]
     for j in range(degree-1):
      z=T[c[j+1]][c[j]]
      if z>=2:faces.append((c[:j]+(z,)+c[j+2:],(-1)**(j+1)))
    combined={}
    for face,a in faces:
     row=indices[face];combined[row]=combined.get(row,0)+a
    for row,a in combined.items():
     if a:B[row,col]=a;entries.append([row,col,a])
   if boundaries:assert boundaries[-1]*B==flint.fmpz_mat(boundaries[-1].nrows(),B.ncols())
   D=B.snf();diag=[abs(int(D[j,j])) for j in range(min(D.nrows(),D.ncols())) if D[j,j]]
   assert all(diag[j+1]%diag[j]==0 for j in range(len(diag)-1))
   boundaries.append(B);triples.append(entries);ranks.append(len(diag));diagonals.append(diag)
  betti=[len(chains[0])-ranks[0],len(chains[1])-ranks[0]-ranks[1],len(chains[2])-ranks[1]-ranks[2]]
  torsion=[[d for d in diagonal if d>1] for diagonal in diagonals]
  # ker(d_k) is saturated, and im(d_k) is free; coker(d_{k+1})
  # is an extension of H_k by a free group, hence has the same torsion.
  receipt={'certificate_index':item['certificate_index'],'source_local_index':item['source_local_index'],
           'right_index':item['right_index'],'chain_dimensions':[len(c) for c in chains],
           'boundary_ranks':ranks,'smith_nonzero_diagonals':diagonals,
           'integral_betti_through2':betti,'integral_torsion_through2':torsion}
  payload={'receipt':receipt,'literal':literal,'chains':chains,'boundary_sparse_entries':triples}
  encoded=json.dumps(payload,separators=(',',':'))+'\n';out.write(encoded)
  receipt['full_chain_record_sha256']=hashlib.sha256(encoded.encode()).hexdigest();records.append(receipt)
  print(json.dumps({'record':item['certificate_index'],'source':item['source_local_index'],'betti':betti,'torsion':torsion}),flush=True)
result={'status':'PASS_COMPLETE_INTEGRAL_H0_H1_H2_OF21_SQUARE_FRONTIERS',
        'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),'input':ref(old),
        'full_literal_chains':ref(chain_path),'records':records,
        'scope':'All normalized integral chains and boundaries through degree3 are written. No higher-homology, rational-square, or CP2 exclusion is inferred.'}
p=BASE/'small_control_frontier_integral_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
