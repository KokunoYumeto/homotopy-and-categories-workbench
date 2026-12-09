"""Construction search through arbitrary balanced short-path relations.

This version uses four middle arrows in each degree and a pure-tensor top cycle. No CP23 label constraint is imposed. Every generated category is an actual
quotient of the free length-four path category, with one extreme 0->4 arrow.
All assertions below are construction checks, not a minimum census.
"""
import argparse, collections, functools, itertools, json, random, time
from pathlib import Path
from certify_five import build, basis, nullspace, transpose

SHAPE = (2, 4, 4, 2)
W = ((1,-1,-1,1),(-1,1,1,-1),(1,-1,-1,1),(-1,1,1,-1))
PAIRS = tuple(itertools.combinations(range(5),2))

def canonical(parts):
    return tuple(sorted(tuple(sorted(p)) for p in parts))

def partition_map(parts, n):
    out = [-1]*n
    for j,block in enumerate(parts):
        for i in block:
            assert out[i] == -1
            out[i] = j
    assert all(v >= 0 for v in out)
    return out

def balanced_partitions(vectors, minimum, maximum):
    """Literal exact covers by nonempty zero-sum subsets, no relabelling cut."""
    n = len(vectors); q = len(vectors[0]); zeros = []
    sums = [None]*(1<<n); sums[0] = (0,)*q
    for mask in range(1,1<<n):
        bit = mask & -mask; i = bit.bit_length()-1
        sums[mask] = tuple(a+b for a,b in zip(sums[mask^bit],vectors[i]))
        if not any(sums[mask]): zeros.append(mask)
    containing = [[m for m in zeros if m>>i&1] for i in range(n)]
    result = []
    def rec(left, blocks):
        if not left:
            if minimum <= len(blocks) <= maximum:
                result.append(canonical([[i for i in range(n) if m>>i&1] for m in blocks]))
            return
        if len(blocks) == maximum:return
        i = (left&-left).bit_length()-1
        for m in containing[i]:
            if m&left == m:rec(left^m,blocks+[m])
    rec((1<<n)-1,[])
    assert len(set(result)) == len(result)
    return result

def random_middle(rng, blocks):
    plus = [4*b+c for b in range(4) for c in range(4) if W[b][c] == 1]
    minus = [4*b+c for b in range(4) for c in range(4) if W[b][c] == -1]
    zero = [4*b+c for b in range(4) for c in range(4) if W[b][c] == 0]
    rng.shuffle(minus)
    p = [[a,b] for a,b in zip(plus,minus)]+[[i] for i in zero]
    while len(p)>blocks:
        i,j = sorted(rng.sample(range(len(p)),2));p[i].extend(p.pop(j))
    return canonical(p)

def reduced_top_rank(parts):
    u,v,w = [partition_map(p,SHAPE[i]*SHAPE[i+1]) for i,p in enumerate(parts)]
    rows = {}; columns = []
    for b in range(4):
        for c in range(4):
            col = 0
            for a in range(2):
                for d in range(2):
                    for f in ((0,u[4*a+b],c,d),(1,a,v[4*b+c],d),(2,a,b,w[2*c+d])):
                        ix = rows.setdefault(f,len(rows));col ^= 1<<ix
            columns.append(col)
    # W is a literal integral cycle, hence also a nonzero mod-two cycle.
    assert not functools.reduce(int.__xor__, (columns[4*b+c] for b in range(4) for c in range(4) if W[b][c]&1), 0)
    return len(basis(columns))

def construct(parts, long_parts=None):
    classes = {}; maps = {}
    for length in range(1,5):
        for i in range(5-length):
            j=i+length; words=list(itertools.product(*(range(SHAPE[k]) for k in range(i,j))))
            if length == 1:groups=[[p] for p in words]
            elif length == 2:groups=[[words[x] for x in block] for block in parts[i]]
            elif length == 4:groups=[words]
            else:
                parent=list(range(len(words)));ix={p:k for k,p in enumerate(words)}
                def root(x):
                    while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
                    return x
                for cut in range(2):
                    seen={}
                    for p in words:
                        key=(p[:cut],maps[i+cut,i+cut+2][p[cut:cut+2]],p[cut+2:])
                        x=root(ix[p])
                        if key in seen:parent[x]=root(seen[key])
                        else:seen[key]=x
                d=collections.defaultdict(list)
                for p in words:d[root(ix[p])].append(p)
                groups=list(d.values())
                if long_parts is not None:
                    groups=[sum((groups[x] for x in block),[]) for block in long_parts[i]]
            groups=sorted(groups,key=lambda x:x[0]);classes[i,j]=groups
            maps[i,j]={p:k for k,block in enumerate(groups) for p in block}
    arrows=[(i,i,None) for i in range(5)];ids={}
    for i,j in PAIRS:
        for k,block in enumerate(classes[i,j]):ids[i,j,k]=len(arrows);arrows.append((i,j,block[0]))
    products=[ids[i,l,maps[i,l][p+q]] for i,j,p in arrows[5:] for k,l,q in arrows[5:] if j==k]
    table={'profile':[len(classes[p]) for p in PAIRS],'products':products}
    ar,comp,ch,idx,bd,checks=build(table)
    ranks={d:len(basis(bd[d])) for d in bd}
    betti=[len(ch[d])-ranks.get(d,0)-ranks.get(d+1,0) for d in range(5)]
    z=[]
    for chain in ch[4]:
        a,b,c,d=(arrows[x][2][0] for x in chain)
        z.append((1 if a==d else -1)*W[b][c])
    assert not functools.reduce(int.__xor__, (col for col,c in zip(bd[4],z) if c&1),0)
    result={'table':table,'betti_mod2':betti,'f_vector':[len(ch[d]) for d in range(5)],
            'short_partitions':parts,'long_partitions':long_parts,'preserved_four_cycle':z,
            'arrows':len(arrows),'associativity_checks':checks}
    if betti[3:] == [0,1]:
        # In characteristic two the square pairing is additive on H^2.
        # Every cochain returned below is checked against every d3 column.
        square_alpha=None
        for alpha in nullspace(bd[3],len(ch[2])):
            pairing=0
            for chain,c in zip(ch[4],z):
                if c&1:pairing^=((alpha>>idx[2][chain[:2]])&(alpha>>idx[2][chain[2:]])&1)
            if pairing:square_alpha=alpha;break
        result['nonzero_square_mod2']=square_alpha is not None
        if square_alpha is not None:result['alpha_mod2']=hex(square_alpha)
    else:result['nonzero_square_mod2']=False
    return result

