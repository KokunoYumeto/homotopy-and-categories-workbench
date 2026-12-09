#!/usr/bin/env python3
"""Exact Tor tables and exhaustive (3,2)-dimensional pairs for two algebras.

New derivation from the literal multiplication tables and displayed
right-projective resolutions, with rational matrix ranks. The tables
describe algebras, not finite monoids and not a monoid census.
"""
from pathlib import Path
from itertools import product
import hashlib,json
import flint

ROOT=Path(__file__).resolve().parents[1]


def run(kind):
    if kind=='line':
        names=['e1','e2','e3','a','b'];vertices=[0,1,2];corners=[(0,0),(1,1),(2,2),(0,1),(1,2)];extra={}
        left=[('S1',[0],False),('S2',[1],False),('S3',[2],False),('Ae2',[1,3],True),('Ae3',[2,4],True)]
        right=[('T1',1,[0,1,2],[3,4]),('T2',1,[1,2],[4]),('T3',1,[2],[]),('e1A',2,[0],[]),('e2A',2,[1],[])]
    else:
        names=['e1','e2','a','b','c'];vertices=[0,1];corners=[(0,0),(1,1),(0,1),(1,0),(0,0)];extra={(2,3):4}
        left=[('S1',[0],False),('S2',[1],False),('L',[0,3],True),('Ae1',[0,3,4],True),('Ae2',[1,2],True)]
        right=[('T1',1,[0,1],[2]),('T2',1,[1,0,1],[3,2]),('R',2,[0,0,1],[4,2]),('e1A',3,[0],[]),('e2A',2,[1],[])]
    n=len(names);T=[[-1]*n for _ in range(n)]
    for x,y in product(range(n),repeat=2):
        if x in vertices and corners[y][0]==x:T[x][y]=y
        elif y in vertices and corners[x][1]==y:T[x][y]=x
        elif (x,y) in extra:T[x][y]=extra[x,y]
    mul=lambda x,y:-1 if x<0 or y<0 else T[x][y]
    assert all(mul(mul(x,y),z)==mul(x,mul(y,z)) for x,y,z in product(range(n),repeat=3))
    modules={}
    for name,basis,regular in left:
        loc={b:i for i,b in enumerate(basis)};d=len(basis);action=[]
        for a in range(n):
            A=flint.fmpz_mat(d,d)
            for j,b in enumerate(basis):
                m=T[a][b]
                if regular and m in loc:A[loc[m],j]=1
                elif not regular and a==basis[0]:A[j,j]=1
            action.append(A)
        assert all(action[x]*action[y]==(flint.fmpz_mat(d,d) if T[x][y]<0 else action[T[x][y]]) for x,y in product(range(n),repeat=2))
        modules[name]=(basis,action)
    table=[]
    for rn,dim,proj,differentials in right:
        row=[]
        for ln,basis,_ in left:
            _,action=modules[ln];indices=[[j for j in range(len(basis)) if action[e][j,j]] for e in proj]
            ranks=[];matrices=[]
            for k,a in enumerate(differentials,start=1):
                rr,cc=indices[k-1],indices[k]
                D=flint.fmpz_mat(len(rr),len(cc),[int(action[a][i,j]) for i in rr for j in cc]);ranks.append(D.rank());matrices.append(D)
                if len(matrices)>1:assert matrices[-2]*D==flint.fmpz_mat(matrices[-2].nrows(),D.ncols())
            ranks=[0]+ranks+[0]
            betti=[len(indices[k])-ranks[k]-ranks[k+1] for k in range(len(indices))]
            row.append((betti+[0,0,0])[:3])
        table.append(row)
    def decompositions(dims,total):
        for v in product(range(total+1),repeat=len(dims)):
            if sum(a*b for a,b in zip(v,dims))==total:yield v
    ld=[len(x[1]) for x in left];rd=[x[1] for x in right];pairs=[];near=[];tested=0
    for v,w in product(list(decompositions(ld,3)),list(decompositions(rd,2))):
        tested+=1;h=[sum(w[i]*v[j]*table[i][j][k] for i,j in product(range(len(right)),range(len(left)))) for k in range(3)]
        if h[1:]==[0,1]:near.append({'V':v,'W':w,'Tor0_1_2':h})
        if h==[1,0,1]:pairs.append({'V':v,'W':w,'Tor0_1_2':h})
    ans={'algebra':kind,'basis':names,'zero_product':-1,'table':T,'left_indecomposables':[x[0] for x in left],
         'right_indecomposables':[x[0] for x in right],'right_projective_resolutions':right,
         'Tor_table':table,'dimension_pairs_tested':tested,'Tor1_zero_Tor2_one_pairs':near,'CP2_additive_pairs':pairs}
    if kind=='line':assert len(pairs)==1 and pairs[0]['V']==(0,0,1,1,0) and pairs[0]['W']==(1,0,1,0,0)
    else:assert len(pairs)==1 and pairs[0]['V']==(0,1,0,0,1) and pairs[0]['W']==(0,0,1,0,0)
    return ans


if __name__=='__main__':
    ans={'status':'PASS','line':run('line'),'nakayama':run('nakayama')}
    out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/ordinary13_five_algebra/five_dimensional_three_two_pairs.json');assert not out.exists();out.write_text(json.dumps(ans,indent=2)+'\n')
    print(json.dumps({'status':'PASS','line_pairs':ans['line']['CP2_additive_pairs'],'nakayama_pairs':ans['nakayama']['CP2_additive_pairs'],
          'tested':[ans[k]['dimension_pairs_tested'] for k in ('line','nakayama')],
          'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
