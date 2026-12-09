"""Find a primitive integral top cycle in the40-arrow monoid-labelled seed."""
import collections,itertools,json,math
from pathlib import Path
from flint import fmpz_mat
from certify_five import build
def bezout(a,b):
 if b==0:return (abs(a),1 if a>=0 else -1,0)
 g,x,y=bezout(b,a%b);return g,y,x-(a//b)*y
def main():
 Mdata=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'));M=Mdata['table'];sets=[[1,3],[1,2,11,16,17,20,21],[4,18,19,22],[1,6]];pairs=list(itertools.combinations(range(5),2));hom={(i,i+1):sets[i] for i in range(4)}
 for length in range(2,5):
  for i in range(5-length):hom[i,i+length]=sorted({M[a][b] for a in hom[i,i+length-1] for b in hom[i+length-1,i+length]})
 ar=[(i,i,0) for i in range(5)]+[(i,j,a) for i,j in pairs for a in hom[i,j]];ix={a:i for i,a in enumerate(ar)};table={'profile':[len(hom[p]) for p in pairs],'products':[ix[i,l,M[a][b]] for i,j,a in ar[5:] for k,l,b in ar[5:] if j==k]};_,comp,ch,index,_,_=build(table)
 D=fmpz_mat(len(ch[3]),len(ch[4]))
 for j,w in enumerate(ch[4]):
  faces=[(w[1:],1),(w[:-1],1)]+[(w[:i-1]+(comp[w[i-1],w[i]],)+w[i+1:],(-1)**i) for i in range(1,4)]
  for f,coef in faces:D[index[3][f],j]+=coef
 H,U=D.transpose().hnf(transform=True);rank=sum(any(H[i,j] for j in range(H.ncols())) for i in range(H.nrows()));K=[[int(U[i,j]) for j in range(U.ncols())] for i in range(rank,U.nrows())];assert len(K)==3
 for z in K:assert D*fmpz_mat(len(z),1,z)==fmpz_mat(len(ch[3]),1)
 alpha=[Mdata['cocycle'][ar[a][2]][ar[b][2]] for a,b in ch[2]];square=[alpha[index[2][w[:2]]]*alpha[index[2][w[2:]]] for w in ch[4]];evals=[sum(a*b for a,b in zip(z,square)) for z in K];coeff=[0]*len(K);g=0
 for i,value in enumerate(evals):
  g,p,q=bezout(g,value);coeff=[p*c for c in coeff];coeff[i]+=q
 assert g==1,(evals,g)
 z=[sum(c*K[i][j] for i,c in enumerate(coeff)) for j in range(len(ch[4]))];lookup={tuple(ar[a][2] for a in w):c for w,c in zip(ch[4],z)};A,B,C,E=sets;W=[[lookup[A[0],b,c,E[0]] for c in C] for b in B]
 for ai,a in enumerate(A):
  for di,d in enumerate(E):
   for bi,b in enumerate(B):
    for ci,c in enumerate(C):assert lookup[a,b,c,d]==(-1)**(ai+di)*W[bi][ci]
 result={'status':'PASS','adjacent_sets':sets,'table':table,'monoid_labels':[a[2] for a in ar],'H4_rank_Z':len(K),'kernel_basis':K,'kernel_basis_square_evaluations':evals,'bezout_coefficients':coeff,'four_cycle':z,'W':W,'alpha':alpha,'square':square,'pairing':sum(a*b for a,b in zip(z,square))};Path('FINMON_CP2/acyclic/outputs/seed40_primitive_cycle.json').write_text(json.dumps(result,indent=2)+'\n');print('evals',evals,'coeff',coeff,'W',W)
if __name__=='__main__':main()
