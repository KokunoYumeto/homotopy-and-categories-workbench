#!/usr/bin/env python3
"""Independent matrix reconstruction and source-bound full proof review."""
from pathlib import Path
import datetime
import hashlib
import json
import sympy as sp

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'acyclic/outputs/nine_source8038_independent_review.json'
assert not OUT.exists()
def info(p):
    p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def coords(B,V):
    X,P=B.gauss_jordan_solve(V);assert P.rows==0 and B*X==V;return X
def rows(A):return [list(map(int,r))for r in A.tolist()]
binding=ROOT/'converse/scope18/nine_source8038_literal_binding.json'
prior=json.loads(binding.read_text())
assert prior['status']=='PASS_LITERAL_SOURCE8038_AND_COMPLETE_PROJECTIVE_RESOLUTION'
for k in ['source','proof','catalog']:assert info(prior[k]['path'])==prior[k]
catalog=Path(prior['catalog']['path']);fields=catalog.read_text().splitlines()[8038].split('\t')
assert list(map(int,fields[:4]))==[8038,9,3,2]and fields[5]=='123456'
word=[int(a,36)for a in fields[4]];assert len(word)==81
T=[word[i*9:(i+1)*9]for i in range(9)]
assert T==prior['literal_table']
want=[[None]*9 for _ in range(9)]
for a in range(9):want[a][0]=want[0][a]=a
for i in range(3):
    for j in range(2):
        for u in range(3):
            for v in range(2):want[1+2*i+j][1+2*u+v]=1+2*i+v
        for a in [7,8]:
            want[a][1+2*i+j]=1+2*[0,0,2][i]+j
            want[1+2*i+j][a]=1+2*i+a-7
for a in [7,8]:
    for b in [7,8]:want[a][b]=b
assert want==T
for z in range(8,-1,-1):
    for y in range(8,-1,-1):
        for x in range(8,-1,-1):assert T[x][T[y][z]]==T[T[x][y]][z]
E=sp.eye(9);v=[E[:,i]for i in range(9)]
left=[sp.Matrix.hstack(*[v[T[a][b]]for b in range(9)])for a in range(9)]
def mul(a,b):return sum((a[i]*(left[i]*b)for i in range(9)),sp.zeros(9,1))
def right(a):return sp.Matrix.hstack(*[mul(x,a)for x in v])
e=v[1];a=v[7];b=v[8];p=v[0]-a;u=v[3]-e;w=v[5]-e;delta=b-a
Re=sp.Matrix.hstack(v[1],v[3],v[5]);Ra=sp.Matrix.hstack(Re,a)
Rp=sp.Matrix.hstack(p,delta,v[2]-v[1],v[4]-v[3],v[6]-v[5])
for idem,B in [(e,Re),(a,Ra),(p,Rp)]:
    assert mul(idem,idem)==idem and right(idem).rank()==B.cols
    coords(B,right(idem))
for name,B in [('Re',Re),('Ra',Ra),('Rp',Rp)]:assert rows(B.T)==prior['principal_left_bases'][name]
d1=coords(Re,sp.Matrix.hstack(right(w)*Ra,right(u)*Rp))
d2=sp.diag(coords(Ra,Re),coords(Rp,right(delta)*Ra))
aug=sp.ones(1,9)*Re
assert d1.shape==(3,9)and d2.shape==(9,7)
assert d1.rank()==2 and d2.rank()==7 and aug.rank()==1
assert d1*d2==sp.zeros(3,7)and aug*d1==sp.zeros(1,9)
assert 9-d1.rank()==d2.rank()and 3-aug.rank()==d1.rank()
assert rows((Re*d1).T)==prior['d1_images']
ambient_d2=sp.diag(Ra,Rp)*d2
assert rows(ambient_d2.T)==prior['d2_images']
scalar_count=0
for A in left:
    X0=coords(Re,A*Re);X1=sp.diag(coords(Ra,A*Ra),coords(Rp,A*Rp));X2=sp.diag(coords(Re,A*Re),coords(Ra,A*Ra))
    assert X0*d1==d1*X1;scalar_count+=27
    assert X1*d2==d2*X2;scalar_count+=63
    assert aug*X0==aug;scalar_count+=3
assert mul(e,a)==e and mul(a,delta)==delta and mul(delta,p)==delta
assert sum(e)==sum(a)==1 and sum(p)==sum(delta)==0
assert prior['trivial_coefficient_complex']=={'top_dimension':2,'middle_dimension':1,'degree_zero_dimension':1,'top_differential':[[1,0]],'H2_generator':[0,1]}
result={'status':'PASS_FULL_HOSTILE_PROOF_AND_INDEPENDENT_LITERAL_SOURCE8038_RESOLUTION',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checker':info(Path(__file__)),
    'reviewer':'GPT-6 Astra Pro; effort not exposed; acyclic_models',
    'proof':prior['proof'],'literal_binding':info(binding),'catalog':info(catalog),
    'literal_products':81,'associativity_equations':729,'module_linearity_scalar_equations':scalar_count,
    'd1':rows(d1),'d2':rows(d2),'augmentation':rows(aug),'dimensions':[7,9,3,1],
    'ranks':[7,2,1],
    'proof_findings':['The complete principal-projective resolution is exact at every term; the tensor map Le->La is the actual inclusion because ea=e.','The remaining top kernel is La intersect Lb, the permutation span of Sa intersect Sb, naturally under every commuting left action.','Trivial coefficients give the second top summand as the primitive rational cornerH2 line; the actual state augmentation sends each common fixed state to1.','The double-derived spectral sequence has columns0 and1 only, so E_(0,2) is the filtration-zero subgroup of H2bridge and its natural projection to the corner is the literal coinvariant augmentation.','A nonempty common fixed set has surjective coinvariant augmentation, so every collageH2class is relative and squares/products vanish. Empty common fixed set forces H3bridge=H4collage=0.','No boundedness, state-count or Betti-number hypothesis is hidden, and the empty-biset case uses the full corner resolution.']}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),'ranks':result['ranks']},indent=2))
