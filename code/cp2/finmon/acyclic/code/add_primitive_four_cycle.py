"""Attach a saturated integral fourth-cycle generator to a literal category.
This is a certificate producer; check_cp2_five_integral.py independently
rebuilds and verifies its proposed cycle, homology and square.
"""
import argparse,hashlib,itertools,json
from pathlib import Path
from flint import fmpz_mat
from certify_five import build
def main():
 p=argparse.ArgumentParser();p.add_argument('candidate');p.add_argument('output');a=p.parse_args();data=json.loads(Path(a.candidate).read_text());_,T,ch,ix,_,_=build(data['table']);D=fmpz_mat(len(ch[3]),len(ch[4]))
 for j,w in enumerate(ch[4]):
  faces=[(w[1:],1),(w[:-1],1)]+[(w[:i-1]+(T[w[i-1],w[i]],)+w[i+1:],(-1)**i) for i in range(1,4)]
  for f,c in faces:D[ix[3][f],j]+=c
 H,U=D.transpose().hnf(transform=True);rank=sum(any(H[i,j] for j in range(H.ncols())) for i in range(H.nrows()));assert len(ch[4])-rank==1
 z=[int(U[rank,j]) for j in range(U.ncols())];assert D*fmpz_mat(len(z),1,z)==fmpz_mat(len(ch[3]),1)
 monoid=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'));labels=data['monoid_labels'];alpha=[monoid['cocycle'][labels[x]][labels[y]] for x,y in ch[2]];sq=[alpha[ix[2][w[:2]]]*alpha[ix[2][w[2:]]] for w in ch[4]];pair=sum(a*b for a,b in zip(z,sq));assert abs(pair)==1,pair
 z=[pair*a for a in z];data['preserved_four_cycle']=z;data['cycle_source']='Primitive zero row of the unimodular row-Hermite transform of the transposed fourth boundary; orientation chosen for square+1';data['original_candidate_sha256']=hashlib.sha256(Path(a.candidate).read_bytes()).hexdigest();Path(a.output).write_text(json.dumps(data,indent=2)+'\n');print(json.dumps({'status':'PRODUCED','four_cycle_length':len(z),'nonzero_coefficients':sum(c!=0 for c in z),'original_square_pairing':pair,'oriented_pairing':1}))
if __name__=='__main__':main()
