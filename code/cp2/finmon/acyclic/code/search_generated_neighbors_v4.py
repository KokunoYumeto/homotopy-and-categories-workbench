"""Construction-only CP23-labelled search with variable endpoint sizes.

Unlike the earlier searches this allows two or three arrows in either
endpoint adjacent hom-set. Independent integral verification is required
before any candidate is asserted to be a projective-plane model.
"""
import argparse, collections, itertools, json, random, time
from pathlib import Path
from certify_five import basis
from search_generated_neighbors_v2 import category
from refine_longest_hom import refine

def top(S,M,alpha):
    A,B,C,D=S
    P=[[M[a][b] for b in B] for a in A]
    Q=[[M[b][c] for c in C] for b in B]
    R=[[M[c][d] for d in D] for c in C]
    p=[[(alpha[a][b]-alpha[A[0]][b])&1 for b in B] for a in A]
    q=[[(alpha[c][d]-alpha[c][D[0]])&1 for d in D] for c in C]
    if not any(itertools.chain.from_iterable(p)) or not any(itertools.chain.from_iterable(q)):return None
    rows={};cols=[];squares=[]
    for a in range(1,len(A)):
        for b in range(len(B)):
            for c in range(len(C)):
                for d in range(1,len(D)):
                    z=0
                    for aa in (0,a):
                        for dd in (0,d):
                            for face in ((0,P[aa][b],c,dd),(1,aa,Q[b][c],dd),(2,aa,b,R[c][dd])):
                                ix=rows.setdefault(face,len(rows));z^=1<<ix
                    cols.append(z);squares.append(p[a][b]*q[c][d])
    rank=len(basis(cols));aug=len(basis([x|(y<<len(rows)) for x,y in zip(cols,squares)]))
    return len(cols)-rank if aug>rank else None

def main():
    p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=100000);p.add_argument('--seed',type=int,default=0);p.add_argument('--output',required=True);p.add_argument('--initial',required=True);a=p.parse_args()
    rng=random.Random(a.seed);data=json.load(open('FINMON_CP2/monoid/certificates/cp23_literal.json'));M=data['table'];alpha=data['cocycle']
    initial=json.load(open(a.initial));base=tuple(tuple(x) for x in initial['adjacent_sets']);best=initial['arrows']
    pools={(len(base[0]),len(base[3])):[(best,base)]};seen=set();hist=collections.Counter();passing=0;found=[];start=time.monotonic()
    stream=Path(a.output+'.records.jsonl').open('w')
    for trial in range(a.samples):
        if trial==0:S=base
        else:
            key=rng.choice(list(pools));pool=pools[key]
            parent=rng.choice(pool[:min(50,len(pool))] if trial%3 else pool)[1]
            S=[list(x) for x in parent];level=rng.randrange(4);x=S[level];kind=rng.randrange(8)
            cap=3 if level in (0,3) else 8
            if kind==0 and len(x)>2:x.pop(rng.randrange(len(x)))
            elif kind==1 and len(x)<cap:x.append(rng.choice([i for i in range(23) if i not in x]))
            else:x[rng.randrange(len(x))]=rng.choice([i for i in range(23) if i not in x])
            S=tuple(tuple(sorted(x)) for x in S)
        if S in seen:continue
        seen.add(S);b4=top(S,M,alpha)
        if b4 is None:hist['pulled_square_zero']+=1;continue
        r=category(S,M);assert r['betti_mod2'][4]==b4
        hist[str(r['betti_mod2'])]+=1
        if r['betti_mod2'][1]!=0:continue
        original=r
        if r['betti_mod2'][2]>1:
            improved=refine(r)
            if improved is not None:r=improved
        score=r['arrows']+b4-1+2*r['betti_mod2'][3]+2*(r['betti_mod2'][2]-1)
        shape=(len(S[0]),len(S[3]));pool=pools.setdefault(shape,[])
        # Keep a separate population for each endpoint size. This avoids
        # losing larger endpoint seeds before neighboring middle reductions.
        if not pool or score<=pool[0][0]+12:
            pool.append((score,S));pool.sort(key=lambda x:x[0]);del pool[300:]
        if r['betti_mod2'][2]==1:
            passing+=1;r.update(score=score,trial=trial,seed=a.seed)
            stream.write(json.dumps(r,separators=(',',':'))+'\n')
            if r['betti_mod2']==[1,0,1,0,1] and r['arrows']<best:
                best=r['arrows'];filename=a.output+'.candidate_'+str(best)+'.json';found.append(filename)
                Path(filename).write_text(json.dumps(r,indent=2)+'\n')
                print(json.dumps({'new_candidate':best,'profile':r['table']['profile'],'trial':trial,'path':filename}),flush=True)
        if trial%2000==0:
            stream.flush();print(json.dumps({'trial':trial,'distinct':len(seen),'best':best,'passing':passing,'pools':{str(k):[len(v),v[0][0]] for k,v in pools.items()},'seconds':time.monotonic()-start}),flush=True)
    stream.close();result={'status':'COMPLETE_CONSTRUCTION_SEARCH_ONLY','seed':a.seed,'requested_trials':a.samples,'distinct_seeds_tested':len(seen),'passing_H1_H2_and_nonzero_pulled_square':passing,'best_arrows':best,'candidate_files':found,'histogram':dict(hist),'pools':{str(k):[len(v),v[0][0]] for k,v in pools.items()},'seconds':time.monotonic()-start}
    Path(a.output+'.summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
