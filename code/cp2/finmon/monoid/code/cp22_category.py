#!/usr/bin/env python3
"""Literal 22-arrow category and functor to a retract enlargement of N^op.

This uses only the independently verified CP23 table. The composition
convention is table[g][f] = g after f, with -1 for an undefined product.
"""
from pathlib import Path
from itertools import product
import json,hashlib,time,argparse

ROOT=Path(__file__).resolve().parents[1]


def main():
    started=time.monotonic()
    parser=argparse.ArgumentParser();parser.add_argument('--certificate',default='cp23_literal.json')
    options=parser.parse_args();input_path=ROOT/'certificates'/options.certificate
    rec=json.loads(input_path.read_text())
    N=rec['table'];acts=rec['actors'];keep=[0]+list(range(1,6))+list(range(11,23))
    assert len(keep)==18
    position={a:i for i,a in enumerate(keep)}
    M=[[position[N[b][a]] for b in keep] for a in keep]
    action=[acts[a][0] for a in keep]
    for a,b,x in product(range(18),range(18),range(3)):
        assert action[M[a][b]][x]==action[b][action[a][x]]
    # Labels: 0..17 are the corner M, 18 is the sink identity,
    # and 19..21 are the three arrows from source to sink.
    src=[0]*18+[1]+[0]*3;dst=[0]*18+[1]*4;ids=[0,18]
    C=[[-1]*22 for _ in range(22)]
    for a,b in product(range(18),repeat=2):C[a][b]=M[a][b]
    C[18][18]=18
    for x in range(3):
        C[18][19+x]=19+x
        for a in range(18):C[19+x][a]=19+action[a][x]
    for z in range(22):assert C[ids[dst[z]]][z]==z==C[z][ids[src[z]]]
    pairs=triples=0
    for g,f in product(range(22),repeat=2):
        assert (C[g][f]>=0)==(src[g]==dst[f])
        if C[g][f]>=0:
            pairs+=1;assert (src[C[g][f]],dst[C[g][f]])==(src[f],dst[g])
    for h,g,f in product(range(22),repeat=3):
        if src[h]==dst[g] and src[g]==dst[f]:
            triples+=1;assert C[h][C[g][f]]==C[C[h][g]][f]
    # D is the full subcategory of Kar(N^op) on the idempotents 1,x00.
    opposite=lambda a,b:N[b][a]
    objects=[0,1]
    arrows=[(s,t,m) for s,t in product(range(2),repeat=2) for m in range(23)
            if opposite(objects[t],opposite(m,objects[s]))==m]
    ai={v:i for i,v in enumerate(arrows)}
    D=[[-1]*len(arrows) for _ in arrows]
    for g,(s,t,m) in enumerate(arrows):
        for f,(r,q,k) in enumerate(arrows):
            if s==q:D[g][f]=ai[(r,t,opposite(m,k))]
    image=[ai[(0,0,m)] for m in keep]+[ai[(1,1,1)]]+[ai[(0,1,1+5*x)] for x in range(3)]
    for g,f in product(range(22),repeat=2):
        if C[g][f]>=0:assert image[C[g][f]]==D[image[g]][image[f]]
    answer={'description':'22-arrow category with certified comparison C to Kar(Nop){1,x00}',
       'objects':['a','b'],'identities':ids,'source':src,'target':dst,'composition_table':C,
       'corner_original_labels':keep,'corner_table':M,'right_action':action,
       'comparison_target_objects_in_N':[0,1],'comparison_target_arrows':arrows,'comparison_target_table':D,
       'comparison_arrow_map':image,'checks':{'action_equations':18*18*3,'composable_pairs':pairs,
       'composable_triples':triples,'functor_composition_equations':pairs},
       'cp23_input':options.certificate,'cp23_literal_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),
       'seconds':time.monotonic()-started}
    name='cp22_literal.json' if options.certificate=='cp23_literal.json' else input_path.stem.replace('cp23','cp22')+'.json'
    path=ROOT/'certificates'/name;path.write_text(json.dumps(answer,indent=2)+'\n')
    print(json.dumps({'status':'PASS','counts':answer['checks'],'target_arrows':len(arrows),
       'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':answer['seconds']},indent=2))


if __name__=='__main__':main()
