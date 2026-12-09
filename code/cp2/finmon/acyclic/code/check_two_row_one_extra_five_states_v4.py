#!/usr/bin/env python3
"""Literal2x4 source scope, exact quotients, all involution comparisons, core symmetry."""
from pathlib import Path
from itertools import permutations
from collections import Counter
import datetime
import hashlib
import json
import sympy as sp

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'acyclic/outputs/two_row_one_extra_five_states_literal.json'
assert not OUT.exists()
def info(p):
    p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def scalar(x):
    x=sp.Rational(x);return int(x)if x.q==1 else str(x)
def rows(A):return [[scalar(a)for a in row]for row in A.tolist()]
def coords(B,A):
    if A.cols==0:
        X=sp.zeros(B.cols,0);assert B*X==A;return X
    if B.cols==0:
        X=sp.zeros(0,A.cols);assert B*X==A;return X
    X,free=B.gauss_jordan_solve(A);assert free.rows==0 and B*X==A;return X
def pure(c):
    n=2*c+1
    return [[b if a==0 else a if b==0 else 1+c*((a-1)//c)+(b-1)%c for b in range(n)]for a in range(n)]
def extension(c,sigma,tau,square):
    n=2*c+2;a=n-1;T=[[None]*n for _ in range(n)]
    for x in range(n):T[x][0]=T[0][x]=x
    P=pure(c)
    for x in range(1,a):
        for y in range(1,a):T[x][y]=P[x][y]
    for i in range(2):
        for j in range(c):
            T[a][1+c*i+j]=1+c*sigma[i]+j
            T[1+c*i+j][a]=1+c*i+tau[j]
    T[a][a]=square;return T
def validate(T):
    n=len(T)
    assert all(T[0][a]==T[a][0]==a for a in range(n))
    for a in range(n):
        for b in range(n):
            for z in range(n):assert T[T[a][b]][z]==T[a][T[b][z]]
def block(A,k):return sp.diag(*([A]*k))if k else sp.zeros(0,0)
def kron2(A):return sp.Matrix(2*A.rows,2*A.cols,lambda i,j:A[i//2,j//2]*int(i%2==j%2))

def involution_certificate(T,tau):
    c=len(tau);n=len(T);a=n-1
    assert all(tau[tau[j]]==j for j in range(c)) and T[a][a]==0
    assert T==extension(c,[1,0],tau,0);validate(T)
    pairs=[(j,tau[j])for j in range(c)if j<tau[j]];t=len(pairs)
    E=sp.eye(n);v=[E[:,i]for i in range(n)];zero=sp.zeros(n,1)
    left=[sp.Matrix.hstack(*[v[T[x][y]]for y in range(n)])for x in range(n)]
    def mul(x,y):return sum((x[i]*(left[i]*y)for i in range(n)),zero)
    def right(x):return sp.Matrix.hstack(*[mul(y,x)for y in v])
    e=v[1];w=v[1+c]-e;q=(v[0]-v[a])/2;q0=v[0]-e
    delta=[v[1+u]-v[1+z]for u,z in pairs]
    P0=sp.Matrix.hstack(e,v[1+c])
    P1=sp.Matrix.hstack(q,*[v[1+c*i+u]-v[1+c*i+z]for u,z in pairs for i in range(2)])
    assert mul(q,q)==q and mul(q,w)==w
    assert right(e).rank()==2 and right(q).rank()==1+2*t
    coords(P0,right(e));coords(P1,right(q))
    d1=coords(P0,right(w)*P1)
    d2=coords(P1,sp.Matrix.hstack(*[right(z)*P0 for z in delta]))if t else sp.zeros(1,0)
    aug=sp.ones(1,n)*P0
    assert d1.rank()==1 and d2.rank()==2*t and aug.rank()==1
    assert d1*d2==sp.zeros(2,2*t)and aug*d1==sp.zeros(1,1+2*t)
    assert P1.cols-d1.rank()==d2.rank()and P0.cols-aug.rank()==d1.rank()
    act0=[coords(P0,A*P0)for A in left];act1=[coords(P1,A*P1)for A in left]
    for x in range(n):
        assert act0[x]*d1==d1*act1[x]
        assert act1[x]*d2==d2*block(act0[x],t)
        assert aug*act0[x]==aug
    B1=sp.Matrix.hstack(q0,*[v[1+c*i+j]-v[1+c*i]for i in range(2)for j in range(1,c)])
    assert right(q0)[:,:a].rank()==2*c-1;coords(B1,right(q0)[:,:a])
    differences=[v[1+j]-e for j in range(1,c)]
    bd1=coords(P0,right(w)*B1)
    bd2=coords(B1,sp.Matrix.hstack(*[right(z)*P0 for z in differences]))
    assert bd1.rank()==1 and bd2.rank()==2*(c-1)
    assert bd1*bd2==sp.zeros(2,2*(c-1))and aug*bd1==sp.zeros(1,2*c-1)
    D=sp.Matrix.hstack(*delta)if t else sp.zeros(n,0)
    W=sp.Matrix.hstack(*differences)
    projection=coords(D,right(q)*W)
    section=coords(W,D)
    assert projection*section==sp.eye(t)and W*section==D
    f1=coords(P1,right(q)*B1)
    f2=kron2(projection)
    cycle_section=kron2(section)
    assert d1*f1==bd1 and d2*f2==f1*bd2
    assert f2*cycle_section==sp.eye(2*t)
    for x in range(a):
        b1=coords(B1,left[x]*B1)
        assert act0[x]*bd1==bd1*b1
        assert b1*bd2==bd2*block(act0[x],c-1)
        assert act1[x]*f1==f1*b1
        assert block(act0[x],t)*f2==f2*block(act0[x],c-1)
    return {'column_involution':tau,'pairs':pairs,'base_column_moved':tau[0]!=0,
        'Re_basis':rows(P0),'Rq_basis':rows(P1),'Bq0_basis':rows(B1),
        'R_d1':rows(d1),'R_d2':rows(d2),'augmentation':rows(aug),
        'B_d1':rows(bd1),'B_d2':rows(bd2),'comparison_degree1':rows(f1),
        'anti_column_projection':rows(projection),'column_cycle_section':rows(section),
        'comparison_degree2':rows(f2),'cycle_section':rows(cycle_section),
        'Rq_dimension':1+2*t,'R_resolution_ranks':[1,1,2*t],
        'universal_cycle_identity':'W*section=D and anti_projection*section=I; all maps commute with every left action on the right-module coefficient.'}

catalog=Path('/workspace/library-files/FINMON_CP2_work/monoid_source10/band_sources_10.tsv')
priorpath=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners/proof_flags_verified.json')
prior=json.loads(priorpath.read_text());old=next(r for r in prior['orders']if r['order']==10)
assert old['source']==info(catalog)
retained=set(old['remaining_indices_before_other_theorems']);records=[];count=0;hist=Counter()
for sid,line in enumerate(catalog.read_text().splitlines()):
    f=line.split('\t');assert int(f[0])==sid and int(f[1])==10;count+=1
    if list(map(int,f[2:4]))!=[2,4]:continue
    word=[int(a,36)for a in f[4]];T=[word[10*i:10*i+10]for i in range(10)]
    assert len(word)==100 and f[5]=='12345678'
    sigma=[(T[9][1+4*i]-1)//4 for i in range(2)]
    tau=[(T[1+j][9]-1)%4 for j in range(4)];chi=sigma[1]-sigma[0]
    assert T==extension(4,sigma,tau,T[9][9]);validate(T)
    rel=sp.Matrix([[int(tau[j]==i)-int(tau[0]==i)-chi*int(i==j)for j in range(1,4)]for i in range(1,4)])
    rec={'source_index':sid,'literal_table':T,'row_actor':sigma,'column_actor':tau,
         'extra_square':T[9][9],'row_character':chi,'balanced_relation_matrix':rows(rel),
         'corner_H2_dimension':3-rel.rank(),'previously_retained':sid in retained}
    if chi in[0,1]:
        if chi==0:
            image=sorted(set(tau));blocks=[image]+[[j]for j in range(4)if j not in image]
            assert T[9][9]in range(1,10)
        else:
            classes=[{j}for j in range(4)]
            for j in range(4):
                u=next(i for i,b in enumerate(classes)if j in b)
                v=next(i for i,b in enumerate(classes)if tau[j]in b)
                if u!=v:
                    classes[u]|=classes[v];classes.pop(v)
            blocks=sorted([sorted(b)for b in classes]);assert T[9][9]in[0,9]
        pi=[next(i for i,b in enumerate(blocks)if j in b)for j in range(4)]
        c=len(blocks);H=pure(c);qa=1+c*sigma[0]if chi==0 else 0
        rho=[0]+[1+c*i+pi[j]for i in range(2)for j in range(4)]+[qa]
        assert set(rho)==set(range(len(H)))
        for a in range(10):
            for b in range(10):assert rho[T[a][b]]==H[rho[a]][rho[b]]
        P=sp.Matrix([[int(pi[j]==i)-int(pi[0]==i)for j in range(1,4)]for i in range(1,c)])if c>1 else sp.zeros(0,3)
        assert P*rel==sp.zeros(c-1,3)and P.rank()==c-1 and rel.rank()+P.rank()==3
        left=sorted({T[a][1]for a in range(10)})
        target=sorted({H[a][rho[1]]for a in range(len(H))})
        assert len(left)==len(target)==2 and sorted(rho[a]for a in left)==target
        rec['quotient']={'column_blocks':blocks,'column_map':pi,'target_columns':c,
                         'target_table':H,'literal_map':rho,'H2_map':rows(P),
                         'minimal_left_ideal':left,'target_minimal_left_ideal':target}
        hist['quotient_chi'+str(chi)]+=1
    else:
        assert chi==-1;rec['resolution_comparison']=involution_certificate(T,tau)
        hist['unit_anti_column_transfer']+=1
    records.append(rec)
assert count==157131 and len(records)==16
new=[r['source_index']for r in records if r['previously_retained']]
assert len(new)==11

# All ten labelled column involutions include the zero-pair case and moved base columns.
controls=[]
for perm in permutations(range(4)):
    if all(perm[perm[j]]==j for j in range(4)):
        tau=list(perm);controls.append(involution_certificate(extension(4,[1,0],tau,0),tau))
assert len(controls)==10 and any(x['base_column_moved']for x in controls)
assert any(len(x['pairs'])==0 for x in controls)and any(len(x['pairs'])==2 for x in controls)

# Every possible ordered pair of nonsingleton core partitions at <=5 states.
partitions=[]
def extend(prefix):
    if len(prefix)==4:partitions.append(prefix);return
    for a in range(max(prefix,default=-1)+2):extend(prefix+[a])
extend([]);assert len(partitions)==15
E=sp.eye(4);W=sp.Matrix.hstack(*[E[:,j]-E[:,0]for j in range(1,4)])
core_records=[]
for p1 in partitions:
    n1=max(p1)+1
    for p0 in partitions:
        n0=max(p0)+1
        if min(n0,n1)<2 or n0+n1>5:continue
        if any(p1[i]==p1[j]and p0[i]!=p0[j]for i in range(4)for j in range(4)):continue
        def kernel(p):
            k=max(p)+1;P=sp.Matrix([[int(p[j]==i)for j in range(4)]for i in range(k)])*W
            ns=P.nullspace();return sp.Matrix.hstack(*ns)if ns else sp.zeros(3,0)
        K0=kernel(p0);K1=kernel(p1)
        coords(K0,K1);generators=[];stack=[]
        for i in range(4):
            for j in range(i+1,4):
                if p1[i]!=p1[j]:continue
                g=list(range(4));g[i],g[j]=g[j],g[i]
                assert all(p1[g[k]]==p1[k]and p0[g[k]]==p0[k]for k in range(4))
                A=coords(W,sp.Matrix.hstack(*[E[:,g[k]]for k in range(4)])*W)
                action=coords(K1,A*K1)
                stack.append(action-sp.eye(K1.cols))
                assert K0.row_join(A-sp.eye(3)).rank()==K0.cols
                generators.append({'transposition':[i,j],'Wpi1_action':rows(action)})
        fixed_rank=sp.Matrix.vstack(*stack).rank()if stack else 0
        assert fixed_rank==K1.cols
        core_records.append({'fixed_partition':p0,'nonfixed_partition':p1,
                             'Wpi0_dimension':K0.cols,'Wpi1_dimension':K1.cols,
                             'generators':generators,'fixed_subspace_dimension':0})
assert len(core_records)==25

result={'status':'PASS_FULL_TWO_BY_FOUR_SCOPE_QUOTIENTS_INVOLUTION_RESOLUTIONS_AND_CORE_SYMMETRY',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checker':info(Path(__file__)),
    'proof':info(ROOT/'acyclic/notes/two_row_one_extra_five_states.tex'),
    'catalog':info(catalog),'prior_scope':info(priorpath),'full_catalog_rows':count,
    'qualifying_sources':records,'previously_retained_indices':new,'case_histogram':dict(hist),
    'literal_products':1600,'associativity_equations':16000,'actual_quotient_equations':1400,
    'involution_controls':controls,'involution_control_associativity_equations':10000,
    'all_four_column_partitions':partitions,'two_core_orbit_cases':core_records,
    'dependencies':[info(ROOT/'monoid/sections_actor_quotient_compression.tex'),
                    info(ROOT/'acyclic/notes/eight_two_by_three_all_sources.tex'),
                    info(ROOT/'acyclic/notes/larger_pure_band_right_zero.tex')],
    'scope':'The complete16 two-by-four M10 source tables, all11 prior residuals, all10 labelled unit involutions and all25 allowed two-core partition pairs. The theorem is uniform in <=5 states; no state-action census is a premise.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),'case_histogram':dict(hist),'new':new},indent=2))
