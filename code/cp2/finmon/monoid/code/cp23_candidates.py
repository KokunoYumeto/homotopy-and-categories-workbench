#!/usr/bin/env python3
"""Construct exact projective certificates for all order-23 hull candidates.

An independent implementation using lattice kernels and principal idempotent
projectives. It imports no FINMON code. Certificate checking is separate.
"""
from pathlib import Path
from itertools import product
from collections import defaultdict
import json,time,sys,gzip
import flint

ROOT=Path(__file__).resolve().parents[1]


def mat(rows,cols,entries=None):return flint.fmpz_mat(rows,cols,[] if entries is None and rows*cols==0 else ([0]*(rows*cols) if entries is None else entries))
def rows(A):return [[int(A[i,j]) for j in range(A.ncols())] for i in range(A.nrows())]
def select(A,rr,cc):return mat(len(rr),len(cc),[int(A[i,j]) for i in rr for j in cc])
def hjoin(arrays):
    assert arrays
    n=arrays[0].nrows()
    return mat(n,sum(A.ncols() for A in arrays),[int(A[i,j]) for i in range(n) for A in arrays for j in range(A.ncols())])
def lattice(A):
    H=A.transpose().hnf()
    rr=[i for i in range(H.nrows()) if any(H[i,j] for j in range(H.ncols()))]
    return select(H,rr,list(range(H.ncols()))).transpose()
def kernel(A):
    H,U=A.transpose().hnf(transform=True)
    rank=sum(any(H[i,j] for j in range(H.ncols())) for i in range(H.nrows()))
    K=select(U,list(range(rank,U.nrows())),list(range(U.ncols()))).transpose()
    inv=U.inv().transpose()
    left=mat(K.ncols(),K.nrows(),[int(inv[i,j]) for i in range(rank,inv.nrows()) for j in range(inv.ncols())])
    assert A*K==mat(A.nrows(),K.ncols()) and left*K==flint.fmpz_mat([[int(i==j) for j in range(K.ncols())] for i in range(K.ncols())])
    return K,left


