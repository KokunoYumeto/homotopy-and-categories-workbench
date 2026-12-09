#!/usr/bin/env python3
"""Attach a literal normalized-bar comparison to an existing exact prefix.

This avoids recomputing the integral projective covers; the independent
checker still verifies the entire prefix and every comparison equation.
"""
from pathlib import Path
from collections import Counter
import argparse,gzip,json,subprocess,sys,time

ROOT=Path(__file__).resolve().parents[1]


def attach(filename,name=None):
    path=ROOT/'certificates'/filename;start=time.monotonic()
    if path.suffix=='.gz':
        with gzip.open(path,'rt') as stream:r=json.load(stream)
    else:r=json.loads(path.read_text())
    T=r['table'];n=len(T);P=r['projectives'];terms=r['terms'];D=r['differentials'];L=r['balanced_matrix_with_zero_row_column']
    def clean(c):return {k:v for k,v in c.items() if v}
    def act(a,c):
        out=Counter()
        for (b,w),v in c.items():out[T[a][b],w]+=v
        return clean(out)
    def combination(chains,coeff):
        out=Counter()
        for c,a in zip(chains,coeff):
            if a:
                for k,v in c.items():out[k]+=a*v
        return clean(out)
    assert len(terms)>=5 and len(terms[0])==1
    F=[[{(b,()):1} for b in P[terms[0][0]]['basis_labels']]]
    for degree in range(1,5):
        images=[];offset=0
        for pn in terms[degree]:
            p=P[pn];column=offset+p['basis_labels'].index(p['e']);offset+=len(p['basis_labels'])
            b=combination(F[-1],[row[column] for row in D[degree]])
            contracted={(0,(a,)+w):v for (a,w),v in b.items() if a!=0}
            gen=act(p['e'],contracted)
            if p['f']>=0:gen=combination([gen,act(p['f'],contracted)],[1,-1])
            images.extend(act(a,gen) for a in p['basis_labels'])
        F.append(images);print(path.stem,'comparison degree',degree,'terms',sum(map(len,images)),flush=True)
    u=[[L[r['actors'][a][1][0]][r['actors'][b][0][0]] for b in range(n)] for a in range(n)]
    values={str(k):[sum(v*u[w[0]][w[1]]*(u[w[2]][w[3]] if k==4 else 1) for (_,w),v in c.items()) for c in F[k]] for k in (2,4)}
    r.update(description='New literal integral bar comparison attached to '+filename,
       bar_comparison=[[[[a,list(w),v] for (a,w),v in sorted(c.items())] for c in row] for row in F],
       cocycle=u,cup_values_on_projective_bases=values)
    out=ROOT/'certificates'/((name or path.name.removesuffix('.gz').removesuffix('.json')+'_cup')+'.json.gz')
    with gzip.open(out,'wt') as stream:json.dump(r,stream,separators=(',',':'));stream.write('\n')
    checked=subprocess.run([sys.executable,str(ROOT/'code/projective_prefix_check.py'),out.name],capture_output=True,text=True)
    assert checked.returncode==0,(out.name,checked.stdout,checked.stderr)
    proof=json.loads(checked.stdout)
    result={'source':filename,'certificate':out.name,'status':'PASS','verification':proof,'seconds':time.monotonic()-start}
    print(json.dumps(result,indent=2),flush=True);return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('certificates',nargs='+');a=p.parse_args()
    results=[]
    for file in a.certificates:results.append(attach(file))
    (ROOT/'certificates/attached_bar_comparisons.json').write_text(json.dumps(results,indent=2)+'\n')
