"""Small independent checker of the literal square-vanishing certificates.
No import from generator/certifier. Its acceptance proves that the supplied
nonzero H^2 class has zero square. It also verifies H^2 dimension is one.
"""
import argparse,hashlib,itertools,json,time,gzip
from pathlib import Path

def rank(vectors):
    reduced=[]
    for x in vectors:
        for pivot in reduced:x=min(x,x^pivot)
        if x:
            reduced.append(x);reduced.sort(reverse=True)
    return len(reduced)

def verify(record):
    tbl=record['table'];objects=range(5);arrows=[(i,i) for i in objects]
    for pair,size in zip(itertools.combinations(objects,2),tbl['profile']):arrows += [pair]*size
    length=len(arrows);multiply={};values=iter(tbl['products'])
    for a in range(length):
        for b in range(length):
            if arrows[a][1]!=arrows[b][0]:continue
            value=b if a<5 else a if b<5 else next(values)
            assert 0<=value<length and arrows[value]==(arrows[a][0],arrows[b][1])
            multiply[a,b]=value
    assert next(values,None) is None
    triple_count=0
    for a,b in multiply:
        for c in range(length):
            if (b,c) in multiply:
                assert multiply[multiply[a,b],c]==multiply[a,multiply[b,c]]
                triple_count+=1
    assert triple_count==record['associativity_checks']
    simplexes={1:[(a,) for a in range(5,length)]}
    for degree in (2,3,4):simplexes[degree]=sorted(seq+(a,) for seq in simplexes[degree-1] for a in range(5,length) if arrows[seq[-1]][1]==arrows[a][0])
    indexes={d:{s:i for i,s in enumerate(sq)} for d,sq in simplexes.items()}
    def faces(s):
        return [s[1:]]+[s[:j-1]+(multiply[s[j-1],s[j]],)+s[j+1:] for j in range(1,len(s))]+[s[:-1]]
    bounds={}
    for d in (2,3,4):
        cols=[]
        for s in simplexes[d]:
            v=0
            for face in faces(s):v ^= 1<<indexes[d-1][face]
            cols.append(v)
        bounds[d]=cols
    f=[5]+[len(simplexes[d]) for d in (1,2,3,4)];assert f==record['f_vector']
    r2,r3,r4=[rank(bounds[d]) for d in (2,3,4)]
    assert [4,r2,r3,r4]==record['ranks']
    assert [f[1]-4-r2,f[2]-r2-r3,f[3]-r3-r4,f[4]-r4]==[0,1,0,1]
    alpha=int(record['alpha'],16);z=int(record['witness2'],16);sq=int(record['square'],16)
    assert alpha>>f[2]==0 and z>>f[2]==0 and sq>>f[4]==0
    assert all((v&alpha).bit_count()%2==0 for v in bounds[3])
    bz=0
    for i,v in enumerate(bounds[2]):
        if z>>i&1:bz^=v
    assert bz==0 and (alpha&z).bit_count()%2==1
    actual_square=0
    for j,s in enumerate(simplexes[4]):
        if ((alpha>>indexes[2][s[:2]])&1) and ((alpha>>indexes[2][s[2:]])&1):actual_square ^= 1<<j
    assert sq==actual_square
    if record['primitive'] is not None:
        beta=int(record['primitive'],16);assert beta>>f[3]==0
        assert all((beta&col).bit_count()%2 == ((sq>>j)&1) for j,col in enumerate(bounds[4]))
        return 'zero-square',triple_count
    z4=int(record['witness4'],16);assert z4>>f[4]==0
    bd=0
    for j,col in enumerate(bounds[4]):
        if z4>>j&1:bd^=col
    assert bd==0 and (z4&sq).bit_count()%2==1
    return 'nonzero-square',triple_count

def stream_digest(path):
    sha=hashlib.sha256()
    with (gzip.open(path,'rb') if str(path).endswith('.gz') else path.open('rb')) as inf:
        while chunk:=inf.read(1048576):sha.update(chunk)
    return sha.hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('path');args=p.parse_args();path=Path(args.path);start=time.monotonic();counts={};triples=0
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else path.open()) as inf:
        for line in inf:
            result,checks=verify(json.loads(line));counts[result]=counts.get(result,0)+1;triples+=checks
    output={'status':'PASS','certificate_sha256':stream_digest(path),'records':sum(counts.values()),'outcomes':counts,'associativity_checks':triples,'seconds':time.monotonic()-start}
    Path(str(path).removesuffix('.gz')+'.verification.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output),flush=True)
if __name__=='__main__':main()
