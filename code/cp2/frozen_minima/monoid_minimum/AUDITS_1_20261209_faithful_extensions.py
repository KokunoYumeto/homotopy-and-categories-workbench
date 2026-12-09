#!/usr/bin/env python3
"""Targeted extension experiment for submonoids of the literal candidate.

This searches only faithful one-element extensions of its five 22-element
single-deletion submonoids. It is not a global finite-monoid census.
"""
import argparse
import itertools
import json
from pathlib import Path
import numpy as np


def transformations(n):
    return np.array(list(itertools.product(range(n),repeat=n)),dtype=int)


def encode(rows,n):
    return np.array(rows,dtype=int)@np.array([n**k for k in reversed(range(n))],dtype=int)


def compose(a,b):
    return tuple(a[x] for x in b)


def conjugate(f,p):
    inv=np.argsort(p)
    return tuple(p[f[inv[i]]] for i in range(len(p)))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('input');parser.add_argument('--output',required=True);args=parser.parse_args()
    t=np.array(json.loads(Path(args.input).read_text())['candidates'][0]['table'],dtype=int)
    X=transformations(3);Y=transformations(5);ny=len(Y)
    xidx={tuple(f):i for i,f in enumerate(X)};yidx={tuple(f):i for i,f in enumerate(Y)}
    pairs=[]
    for a in range(len(t)):
        lx=tuple((t[a,b]-1)//5 for b in [1,6,11])
        ry=tuple((t[b,a]-1)%5 for b in [1,2,3,4,5])
        pairs.append((xidx[lx],yidx[ry]))
    assert len(set(pairs))==len(t)
    for a in range(len(t)):
        for b in range(len(t)):
            found=(xidx[compose(X[pairs[a][0]],X[pairs[b][0]])],yidx[compose(Y[pairs[b][1]],Y[pairs[a][1]])])
            assert found==pairs[t[a,b]]
    lc=np.array([[xidx[compose(a,b)]for b in X]for a in X],dtype=int)
    lsq=np.diag(lc)
    rsq=encode(np.array([f[f]for f in Y]),5)
    allx=np.repeat(np.arange(len(X)),ny);ally=np.tile(np.arange(ny),len(X))
    allid=allx*ny+ally
    base_sets=[];survivors={}
    for deleted in range(1,len(t)):
        labels=[i for i in range(len(t))if i!=deleted]
        if any(t[a,b]==deleted for a in labels for b in labels):continue
        base={pairs[a]for a in labels};baseids=np.array([a*ny+b for a,b in base])
        valid=~np.isin(allid,baseids)
        for label in labels:
            if label==0 or label<=15:continue
            l,r=pairs[label]
            # x*s has left action L_x L_s and right action R_s R_x.
            rout1=encode(Y[r][Y],5)
            out1=lc[allx,l]*ny+rout1[ally]
            rout2=encode(Y[:,Y[r]],5)
            out2=lc[l,allx]*ny+rout2[ally]
            valid &= (np.isin(out1,baseids)|(out1==allid))
            valid &= (np.isin(out2,baseids)|(out2==allid))
        out=lsq[allx]*ny+rsq[ally]
        valid &= (np.isin(out,baseids)|(out==allid))
        ids=allid[valid]
        print(json.dumps({'deleted_label':deleted,'closed_one_element_extensions':len(ids)}),flush=True)
        base_sets.append({'deleted_label':deleted,'count':len(ids)})
        for identifier in ids:
            pair=(int(identifier)//ny,int(identifier)%ny)
            full=frozenset(base|{pair})
            survivors.setdefault(full,[]).append(deleted)
    px=list(itertools.permutations(range(3)));py=list(itertools.permutations(range(5)))
    cx=np.array([[xidx[conjugate(f,p)]for f in X]for p in px],dtype=int)
    cy=np.array([[yidx[conjugate(f,p)]for f in Y]for p in py],dtype=int)
    constx={xidx[(i,)*3]for i in range(3)};consty={yidx[(j,)*5]for j in range(5)}
    def canonical(full):
        extras=[(a,b)for a,b in full if not(a in constx and b in consty)]
        return min(tuple(sorted(int(cx[i,a])*ny+int(cy[j,b])for a,b in extras))
                   for i in range(len(px))for j in range(len(py)))
    classes={}
    for full,deleted in survivors.items():
        key=canonical(full)
        classes.setdefault(key,{'pairs':sorted(full),'deletion_bases':set(),'labelled_occurrences':0})
        classes[key]['deletion_bases'].update(deleted);classes[key]['labelled_occurrences']+=1
    out=[]
    for key,record in sorted(classes.items()):
        record['deletion_bases']=sorted(record['deletion_bases'])
        ps=[tuple(v)for v in record['pairs']]
        identity=(xidx[(0,1,2)],yidx[(0,1,2,3,4)])
        ps.remove(identity);ps.insert(0,identity)
        pos={v:i for i,v in enumerate(ps)}
        table=[]
        for la,ra in ps:
            row=[]
            for lb,rb in ps:
                product=(int(lc[la,lb]),yidx[compose(Y[rb],Y[ra])])
                assert product in pos
                row.append(pos[product])
            table.append(row)
        record.update({'table':table,'identity':0,'canonical_nonideal_codes':list(key)})
        out.append(record)
    result={'scope':'faithful one-element extensions of the five literal single-deletion submonoids only',
            'bases':base_sets,'distinct_labelled_sets':len(survivors),'isomorphism_classes':len(out),'classes':out}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='classes'},indent=2),flush=True)


if __name__=='__main__':main()
