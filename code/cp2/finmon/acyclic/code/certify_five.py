"""Independent normalized-nerve construction and F2 certificates.
Reads the labelled tables from search_five.cpp; does not import generator code.
Bit strings encode cochains/chains by the listed lexicographic simplex order.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, time, gzip, io
from pathlib import Path

PAIRS=list(itertools.combinations(range(5),2))

def basis(vectors):
    piv={}
    for value in vectors:
        while value:
            j=value.bit_length()-1
            if j in piv:value^=piv[j]
            else:piv[j]=value;break
    return piv

def reduce(value,piv):
    while value:
        j=value.bit_length()-1
        if j not in piv:return value
        value^=piv[j]
    return 0

def nullspace(rows,dimension):
    piv=basis(rows)
    free=[j for j in range(dimension) if j not in piv]
    result=[]
    for f in free:
        v=1<<f
        for j in sorted(piv):
            if (piv[j]&v).bit_count()%2:v^=1<<j
        result.append(v)
    return result

def solve_columns(columns,target):
    piv={}
    for j,v in enumerate(columns):
        mask=1<<j
        while v:
            b=v.bit_length()-1
            if b in piv:v^=piv[b][0];mask^=piv[b][1]
            else:piv[b]=(v,mask);break
    mask=0
    while target:
        b=target.bit_length()-1
        if b not in piv:return None
        target^=piv[b][0];mask^=piv[b][1]
    return mask

def transpose(columns,dimension):
    rows=[0]*dimension
    for j,v in enumerate(columns):
        while v:
            bit=(v&-v).bit_length()-1
            rows[bit]|=1<<j
            v&=v-1
    return rows

def build(data):
    arrows=[(i,i) for i in range(5)]
    for (i,j),size in zip(PAIRS,data['profile']):arrows.extend([(i,j)]*size)
    n=len(arrows);it=iter(data['products']);composition={}
    for a,(i,j) in enumerate(arrows):
        for b,(k,l) in enumerate(arrows):
            if j!=k:continue
            v=b if a<5 else a if b<5 else next(it)
            assert arrows[v]==(i,l)
            composition[a,b]=v
    try:next(it);raise AssertionError('extra products')
    except StopIteration:pass
    triples=0
    for a,(i,j) in enumerate(arrows):
        for b,(k,l) in enumerate(arrows):
            if j!=k:continue
            for c,(s,t) in enumerate(arrows):
                if l!=s:continue
                assert composition[composition[a,b],c]==composition[a,composition[b,c]]
                triples+=1
    chains={0:[(i,) for i in range(5)],1:[(a,) for a in range(5,n)]}
    for d in range(2,5):
        chains[d]=[s+(a,) for s in chains[d-1] for a in range(5,n) if arrows[s[-1]][1]==arrows[a][0]]
    index={d:{s:j for j,s in enumerate(chains[d])} for d in chains}
    boundaries={1:[(1<<arrows[s[0]][0])^(1<<arrows[s[0]][1]) for s in chains[1]]}
    for d in range(2,5):
        columns=[]
        for s in chains[d]:
            faces=[s[1:],s[:-1]]
            for j in range(1,d):faces.append(s[:j-1]+(composition[s[j-1],s[j]],)+s[j+1:])
            value=0
            for face in faces:value^=1<<index[d-1][face]
            columns.append(value)
        boundaries[d]=columns
    return arrows,composition,chains,index,boundaries,triples

def certify(data):
    arrows,composition,chains,index,d,triples=build(data)
    ranks={j:len(basis(d[j])) for j in range(1,5)}
    betti=[len(chains[0])-ranks[1]]+[len(chains[j])-ranks[j]-(ranks.get(j+1,0)) for j in range(1,5)]
    assert betti==[1,0,1,0,1],betti
    coboundary1=transpose(d[2],len(chains[1]));b2=basis(coboundary1)
    alpha=next(v for v in nullspace(d[3],len(chains[2])) if reduce(v,b2))
    cycles2=nullspace(transpose(d[2],len(chains[1])),len(chains[2]))
    witness2=next(z for z in cycles2 if (z&alpha).bit_count()%2)
    square=0
    for j,s in enumerate(chains[4]):
        a=index[2][s[:2]];b=index[2][s[2:]]
        if (alpha>>a)&(alpha>>b)&1:square|=1<<j
    beta=solve_columns(transpose(d[4],len(chains[3])),square)
    certificate={'table':data,'f_vector':[len(chains[j]) for j in range(5)],'ranks':[ranks[j] for j in range(1,5)],'alpha':hex(alpha),'witness2':hex(witness2),'square':hex(square),'primitive':None if beta is None else hex(beta),'associativity_checks':triples}
    if beta is None:
        topcycles=nullspace(transpose(d[4],len(chains[3])),len(chains[4]))
        certificate['witness4']=hex(next(z for z in topcycles if (z&square).bit_count()%2))
    return certificate

def stream_digest(path):
    sha=hashlib.sha256()
    with (gzip.open(path,'rb') if str(path).endswith('.gz') else path.open('rb')) as inf:
        while chunk:=inf.read(1048576):sha.update(chunk)
    return sha.hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stem');args=ap.parse_args()
    stem=Path(args.stem);input_path=Path(str(stem)+'.tables.jsonl')
    if not input_path.exists():input_path=Path(str(input_path)+'.gz')
    output_path=Path(str(stem)+'.certificates.jsonl.gz');start=time.monotonic();count=0;survivors=0;checks=0
    input_open=gzip.open(input_path,'rt') if str(input_path).endswith('.gz') else input_path.open()
    output_open=io.TextIOWrapper(gzip.GzipFile(filename=str(output_path),mode='wb',compresslevel=6,mtime=0))
    with input_open as inf,output_open as out,Path(str(stem)+'.survivors.jsonl').open('w') as surv:
        for line in inf:
            cert=certify(json.loads(line));out.write(json.dumps(cert,separators=(',',':'))+'\n');count+=1;checks+=cert['associativity_checks']
            if cert['primitive'] is None:surv.write(json.dumps(cert,separators=(',',':'))+'\n');surv.flush();survivors+=1;print('SURVIVOR',cert['table']['profile'],flush=True)
    result={'status':'COMPLETE','tables_checked':count,'zero_squares':count-survivors,'survivors':survivors,'associativity_checks':checks,'seconds':time.monotonic()-start,'input_sha256':stream_digest(input_path),'certificate_sha256':stream_digest(output_path)}
    Path(str(stem)+'.certify_summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
