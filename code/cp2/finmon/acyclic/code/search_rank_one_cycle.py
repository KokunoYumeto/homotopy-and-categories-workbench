#!/usr/bin/env python3
"""Construction-only search on the4x4 primitive cycle underlying the38 model.

Adjacent shape(2,4,4,2), arbitrary balanced short-path partitions, no CP23
label constraint. The free-path quotient constructor is reused explicitly;
every improvement still requires a separate integral/cup/pi1 certificate.
"""
from pathlib import Path
import argparse,collections,functools,itertools,json,random,time
import search_balanced_short as core
from certify_five import basis

SHAPE=(2,4,4,2)
W=((1,-1,-1,1),(-1,1,1,-1),(1,-1,-1,1),(-1,1,1,-1))
core.SHAPE=SHAPE
core.W=W

def rank(parts):
    p,q,r=[core.partition_map(x,SHAPE[i]*SHAPE[i+1])for i,x in enumerate(parts)]
    rows={};columns=[]
    for b in range(4):
        for c in range(4):
            v=0
            for a in range(2):
                for d in range(2):
                    for face in [(0,p[4*a+b],c,d),(1,a,q[4*b+c],d),(2,a,b,r[2*c+d])]:
                        ix=rows.setdefault(face,len(rows));v^=1<<ix
            columns.append(v)
    assert functools.reduce(int.__xor__,columns,0)==0
    return len(basis(columns))

def random_q(rng,n):
    plus=[4*b+c for b in range(4)for c in range(4)if W[b][c]>0]
    minus=[4*b+c for b in range(4)for c in range(4)if W[b][c]<0]
    rng.shuffle(minus);blocks=[[x,y]for x,y in zip(plus,minus)]
    while len(blocks)>n:
        i,j=sorted(rng.sample(range(len(blocks)),2));blocks[i].extend(blocks.pop(j))
    return core.canonical(blocks)

def main():
    p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=100000);p.add_argument('--seed',type=int,default=0);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert not list(a.output.parent.glob(a.output.name+'.*'))
    rng=random.Random(a.seed);start=time.monotonic();best=38;hist=collections.Counter();seen=set();found=[]
    us=core.balanced_partitions([tuple((1 if aa==0 else -1)*v for v in W[b])for aa in range(2)for b in range(4)],2,4)
    ws=core.balanced_partitions([tuple((1 if d==0 else -1)*W[b][c]for b in range(4))for c in range(4)for d in range(2)],2,4)
    print(json.dumps({'status':'CONSTRUCTION_ONLY_STARTED','u_partitions':len(us),'w_partitions':len(ws),'shape':SHAPE,'cycle':W}),flush=True)
    with Path(str(a.output)+'.records.jsonl').open('x')as stream:
        for trial in range(a.samples):
            u,w=rng.choice(us),rng.choice(ws);nv=rng.randrange(3,9)
            predicted=-3+6*len(u)+2*nv+6*len(w)-len(u)*len(w)
            if predicted>=best or predicted<32:hist['outside_improvement_budget']+=1;continue
            q=random_q(rng,nv);parts=(u,q,w)
            if parts in seen:hist['duplicate']+=1;continue
            seen.add(parts);rk=rank(parts)
            if rk!=15:hist['top_rank_'+str(rk)]+=1;continue
            model=core.construct(parts);hist['betti_'+str(model['betti_mod2'])]+=1
            assert model['betti_mod2'][1]==0 and model['betti_mod2'][4]==1
            if model['betti_mod2'][3]or not model['nonzero_square_mod2']:continue
            assert model['arrows']-model['betti_mod2'][2]+1==predicted
            candidate=core.minimize_longs(parts,model,rng)
            candidate.update(trial=trial,seed=a.seed,preserved_cycle_shape=SHAPE,preserved_cycle_matrix=W,predicted_final_arrows=predicted)
            stream.write(json.dumps(candidate,separators=(',',':'))+'\n');stream.flush()
            hist['nonzero_square_mod2']+=1
            if candidate['betti_mod2']==[1,0,1,0,1]and candidate['arrows']<best:
                best=candidate['arrows'];filename=Path(str(a.output)+f'.candidate_{best}.json')
                with filename.open('x')as f:f.write(json.dumps(candidate,indent=2)+'\n')
                found.append(str(filename));print(json.dumps({'candidate_arrows':best,'path':str(filename),'trial':trial}),flush=True)
            if trial%1000==0:print(json.dumps({'trial':trial,'distinct':len(seen),'best':best,'histogram':dict(hist),'seconds':time.monotonic()-start}),flush=True)
    result={'status':'COMPLETE_CONSTRUCTION_PROBE_ONLY','samples':a.samples,'seed':a.seed,'shape':SHAPE,'cycle':W,'distinct_partitions':len(seen),'best_arrows':best,'candidate_files':found,'histogram':dict(hist),'seconds':time.monotonic()-start}
    with Path(str(a.output)+'.summary.json').open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
