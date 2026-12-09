#!/usr/bin/env python3
import argparse,json
from pathlib import Path
import numpy as np


def rref_rows(a):
    a=np.array(a,dtype=int).copy()%3;row=0
    for col in range(a.shape[1]):
        pos=next((i for i in range(row,len(a))if a[i,col]),None)
        if pos is None:continue
        a[[row,pos]]=a[[pos,row]];a[row]=a[row]*a[row,col]%3
        for i in range(len(a)):
            if i!=row and a[i,col]:a[i]=(a[i]-a[i,col]*a[row])%3
        row+=1
        if row==len(a):break
    return a[:row]


def prepare(source,output):
    ambients=source['ambients'];lines=[str(len(ambients))];maps=[]
    for a in ambients:
        p,q=a['p'],a['q'];d=(p-1)*(q-1);K=set(a['minimal_ideal']);extras=[i for i in range(a['size'])if i!=0 and i not in K];pos={v:i for i,v in enumerate(extras)}
        lines.append(' '.join(map(str,[a['ambient_index'],p,q,d,len(extras)])))
        for u in extras:lines.append(' '.join(str(pos.get(a['table'][u][v],-1))for v in extras))
        ex=[np.zeros(p-1,dtype=int)]+[np.eye(p-1,dtype=int)[:,k]for k in range(p-1)]
        ey=[np.zeros(q-1,dtype=int)]+[np.eye(q-1,dtype=int)[:,k]for k in range(q-1)]
        allrows=[]
        for u in extras:
            L=a['actions'][u]['L'];R=a['actions'][u]['R']
            F=np.column_stack([ex[L[k]]-ex[L[0]]for k in range(1,p)])
            G=np.column_stack([ey[R[k]]-ey[R[0]]for k in range(1,q)])
            rows=rref_rows(np.kron(F.T,np.eye(q-1,dtype=int))-np.kron(np.eye(p-1,dtype=int),G.T))
            allrows.append(rows.tolist());lines.append(str(len(rows)))
            lines.extend(' '.join(map(str,row))for row in rows)
        maps.append({'ambient_index':a['ambient_index'],'extra_labels':extras,'constraints':allrows})
    output.write_text('\n'.join(lines)+'\n')
    return maps

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('input');parser.add_argument('--output',required=True);parser.add_argument('--map',required=True);args=parser.parse_args()
    maps=prepare(json.loads(Path(args.input).read_text()),Path(args.output));Path(args.map).write_text(json.dumps(maps,indent=2)+'\n')
