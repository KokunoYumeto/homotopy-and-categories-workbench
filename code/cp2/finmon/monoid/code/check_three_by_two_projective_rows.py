#!/usr/bin/env python3
"""Independent Fraction checker: literal sections and all1504 quotient maps."""
from pathlib import Path
from fractions import Fraction as F
import collections,datetime,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/actor_hull_reductions')
CERT=BASE/'three_by_two_projective_rows.json';SCOPE=BASE/'three_by_two_actor_hulls_complete.json'
OUT=BASE/'three_by_two_projective_rows_verified.json';assert not OUT.exists()
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def read(p):return json.loads(p.read_text())
def checkfile(x):
    y=info(Path(x['path']));assert y['sha256']==x['sha256']
    if 'bytes' in x:assert y['bytes']==x['bytes']
def mat(x):return [[F(v) for v in row] for row in x]
def zero(r,c):return [[F(0) for _ in range(c)] for _ in range(r)]
def eye(n):return [[F(i==j) for j in range(n)] for i in range(n)]
def mul(A,B):
    assert len(A[0])==len(B)
    return [[sum((A[i][k]*B[k][j] for k in range(len(B))),F(0)) for j in range(len(B[0]))] for i in range(len(A))]
def block(A):
    q=len(A);B=zero(2*q,2*q)
    for i in range(q):
        for j in range(q):B[i][j]=B[q+i][q+j]=A[i][j]
    return B
d=read(CERT);scope=read(SCOPE)
checkfile(d['hull_scope']);assert d['hull_scope']==info(SCOPE)
checkfile(d['source']);checkfile(scope['program']);checkfile(scope['source_scope']);checkfile(scope['witness_stream'])
flags=read(Path(scope['source_scope']['path']))
remaining_by_order={x['order']:set(x['remaining_indices_before_other_theorems']) for x in flags['orders']}
want_targets={(x['target_order'],x['target_index']) for x in scope['target_groups']}
want_sources={(x['source_order'],sid) for x in scope['source_profiles'] for sid in x['source_indices']}
want_all=want_sources|want_targets
tables={};all_retained={};catalogs=[]
for item in scope['catalogs']:
    checkfile(item);p=Path(item['path']);catalogs.append(info(p))
    with p.open() as f:
        for line in f:
            z=line.split('\t');sid,m,r,c=map(int,z[:4])
            if m in [9,10]:
                if sid in remaining_by_order[m] and (r,c)==(3,2):all_retained[m,sid]=True
            if (m,sid) not in want_all:continue
            assert (r,c)==(3,2)
            word=[int(v) for v in z[4]];T=[word[m*i:m*i+m] for i in range(m)];K=[int(v) for v in z[5]]
            assert len(K)==6 and T[0]==list(range(m)) and all(T[a][0]==a for a in range(m))
            for i in range(3):
                for j in range(2):
                    for k in range(3):
                        for l in range(2):assert T[K[2*i+j]][K[2*k+l]]==K[2*i+l]
            tables[m,sid]=(T,K)
assert set(all_retained)==want_sources and len(want_sources)==1504
records=d['records'];assert len(records)==51
seen=set();projective=set();coefficient_equations=0
for rec in records:
    key=(rec['target_order'],rec['target_index']);assert key in want_targets and key not in seen;seen.add(key)
    T,K=tables[key];m=len(T);assert rec['table']==T and rec['minimal_band']==K
    outside=sorted(set(range(m))-set(K));q=len(outside);assert rec['outside']==outside
    indices={x:i for i,x in enumerate(outside)}
    contracted=[[indices.get(T[a][b],-1) for b in outside] for a in outside]
    assert rec['contracted_table_zero_minus_one']==contracted
    regular=[];actions=[];coords={x:divmod(i,2) for i,x in enumerate(K)};vectors=[[0,0],[1,0],[0,1]]
    for a in outside:
        L=zero(q,q)
        for j,b in enumerate(outside):
            if T[a][b] in indices:L[indices[T[a][b]]][j]=1
        regular.append(L)
        sig=[coords[T[a][K[2*i]]][0] for i in range(3)]
        V=[[F(vectors[sig[j]][i]-vectors[sig[0]][i]) for j in [1,2]] for i in range(2)]
        actions.append(V)
        for i in range(3):
            for j in range(2):assert T[a][K[2*i+j]]==K[2*sig[i]+j]
    assert [mat(x) for x in rec['regular_left_matrices']]==regular
    assert [mat(x) for x in rec['row_augmentation_matrices']]==actions
    P=[[actions[a][i][g] for g in range(2) for a in range(q)] for i in range(2)]
    assert mat(rec['free_cover'])==P
    for a in range(q):
        for b in range(q):
            c=contracted[a][b]
            assert mul(regular[a],regular[b])==(zero(q,q) if c<0 else regular[c])
            assert mul(actions[a],actions[b])==(zero(2,2) if c<0 else actions[c])
    if rec['projective_section'] is None:
        assert rec['projective'] is False;continue
    assert rec['projective'] is True
    X=mat(rec['projective_section']);assert len(X)==2*q and all(len(row)==2 for row in X)
    assert mul(P,X)==eye(2);coefficient_equations+=4
    for a in range(q):
        assert mul(block(regular[a]),X)==mul(X,actions[a]);coefficient_equations+=4*q
    projective.add(key)
