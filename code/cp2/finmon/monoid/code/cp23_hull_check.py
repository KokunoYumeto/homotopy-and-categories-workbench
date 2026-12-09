#!/usr/bin/env python3
"""Independent scope and homology verifier for cp23_hull.json.

The producer tests all subsets. This checker instead generates the finite
closure lattice by adjoining each remaining actor to each closed set. It
recovers module actions from the multiplication table rather than reading
the producer's transformations into its boundary routine.
"""
from pathlib import Path
from itertools import product
from collections import deque,Counter
import json,time,hashlib
import flint

ROOT=Path(__file__).resolve().parents[1]


def main():
    started=time.monotonic();path=ROOT/'certificates/cp23_hull.json'
    r=json.loads(path.read_text());actors=[(tuple(a),tuple(b)) for a,b in r['hull_actors']]
    L=r['balanced_matrix'];found=[]
    for sig in product(range(3),repeat=3):
        for tau in product(range(5),repeat=5):
            matrix=[[L[tau[j]][i]-L[tau[0]][i]-L[j][sig[i]]+L[j][sig[0]]
                     for i in range(1,3)] for j in range(1,5)]
            if not any(any(row) for row in matrix):found.append((sig,tau))
    assert found==actors and len(actors)==34
    ids={v:i for i,v in enumerate(actors)};T=r['hull_table'];n=len(T)
    for a,b in product(range(n),repeat=2):
        s,t=actors[a];u,v=actors[b]
        expected=(tuple(s[u[i]] for i in range(3)),tuple(v[t[j]] for j in range(5)))
        assert T[a][b]==ids[expected]
    for a,b,c in product(range(n),repeat=3):assert T[T[a][b]][c]==T[a][T[b][c]]
    one=r['identity'];K=r['band'];assert len(K)==15
    assert all(T[a][one]==T[one][a]==a for a in range(n))
    assert [actors[a] for a in K]==[((i,)*3,(j,)*5) for i in range(3) for j in range(5)]
    def cocycle(a,b):return L[actors[a][1][0]][actors[b][0][0]]
    prohibited=[]
    for a in range(n):
        z=a;seen={};seq=[]
        while z not in seen:seen[z]=len(seq);seq.append(z);z=T[z][a]
        cyc=seq[seen[z]:]
        e=next(b for b in cyc if T[b][b]==b);g=T[e][a]
        value=sum(cocycle(b,g) for b in cyc)
        if value%len(cyc):prohibited.append(a)
    assert prohibited==[e['actor'] for e in r['cyclic_character_exclusions']]
    allowed=set(range(n))-set(prohibited);base=frozenset(K+[one]);extra=sorted(allowed-base)
    assert extra==r['allowed_extra_actors']
    def closure(elements):
        ans=set(elements)
        while True:
            new={T[a][b] for a,b in product(ans,repeat=2)}-ans
            if not new:return frozenset(ans)
            ans|=new
    seen={base};todo=deque([base])
    while todo:
        S=todo.popleft()
        for a in extra:
            if a in S:continue
            V=closure(S|{a});assert V<=allowed
            if V not in seen:seen.add(V);todo.append(V)
    assert len(seen)==2186 and seen=={frozenset(S) for S in r['closed_subsets']}
    assert r['closed_subsets']==sorted(map(sorted,seen),key=lambda z:(len(z),z))
    # Reconstruct the row and column actions solely from the band and table.
    coord={K[5*i+j]:(i,j) for i in range(3) for j in range(5)}
    rowact=[[coord[T[a][K[5*i]]][0] for i in range(3)] for a in range(n)]
    colact=[[coord[T[K[j]][a]][1] for j in range(5)] for a in range(n)]
    def matrix(S,degree):
        letters=sorted(set(S)-base);q=len(letters)
        src=[(j,w,i) for j in range(1,5) for w in product(letters,repeat=degree) for i in range(1,3)]
        tgt=[(j,w,i) for j in range(1,5) for w in product(letters,repeat=degree-1) for i in range(1,3)]
        rowno={key:i for i,key in enumerate(tgt)};A=flint.fmpz_mat(len(tgt),len(src))
        for col,(j,w,i) in enumerate(src):
            coefficients=Counter()
            if colact[w[0]][j]:coefficients[(colact[w[0]][j],w[1:],i)]+=1
            if colact[w[0]][0]:coefficients[(colact[w[0]][0],w[1:],i)]-=1
            for d in range(1,degree):
                middle=T[w[d-1]][w[d]]
                if middle in letters:coefficients[(j,w[:d-1]+(middle,)+w[d+1:],i)]+=(-1)**d
            if rowact[w[-1]][i]:coefficients[(j,w[:-1],rowact[w[-1]][i])]+=(-1)**degree
            if rowact[w[-1]][0]:coefficients[(j,w[:-1],rowact[w[-1]][0])]-=(-1)**degree
            for key,v in coefficients.items():A[rowno[key],col]=v
        return A
    expectations={z['subset_index']:z for z in r['homology_records']}
    assert set(expectations)=={i for i,S in enumerate(r['closed_subsets']) if len(S)<=23}
    validated=[];survivors=[]
    for no,rec in sorted(expectations.items()):
        S=r['closed_subsets'][no];assert S==rec['actors'] and len(S)==rec['order']
        A=matrix(S,1);D=A.snf()
        inv=[abs(int(D[i,i])) for i in range(min(D.nrows(),D.ncols())) if D[i,i]]
        assert rec['H2_rank']==8-len(inv) and rec['H2_torsion']==[v for v in inv if v>1]
        if rec['H2_rank']==1 and not rec['H2_torsion']:
            mats=[A,matrix(S,2),matrix(S,3)];ranks=[]
            for degree,Z in enumerate(mats):
                N=flint.nmod_mat(Z.nrows(),Z.ncols(),[int(x)%5 for x in Z.entries()],5)
                cols=rec['independent_column_indices'][degree]
                sub=flint.nmod_mat(N.nrows(),len(cols),[int(N[i,j]) for i in range(N.nrows()) for j in cols],5)
                assert sub.rank()==len(cols)==rec['mod5_ranks'][degree]
                # Full rank evaluation additionally rules out an understated rank.
                rank=N.rank();assert rank==len(cols);ranks.append(rank)
                if degree:assert mats[degree-1]*Z==flint.fmpz_mat(mats[degree-1].nrows(),Z.ncols())
            q=len(S)-16;b=[8-ranks[0],8*q-ranks[0]-ranks[1],8*q*q-ranks[1]-ranks[2]]
            assert b==rec['H2_H3_H4_mod5']
            if b==[1,0,1]:survivors.append(no)
            validated.append(no)
        if no%200==0:print('checked',no,'seconds',round(time.monotonic()-started,2),flush=True)
    assert survivors==r['CP2_homology_candidates']
    result={'status':'PASS','actor_pairs_checked':84375,'hull_order':n,'forbidden_actors':prohibited,
       'closure_lattice_size':len(seen),'through_order':23,'H2_records_checked':len(expectations),
       'full_three_boundary_rank_checks':len(validated),'candidate_indices':survivors,
       'scope':'The one explicit CP23 balanced-form hull, not all 3x5 monoids',
       'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':time.monotonic()-started}
    (ROOT/'certificates/cp23_hull_verified.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
