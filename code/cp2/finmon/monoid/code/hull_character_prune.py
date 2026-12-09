#!/usr/bin/env python3
"""Cyclic-character exclusions and full allowed-subset enumeration when small.

The numerical characters are certified here. Their use for a finite CW
source additionally uses the topological line-bundle restriction lemma.
"""
from pathlib import Path
from itertools import product
import argparse,json,time
from cp23_candidates import build

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('certificate');a=p.parse_args();path=ROOT/'certificates'/a.certificate
    rec=json.loads(path.read_text());T=rec['table'];actors=rec['actors'];L=rec['balanced_matrix_with_zero_row_column'];n=len(T)
    r=len(actors[0][0]);s=len(actors[0][1]);base=set(range(1+r*s));bad=[]
    def u(a,b):return L[actors[a][1][0]][actors[b][0][0]]
    for a in range(n):
        seq=[];z=a
        while z not in seq:seq.append(z);z=T[z][a]
        G=seq[seq.index(z):];e=next(z for z in G if T[z][z]==z);g=T[e][a];v=sum(u(h,g) for h in G)
        if v%len(G):bad.append({'actor':a,'cyclic_group':G,'group_identity':e,'generator':g,'character_sum':v,'modulus':len(G)})
    allowed=set(range(n))-{b['actor'] for b in bad};extra=sorted(allowed-base)
    ans={'source':path.name,'shape':[r,s],'order':n,'cyclic_character_exclusions':bad,'allowed_actors':sorted(allowed),'optional_allowed_actors':len(extra)}
    if not bad:ans['status']='No excluded actors';maximal=[]
    elif all(T[a][b] in allowed for a,b in product(allowed,repeat=2)):
        maximal=[sorted(allowed)];ans['scope']='Allowed actors form a closed monoid; it is the unique maximal allowed set.'
    elif len(extra)<=20:
        closed=[]
        for mask in range(1<<len(extra)):
            S=base|{a for j,a in enumerate(extra) if mask>>j&1}
            if all(T[a][b] in S for a,b in product(S,repeat=2)):closed.append(frozenset(S))
        maximal=[]
        for S in sorted(closed,key=lambda x:-len(x)):
            if not any(S<=set(U) for U in maximal):maximal.append(sorted(S))
        ans.update(scope='Every subset of allowed optional actors tested for closure',subset_masks_tested=1<<len(extra),closed_subsets=[sorted(S) for S in closed])
    else:
        maximal=[];ans['status']='Unresolved: too many optional actors for literal subset sweep'
    ans['maximal_sets']=maximal;ans['maximal_homology']=[]
    for i,S in enumerate(maximal):
        assert S[:1+r*s]==list(range(1+r*s))
        name=path.stem+f'_allowed_{i}'
        h=build([actors[z] for z in S],L,name,maxdegree=5,with_bar=False)
        ans['maximal_homology'].append(h)
    outfile=path.with_name(path.stem+'_character_prune.json');outfile.write_text(json.dumps(ans,indent=2)+'\n')
    print(json.dumps({k:v for k,v in ans.items() if k!='closed_subsets'},indent=2))


if __name__=='__main__':main()
