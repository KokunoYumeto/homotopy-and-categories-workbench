#!/usr/bin/env python3
"""Check the completed audit's literal dependency records and stream digests."""
from pathlib import Path
import gzip,hashlib,json,math,platform,sys
import flint,numpy

ROOT=Path(__file__).resolve().parents[1];C=ROOT/'certificates'
def read(name):return json.loads((C/name).read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert all(65521%d for d in range(2,math.isqrt(65521)+1))
assert 8**9<65521**2
expected={(3,3):(111,13),(3,4):(2767,53),(3,5):(68719,214),(4,4):(169323,577)}
lattices=[]
for (r,s),(spaces,orbits) in expected.items():
    prefix=f'relation_lattice_{r}x{s}';v=read(prefix+'_verified.json')
    assert v['status']=='PASS' and v['proper_relation_spaces']==spaces and v['permutation_orbits']==orbits
    assert v['certificate_sha256']==sha(C/(prefix+'.json'));lattices.append(v)
prefixes=read('projective_prefix_batch_verified.json');assert len(prefixes)==129 and len({r['file'] for r in prefixes})==129
for p in prefixes:
    assert p['status']=='PASS'
    assert p['verification']['certificate_sha256']==sha(C/p['file'])
for sh,n in [('3x3',6),('3x4',21),('3x5',71),('4x4',149)]:
    rows=read(f'hull_prefixes_{sh}.json');assert len(rows)==n
    for r in rows:
        if 'structural_case' not in r:assert not r.get('error')
residual=read('bounded4_residual_cups.json');assert len(residual)==43
for r in residual:
    v=r['verification'];assert r['status']=='PASS' and v['cup_contents']=={'2':1,'4':0}
    assert v['certificate_sha256']==sha(C/r['certificate'])
ambient=[]
for no in (223,359,448,454,455,495,499):
    v=read(f'hull_4x4_{no}_cup_verified.json');assert v['status']=='PASS'
    assert v['cup_contents']=={'2':1,'4':0 if no==223 else 2}
    assert v['certificate_sha256']==sha(C/f'hull_4x4_{no}_cup.json.gz');ambient.append(v)
streams=read('bounded4_stream_manifest.json')
for s in streams:
    path=C/s['file'];assert sha(path)==s['compressed_sha256'];h=hashlib.sha256();n=0
    with gzip.open(path,'rb') as f:
        for line in f:h.update(line);n+=1
    assert h.hexdigest()==s['uncompressed_sha256'] and n-1==s['data_rows']
for no,closed,orbits,cups in [(216,15606,5426,10),(217,128639,6495,17),(221,33274,6297,16)]:
    v=read(f'bounded4_{no}_verified.json');assert v['status']=='PASS'
    assert (v['closed_subsets'],v['orbits'],v['cup_residuals'])==(closed,orbits,cups)
    v=read(f'bounded4_{no}_input_verified.json');assert v['sha256']==sha(C/f'bounded4_{no}_input.json')
for no in (1412,1651):
    v=read(f'cp23_candidate_{no}_verified.json');assert v['status']=='PASS'
assert read('cp22_verified.json')['status']=='PASS'
assert read('cp23_hull_verified.json')['status']=='PASS'
assert read('minimal_monoids.json')['ordinary_isomorphism_classes']==2
ans={'status':'PASS','claim':'A4 and A6 complete in the stated monoid audit scope; the overall category problem is separate',
 'minimum_monoid_order':23,'ordinary_isomorphism_classes_at_minimum':2,'classes_up_to_isomorphism_and_opposition':1,
 'relation_lattices':[{'shape':r['shape'],'spaces':r['proper_relation_spaces'],'orbits':r['permutation_orbits']} for r in lattices],
 'independent_integral_projective_prefixes':129,'ambient_4x4_cup_certificates':7,'bounded_4x4_cup_certificates':43,
 'bounded_4x4_closed_subsets':15606+128639+33274,'bounded_4x4_homology_orbits':5426+6495+6297,
 'stream_digests_all_checked':True,'rank_filter_prime':65521,'prime_and_Hadamard_bound_checked':True,
 'environment':{'python':sys.version,'python_flint':flint.__version__,'numpy':numpy.__version__,'platform':platform.platform()}}
(C/'complete_monoid_audit_verified.json').write_text(json.dumps(ans,indent=2)+'\n');print(json.dumps(ans,indent=2))
