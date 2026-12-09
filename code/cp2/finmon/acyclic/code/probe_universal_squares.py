"""Construction-only probe of universal categories over retained tables.

This is not an exclusion certificate or enumeration-scope claim.
"""
import argparse
from collections import Counter, deque
import gzip
import json
from pathlib import Path
import time
from compare_v10_v11_regression import short_record
from certify_five import build, basis, nullspace

PAIRS = [(i,j) for i in range(5) for j in range(i+1,5)]


def universal(record):
    h=record['profile'];A,U,_,_,B,V,_,C,W,D=h
    P,Q,R=record['p'],record['q'],record['r']
    def components(n,edges):
        graph=[[] for _ in range(n)]
        for x,y in edges:graph[x].append(y);graph[y].append(x)
        out=[-1]*n;count=0
        for i in range(n):
            if out[i]>=0:continue
            out[i]=count;todo=deque([i])
            while todo:
                x=todo.popleft()
                for y in graph[x]:
                    if out[y]<0:out[y]=count;todo.append(y)
            count+=1
        return out,count
    L,nL=components(A*V+U*C,((a*V+Q[b*C+c],A*V+P[a*B+b]*C+c)
                    for a in range(A) for b in range(B) for c in range(C)))
    K,nK=components(B*W+V*D,((b*W+R[c*D+d],B*W+Q[b*C+c]*D+d)
                    for b in range(B) for c in range(C) for d in range(D)))
    shape=[A,U,nL,1,B,V,nK,C,W,D]
    arrows=[(i,i,0) for i in range(5)];hom={}
    for (i,j),size in zip(PAIRS,shape):
        hom[i,j]=list(range(len(arrows),len(arrows)+size))
        arrows.extend((i,j,x) for x in range(size))
    products=[]
    for i,j,x in arrows[5:]:
        for l,k,y in arrows[5:]:
            if j!=l:continue
            if (i,j,k)==(0,1,2):z=P[x*B+y]
            elif (i,j,k)==(1,2,3):z=Q[x*C+y]
            elif (i,j,k)==(2,3,4):z=R[x*D+y]
            elif (i,j,k)==(0,1,3):z=L[x*V+y]
            elif (i,j,k)==(0,2,3):z=L[A*V+x*C+y]
            elif (i,j,k)==(1,2,4):z=K[x*W+y]
            elif (i,j,k)==(1,3,4):z=K[B*W+x*D+y]
            else:assert i==0 and k==4;z=0
            products.append(hom[i,k][z])
    return {'profile':shape,'products':products}


def analyze(table):
    ar,comp,ch,idx,bd,assoc=build(table)
    ranks={d:len(basis(bd[d])) for d in bd}
    betti=[len(ch[d])-ranks.get(d,0)-ranks.get(d+1,0) for d in range(5)]
    # Columns of d4 are represented in C3.  Form its rows for kernel vectors
    # whose coordinates index the literal four-simplices.
    rows=[sum(((col>>r)&1)<<j for j,col in enumerate(bd[4])) for r in range(len(ch[3]))]
    cycles=list(nullspace(rows,len(ch[4])))
    assert len(cycles)==betti[4]
    positive=[]
    for alpha in nullspace(bd[3],len(ch[2])):
        values=0
        for j,word in enumerate(ch[4]):
            if (alpha>>idx[2][word[:2]])&(alpha>>idx[2][word[2:]])&1:values|=1<<j
        if any((values&z).bit_count()%2 for z in cycles):positive.append(alpha);break
    return {'betti':betti,'f_vector':[len(ch[d]) for d in range(5)],
            'arrows':len(ar),'nonzero_square':bool(positive),
            'positive_cocycle':hex(positive[0]) if positive else None}


def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--limit',type=int,default=1000);a=p.parse_args()
    seen=set();hist=Counter();start=time.monotonic();positive=[]
    with gzip.open(a.source,'rt') as source,a.out.open('w') as dest:
        for line in source:
            short=short_record(json.loads(line));key=tuple(tuple(short[k]) for k in ('profile','p','q','r'))
            if key in seen:continue
            seen.add(key);table=universal(short);result=analyze(table)
            hist[str((tuple(result['betti']),result['nonzero_square']))]+=1
            dest.write(json.dumps({'short':short,'table':table,'analysis':result},separators=(',',':'))+'\n')
            if result['nonzero_square']:positive.append({'arrows':result['arrows'],'profile':table['profile'],'betti':result['betti']})
            if len(seen)>=a.limit:break
    report={'status':'CONSTRUCTION_PROBE_ONLY','distinct_short_records':len(seen),'histogram':dict(hist),'positive_models':positive,'seconds':time.monotonic()-start}
    Path(str(a.out)+'.summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))


if __name__=='__main__':main()
