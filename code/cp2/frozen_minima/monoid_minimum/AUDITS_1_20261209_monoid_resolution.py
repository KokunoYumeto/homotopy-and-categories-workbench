#!/usr/bin/env python3
"""Independently constructed integral projective resolutions from literal tables.

Projectives are the left ideals Z[M e] for idempotents e. Each cover is checked
as an integral lattice surjection. Kernels use explicit unimodular operations.
Failure to finish is reported as failure, never as bounded homology evidence.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form


def diagonal_units(A):
    A=np.array(A,dtype=object).copy()
    nr,nc=A.shape
    U=np.eye(nr,dtype=object)
    V=np.eye(nc,dtype=object)
    Vinv=np.eye(nc,dtype=object)
    rank=0
    while rank<min(nr,nc):
        unit=np.argwhere((A[rank:,rank:]==1)|(A[rank:,rank:]==-1))
        if not len(unit):
            assert not np.any(A[rank:,rank:]), 'nonunit residual: unsupported integral elimination'
            break
        r,c=map(lambda x:int(x)+rank,unit[0])
        A[[rank,r],:]=A[[r,rank],:]
        U[[rank,r],:]=U[[r,rank],:]
        A[:,[rank,c]]=A[:,[c,rank]]
        V[:,[rank,c]]=V[:,[c,rank]]
        Vinv[[rank,c],:]=Vinv[[c,rank],:]
        if A[rank,rank]==-1:
            A[rank,:]*=-1
            U[rank,:]*=-1
        for j in range(rank+1,nc):
            q=int(A[rank,j])
            if q:
                A[:,j]-=q*A[:,rank]
                V[:,j]-=q*V[:,rank]
                Vinv[rank,:]+=q*Vinv[j,:]
        for i in range(rank+1,nr):
            q=int(A[i,rank])
            if q:
                A[i,:]-=q*A[rank,:]
                U[i,:]-=q*U[rank,:]
        rank+=1
    return rank,U,V,Vinv,A


def hnf(A):
    if A.shape[1]==0:
        return np.zeros((A.shape[0],0),dtype=object)
    return np.array(hermite_normal_form(sp.Matrix(A.tolist())).tolist(),dtype=object).reshape(A.shape[0],-1)


class Monoid:
    def __init__(self,data):
        self.t=np.array(data['table'],dtype=int)
        self.n=len(self.t)
        self.one=int(data['identity'])
        assert self.t.shape==(self.n,self.n)
        assert self.t.min()>=0 and self.t.max()<self.n
        assert np.array_equal(self.t[self.one,:],np.arange(self.n))
        assert np.array_equal(self.t[:,self.one],np.arange(self.n))
        for a in range(self.n):
            for b in range(self.n):
                assert np.array_equal(self.t[self.t[a,b],:],self.t[a,self.t[b,:]]), 'associativity'
        self.idems=[e for e in range(self.n) if self.t[e,e]==e]
        self.ideals={e:sorted(set(self.t[:,e])) for e in self.idems}
        self.idems.sort(key=lambda e:(len(self.ideals[e]),e))
        self.actions={}
        for e in self.idems:
            xs=self.ideals[e]
            pos={x:k for k,x in enumerate(xs)}
            mats=[]
            for a in range(self.n):
                mat=np.zeros((len(xs),len(xs)),dtype=object)
                for k,x in enumerate(xs):
                    mat[pos[self.t[a,x]],k]=1
                mats.append(mat)
            self.actions[e]=mats

    def projective(self,es):
        sizes=[len(self.ideals[e]) for e in es]
        offsets=np.cumsum([0]+sizes).tolist()
        acts=[np.zeros((sum(sizes),sum(sizes)),dtype=object) for _ in range(self.n)]
        for e,left,right in zip(es,offsets[:-1],offsets[1:]):
            for a in range(self.n):
                acts[a][left:right,left:right]=self.actions[e][a]
        return {'idempotents':list(es),'offsets':offsets,'actions':acts,'dimension':sum(sizes)}

    def block_map(self,e,v,actions):
        # v=e.v is the image of the distinguished generator e. The basis
        # element x in M e maps to x.v; this is well-defined and M-linear.
        assert np.array_equal(actions[e]@v,v)
        return np.column_stack([actions[x]@v for x in self.ideals[e]])

    def cover(self,actions):
        dim=actions[0].shape[0]
        span=np.zeros((dim,0),dtype=object)
        blocks=[]
        es=[]
        chosen=[]
        for e in self.idems:
            for k in range(dim):
                v=actions[e][:,k]
                if not np.any(v):
                    continue
                block=self.block_map(e,v,actions)
                candidate=hnf(np.column_stack([span,block]))
                if not np.array_equal(candidate,span):
                    es.append(e);blocks.append(block);chosen.append(v.copy())
                    span=candidate
                if span.shape==(dim,dim) and np.array_equal(span,np.eye(dim,dtype=object)):
                    break
            if span.shape==(dim,dim) and np.array_equal(span,np.eye(dim,dtype=object)):
                break
        assert span.shape==(dim,dim) and np.array_equal(span,np.eye(dim,dtype=object)), 'cover not surjective'
        # Remove any block whose deletion preserves the full integral lattice.
        for k in reversed(range(len(blocks))):
            keep=[b for j,b in enumerate(blocks) if j!=k]
            alt=np.column_stack(keep) if keep else np.zeros((dim,0),dtype=object)
            hh=hnf(alt)
            if hh.shape==(dim,dim) and np.array_equal(hh,np.eye(dim,dtype=object)):
                del blocks[k];del es[k];del chosen[k]
        P=self.projective(es)
        Q=np.column_stack(blocks)
        for a in range(self.n):
            assert np.array_equal(Q@P['actions'][a],actions[a]@Q), 'nonlinear projective map'
        rank,U,V,Vinv,R=diagonal_units(Q)
        assert rank==dim and np.array_equal(U@Q@V,R)
        assert np.array_equal(V@Vinv,np.eye(len(V),dtype=object))
        section=V[:,:dim]@U
        assert np.array_equal(Q@section,np.eye(dim,dtype=object))
        kernel=V[:,dim:]
        projection=Vinv[dim:,:]
        assert not np.any(Q@kernel)
        assert np.array_equal(projection@kernel,np.eye(kernel.shape[1],dtype=object))
        # The full identity proves exactness integrally, not just over Q.
        assert np.array_equal(section@Q+kernel@projection,np.eye(Q.shape[1],dtype=object))
        nextacts=[projection@a@kernel for a in P['actions']]
        for a in range(self.n):
            assert np.array_equal(kernel@nextacts[a],P['actions'][a]@kernel)
        return P,Q,section,kernel,projection,nextacts


def group_certificate(M):
    known=set(M.idems)
    events=[{'idempotent':e} for e in sorted(known)]
    changed=True
    while changed:
        changed=False
        for a in range(M.n):
            for b in range(M.n):
                c=int(M.t[a,b])
                unknown={a,b,c}-known
                if len(unknown)==1 and sum(x in known for x in (a,b,c))>=2:
                    x=unknown.pop()
                    known.add(x);changed=True
                    events.append({'relation':[a,b,c],'deduced_identity':x})
    assert len(known)==M.n, 'group completion not proved trivial'
    return events


def resolution(M,max_degree=12):
    actions=[np.ones((1,1),dtype=object) for _ in range(M.n)]
    levels=[]
    previous_kernel=np.ones((1,1),dtype=object)
    for degree in range(max_degree+1):
        P,Q,section,kernel,projection,nextacts=M.cover(actions)
        D=previous_kernel@Q
        levels.append({'P':P,'Q':Q,'section':section,'kernel':kernel,'projection':projection,'D':D})
        print(json.dumps({'degree':degree,'module_rank':Q.shape[0],
                          'projectives':P['idempotents'],'projective_rank':P['dimension'],
                          'kernel_rank':kernel.shape[1]}),flush=True)
        if not kernel.shape[1]:
            return levels
        previous_kernel=kernel
        actions=nextacts
    raise RuntimeError('resolution did not finish; no bounded-homology conclusion')


def tor_complex(M,levels):
    D=[np.zeros((0,len(levels[0]['P']['idempotents'])),dtype=object)]
    for n in range(1,len(levels)):
        prev=levels[n-1]['P'];here=levels[n]['P']
        mat=np.zeros((len(prev['idempotents']),len(here['idempotents'])),dtype=object)
        for col,(e,off) in enumerate(zip(here['idempotents'],here['offsets'][:-1])):
            distinguished=off+M.ideals[e].index(e)
            vec=levels[n]['D'][:,distinguished]
            for row,(left,right) in enumerate(zip(prev['offsets'][:-1],prev['offsets'][1:])):
                mat[row,col]=sum(vec[left:right])
        D.append(mat)
    D.append(np.zeros((len(levels[-1]['P']['idempotents']),0),dtype=object))
    for n in range(1,len(D)-1):
        assert not np.any(D[n]@D[n+1])
    return D


def augment_functional(P,values):
    return np.concatenate([np.full(right-left,v,dtype=object)
                           for v,left,right in zip(values,P['offsets'][:-1],P['offsets'][1:])])


def cup_square(M,levels,alpha,z):
    a=augment_functional(levels[2]['P'],alpha)
    lifts=[]
    for n in range(3):
        source=levels[n+2]['P'];target=levels[n]['P']
        blocks=[]
        for e,off in zip(source['idempotents'],source['offsets'][:-1]):
            col=off+M.ideals[e].index(e)
            if n==0:
                wanted=np.array([a[col]],dtype=object)
                v=levels[0]['section']@wanted
            else:
                wanted=lifts[n-1]@levels[n+2]['D'][:,col]
                # wanted is a cycle, so project to kernel coordinates, and use
                # the previously checked integral section of the next cover.
                coords=levels[n-1]['projection']@wanted
                assert np.array_equal(levels[n-1]['kernel']@coords,wanted)
                v=levels[n]['section']@coords
            v=target['actions'][e]@v
            blocks.append(M.block_map(e,v,target['actions']))
        F=np.column_stack(blocks)
        if n==0:
            assert np.array_equal(levels[0]['D']@F,a.reshape(1,-1))
        else:
            assert np.array_equal(levels[n]['D']@F,lifts[n-1]@levels[n+2]['D'])
        for x in range(M.n):
            assert np.array_equal(F@source['actions'][x],target['actions'][x]@F)
        lifts.append(F)
    square=[]
    P4=levels[4]['P']
    for e,off in zip(P4['idempotents'],P4['offsets'][:-1]):
        col=off+M.ideals[e].index(e)
        square.append(int(a@lifts[2][:,col]))
    return int(np.array(square,dtype=object)@z),square,lifts


def jsonable(v):
    if isinstance(v,np.ndarray):return v.tolist()
    if isinstance(v,np.integer):return int(v)
    if isinstance(v,dict):return {str(k):jsonable(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [jsonable(x) for x in v]
    return v


def verify_certificate(data,cert):
    M=Monoid(data)
    Ps=[M.projective(es) for es in cert['projectives']]
    Ds=[np.array(a,dtype=object).reshape((1 if n==0 else Ps[n-1]['dimension']),Ps[n]['dimension'])
        for n,a in enumerate(cert['differentials'])]
    Ks=[np.array(a,dtype=object).reshape(Ps[n]['dimension'],-1)
        for n,a in enumerate(cert['kernel_bases'])]
    Rs=[np.array(a,dtype=object) for a in cert['cover_sections']]
    projs=[np.array(a,dtype=object).reshape(Ks[n].shape[1],Ps[n]['dimension'])
           for n,a in enumerate(cert['kernel_projections'])]
    assert np.array_equal(Ds[0],np.ones_like(Ds[0])), 'augmentation'
    assert not Ks[-1].shape[1], 'unterminated resolution'
    for n in range(len(Ps)):
        Q=Ds[n] if n==0 else projs[n-1]@Ds[n]
        R=Rs[n].reshape(Ps[n]['dimension'],Q.shape[0])
        if n:
            assert not np.any(Ds[n-1]@Ds[n]), 'boundary square'
            assert np.array_equal(Ks[n-1]@Q,Ds[n]), 'image not in saved kernel'
        assert np.array_equal(Q@R,np.eye(Q.shape[0],dtype=object)), 'non-surjective cover'
        assert not np.any(Q@Ks[n]), 'false kernel'
        assert np.array_equal(projs[n]@Ks[n],np.eye(Ks[n].shape[1],dtype=object)), 'kernel projection'
        assert np.array_equal(R@Q+Ks[n]@projs[n],np.eye(Ps[n]['dimension'],dtype=object)), 'exact splitting'
        for a in range(M.n):
            target=np.ones((1,1),dtype=object) if n==0 else Ps[n-1]['actions'][a]
            assert np.array_equal(Ds[n]@Ps[n]['actions'][a],target@Ds[n]), 'module linearity'
    alpha=augment_functional(Ps[2],cert['cocycle2'])
    Fs=[np.array(a,dtype=object) for a in cert['square_lifts']]
    for n,F in enumerate(Fs):
        target=alpha.reshape(1,-1) if n==0 else Fs[n-1]@Ds[n+2]
        assert np.array_equal(Ds[n]@F,target), 'false cup lift'
        for a in range(M.n):
            assert np.array_equal(F@Ps[n+2]['actions'][a],Ps[n]['actions'][a]@F), 'cup lift module linearity'
    values=[]
    for e,off in zip(Ps[4]['idempotents'],Ps[4]['offsets'][:-1]):
        values.append(int(alpha@Fs[2][:,off+M.ideals[e].index(e)]))
    assert values==cert['square_values'], 'square functional'
    assert int(np.array(values,dtype=object)@np.array(cert['cycle4'],dtype=object))==cert['cup_square'], 'square evaluation'
    assert abs(cert['cup_square'])==1, 'nonprimitive square'
    group_certificate(M)


def controls(data,cert):
    results=[]
    def reject(name,fn):
        try:fn()
        except (AssertionError,RuntimeError) as e:results.append([name,str(e)])
        else:raise AssertionError('must-fail control accepted: '+name)
    bad=copy.deepcopy(data)
    bad['table'][16][18]=2
    reject('altered_multiplication',lambda:Monoid(bad))
    badcert=copy.deepcopy(cert)
    badcert['differentials'][2][0][0]+=1
    reject('altered_differential',lambda:verify_certificate(data,badcert))
    badcert=copy.deepcopy(cert)
    badcert['cover_sections'][2][0][0]+=1
    reject('altered_integral_section',lambda:verify_certificate(data,badcert))
    badcert=copy.deepcopy(cert)
    badcert['square_lifts'][2][0][0]+=1
    reject('altered_cup_lift',lambda:verify_certificate(data,badcert))
    reject('nontrivial_group_completion',lambda:group_certificate(Monoid({'table':[[0,1],[1,0]],'identity':0})))
    badcert=copy.deepcopy(cert)
    badcert['projectives']=badcert['projectives'][:-1]
    for key in ['differentials','kernel_bases','cover_sections','kernel_projections']:
        badcert[key]=badcert[key][:-1]
    reject('premature_resolution_cutoff',lambda:verify_certificate(data,badcert))
    return results


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('--candidate',type=int,default=0)
    parser.add_argument('--max-degree',type=int,default=12)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    raw=Path(args.input).read_bytes()
    data=json.loads(raw)['candidates'][args.candidate]
    M=Monoid(data)
    group=group_certificate(M)
    levels=resolution(M,args.max_degree)
    D=tor_complex(M,levels)
    helper=Path(__file__).with_name('AUDITS_1_20261209_category_arithmetic.py')
    spec=importlib.util.spec_from_file_location('own_nerve_arithmetic',helper)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    inc,proj,pivots=module.unit_contract(D)
    betti=[a.shape[1] for a in inc]
    assert betti[:5]==[1,0,1,0,1] and not any(betti[5:]), ('wrong homology',betti)
    square,square_values,lifts=cup_square(M,levels,proj[2][0,:],inc[4][:,0])
    assert abs(square)==1, ('nonprimitive square',square)
    out={'candidate':data['name'],'order':M.n,'integral_betti_numbers':betti,
         'cup_square':square,'tor_differentials':D,'group_certificate':group,
         'projectives':[r['P']['idempotents'] for r in levels],
         'differentials':[r['D'] for r in levels],
         'cover_sections':[r['section'] for r in levels],
         'kernel_bases':[r['kernel'] for r in levels],
         'kernel_projections':[r['projection'] for r in levels],
         'cocycle2':proj[2][0,:],'cycle4':inc[4][:,0],
         'square_values':square_values,'square_lifts':lifts}
    out=jsonable(out)
    out['input_sha256']=hashlib.sha256(raw).hexdigest()
    verify_certificate(data,out)
    out['must_fail_controls']=controls(data,out)
    Path(args.output).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'order':M.n,'degrees':len(levels)-1,'betti':betti,'cup_square':square}),flush=True)


if __name__=='__main__':main()
