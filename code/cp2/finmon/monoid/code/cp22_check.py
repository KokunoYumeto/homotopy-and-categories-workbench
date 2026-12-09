#!/usr/bin/env python3
"""Second checker for both literal CP22 category constructions and their iso."""
from pathlib import Path
from itertools import product
import json,hashlib

ROOT=Path(__file__).resolve().parents[1]


def check(name):
    path=ROOT/'certificates'/name;C=json.loads(path.read_text())
    p=ROOT/'certificates'/C['cp23_input'];N=json.loads(p.read_text())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==C['cp23_literal_sha256']
    table=C['composition_table'];src=C['source'];dst=C['target'];ids=C['identities']
    assert len(table)==22 and ids==[0,18]
    checks=0
    for a in range(22):
        assert table[ids[dst[a]]][a]==a==table[a][ids[src[a]]]
        for b in range(22):
            z=table[a][b]
            assert (z>=0)==(src[a]==dst[b])
            if z>=0:assert src[z]==src[b] and dst[z]==dst[a]
            for c in range(22):
                if src[a]==dst[b] and src[b]==dst[c]:
                    checks+=1;assert table[table[a][b]][c]==table[a][table[b][c]]
    labels=C['corner_original_labels'];assert len(labels)==18
    for a,b in product(range(18),repeat=2):
        assert labels[table[a][b]]==N['table'][labels[b]][labels[a]]
    for a,x in product(range(18),range(3)):
        assert table[19+x][a]==19+N['actors'][labels[a]][0][x]
    D=C['comparison_target_arrows'];DT=C['comparison_target_table'];F=C['comparison_arrow_map'];object_id=[0,1]
    assert len(D)==32 and len(F)==22
    for a,(sa,ta,m) in enumerate(D):
        # e_target*m*e_source=m in the opposite multiplication.
        assert N['table'][N['table'][object_id[sa]][m]][object_id[ta]]==m
        for b,(sb,tb,k) in enumerate(D):
            assert (DT[a][b]>=0)==(sa==tb)
            if sa==tb:assert D[DT[a][b]]==[sb,ta,N['table'][k][m]]
    for a in range(22):
        assert D[F[a]][:2]==[src[a],dst[a]]
        for b in range(22):
            if table[a][b]>=0:assert F[table[a][b]]==DT[F[a]][F[b]]
    return C,{'file':name,'status':'PASS','arrows':22,'objects':2,'associativity_triples':checks,
      'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    A,ra=check('cp22_candidate_1412.json');B,rb=check('cp22_candidate_1651.json')
    isos=json.loads((ROOT/'certificates/cp23_isomorphisms.json').read_text())
    iso=next(r['isomorphisms'][0] for r in isos['pairs'] if r['source']==1412 and r['target']==1651)
    targetpos={x:i for i,x in enumerate(B['corner_original_labels'])}
    mapping=[targetpos[iso['element_map'][x]] for x in A['corner_original_labels']]+[18]+[19+i for i in iso['row_permutation']]
    assert sorted(mapping)==list(range(22))
    for a,b in product(range(22),repeat=2):
        z=A['composition_table'][a][b];w=B['composition_table'][mapping[a]][mapping[b]]
        assert (z<0)==(w<0)
        if z>=0:assert mapping[z]==w
    result={'status':'PASS','models':[ra,rb],'two_constructed_models_isomorphic':True,'isomorphism':mapping}
    (ROOT/'certificates/cp22_verified.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
