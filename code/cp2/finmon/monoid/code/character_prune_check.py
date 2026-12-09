#!/usr/bin/env python3
"""Independent cyclic-character and maximal-allowed-submonoid checker.

The producer swept masks.  This checker grows submonoids by generated
closures and separately verifies each reported maximal target table.
No constructor or producer module is imported.
"""
from pathlib import Path
from itertools import product
import argparse,hashlib,json,time

ROOT=Path(__file__).resolve().parents[1]


def check(path):
    started=time.monotonic();p=json.loads(path.read_text())
    source=path.parent/p['source'];h=json.loads(source.read_text())
    T=h['table'];actors=h['actors'];L=h['balanced_matrix_with_zero_row_column']
    n=len(T);r=len(actors[0][0]);s=len(actors[0][1]);base=frozenset(range(1+r*s))
    assert all(T[0][x]==x==T[x][0] for x in range(n))
    assert all(T[T[x][y]][z]==T[x][T[y][z]] for x,y,z in product(range(n),repeat=3))
    def u(x,y):return L[actors[x][1][0]][actors[y][0][0]]
    assert all(u(y,z)-u(T[x][y],z)+u(x,T[y][z])-u(x,y)==0 for x,y,z in product(range(n),repeat=3))
    bad={}
    for x in range(n):
        powers=[0];positions={0:0};a=x
        while a not in positions:
            positions[a]=len(powers);powers.append(a);a=T[a][x]
        G=set(powers[positions[a]:]);e=[y for y in G if all(T[y][z]==z==T[z][y] for z in G)]
        assert len(e)==1;e=e[0];g=T[e][x]
        assert {T[y][g] for y in G}==G
        assert all(u(e,y)==u(e,e)==u(y,e) for y in G)
        value=sum(u(y,g)-u(e,e) for y in G)
        if value%len(G):bad[x]=(G,e,g,value%len(G))
    reported={x['actor']:x for x in p['cyclic_character_exclusions']}
    assert set(reported)==set(bad)
    for x,(G,e,g,v) in bad.items():
        b=reported[x]
        assert set(b['cyclic_group'])==G and b['group_identity']==e and b['generator']==g
        assert b['modulus']==len(G) and b['character_sum']%len(G)==v
    allowed=frozenset(set(range(n))-bad.keys())
    assert allowed==set(p['allowed_actors']) and base<=allowed
    def closure(S):
        S=set(S)
        while True:
            added={T[x][y] for x,y in product(S,repeat=2)}-S
            if not added:return frozenset(S)
            if not added<=allowed:return None
            S.update(added)
    if closure(allowed)==allowed:
        maxima=[allowed];closed_count=None;scope='Entire allowed actor set is closed'
        if 'closed_subsets' in p:
            raise AssertionError('Producer scope differs unexpectedly')
    else:
        queue=[base];seen={base};at=0
        while at<len(queue):
            S=queue[at];at+=1
            for x in allowed-S:
                U=closure(S|{x})
                if U is not None and U not in seen:seen.add(U);queue.append(U)
        assert seen=={frozenset(S) for S in p['closed_subsets']}
        maxima=[S for S in seen if not any(S<U for U in seen)]
        closed_count=len(seen);scope='Every submonoid grown by generated closures'
    assert set(maxima)=={frozenset(S) for S in p['maximal_sets']}
    target_checks=[]
    for i,S in enumerate(p['maximal_sets']):
        target=source.with_name(source.stem+f'_allowed_{i}.json');v=json.loads(target.read_text())
        assert v['actors']==[actors[x] for x in S]
        inverse={a:j for j,a in enumerate(S)}
        assert v['table']==[[inverse[T[x][y]] for y in S] for x in S]
        verified=target.with_name(target.stem+'_verified.json');q=json.loads(verified.read_text())
        assert q['status']=='PASS' and q['certificate_sha256']==hashlib.sha256(target.read_bytes()).hexdigest()
        betti=q['rational_betti']
        assert (len(betti)>4 and betti[4]==0) or (q['finite_resolution'] and len(betti)<=4)
        target_checks.append({'file':target.name,'order':len(S),'H4_rational_zero':True})
    ans={'status':'PASS','source':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
         'forbidden_actors':len(bad),'allowed_actors':len(allowed),'scope':scope,
         'closed_submonoids':closed_count,'maximal_allowed_targets':target_checks,
         'every_target_independently_checked':True,'seconds':time.monotonic()-started}
    out=path.with_name(path.stem+'_verified.json');out.write_text(json.dumps(ans,indent=2)+'\n')
    return ans


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('files',nargs='*');a=p.parse_args()
    paths=[ROOT/'certificates'/f for f in a.files] if a.files else sorted((ROOT/'certificates').glob('*_character_prune.json'))
    for path in paths:print(json.dumps(check(path),indent=2),flush=True)
