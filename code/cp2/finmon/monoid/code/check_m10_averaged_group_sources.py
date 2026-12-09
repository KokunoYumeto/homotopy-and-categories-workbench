#!/usr/bin/env python3
"""Literal averaged-column witnesses for all14 positive order10 group sources.

This is a fresh algebraic source join, not a six-state action enumeration.
It collapses the four minimal H-classes without using supplied coordinates.
"""
from pathlib import Path
from collections import Counter
import datetime,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT=BASE/'m10_averaged_group_sources_verified.json'
assert not OUT.exists()
def read(p):return json.loads(Path(p).read_text())
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
manifest_path=ROOT/'monoid/certificates/source10_complete_manifest.json'
manifest=read(manifest_path)
assert manifest['status']=='PASS_COMPLETE_ORDER10_POSITIVE_SOURCE_CATALOG'
assert (manifest['ordinary_positive_classes'],manifest['band_classes'],manifest['nontrivial_minimal_group_classes'])==(157145,157131,14)
catalog_path=Path(manifest['group_family']['catalog']['path'])
independent_path=Path(manifest['group_family']['independent_receipt']['path'])
for p,item in [(catalog_path,manifest['group_family']['catalog']),
               (independent_path,manifest['group_family']['independent_receipt'])]:
    assert info(p)['sha256']==item['sha256']
catalog=read(catalog_path);independent=read(independent_path)
assert independent['status'].startswith('PASS')
positive=[x for x in catalog['classes']if x['H2_Q']>0]
assert len(positive)==catalog['positive_H2_classes']==14
combined=Path(manifest['combined_catalog']['path'])
assert info(combined)['sha256']==manifest['combined_catalog']['sha256']
actual=[]
with combined.open()as f:
    assert next(f).strip()=='index\torder\tminimal_rows\tminimal_columns\tminimal_group_order\tH2_Q\tideal_labels\ttable_word'
    for line in f:
        z=line.rstrip('\n').split('\t');assert len(z)==8
        if int(z[4])>1:
            assert list(map(int,z[1:6]))==[10,2,2,2,1]
            actual.append((int(z[0]),z[-1]))
assert len(actual)==14
assert set(w for _,w in actual)==set(x['canonical_table']for x in positive)
rows=[];counts=Counter()
for source_index,word in actual:
    assert len(word)==100
    T=[[ord(x)-48 for x in word[10*i:10*i+10]]for i in range(10)]
    assert all(0<=x<10 for row in T for x in row)
    for a in range(10):
        assert T[0][a]==T[a][0]==a
        for b in range(10):
            for c in range(10):
                assert T[T[a][b]][c]==T[a][T[b][c]]
                counts['source_associativity']+=1
    I=set.intersection(*[{T[T[a][x]][b]for a in range(10)for b in range(10)}for x in range(10)])
    assert len(I)==8 and 0 not in I
    right={x:frozenset(T[x][a]for a in range(10))for x in I}
    left={x:frozenset(T[a][x]for a in range(10))for x in I}
    assert len(set(right.values()))==len(set(left.values()))==2
    classes=sorted({tuple(sorted(right[x]&left[x]))for x in I})
    assert len(classes)==4 and all(len(c)==2 for c in classes)
    outside=sorted(set(range(10))-I);assert len(outside)==2 and outside[0]==0
    fibers=[(0,)]+classes+[(outside[1],)]
    rho=[-1]*10
    for q,part in enumerate(fibers):
        for x in part:assert rho[x]<0;rho[x]=q
    assert all(x>=0 for x in rho)
    H=[[rho[T[a[0]][b[0]]]for b in fibers]for a in fibers]
    for a in range(10):
        for b in range(10):
            assert rho[T[a][b]]==H[rho[a]][rho[b]]
            counts['quotient_products']+=1
    assert all(H[0][a]==H[a][0]==a for a in range(6))
    for a in range(6):
        for b in range(6):
            for c in range(6):
                assert H[H[a][b]][c]==H[a][H[b][c]]
                counts['target_associativity']+=1
    J={rho[x]for x in I};assert J=={1,2,3,4}
    assert all(H[x][x]==x for x in J)
    assert all(H[H[x][y]][z]==H[x][z]for x in J for y in J for z in J)
    assert len({frozenset(H[x][y]for y in J)for x in J})==2
    assert len({frozenset(H[y][x]for y in J)for x in J})==2
    e=min(x for x in I if T[x][x]==x)
    G=sorted({T[T[e][x]][e]for x in range(10)})
    assert len(G)==2 and e in G
    assert all(T[e][x]==T[x][e]==x for x in G)
    assert all(any(T[x][y]==T[y][x]==e for y in G)for x in G)
    assert Counter(T[a][b]for a in G for b in G)==Counter({x:2 for x in G})
    basis=sorted({tuple(sorted(T[x][g]for g in G))for x in range(10)})
    assert len(basis)==2 and all(len(set(v))==2 for v in basis)
    assert set(basis[0]).isdisjoint(basis[1])
    image=[rho[v[0]]for v in basis]
    assert len(set(image))==2
    assert all(rho[v[0]]==rho[v[1]]for v in basis)
    f=rho[e];assert set(image)=={H[x][f]for x in range(6)}
    for a in range(10):
        for v,target in zip(basis,image):
            new_target=H[rho[a]][target]
            destination=basis[image.index(new_target)]
            assert Counter(T[a][g]for g in v)==Counter(destination)
            counts['averaged_column_intertwining']+=1
    rows.append({'full_source_index':source_index,'canonical_table_word':word,
                 'source_table':T,'minimal_ideal':sorted(I),'collapse_fibers':fibers,
                 'actual_quotient_map':rho,'collapsed_table':H,'chosen_idempotent':e,
                 'local_group':G,'twice_averaged_column_basis':basis,
                 'averaged_basis_images':image,'gate':'actual_H2_comparison_to_two_by_two_band_source'})
proof=ROOT/'monoid/sections_averaged_minimal_group_bridge.tex'
root_review=ROOT/'outputs/nineteen_structural_proofs_root_review.json'
peer_review=ROOT/'acyclic/outputs/averaged_minimal_group_bridge_hostile_review.json'
for p in [root_review,peer_review]:
    d=read(p);assert d['status'].startswith('PASS')
    assert info(proof)['sha256']in json.dumps(d)
result={'status':'PASS_ALL_FOURTEEN_ORDER10_AVERAGED_MINIMAL_GROUP_COMPARISONS',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
        'complete_source_catalog':info(manifest_path),'literal_group_catalog':info(catalog_path),
        'independent_group_catalog_review':info(independent_path),'combined_catalog':info(combined),
        'group_source_classes':14,'source_rows':rows,'equations':dict(counts),
        'proof':info(proof),'reviews':[info(root_review),info(peer_review)],
        'scope':'All positive order10 nontrivial-minimal-group sources, every finite nonempty state set oppositeR3. Actual averaging quotient gives H2 isomorphism to an order6 two-by-two-band source; its all-state products vanish unconditionally. No finite action enumeration or target boundedness inference is used.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
link=ROOT/'monoid/certificates/m10_averaged_group_sources_verified.json';assert not link.exists();link.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'sources':len(rows),'equations':dict(counts)}),flush=True)
