#!/usr/bin/env python3
"""Prepare literal bounded-image searches from the newly generated 4x4 lattice."""
from pathlib import Path
from itertools import product,permutations
import argparse,json,hashlib

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('orbits',nargs='+',type=int);a=p.parse_args()
    data=json.loads((ROOT/'certificates/relation_lattice_4x4.json').read_text());assert data['complete']
    for no in a.orbits:
        h=data['orbits'][no];assert h['H2_rational_rank']==1
        raw=[tuple(map(tuple,x)) for x in h['actors']]
        one=(tuple(range(4)),tuple(range(4)))
        band=[((i,)*4,(j,)*4) for i,j in product(range(4),repeat=2)]
        actors=[one]+band+sorted(set(raw)-set(band)-{one});index={x:i for i,x in enumerate(actors)}
        f=h['balanced_forms'][0];L=[[0]*4]+[[0]+f[3*j:3*j+3] for j in range(3)]
        T=[]
        for s,t in actors:
            T.append([index[(tuple(s[z] for z in x),tuple(y[z] for z in t))] for x,y in actors])
        def u(x,y):return L[actors[x][1][0]][actors[y][0][0]]
        bad=[];chars=[]
        for x in range(len(actors)):
            seq=[];z=x
            while z not in seq:seq.append(z);z=T[z][x]
            G=seq[seq.index(z):];e=next(z for z in G if T[z][z]==z);g=T[e][x];v=sum(u(h,g) for h in G)
            if v%len(G):bad.append(x);chars.append({'actor':x,'group':G,'identity':e,'generator':g,'sum':v})
        sym=[]
        for p,q,op in product(permutations(range(4)),permutations(range(4)),range(2)):
            pi=[p.index(i) for i in range(4)];qi=[q.index(i) for i in range(4)];mapping=[]
            for s,t in actors:
                if op:s,t=t,s
                z=(tuple(p[s[pi[i]]] for i in range(4)),tuple(q[t[qi[i]]] for i in range(4)))
                if z not in index:break
                mapping.append(index[z])
            else:
                assert {mapping[x] for x in bad}==set(bad)
                sym.append({'rows':p,'columns':q,'opposite':op,'map':mapping})
        relations=[]
        for s,t in actors:
            rows=[]
            for j,i in product(range(1,4),repeat=2):
                row=[0]*9
                for k in range(1,4):row[(k-1)*3+i-1]+=int(t[j]==k)-int(t[0]==k)
                for k in range(1,4):row[(j-1)*3+k-1]-=int(s[i]==k)-int(s[0]==k)
                assert sum(x*x for x in row)<=8
                rows.append(row)
            relations.append(rows)
        ans={'orbit':no,'actors':actors,'table':T,'balanced_matrix':L,'forbidden_actors':bad,'characters':chars,
             'permutation_opposite_symmetries':sym,'raw_relations':relations,'maximum_optional':6,
             'scope':'All closed subsets with identity and full4x4 band, excluding nonzero local characters; through order23'}
        file=ROOT/'certificates'/f'bounded4_{no}_input.json';file.write_text(json.dumps(ans,separators=(',',':'))+'\n')
        lines=[f'{len(actors)} {len(bad)} {len(sym)} 6',' '.join(map(str,bad))]
        lines+=[' '.join(map(str,row)) for row in T]
        lines+=[' '.join(map(str,s+t)) for s,t in actors]
        lines+=[' '.join(map(str,row)) for rows in relations for row in rows]
        lines+=[' '.join(map(str,x['map'])) for x in sym]
        txt=file.with_suffix('.txt');txt.write_text('\n'.join(lines)+'\n')
        print(no,len(actors),'bad',len(bad),'symmetries',len(sym),hashlib.sha256(file.read_bytes()).hexdigest(),flush=True)


if __name__=='__main__':main()