assert seen==want_targets and len(projective)==27

source_seen=set();grouped=collections.defaultdict(list);product_equations=0;covered=collections.defaultdict(list);pending=collections.defaultdict(list)
with gzip.open(scope['witness_stream']['path'],'rt') as f:
    for line in f:
        rec=json.loads(line);key=(rec['source_order'],rec['source_index'])
        target=(rec['target_catalog_order'],rec['target_catalog_index'])
        assert key in want_sources and key not in source_seen and target in want_targets;source_seen.add(key)
        T,K=tables[key];H,J=tables[target];rho=rec['quotient_map'];m=len(T);h=len(H)
        assert len(rho)==m and rho[0]==0 and set(rho)==set(range(h))
        for a in range(m):
            for b in range(m):assert rho[T[a][b]]==H[rho[a]][rho[b]];product_equations+=1
        assert len({rho[x] for x in K})==6 and {rho[x] for x in K}==set(J)
        e=K[0];assert {rho[T[x][e]] for x in range(m)}=={H[x][rho[e]] for x in range(h)} and len({T[x][e] for x in range(m)})==3
        grouped[target].append(list(key))
        (covered if target in projective else pending)[m].append(key[1])
assert source_seen==want_sources and product_equations==148880
for rec in scope['target_groups']:
    key=(rec['target_order'],rec['target_index'])
    assert sorted(grouped[key])==rec['sources'] and len(grouped[key])==rec['source_classes']
assert {k:len(v) for k,v in covered.items()}=={9:76,10:1372}
assert {k:len(v) for k,v in pending.items()}=={9:4,10:52}
proof=ROOT/'monoid/sections_projective_rows_actor_hulls.tex'
result={'status':'PASS_EXACT_PROJECTIVE_ROW_SECTIONS_AND_BAND_QUOTIENT_SCOPE',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checker':info(Path(__file__)),
        'producer_certificate':info(CERT),'hull_scope':info(SCOPE),'witness_stream':scope['witness_stream'],
        'proof':info(proof),'source_catalogs':catalogs,'source_scope':scope['source_scope'],
        'faithful_target_classes':51,'targets_with_verified_projective_sections':27,
        'projective_targets':[list(x) for x in sorted(projective)],'section_coefficient_equations':coefficient_equations,
        'source_quotient_records':1504,'quotient_multiplication_equations':product_equations,
        'covered_sources':{str(k):{'count':len(v),'indices':sorted(v)} for k,v in covered.items()},
        'remaining_sources':{str(k):{'count':len(v),'indices':sorted(v)} for k,v in pending.items()},
        'scope':'Only displayed projective sections are accepted. No negative projectivity or local-only conclusion is used. Actual band-bijective quotient maps transfer the all-state projective-row theorem; no boundedness transfer is assumed.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
link=ROOT/'monoid/certificates/three_by_two_projective_rows_verified.json';assert not link.exists();link.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'projective_targets':len(projective),'equations':coefficient_equations,
                  'covered':{k:len(v) for k,v in covered.items()},'remaining':{k:len(v) for k,v in pending.items()}}))
