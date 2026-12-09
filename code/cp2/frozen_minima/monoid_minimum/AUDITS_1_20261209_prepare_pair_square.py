#!/usr/bin/env python3
import argparse,json
from pathlib import Path
import numpy as np


def prepare(ambients,output):
    lines=[str(len(ambients))]
    for z in ambients:
        p,q,n=z['p'],z['q'],z['size'];aa,bb=p-1,q-1
        X=np.array(z['X']);Y=np.array(z['Y']);phi=((Y[1:]-Y[0])@(X[1:]-X[0]).T)%3
        K=set(z['minimal_ideal']);extras=[j for j in range(n)if j and j not in K];pos={v:i for i,v in enumerate(extras)}
        lines.append(' '.join(map(str,[z['ambient_index'],p,q,n])))
        lines.extend(' '.join(map(str,row))for row in z['table']);lines.append(' '.join(str(pos.get(j,-1))for j in range(n)))
        ex=[np.zeros(aa,dtype=int)]+[np.eye(aa,dtype=int)[:,k]for k in range(aa)];ey=[np.zeros(bb,dtype=int)]+[np.eye(bb,dtype=int)[:,k]for k in range(bb)]
        for j in range(n):
            L=z['actions'][j]['L'];R=z['actions'][j]['R']
            A=np.column_stack([ex[L[k]]-ex[L[0]]for k in range(1,p)])%3
            B=np.column_stack([ey[R[k]]-ey[R[0]]for k in range(1,q)]).T%3
            f=phi@ex[L[0]]%3;g=ey[R[0]]@phi%3
            h=-np.outer(f,g)%3 if j in K else np.zeros((bb,aa),dtype=int)
            assert np.array_equal(B@phi%3,phi@A%3)
            vals=np.concatenate([A.flatten(),B.flatten(),f,g,h.flatten()]);lines.append(' '.join(map(str,vals)))
    output.write_text('\n'.join(lines)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('input');parser.add_argument('--output',required=True);args=parser.parse_args()
    prepare(json.loads(Path(args.input).read_text())['ambients'],Path(args.output))
