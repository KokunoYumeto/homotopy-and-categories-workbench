#!/usr/bin/env python3
"""Six literal M8 tables, five actual quotients, and the source500 comparison."""
from pathlib import Path
import datetime
import hashlib
import json
import sympy as sp

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'acyclic/outputs/eight_two_by_three_literal_binding.json'
assert not OUT.exists()

def info(path):
    p = Path(path)
    return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'bytes':p.stat().st_size}
def scalar(a):
    a=sp.Rational(a)
    return int(a) if a.q==1 else str(a)
def rows(A): return [[scalar(a) for a in row] for row in A.tolist()]
def coords(B,A):
    C,free=B.gauss_jordan_solve(A)
    assert free.rows==0 and B*C==A
    return C

catalog=Path('/tmp/FINMON_CP2_triangular_inputs/sources_8.tsv')
lines=catalog.read_text().splitlines()
specs={492:([0,0],[0,0,0],1),494:([0,0],[0,0,1],1),
       495:([0,0],[0,0,2],7),497:([0,1],[0,1,2],0),
       499:([0,1],[0,2,1],0),500:([1,0],[0,2,1],0)}
qspec={492:([0,1,2],1),494:([0,0,1],1),495:([0,1,0],1),
       497:([0,1,2],0),499:([0,1,1],0)}
