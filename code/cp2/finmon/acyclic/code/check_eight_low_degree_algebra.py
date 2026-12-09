#!/usr/bin/env python3
"""Literal tables and all-degree triangular resolutions for sources7/18."""
from pathlib import Path
import datetime
import hashlib
import json
import sympy as sp

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'acyclic/outputs/eight_low_degree_quotients_literal_binding.json'
assert not OUT.exists()
def info(p):
    p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def coords(B,V):
    C,P=B.gauss_jordan_solve(V);assert P.rows==0 and B*C==V;return C
def rows(A):return [list(map(int,row)) for row in A.tolist()]

catalog=Path('/tmp/FINMON_CP2_triangular_inputs/sources_8.tsv')
lines=catalog.read_text().splitlines();records=[]
for sid,outside in [(7,[[1,1,1],[1,1,1],[5,6,7]]),(18,[[1,1,1],[1,1,6],[5,6,7]])]:
    fs=lines[sid].split('\t');assert list(map(int,fs[:4]))==[sid,8,2,2]
    word=list(map(int,fs[4]));T=[word[8*i:8*(i+1)] for i in range(8)]
    want=[[None]*8 for _ in range(8)]
    for a in range(8):want[a][0]=want[0][a]=a
    for i in range(2):
        for j in range(2):
            k=1+2*i+j
            for u in range(2):
                for v in range(2):want[k][1+2*u+v]=1+2*i+v
            for a in [5,6,7]:want[a][k]=1+j;want[k][a]=1+2*i
    for i,a in enumerate([5,6,7]):
        for j,b in enumerate([5,6,7]):want[a][b]=outside[i][j]
    assert T==want
    for a in range(8):
        for b in range(8):
            for c in range(8):assert T[T[a][b]][c]==T[a][T[b][c]]
    eye=sp.eye(8);v=[eye[:,i] for i in range(8)]
    left=[sp.Matrix.hstack(*[v[T[a][b]] for b in range(8)]) for a in range(8)]
    def mult(a,b):return sum((a[i]*(left[i]*b) for i in range(8)),sp.zeros(8,1))
    def L(a):return sum((a[i]*left[i] for i in range(8)),sp.zeros(8,8))
    def right(a):return sp.Matrix.hstack(*[mult(w,a) for w in v])
    e=v[1];h=v[7]-e;p=v[0]-h;za=v[5]-e;zb=v[6]-e
    assert mult(h,h)==h and mult(p,p)==p and mult(h,p)==mult(p,h)==sp.zeros(8,1)
    for k in range(1,5):assert mult(h,v[k])==mult(v[k],h)==sp.zeros(8,1)
    Rh=sp.Matrix.hstack(h) if sid==7 else sp.Matrix.hstack(h,zb)
    Rp=sp.Matrix.hstack(p,*v[1:5],za,zb) if sid==7 else sp.Matrix.hstack(p,*v[1:5],za)
    B=sp.Matrix.hstack(p,*v[1:5])
    assert right(h).rank()==Rh.cols and right(p).rank()==Rp.cols
    assert coords(Rh,right(h)).rows==Rh.cols and coords(Rp,right(p)).rows==Rp.cols
    assert L(p)*Rh==sp.zeros(8,Rh.cols)
    assert L(p)*Rp==B*coords(B,L(p)*Rp)
    full=sp.Matrix.hstack(Rp,Rh);assert abs(full.det())==1
    rho=[0,1,2,3,4,1,1,1]
    P=[[b if a==0 else a if b==0 else 1+2*((a-1)//2)+(b-1)%2 for b in range(5)]for a in range(5)]
    for a in range(8):
        for b in range(8):assert rho[T[a][b]]==P[rho[a]][rho[b]]
    for a in range(5):
        for b in range(5):assert mult(B[:,a],B[:,b])==B[:,P[a][b]]
    quotient=sp.zeros(5,8)
    for a in range(8):quotient[rho[a],a]=1
    d0=quotient*Rp;assert d0.rank()==5
    acts0=[coords(Rp,A*Rp) for A in left]
    acts_h=[coords(Rh,A*Rh) for A in left]
    if sid==7:
        d1=coords(Rp,sp.Matrix.hstack(za,zb));d2=sp.zeros(2,0)
        acts1=[sp.diag(A,A) for A in acts_h]
        assert d1.rank()==2 and d0*d1==sp.zeros(5,2)
        assert len(d1.nullspace())==0 and Rp.cols-d0.rank()==d1.rank()
    else:
        x=zb;z=za
        assert mult(x,x)==sp.zeros(8,1) and mult(h,x)==mult(x,h)==x
        assert mult(x,z)==sp.zeros(8,1) and mult(h,z)==z
        d1=coords(Rp,right(z)*Rh);d2=coords(Rh,right(x)*Rh)
        acts1=acts_h
        assert d1.rank()==d2.rank()==1 and d1*d2==sp.zeros(Rp.cols,2)
        assert d2*d2==sp.zeros(2,2) and len(d2.nullspace())==1
        assert Rp.cols-d0.rank()==1 and d0*d1==sp.zeros(5,2)
        assert d2.columnspace()[0]==d1.nullspace()[0]==d2.nullspace()[0]
    linear=0
    for a in range(8):
        assert acts0[a]*d1==d1*acts1[a];linear+=d1.rows*d1.cols
        if sid==18:assert acts1[a]*d2==d2*acts1[a];linear+=4
    for j in range(5):
        A=coords(Rp,right(B[:,j])*Rp)
        assert A*d1==d1*(sp.eye(d1.cols) if j==0 else sp.zeros(d1.cols))
    for z in ([za,zb] if sid==7 else [za]):
        assert mult(h,z)==z and mult(z,p)==z
        for k in range(1,5):assert mult(z,v[k])==sp.zeros(8,1)
    assert (sp.ones(1,8)*Rh)==sp.zeros(1,Rh.cols)
    records.append({'source_index':sid,'literal_table':T,'literal_products':64,'associativity_equations':512,
                    'quotient_products':64,'full_integral_basis_determinant':int(full.det()),
                    'Rh_basis':rows(Rh),'Rp_basis':rows(Rp),'B_basis':rows(B),
                    'd0':rows(d0),'d1':rows(d1),'d2_periodic':rows(d2),
                    'left_linearity_scalar_equations':linear,'right_B_linearity_generators':5,
                    'all_degree_exactness':'finite_injection' if sid==7 else 'ker_z=im_x=ker_x; repeated x differential'})

proof=ROOT/'acyclic/notes/eight_triangular_low_degree_quotients.tex'
result={'status':'PASS_LITERAL_EIGHT_SOURCE7_AND18_TRIANGULAR_BIMODULES_AND_COMPLETE_RESOLUTIONS',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':info(Path(__file__)),
        'proof':info(proof),'catalog':info(catalog),'records':records,
        'literal_products':128,'associativity_equations':1024,'quotient_products':128,
        'scope':'Exact algebra and complete projective resolution checks. The actual set quotient and low-degree derived comparison are proved in the linked manuscript and require their separate hostile proof reviews; no engine omission is asserted.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT)},indent=2))
