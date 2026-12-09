"""Independent full integral nerve/cup verification for a five-object table.
No constructor, search, or prior homology routine is imported.
"""
import argparse,hashlib,itertools,json,time
from pathlib import Path
from flint import fmpz_mat
def matrix(rows,columns):
 return fmpz_mat(rows,len(columns),[columns[j].get(i,0) for i in range(rows) for j in range(len(columns))])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('candidate');ap.add_argument('output');a=ap.parse_args();start=time.monotonic();input_path=Path(a.candidate);D=json.loads(input_path.read_text());P=D['table']['profile'];pairs=list(itertools.combinations(range(5),2));source=list(range(5));target=list(range(5))
 for (i,j),size in zip(pairs,P):source.extend([i]*size);target.extend([j]*size)
 n=len(source);values=iter(D['table']['products']);T=[[-1]*n for _ in range(n)]
 for x in range(n):
  for y in range(n):
   if target[x]!=source[y]:continue
   z=y if x<5 else x if y<5 else next(values);assert 0<=z<n and source[z]==source[x] and target[z]==target[y];T[x][y]=z
 try:next(values);raise AssertionError('extra product')
 except StopIteration:pass
 assoc=0
 for x in range(n):
  assert T[source[x]][x]==x and T[x][target[x]]==x
  for y in range(n):
   if T[x][y]<0:continue
   for z in range(n):
    if T[y][z]<0:continue
    assert T[T[x][y]][z]==T[x][T[y][z]];assoc+=1
 chains={0:[(i,) for i in range(5)],1:[(i,) for i in range(5,n)]}
 for d in range(2,6):chains[d]=[w+(x,) for w in chains[d-1] for x in range(5,n) if target[w[-1]]==source[x]]
 assert not chains[5];index={d:{w:i for i,w in enumerate(ws)} for d,ws in chains.items()};boundaries={};columns={}
 for d in range(1,5):
  cols=[]
  for w in chains[d]:
   entries={}
   if d==1:entries={source[w[0]]:-1,target[w[0]]:1}
   else:
    fs=[(w[1:],1),(w[:-1],(-1)**d)]
    for j in range(1,d):fs.append((w[:j-1]+(T[w[j-1]][w[j]],)+w[j+1:],(-1)**j))
    for f,c in fs:
     i=index[d-1][f];entries[i]=entries.get(i,0)+c
    entries={i:c for i,c in entries.items() if c}
   cols.append(entries)
  columns[d]=cols;boundaries[d]=matrix(len(chains[d-1]),cols)
 for d in range(1,4):assert boundaries[d]*boundaries[d+1]==fmpz_mat(len(chains[d-1]),len(chains[d+1]))
 smith={};ranks={}
 for d,B in boundaries.items():
  normal=B.snf();diag=[abs(int(normal[i,i])) for i in range(min(normal.nrows(),normal.ncols())) if normal[i,i]];smith[d]=diag;ranks[d]=len(diag)
 homology=[]
 for d in range(5):homology.append({'free_rank':len(chains[d])-ranks.get(d,0)-ranks.get(d+1,0),'torsion':[v for v in smith.get(d+1,[]) if v>1]})
 assert homology==[{'free_rank':r,'torsion':[]} for r in (1,0,1,0,1)],homology
 monoid_path=Path('FINMON_CP2/monoid/certificates/cp23_literal.json');monoid=json.loads(monoid_path.read_text());labels=D['monoid_labels'];M=monoid['table'];assert len(labels)==n
 for x in range(n):
  for y in range(n):
   if T[x][y]>=0:assert labels[T[x][y]]==M[labels[x]][labels[y]]
 alpha=[int(monoid['cocycle'][labels[x]][labels[y]]) for x,y in chains[2]]
 for col in columns[3]:assert sum(alpha[i]*c for i,c in col.items())==0
 word_index={tuple(labels[x] for x in w):i for i,w in enumerate(chains[4])};assert len(word_index)==len(chains[4]);z=[0]*len(chains[4])
 if 'preserved_four_cycle' in D:
  z=D['preserved_four_cycle'];assert len(z)==len(chains[4]) and all(isinstance(c,int) for c in z)
 else:
  for lead,w,c in monoid['bar_comparison'][4][0]:z[word_index[tuple(w)]]+=c
 assert boundaries[4]*fmpz_mat(len(z),1,z)==fmpz_mat(len(chains[3]),1)
 square=[alpha[index[2][w[:2]]]*alpha[index[2][w[2:]]] for w in chains[4]];pairing=sum(x*y for x,y in zip(z,square));assert abs(pairing)==1
 witness=[0]*len(chains[2])
 for w,c in zip(chains[4],z):witness[index[2][w[:2]]]+=c*alpha[index[2][w[2:]]]
 assert boundaries[2]*fmpz_mat(len(witness),1,witness)==fmpz_mat(len(chains[1]),1)
 assert sum(x*y for x,y in zip(alpha,witness))==pairing
 result={'status':'PASS','objects':5,'arrows':n,'f_vector':[len(chains[d]) for d in range(5)],'homology_Z':homology,'boundary_ranks':ranks,'smith_nonzero_diagonals':smith,'associativity_equations':assoc,'cocycle_equations':len(chains[3]),'primitive_square_pairing':pairing,'source':source,'target':target,'chronological_composition':T,'alpha':alpha,'two_cycle':witness,'four_cycle':z,'cup_square':square,'input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),'monoid_input_sha256':hashlib.sha256(monoid_path.read_bytes()).hexdigest(),'seconds':time.monotonic()-start}
 Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source','target','chronological_composition','alpha','two_cycle','four_cycle','cup_square','smith_nonzero_diagonals')},indent=2))
if __name__=='__main__':main()