records=[]
for sid,(sigma,tau,square) in specs.items():
    f=lines[sid].split('\t');assert list(map(int,f[:4]))==[sid,8,2,3]
    values=[int(a,36) for a in f[4]]
    assert len(values)==64 and all(0<=a<8 for a in values)
    T=[values[8*i:8*i+8] for i in range(8)]
    expected=[[None]*8 for _ in range(8)]
    for a in range(8):expected[a][0]=expected[0][a]=a
    for i in range(2):
        for j in range(3):
            k=1+3*i+j
            for u in range(2):
                for v in range(3):expected[k][1+3*u+v]=1+3*i+v
            expected[7][k]=1+3*sigma[i]+j
            expected[k][7]=1+3*i+tau[j]
    expected[7][7]=square
    assert T==expected and f[5]=='123456'
    for a in range(8):
        for b in range(8):
            for c in range(8):assert T[T[a][b]][c]==T[a][T[b][c]]
    assert all(T[a][k] in range(1,7) and T[k][a] in range(1,7)
               for a in range(8) for k in range(1,7))
    rowactors=[];colactors=[]
    for a in range(8):
        rowactors.append([(T[a][1+3*i]-1)//3 for i in range(2)])
        colactors.append([(T[1+j][a]-1)%3 for j in range(3)])
        for i in range(2):
            for j in range(3):
                assert T[a][1+3*i+j]==1+3*rowactors[a][i]+j
                assert T[1+3*i+j][a]==1+3*i+colactors[a][j]
    assert ''.join(str(x) for row in rowactors for x in row)==f[6]
    assert ''.join(str(x) for row in colactors for x in row)==f[7]
    chi=sigma[1]-sigma[0]
    colmatrix=sp.Matrix([[int(tau[j]==i)-int(tau[0]==i) for j in [1,2]] for i in [1,2]])
    relations=colmatrix-chi*sp.eye(2)
    rec={'source_index':sid,'literal_table':T,'row_actors':rowactors,
         'column_actors':colactors,'extra_square':square,'row_character_extra':chi,
         'column_augmentation_extra':rows(colmatrix),'H2_relation_matrix':rows(relations),
         'corner_H2_dimension':2-relations.rank(),'literal_products':64,
         'associativity_equations':512}
    if sid in qspec:
        pi,qa=qspec[sid];c=max(pi)+1;n=1+2*c
        U=[[b if a==0 else a if b==0 else 1+c*((a-1)//c)+(b-1)%c
            for b in range(n)]for a in range(n)]
        rho=[0]+[1+c*i+pi[j] for i in range(2) for j in range(3)]+[qa]
        assert set(rho)==set(range(n))
        for a in range(8):
            for b in range(8):assert rho[T[a][b]]==U[rho[a]][rho[b]]
        assert [rho[1],rho[4]]==[1,1+c]
        P=sp.Matrix([[int(pi[j]==i)-int(pi[0]==i) for j in [1,2]] for i in range(1,c)])
        assert P*relations==sp.zeros(c-1,2)
        assert P.rank()==c-1 and relations.rank()==2-P.rank()
        rec['actual_quotient']={'target_columns':c,'target_table':U,'column_map':pi,
                                'literal_map':rho,'homomorphism_equations':64,
                                'minimal_left_ideal_map':[[1,rho[1]],[4,rho[4]]],
                                'H2_map':rows(P),'H2_kernel_equals_relation_image':True}
    else:
        eye=sp.eye(8);v=[eye[:,i] for i in range(8)];zero=sp.zeros(8,1)
        left=[sp.Matrix.hstack(*[v[T[a][b]] for b in range(8)]) for a in range(8)]
        def mul(a,b):return sum((a[i]*(left[i]*b) for i in range(8)),zero)
        def right(a):return sp.Matrix.hstack(*[mul(w,a) for w in v])
        e=v[1];w=v[4]-v[1];q=(v[0]-v[7])/2;q0=v[0]-e
        t=v[2]-v[3];t1=v[2]-e;t2=v[3]-e
        assert mul(q,q)==q and mul(q,w)==w and mul(e,q)==zero
        P0=sp.Matrix.hstack(e,v[4]);P1=sp.Matrix.hstack(q,v[2]-v[3],v[5]-v[6])
        B1=sp.Matrix.hstack(q0,v[2]-v[1],v[3]-v[1],v[5]-v[4],v[6]-v[4])
        assert right(e).rank()==2 and right(q).rank()==3
        coords(P0,right(e));coords(P1,right(q))
        assert right(q0)[:,:7].rank()==5;coords(B1,right(q0)[:,:7])
        d1=coords(P0,right(w)*P1);d2=coords(P1,right(t)*P0)
        aug=sp.ones(1,8)*P0
        assert d1.rank()==1 and d2.rank()==2 and aug.rank()==1
        assert d1*d2==sp.zeros(2,2) and aug*d1==sp.zeros(1,3)
        assert P1.cols-d1.rank()==d2.rank() and P0.cols-aug.rank()==d1.rank()
        action0=[coords(P0,A*P0) for A in left]
        action1=[coords(P1,A*P1) for A in left]
        for a in range(8):
            assert action0[a]*d1==d1*action1[a]
            assert action1[a]*d2==d2*action0[a]
            assert aug*action0[a]==aug
        bd1=coords(P0,right(w)*B1)
        bd2=coords(B1,sp.Matrix.hstack(right(t1)*P0,right(t2)*P0))
        assert bd1.rank()==1 and bd2.rank()==4
        assert bd1*bd2==sp.zeros(2,4) and aug*bd1==sp.zeros(1,5)
        assert B1.cols-bd1.rank()==bd2.rank()
        bacts=[coords(B1,left[a]*B1) for a in range(7)]
        for a in range(7):
            act2=sp.diag(action0[a],action0[a])
            assert action0[a]*bd1==bd1*bacts[a]
            assert bacts[a]*bd2==bd2*act2
        f0=sp.eye(2);f1=coords(P1,right(q)*B1)
        f2=sp.Matrix.hstack(sp.eye(2)/2,-sp.eye(2)/2)
        assert d1*f1==f0*bd1 and d2*f2==f1*bd2
        for a in range(7):
            assert action1[a]*f1==f1*bacts[a]
            assert action0[a]*f2==f2*sp.diag(action0[a],action0[a])
        section=sp.Matrix.vstack(sp.eye(2),-sp.eye(2))
        assert f2*section==sp.eye(2) and t1-t2==t
        assert mul(t1,q)==t/2 and mul(t2,q)==-t/2
        rec['complete_R_resolution']={'Re_basis':rows(P0),'Rq_basis':rows(P1),
            'd1':rows(d1),'d2':rows(d2),'augmentation':rows(aug),
            'dimensions':[1,2,3,2],'differential_ranks':[1,1,2],
            'left_actions_Re':list(map(rows,action0)),'left_actions_Rq':list(map(rows,action1))}
        rec['complete_B_resolution']={'Bq0_basis':rows(B1),'d1':rows(bd1),
            'd2':rows(bd2),'dimensions':[1,2,5,4], 'differential_ranks':[1,1,4]}
        rec['comparison']={'degree0':rows(f0),'degree1':rows(f1),'degree2':rows(f2),
            'Tor2_cycle_section':rows(section),'cycle_identity':{'t1':rows(t1),'t2':rows(t2),'t':rows(t)},
            'verified':'The section is defined on cycle kernels by t1-t2=t and is natural for every commuting left action. No finite state action was sampled.'}
    records.append(rec)

prior_path=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners/proof_flags_verified.json')
prior=json.loads(prior_path.read_text());old=next(r for r in prior['orders'] if r['order']==8)
assert old['source']==info(catalog)
inventory=[]
for sid in old['remaining_indices_before_other_theorems']:
    f=lines[sid].split('\t')
    if list(map(int,f[2:4]))==[2,3]:inventory.append(sid)
assert inventory==list(specs)
result={'status':'PASS_SIX_TWO_BY_THREE_TABLES_ACTUAL_QUOTIENTS_AND_COMPLETE_SOURCE500_COMPARISON',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'checker':info(Path(__file__)), 'proof':info(ROOT/'acyclic/notes/eight_two_by_three_all_sources.tex'),
    'catalog':info(catalog),'previous_scope':info(prior_path),'records':records,
    'source_indices':list(specs),'literal_products':384,'associativity_equations':3072,
    'actual_quotient_equations':320,'previous_two_by_three_indices':inventory,
    'dependencies':[info(ROOT/'monoid/sections_actor_quotient_compression.tex'),
                    info(ROOT/'acyclic/notes/two_by_three_band_all_states.tex'),
                    info(ROOT/'monoid/sections_lower.tex'),
                    info(ROOT/'converse/scope17/graph_localization.tex')],
    'scope':'Uniform all-state product theorem, with actual natural maps. This certificate checks complete finite corner resolutions and maps, not a sampled biset census; no live engine is changed.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),'indices':list(specs)},indent=2))