def build(actors,L,name,maxdegree=6,with_bar=True,compress=False):
    n=len(actors);index={tuple(map(tuple,a)):i for i,a in enumerate(actors)}
    T=[[index[(tuple(sig[z] for z in s),tuple(t[z] for z in tau))] for s,t in actors] for sig,tau in actors]
    idems=[i for i in range(n) if T[i][i]==i]
    family=[];seen=set();projs={}
    for e,f in [(e,None) for e in idems]+[(e,f) for e,f in product(idems,repeat=2) if e!=f and T[e][f]==T[f][e]==f]:
        high={T[a][e] for a in range(n)};low=set() if f is None else {T[a][f] for a in range(n)}
        labels=sorted(high-low);loc={z:i for i,z in enumerate(labels)}
        actions=[[loc.get(T[a][z],-1) for z in labels] for a in range(n)]
        key=(f is None,tuple(map(tuple,actions)))
        pname=f'e{e}' if f is None else f'e{e}_minus_{f}'
        family.append((len(labels),int(f is not None),e,-1 if f is None else f,pname,labels,actions))
    for dim,negaug,e,f,pname,labels,actions in sorted(family):
        key=(negaug,tuple(map(tuple,actions)))
        if key in seen:continue
        seen.add(key)
        idem=[int(i==e)-int(i==f) for i in range(n)]
        basis=[[int(i==z)-(int(i==T[z][f]) if f>=0 else 0) for i in range(n)] for z in labels]
        projs[pname]={'idempotent':idem,'basis_labels':labels,'basis_vectors':basis,
          'partial_action':actions,'generator_coordinates':[int(z==e) for z in labels],
          'e':e,'f':f,'augment':1-negaug}
    p0=next(name for name,p in projs.items() if p['augment'])
    terms=[[p0]];maps=[mat(1,len(projs[p0]['basis_labels']),[1]*len(projs[p0]['basis_labels']))]
    action_cache={}
    def action_matrix(pn,a):
        key=(pn,a)
        if key not in action_cache:
            p=projs[pn];dim=len(p['basis_labels'])
            action_cache[key]=mat(dim,dim,[int(p['partial_action'][a][j]==i) for i in range(dim) for j in range(dim)])
        return action_cache[key]
    def module_action(row,a,A):
        out=mat(A.nrows(),A.ncols());offset=0
        for name in row:
            p=projs[name];d=len(p['basis_labels']);block=select(A,list(range(offset,offset+d)),list(range(A.ncols())))
            B=action_matrix(name,a)*block
            for i in range(d):
                for j in range(A.ncols()):out[offset+i,j]=B[i,j]
            offset+=d
        return out
    finite=False
    for degree in range(1,maxdegree+2):
        K,left=kernel(maps[-1]);k=K.ncols()
        if not k:finite=True;break
        if degree>maxdegree:break
        assert k<500,('kernel limit',name,degree,k)
        action=[left*module_action(terms[-1],a,K) for a in range(n)]
        generated=mat(k,0);blocks=[];chosen=[]
        unit=mat(k,k,[int(i==j) for i in range(k) for j in range(k)])
        for pn,p in projs.items():
            projection=action[p['e']] if p['f']<0 else action[p['e']]-action[p['f']]
            assert projection*projection==projection
            fixed=lattice(projection)
            for j in range(fixed.ncols()):
                v=select(fixed,list(range(k)),[j])
                block=hjoin([action[z]*v for z in p['basis_labels']])
                fresh=lattice(hjoin([generated,block]))
                if fresh==generated:continue
                generated=fresh;blocks.append(block);chosen.append(pn)
                if generated==unit:break
            if generated==unit:break
        assert generated==unit
        keep=list(range(len(chosen)))
        for j in reversed(range(len(chosen))):
            remaining=[blocks[i] for i in keep if i!=j]
            if remaining and lattice(hjoin(remaining))==unit:keep.remove(j)
        D=K*hjoin([blocks[i] for i in keep]);row=[chosen[i] for i in keep]
        assert maps[-1]*D==mat(maps[-1].nrows(),D.ncols())
        for a in range(n):
            assert module_action(terms[-1],a,D)==D*module_action(row,a,mat(D.ncols(),D.ncols(),[int(i==j) for i in range(D.ncols()) for j in range(D.ncols())]))
        maps.append(D);terms.append(row)
        print(name,'degree',degree,'rank',D.ncols(),'coinvariants',sum(projs[p]['augment'] for p in row),flush=True)
    used={p for row in terms for p in row}
    projs={p:q for p,q in projs.items() if p in used}
    tensor_differentials=[]
    for degree,D in enumerate(maps):
        if degree==0:continue
        source=[];off=0
        for pn in terms[degree]:
            p=projs[pn]
            if p['augment']:source.append(off+p['basis_labels'].index(p['e']))
            off+=len(p['basis_labels'])
        target=[];off=0
        for pn in terms[degree-1]:
            p=projs[pn];dim=len(p['basis_labels'])
            if p['augment']:target.append(list(range(off,off+dim)))
            off+=dim
        tensor_differentials.append({'shape':[len(target),len(source)],'entries':[[sum(int(D[i,j]) for i in block) for j in source] for block in target]})
    if not with_bar:
        cert={'description':'Exact projective resolution prefix for '+name,'actors':actors,'table':T,'projectives':projs,
          'terms':terms,'differentials':list(map(rows,maps)),'tensor_differentials':tensor_differentials,'finite_resolution':finite,
          'balanced_matrix_with_zero_row_column':L}
        path=ROOT/'certificates'/f'{name}.json';path.write_text(json.dumps(cert,separators=(',',':'))+'\n')
        tensor_dims=[sum(projs[p]['augment'] for p in row) for row in terms]
        tranks=[0]+[mat(z['shape'][0],z['shape'][1],[v for row in z['entries'] for v in row]).rank() for z in tensor_differentials]
        betti=[tensor_dims[d]-tranks[d]-(tranks[d+1] if d+1<len(tranks) else 0) for d in range(len(terms)-int(not finite))]
        return {'name':name,'order':n,'finite_resolution':finite,'projective_ranks':[A.ncols() for A in maps],
          'coinvariant_dimensions':tensor_dims,'rational_betti':betti}
    for pn,p in projs.items():p['action_matrices']=[rows(action_matrix(pn,a)) for a in range(n)]
    def add(out,key,v):
        out[key]+=v
        if not out[key]:del out[key]
    def act(a,chain):
        ans=defaultdict(int)
        for (b,w),v in chain.items():add(ans,(T[a][b],w),v)
        return dict(ans)
    def combine(chains,coef):
        ans=defaultdict(int)
        for C,c in zip(chains,coef):
            if c:
                for key,v in C.items():add(ans,key,c*v)
        return dict(ans)
    F=[[{(z,()):1} for z in projs[p0]['basis_labels']]]
    for degree in range(1,min(4,len(terms)-1)+1):
        images=[];off=0
        for pn in terms[degree]:
            p=projs[pn];col=off+p['basis_labels'].index(p['e']);off+=len(p['basis_labels'])
            boundary=combine(F[-1],[int(maps[degree][i,col]) for i in range(maps[degree].nrows())])
            contracted={(0,(z,)+w):v for (z,w),v in boundary.items() if z}
            gen=combine([act(a,contracted) for a in range(n)],p['idempotent'])
            images.extend(act(z,gen) for z in p['basis_labels'])
        F.append(images)
    u=[[L[actors[a][1][0]][actors[b][0][0]] for b in range(n)] for a in range(n)]
    values={str(degree):[sum(v*u[w[0]][w[1]]*(u[w[2]][w[3]] if degree==4 else 1) for (_,w),v in C.items()) for C in F[degree]] for degree in (2,4)}
    tensor=[]
    for degree in (2,4):
        vals=values[str(degree)];out=[];off=0
        for pn in terms[degree]:
            p=projs[pn];dim=len(p['basis_labels']);part=vals[off:off+dim];off+=dim
            if p['augment']:assert len(set(part))==1;out.append(part[0])
            else:assert not any(part)
        tensor.append(out)
    certificate={'description':'Fresh generic projective reconstruction for '+name,'actors':actors,'table':T,
      'projectives':projs,'terms':terms,'differentials':list(map(rows,maps)),
      'bar_comparison':[[[[a,list(w),v] for (a,w),v in sorted(C.items())] for C in row] for row in F],
      'balanced_matrix_with_zero_row_column':L,'cocycle':u,'cup_values_on_projective_bases':values,
      'finite_resolution':finite,'tensor_cup_evaluations':tensor,'tensor_differentials':tensor_differentials}
    path=ROOT/'certificates'/f'{name}.json'
    if compress:
        path=path.with_suffix('.json.gz')
        with gzip.open(path,'wt',encoding='utf-8') as stream:
            json.dump(certificate,stream,separators=(',',':'));stream.write('\n')
    else:path.write_text(json.dumps(certificate,indent=2)+'\n')
    print(name,'finite',finite,'ranks',[A.ncols() for A in maps],'cup',tensor,flush=True)
    return {'name':name,'certificate':path.name,'finite':finite,'projective_ranks':[A.ncols() for A in maps],
       'coinvariant_dimensions':[sum(projs[p]['augment'] for p in row) for row in terms],'tensor_cup_evaluations':tensor}


def main():
    r=json.loads((ROOT/'certificates/cp23_hull.json').read_text());recs=[]
    for no in r['CP2_homology_candidates']:
        S=r['closed_subsets'][no]
        if len(S)!=23:continue
        ordered=[r['identity']]+r['band']+sorted(set(S)-set(r['band'])-{r['identity']})
        actors=[r['hull_actors'][a] for a in ordered]
        recs.append(build(actors,r['balanced_matrix'],f'cp23_candidate_{no}'))
        (ROOT/'certificates/cp23_candidates_summary.json').write_text(json.dumps(recs,indent=2)+'\n')


if __name__=='__main__':main()
