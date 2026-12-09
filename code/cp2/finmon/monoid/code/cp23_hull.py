#!/usr/bin/env python3
"""Exhaustive fresh calculation in the explicit CP23 balanced-form hull.

This is one specified hull, not a classification of all 3x5 monoids. Every
transformation pair is tested and every subset of the allowed extra actors is
tested for closure. Exact integral H2 and mod-5 H3,H4 are recorded through
order 23. The complete scope is reproducible without any FINMON output.
"""
from pathlib import Path
from itertools import product
from collections import Counter
import json,time,hashlib
import flint

ROOT=Path(__file__).resolve().parents[1]
L=((0,0,0),(0,1,1),(0,0,1),(0,-1,0),(0,1,0))


def main():
    started=time.monotonic()
    def balanced(sig,tau):
        return all(L[tau[j]][i]-L[tau[0]][i]==L[j][sig[i]]-L[j][sig[0]]
                   for j in range(1,5) for i in range(1,3))
    hull=[(sig,tau) for sig in product(range(3),repeat=3)
          for tau in product(range(5),repeat=5) if balanced(sig,tau)]
    ix={a:i for i,a in enumerate(hull)}
    def multiply(a,b):
        s,t=hull[a];x,y=hull[b]
        return ix[(tuple(s[z] for z in x),tuple(y[z] for z in t))]
    T=[[multiply(a,b) for b in range(len(hull))] for a in range(len(hull))]
    one=ix[(tuple(range(3)),tuple(range(5)))]
    band=[ix[((i,)*3,(j,)*5)] for i in range(3) for j in range(5)]
    def u(a,b):return L[hull[a][1][0]][hull[b][0][0]]
    exclusions=[]
    for a in range(len(hull)):
        powers=[];p=a
        while p not in powers:powers.append(p);p=T[p][a]
        cycle=powers[powers.index(p):]
        if len(cycle)>1:
            e=next(z for z in cycle if T[z][z]==z)
            g=T[e][a]
            total=sum(u(z,g) for z in cycle)
            if total%len(cycle):exclusions.append({'actor':a,'cycle':cycle,'identity':e,'generator':g,'sum':total,'modulus':len(cycle)})
    forbidden={r['actor'] for r in exclusions}
    allowed=set(range(len(hull)))-forbidden
    assert all(T[a][b] in allowed for a,b in product(allowed,repeat=2))
    base=set(band)|{one};extra=sorted(allowed-base)
    closed=[]
    for mask in range(1<<len(extra)):
        chosen=base|{a for j,a in enumerate(extra) if mask>>j&1}
        if all(T[a][b] in chosen for a,b in product(chosen,repeat=2)):
            closed.append(sorted(chosen))
    closed.sort(key=lambda z:(len(z),z))
    print('hull',len(hull),'forbidden',len(forbidden),'extra',len(extra),'closed',len(closed),flush=True)
    def bar_matrix(sub,k):
        letters=[a for a in sub if a not in base];q=len(letters);pos={a:i for i,a in enumerate(letters)}
        cols=8*q**k;rows=8*q**(k-1)
        A=flint.fmpz_mat(rows,cols)
        def word_index(word):
            z=0
            for a in word:z=z*q+pos[a]
            return z
        def index(j,word,i):return (j*q**len(word)+word_index(word))*2+i
        for j in range(4):
            for w in product(letters,repeat=k):
                for i in range(2):
                    col=index(j,w,i)
                    for jj in range(1,5):
                        v=int(hull[w[0]][1][j+1]==jj)-int(hull[w[0]][1][0]==jj)
                        if v:
                            row=index(jj-1,w[1:],i);A[row,col]+=v
                    for z in range(k-1):
                        m=T[w[z]][w[z+1]]
                        if m in pos:
                            row=index(j,w[:z]+(m,)+w[z+2:],i);A[row,col]+=(-1)**(z+1)
                        else:
                            assert m in band or m==one
                            # Products equal to 1 have normalized degeneracy.
                    for ii in range(1,3):
                        v=int(hull[w[-1]][0][i+1]==ii)-int(hull[w[-1]][0][0]==ii)
                        if v:
                            row=index(j,w[:-1],ii-1);A[row,col]+=(-1)**k*v
        return A
    results=[];counts=Counter();survivors=[]
    for no,sub in enumerate(closed):
        if len(sub)>23:continue
        counts[(len(sub),'all')]+=1
        D1=bar_matrix(sub,1);snf=D1.snf()
        inv=[abs(int(snf[i,i])) for i in range(min(snf.nrows(),snf.ncols())) if snf[i,i]]
        rec={'subset_index':no,'actors':sub,'order':len(sub),'H2_rank':8-len(inv),'H2_torsion':[d for d in inv if d>1]}
        if rec['H2_rank']==1 and not rec['H2_torsion']:
            counts[(len(sub),'H2_Z')]+=1
            q=len(sub)-16;ranks=[];pivots=[];last=None
            for degree in (1,2,3):
                Z=D1 if degree==1 else bar_matrix(sub,degree)
                A=flint.nmod_mat(Z.nrows(),Z.ncols(),[int(v)%5 for v in Z.entries()],5)
                if last is not None:assert last*A==flint.nmod_mat(last.nrows(),A.ncols(),5)
                R,rank=A.rref();ranks.append(rank)
                pivots.append([next(j for j in range(R.ncols()) if R[i,j]) for i in range(rank)])
                last=A
            betti=[8-ranks[0],8*q-ranks[0]-ranks[1],8*q*q-ranks[1]-ranks[2]]
            rec.update(mod5_ranks=ranks,independent_column_indices=pivots,H2_H3_H4_mod5=betti)
            counts[(len(sub),'betti_'+','.join(map(str,betti)))]+=1
            if betti==[1,0,1]:survivors.append(no)
        results.append(rec)
        if no%100==0:print('processed',no,'of',len(closed),'seconds',round(time.monotonic()-started,2),flush=True)
    answer={'scope':'One explicit balanced-form hull; all 84375 actors, then all subsets of allowed extra actors',
       'balanced_matrix':L,'all_actor_pairs_tested':84375,'hull_actors':hull,'hull_table':T,'identity':one,'band':band,
       'cyclic_character_exclusions':exclusions,'allowed_extra_actors':extra,
       'subset_masks_tested':1<<len(extra),'closed_subsets':closed,
       'through_order':23,'homology_records':results,'CP2_homology_candidates':survivors,
       'counts':{str(k):v for k,v in counts.items()},'seconds':time.monotonic()-started}
    path=ROOT/'certificates/cp23_hull.json';path.write_text(json.dumps(answer,indent=2)+'\n')
    print(json.dumps({'counts':answer['counts'],'candidate_indices':survivors,'seconds':answer['seconds'],
       'sha256':hashlib.sha256(path.read_bytes()).hexdigest()},indent=2),flush=True)


if __name__=='__main__':main()