def minimize_longs(parts, initial, rng):
    # Every partition of either length-three hom-set is a valid congruence,
    # because all its further composites land in the singleton Hom(0,4).
    longs=[tuple((i,) for i in range(initial['table']['profile'][j])) for j in (2,6)]
    current=initial
    while current['betti_mod2'][2]>1:
        choices=[(side,i,j) for side in range(2) for i,j in itertools.combinations(range(len(longs[side])),2)]
        rng.shuffle(choices);accepted=False
        for side,i,j in choices:
            trial=list(longs);p=list(trial[side]);p[i]=tuple(sorted(p[i]+p[j]));p.pop(j);trial[side]=tuple(p)
            candidate=construct(parts,trial)
            if candidate['betti_mod2'][3:] == [0,1] and candidate['nonzero_square_mod2']:
                assert candidate['betti_mod2'][2]==current['betti_mod2'][2]-1
                longs=trial;current=candidate;accepted=True;break
        if not accepted:break
    return current

def main():
    p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=10000);p.add_argument('--seed',type=int,default=0);p.add_argument('--output',required=True);a=p.parse_args()
    rng=random.Random(a.seed);start=time.monotonic()
    us=balanced_partitions([tuple((1 if x==0 else -1)*v for v in W[b]) for x in range(2) for b in range(4)],2,4)
    ws=balanced_partitions([tuple((1 if d==0 else -1)*W[b][c] for b in range(4)) for c in range(4) for d in range(2)],2,4)
    print(json.dumps({'u_partitions':len(us),'w_partitions':len(ws),'u_counts':dict(collections.Counter(map(len,us))),'w_counts':dict(collections.Counter(map(len,ws)))}),flush=True)
    hist=collections.Counter();seen=set();best=38;found=[]
    record=Path(a.output+'.records.jsonl').open('w')
    for trial in range(a.samples):
        u=rng.choice(us);w=rng.choice(ws);nv=rng.randrange(2,9)
        predicted=-3+6*len(u)+2*nv+6*len(w)-len(u)*len(w)
        if predicted>=best or predicted<31:hist['outside_improvement_budget']+=1;continue
        v=random_middle(rng,nv);parts=(u,v,w)
        if parts in seen:hist['duplicate']+=1;continue
        seen.add(parts)
        rank=reduced_top_rank(parts)
        if rank!=15:hist['top_rank_'+str(rank)]+=1;continue
        model=construct(parts);hist['initial_'+str(model['betti_mod2'])]+=1
        assert model['betti_mod2'][1]==0 and model['betti_mod2'][4]==1
        if model['betti_mod2'][3] or not model['nonzero_square_mod2']:continue
        hist['initial_nonzero_square']+=1
        candidate=minimize_longs(parts,model,rng);hist['coarsened_'+str(candidate['betti_mod2'])]+=1
        candidate.update(trial=trial,seed=a.seed,predicted_final_arrows=predicted)
        record.write(json.dumps(candidate,separators=(',',':'))+'\n');record.flush()
        if candidate['betti_mod2']==[1,0,1,0,1] and candidate['arrows']<best:
            best=candidate['arrows'];assert best==predicted
            filename=a.output+'.candidate_'+str(best)+'.json';Path(filename).write_text(json.dumps(candidate,indent=2)+'\n');found.append(filename)
            print(json.dumps({'new_candidate':best,'path':filename,'trial':trial,'profile':candidate['table']['profile']}),flush=True)
        if trial%1000==0:print(json.dumps({'trial':trial,'distinct':len(seen),'best':best,'histogram':dict(hist),'seconds':time.monotonic()-start}),flush=True)
    record.close();out={'status':'COMPLETE_CONSTRUCTION_SEARCH_ONLY','seed':a.seed,'requested_trials':a.samples,'distinct_short_partitions':len(seen),'best_arrows':best,'candidate_files':found,'histogram':dict(hist),'seconds':time.monotonic()-start}
    Path(a.output+'.summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)

if __name__=='__main__':main()
