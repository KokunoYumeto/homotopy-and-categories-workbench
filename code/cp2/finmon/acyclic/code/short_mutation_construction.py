#!/usr/bin/env python3
"""Construction-only search of arbitrary short maps near the checked38 model.

No monoid labels are imposed. Every tested universal category is rebuilt by
the existing literal nerve code. Sampling and mod2 candidates are never an
exclusion theorem or a complete integral homotopy certification.
"""
from pathlib import Path
from collections import Counter
import argparse,gzip,hashlib,json,random,time
from compare_v10_v11_regression import short_record
from certify_five import basis
from probe_universal_squares import universal,analyze

ROOT=Path(__file__).resolve().parents[2]

def normalize(values):
    seen={}
    return tuple(seen.setdefault(value,len(seen))for value in values)

def normalized(B,C,P,Q,R):
    return (B,C,normalize(P),normalize(Q),normalize(R))

def record(state):
    B,C,P,Q,R=state
    return {'profile':[2,max(P)+1,1,1,B,max(Q)+1,1,C,max(R)+1,2],
            'p':list(P),'q':list(Q),'r':list(R)}

def top_dimension(state):
    B,C,P,Q,R=state;U=max(P)+1;V=max(Q)+1;W=max(R)+1
    columns=[]
    for b in range(B):
        for c in range(C):
            value=(1<<(P[b]*C+c))^(1<<(P[B+b]*C+c))
            value^=1<<(U*C+Q[b*C+c])
            value^=(1<<(U*C+V+b*W+R[2*c]))^(1<<(U*C+V+b*W+R[2*c+1]))
            columns.append(value)
    return B*C-len(basis(columns))

def mutate(state,rng):
    B,C,P,Q,R=state;data=[list(P),list(Q),list(R)];kind=rng.randrange(16)
    if kind==0 and B>3:
        b=rng.randrange(B);P=[P[a*B+i]for a in range(2)for i in range(B)if i!=b]
        Q=[Q[i*C+c]for i in range(B)if i!=b for c in range(C)]
        return normalized(B-1,C,P,Q,R)
    if kind==1 and C>3:
        c=rng.randrange(C);Q=[Q[b*C+i]for b in range(B)for i in range(C)if i!=c]
        R=[R[2*i+d]for i in range(C)if i!=c for d in range(2)]
        return normalized(B,C-1,P,Q,R)
    if kind==2 and B<7:
        U=max(P)+1;V=max(Q)+1
        P=[x for a in range(2)for x in (*P[a*B:(a+1)*B],rng.randrange(U))]
        Q=[*Q,*(rng.randrange(V)for _ in range(C))]
        return normalized(B+1,C,P,Q,R)
    if kind==3 and C<7:
        V=max(Q)+1;W=max(R)+1
        Q=[x for b in range(B)for x in (*Q[b*C:(b+1)*C],rng.randrange(V))]
        R=[*R,rng.randrange(W),rng.randrange(W)]
        return normalized(B,C+1,P,Q,R)
    level=rng.randrange(3);values=data[level];bound=max(values)+1
    if kind==4 and bound>2:
        a,b=rng.sample(range(bound),2);values[:]=[a if x==b else x for x in values]
    elif kind==5 and bound<8:
        values[rng.randrange(len(values))]=bound
    elif kind in [6,7]:
        a,b=rng.sample(range(len(values)),2);values[a],values[b]=values[b],values[a]
    else:
        for _ in range(2 if kind==8 else 1):values[rng.randrange(len(values))]=rng.randrange(bound)
    return normalized(B,C,*data)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--samples',type=int,default=20000)
    parser.add_argument('--seed',type=int,default=0);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
    model_path=ROOT/'acyclic/outputs/five_object_cp2_generated38_candidate.json'
    model=json.loads(model_path.read_text());s=short_record(model['table']);h=s['profile']
    seed=normalized(h[4],h[7],s['p'],s['q'],s['r']);assert top_dimension(seed)==1
    first=analyze(universal(record(seed)));assert first['betti']==[1,0,1,0,1]and first['nonzero_square']and first['arrows']==38
    rng=random.Random(args.seed);pool=[(38,seed)];seen=set();hist=Counter();best=38;candidates=[];start=time.monotonic()
    stream=gzip.open(out/'positive_records.jsonl.gz','xt')
    for trial in range(args.samples):
        parent=pool[rng.randrange(min(len(pool),80)if trial%4 else len(pool))][1]
        state=seed if trial==0 else mutate(parent,rng)
        if state in seen:continue
        seen.add(state)
        if top_dimension(state)!=1:hist['H4_not_one']+=1;continue
        short=record(state);table=universal(short);n=5+sum(table['profile'])
        if n>44 or min(table['profile'][j]for j in [2,6])<2:hist['size_or_long_gate']+=1;continue
        result=analyze(table);assert result['betti'][4]==1
        if not result['nonzero_square']:hist['all_squares_zero']+=1;continue
        b=result['betti'];assert b[0]==1 and b[1]==0
        score=n+2*b[3]+2*max(b[2]-1,0)
        hist[str((n,tuple(b)))]+=1
        row={'trial':trial,'short':short,'table':table,'analysis':result,'score':score}
        if score<=best+8:
            pool.append((score,state));pool.sort(key=lambda x:x[0]);del pool[500:]
            stream.write(json.dumps(row,separators=(',',':'))+'\n')
        if b==[1,0,1,0,1]and n<best:
            best=n;p=out/f'candidate_{n}_{trial}.json';p.write_text(json.dumps(row,indent=2)+'\n');candidates.append(str(p))
            print(json.dumps({'status':'NEW_MOD2_CONSTRUCTION_CANDIDATE_ONLY','arrows':n,'profile':table['profile'],'trial':trial,'path':str(p)}),flush=True)
        if trial%2000==0:
            stream.flush();print(json.dumps({'trial':trial,'distinct':len(seen),'best':best,'pool':len(pool),'seconds':time.monotonic()-start}),flush=True)
    stream.close()
    result={'status':'COMPLETE_RANDOM_CONSTRUCTION_PROBE_ONLY','samples':args.samples,'seed':args.seed,
            'distinct':len(seen),'best_arrows':best,'candidates':candidates,'histogram':dict(hist),
            'seconds':time.monotonic()-start,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'model_sha256':hashlib.sha256(model_path.read_bytes()).hexdigest(),
            'scope':'No exhaustive exclusion. Any candidate needs independent literal associativity, integral homology, primitive cup and simple-connectivity checks.'}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
