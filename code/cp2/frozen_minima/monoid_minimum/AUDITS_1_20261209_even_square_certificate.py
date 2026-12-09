#!/usr/bin/env python3
"""Finite exact prefixes proving the integral square is divisible by two."""
import json,importlib.util
from pathlib import Path
import numpy as np,sympy as sp
ROOT=Path(__file__).parent

def own(name,file):
 spec=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
alg=own('own_alg_even','AUDITS_1_20261209_monoid_resolution.py');ch=own('own_ch_even','AUDITS_1_20261209_category_arithmetic.py')


def make(z,required_multiple=2):
 M=alg.Monoid(z);acts=[np.ones((1,1),dtype=object)for _ in range(M.n)];K=np.ones((1,1),dtype=object);levels=[]
 for degree in range(6):
  P,Q,S,ker,proj,nxt=M.cover(acts);levels.append({'P':P,'Q':Q,'section':S,'kernel':ker,'projection':proj,'D':K@Q});K=ker;acts=nxt
 D=alg.tor_complex(M,levels);inc,pr,_=ch.unit_contract(D)
 alpha=pr[2][0,:];z2=inc[2][:,0];beta=pr[4][0,:]
 sq,values,lifts=alg.cup_square(M,levels,alpha,inc[4][:,0]);assert abs(sq)==required_multiple
 rhs=sp.Matrix((np.array(values,dtype=object)-sq*beta).tolist());v,params=sp.Matrix(D[4].T.tolist()).gauss_jordan_solve(rhs);v=v.subs({p:0 for p in params});assert all(x.q==1 for x in v)
 cert={'class':z['isomorphism_class'],'candidate_index':z['candidate_index'],'size':M.n,
  'projectives':[lev['P']['idempotents']for lev in levels],
  'differentials':[lev['D']for lev in levels],'kernel_bases':[lev['kernel']for lev in levels],
  'cover_sections':[lev['section']for lev in levels],'kernel_projections':[lev['projection']for lev in levels],
  'cocycle2':alpha,'cycle2':z2,'cocycle4':beta,'square_values':values,'square_lifts':lifts,'square_multiple':sq,
  'coboundary3':[int(x)for x in v],'scope':'exact through degree five; no termination assertion'}
 return alg.jsonable(cert)


def verify(z,c,required_multiple=2):
 M=alg.Monoid(z);Ps=[M.projective(es)for es in c['projectives']];assert len(Ps)==6
 Ds=[np.array(a,dtype=object).reshape(1 if n==0 else Ps[n-1]['dimension'],Ps[n]['dimension'])for n,a in enumerate(c['differentials'])]
 Ks=[np.array(a,dtype=object).reshape(Ps[n]['dimension'],-1)for n,a in enumerate(c['kernel_bases'])]
 projs=[np.array(a,dtype=object).reshape(Ks[n].shape[1],Ps[n]['dimension'])for n,a in enumerate(c['kernel_projections'])]
 for n in range(6):
  Q=Ds[n]if n==0 else projs[n-1]@Ds[n];S=np.array(c['cover_sections'][n],dtype=object).reshape(Ps[n]['dimension'],Q.shape[0])
  assert np.array_equal(Q@S,np.eye(Q.shape[0],dtype=object))
  assert not np.any(Q@Ks[n]);assert np.array_equal(projs[n]@Ks[n],np.eye(Ks[n].shape[1],dtype=object))
  assert np.array_equal(S@Q+Ks[n]@projs[n],np.eye(Ps[n]['dimension'],dtype=object))
  if n:assert np.array_equal(Ks[n-1]@Q,Ds[n])and not np.any(Ds[n-1]@Ds[n])
  for m in range(M.n):
   target=np.ones((1,1),dtype=object)if n==0 else Ps[n-1]['actions'][m]
   assert np.array_equal(Ds[n]@Ps[n]['actions'][m],target@Ds[n])
 levels=[{'P':P,'D':D}for P,D in zip(Ps,Ds)];T=alg.tor_complex(M,levels)
 alpha=np.array(c['cocycle2'],dtype=object);z2=np.array(c['cycle2'],dtype=object);beta=np.array(c['cocycle4'],dtype=object)
 assert not np.any(alpha@T[3])and not np.any(T[2]@z2)and int(alpha@z2)==1
 assert not np.any(beta@T[5])
 scalar=alg.augment_functional(Ps[2],alpha);Fs=[np.array(a,dtype=object)for a in c['square_lifts']]
 for n,F in enumerate(Fs):
  expected=scalar.reshape(1,-1)if n==0 else Fs[n-1]@Ds[n+2]
  assert np.array_equal(Ds[n]@F,expected)
  for m in range(M.n):assert np.array_equal(F@Ps[n+2]['actions'][m],Ps[n]['actions'][m]@F)
 vals=[]
 for e,off in zip(Ps[4]['idempotents'],Ps[4]['offsets'][:-1]):vals.append(int(scalar@Fs[2][:,off+M.ideals[e].index(e)]))
 assert vals==c['square_values'];assert abs(c['square_multiple'])==required_multiple
 assert np.array_equal(np.array(vals,dtype=object)-c['square_multiple']*beta,np.array(c['coboundary3'],dtype=object)@T[4]),'false integral square cochain identity'
 alg.group_certificate(M)


def main():
 records=json.loads((ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').read_text())['records'];out=[]
 for cid in [6,7]:
  z=next(z for z in records if z['isomorphism_class']==cid);c=make(z);verify(z,c);out.append(c);print(cid,c['square_multiple'],flush=True)
 (ROOT/'AUDITS_1_20261209_even_square_certificate_result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
