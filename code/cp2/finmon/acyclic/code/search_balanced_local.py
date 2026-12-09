"""Local search in balanced path partitions, allowing label-breaking moves.

The starting category is the verified39 model. Each proposal redistributes
whole zero-sum pieces across selected short-composite blocks. We retain only
categories with H4(F2)=F2, H3(F2)=0 and a nonzero degree-two square. This is a
construction search, never a complete exclusion or integral certificate.
"""
import argparse, collections, functools, itertools, json, random, time
from pathlib import Path
from certify_five import build
from search_balanced_short import W, canonical, reduced_top_rank, construct, minimize_longs

VECTORS = (
    tuple(tuple((1 if a==0 else -1)*v for v in W[b]) for a in range(2) for b in range(6)),
    tuple((W[b][c],) for b in range(6) for c in range(4)),
    tuple(tuple((1 if d==0 else -1)*W[b][c] for b in range(6)) for c in range(4) for d in range(2)),
)

@functools.lru_cache(maxsize=None)
def vector_covers(level, items, count):
    vectors=VECTORS[level];n=len(items);q=len(vectors[0]);zero=[];sums=[None]*(1<<n);sums[0]=(0,)*q
    for mask in range(1,1<<n):
        bit=mask&-mask;i=bit.bit_length()-1
        sums[mask]=tuple(a+b for a,b in zip(sums[mask^bit],vectors[items[i]]))
        if not any(sums[mask]):zero.append(mask)
    containing=[[m for m in zero if m>>i&1] for i in range(n)];out=[]
    def rec(left,blocks):
        if not left:
            if len(blocks)==count:out.append(canonical([[items[i] for i in range(n) if m>>i&1] for m in blocks]))
            return
        if len(blocks)==count:return
        i=(left&-left).bit_length()-1
        for m in containing[i]:
            if m&left==m:rec(left^m,blocks+[m])
    rec((1<<n)-1,[])
    return tuple(out)

def scalar_cover(rng,items,count):
    values=VECTORS[1];plus=[i for i in items if values[i][0]>0];minus=[i for i in items if values[i][0]<0];zero=[i for i in items if not values[i][0]]
    assert len(plus)==len(minus);rng.shuffle(minus)
    blocks=[[x,y] for x,y in zip(plus,minus)]+[[i] for i in zero]
    if len(blocks)<count:return None
    while len(blocks)>count:
        i,j=sorted(rng.sample(range(len(blocks)),2));blocks[i].extend(blocks.pop(j))
    return canonical(blocks)

def initial():
    x=json.load(open('FINMON_CP2/acyclic/outputs/five_object_cp2_generated39_candidate.json'))
    arrows,comp,*_=build(x['table']);h={(i,j):[k for k,p in enumerate(arrows) if p==(i,j)] for i in range(5) for j in range(i+1,5)}
    parts=[]
    for i in range(3):
        blocks=collections.defaultdict(list)
        for a,x in enumerate(h[i,i+1]):
            for b,y in enumerate(h[i+1,i+2]):blocks[comp[x,y]].append(a*len(h[i+1,i+2])+b)
        parts.append(canonical(blocks.values()))
    return tuple(parts)

def main():
    p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=20000);p.add_argument('--seed',type=int,default=0);p.add_argument('--output',required=True);a=p.parse_args()
    rng=random.Random(a.seed);base=initial();assert construct(base)['nonzero_square_mod2']
    pool=[(39,base)];seen={base};hist=collections.Counter();best=39;start=time.monotonic();found=[]
    stream=Path(a.output+'.records.jsonl').open('w')
    for trial in range(a.samples):
        parent=rng.choice(pool[:min(50,len(pool))] if trial%3 else pool)[1]
        level=rng.choices(range(3),weights=(1,3,1))[0];old=parent[level]
        take=rng.choices((1,2,3),weights=(1,6,2))[0];take=min(take,len(old));selected=sorted(rng.sample(range(len(old)),take))
        items=tuple(sorted(sum((old[i] for i in selected),())))
        count=max(1,take+rng.choice((-1,0,0,0,1)))
        if level==1:new=scalar_cover(rng,items,count)
        else:
            choices=vector_covers(level,items,count);new=rng.choice(choices) if choices else None
        if new is None:hist['no_cover']+=1;continue
        parts=list(parent);parts[level]=canonical([old[i] for i in range(len(old)) if i not in selected]+list(new));parts=tuple(parts)
        if parts in seen:hist['duplicate']+=1;continue
        seen.add(parts)
        rank=reduced_top_rank(parts)
        if rank!=23:hist['top_rank_'+str(rank)]+=1;continue
        r=construct(parts);hist['initial_'+str(r['betti_mod2'])]+=1
        assert r['betti_mod2'][1]==0 and r['betti_mod2'][4]==1
        if r['betti_mod2'][3] or not r['nonzero_square_mod2']:continue
        hist['nonzero_square']+=1
        predicted=-11+6*len(parts[0])+2*len(parts[1])+8*len(parts[2])-len(parts[0])*len(parts[2])
        assert r['arrows']-r['betti_mod2'][2]+1==predicted
        if predicted<=best+8:
            pool.append((predicted,parts));pool.sort(key=lambda x:x[0]);del pool[500:]
        if predicted>=best:continue
        candidate=minimize_longs(parts,r,rng);hist['coarsened_'+str(candidate['betti_mod2'])]+=1
        candidate.update(trial=trial,seed=a.seed,predicted_final_arrows=predicted)
        stream.write(json.dumps(candidate,separators=(',',':'))+'\n');stream.flush()
        if candidate['betti_mod2']==[1,0,1,0,1] and candidate['arrows']<best:
            best=candidate['arrows'];assert best==predicted
            filename=a.output+'.candidate_'+str(best)+'.json';Path(filename).write_text(json.dumps(candidate,indent=2)+'\n');found.append(filename)
            print(json.dumps({'new_candidate':best,'path':filename,'profile':candidate['table']['profile'],'trial':trial}),flush=True)
        if trial%1000==0:print(json.dumps({'trial':trial,'distinct':len(seen),'best':best,'pool':len(pool),'histogram':dict(hist),'seconds':time.monotonic()-start}),flush=True)
    stream.close();out={'status':'COMPLETE_CONSTRUCTION_SEARCH_ONLY','seed':a.seed,'requested_trials':a.samples,'distinct_short_partitions':len(seen),'best_arrows':best,'candidate_files':found,'histogram':dict(hist),'pool_size':len(pool),'seconds':time.monotonic()-start}
    Path(a.output+'.summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)

if __name__=='__main__':main()
