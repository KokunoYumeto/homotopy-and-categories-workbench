#!/usr/bin/env python3
"""Evaluate all new rank-one hulls by exact projective resolution prefixes.

Rank-one matrices and repeated rows/columns are recorded as structural cases;
this program does not itself certify the theorems used to exclude them.
"""
from pathlib import Path
from itertools import product
import argparse,json,time,traceback
from cp23_candidates import build

ROOT=Path(__file__).resolve().parents[1]


def features(L):
    s=len(L);r=len(L[0])
    rankone=all(L[j][i]*L[k][h]==L[j][h]*L[k][i] for j,k in product(range(s),repeat=2) for i,h in product(range(r),repeat=2))
    colduplicates=[(j,k) for j in range(s) for k in range(j) if L[j]==L[k]]
    rowduplicates=[(i,h) for i in range(r) for h in range(i) if all(L[j][i]==L[j][h] for j in range(s))]
    return rankone,colduplicates,rowduplicates


def main():
    p=argparse.ArgumentParser();p.add_argument('rows',type=int);p.add_argument('columns',type=int);p.add_argument('--resume',action='store_true');a=p.parse_args();r,s=a.rows,a.columns
    source=ROOT/'certificates'/f'relation_lattice_{r}x{s}.json';data=json.loads(source.read_text());assert data['complete']
    out=ROOT/'certificates'/f'hull_prefixes_{r}x{s}.json'
    records=json.loads(out.read_text()) if a.resume and out.exists() else []
    done={x['orbit'] for x in records};started=time.monotonic()
    for h in data['orbits']:
        if h['H2_rational_rank']!=1 or h['orbit'] in done:continue
        f=h['balanced_forms'][0];L=[[0]*r]+[[0]+f[j*(r-1):(j+1)*(r-1)] for j in range(s-1)]
        one,dc,dr=features(L);record={'orbit':h['orbit'],'shape':[r,s],'balanced_matrix':L,'hull_order':len(h['actors'])}
        if one:record['structural_case']='rank-one balanced matrix'
        elif dc or dr:record.update(structural_case='duplicate row or column',duplicate_columns=dc,duplicate_rows=dr)
        else:
            ident=[list(range(r)),list(range(s))]
            band=[[[i]*r,[j]*s] for i in range(r) for j in range(s)]
            actors=[ident]+band+[z for z in h['actors'] if z!=ident and z not in band]
            name=f'hull_{r}x{s}_{h["orbit"]}'
            print('START',name,'order',len(actors),'seconds',round(time.monotonic()-started,2),flush=True)
            try:
                result=build(actors,L,name,maxdegree=5,with_bar=False)
                record.update(result)
                assert len(result['rational_betti'])>=5 or result['finite_resolution']
                record['H4_rational_zero']=len(result['rational_betti'])<5 or result['rational_betti'][4]==0
            except Exception as exc:
                record['error']=repr(exc);record['traceback']=traceback.format_exc()
                print('ERROR',name,repr(exc),flush=True)
            print('DONE',name,record.get('rational_betti'),flush=True)
        records.append(record);out.write_text(json.dumps(records,indent=2)+'\n')
    print('COMPLETE',r,s,'records',len(records),'seconds',time.monotonic()-started,flush=True)


if __name__=='__main__':main()
