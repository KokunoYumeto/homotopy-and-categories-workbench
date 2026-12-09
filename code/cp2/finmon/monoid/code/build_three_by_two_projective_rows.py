#!/usr/bin/env python3
"""Exact rational projective sections for the51 faithful3x2 actor hulls."""
from pathlib import Path
import collections,datetime,hashlib,itertools,json
import sympy as s
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/actor_hull_reductions')
INPUT=BASE/'three_by_two_actor_hulls_complete.json'
OUT=BASE/'three_by_two_projective_rows.json'
assert not OUT.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def matrix(M):return [[str(x) for x in row] for row in M.tolist()]
d=json.loads(INPUT.read_text());wanted={(x['target_order'],x['target_index']):x for x in d['target_groups']}
tables={}
for item in d['catalogs']:
    p=Path(item['path'])
    assert info(p)==item
    with p.open() as f:
        for line in f:
            z=line.split('\t');sid,m,r,c=map(int,z[:4])
            if (m,sid) not in wanted:continue
            assert (r,c)==(3,2)
            w=list(map(int,z[4]));T=[w[m*j:m*j+m] for j in range(m)]
            tables[m,sid]=(T,list(map(int,z[5])))
assert set(tables)==set(wanted)
records=[]
for (m,sid),(T,K) in sorted(tables.items()):
    outside=sorted(set(range(m))-set(K));q=len(outside);assert outside[0]==0 and q==m-6
    idx={x:i for i,x in enumerate(outside)}
    mult=[[idx.get(T[a][b],-1) for b in outside] for a in outside]
    regular=[]
    for a in range(q):
        L=s.zeros(q)
        for b in range(q):
            if mult[a][b]>=0:L[mult[a][b],b]=1
        regular.append(L)
    lookup={x:divmod(i,2) for i,x in enumerate(K)}
    sigs=[tuple(lookup[T[a][K[2*i]]][0] for i in range(3)) for a in outside]
    unit=[s.zeros(2,1),s.Matrix([1,0]),s.Matrix([0,1])]
    action=[s.Matrix.hstack(*(unit[sig[j]]-unit[sig[0]] for j in [1,2])) for sig in sigs]
    for a in range(q):
        for b in range(q):assert action[a]*action[b]==(s.zeros(2) if mult[a][b]<0 else action[mult[a][b]])
    P=s.Matrix.hstack(*(action[a][:,g] for g in range(2) for a in range(q)))
    nv=4*q;equations=[];rhs=[]
    for a in range(q):
        L=s.diag(regular[a],regular[a])
        for i in range(2*q):
            for j in range(2):
                row=[0]*nv
                for k in range(2*q):row[2*k+j]+=L[i,k]
                for k in range(2):row[2*i+k]-=action[a][k,j]
                equations.append(row);rhs.append(0)
    for i in range(2):
        for j in range(2):
            row=[0]*nv
            for k in range(2*q):row[2*k+j]=P[i,k]
            equations.append(row);rhs.append(int(i==j))
    E=s.Matrix(equations);b=s.Matrix(rhs);solution=s.linsolve((E,b))
    section=None
    if solution is not s.EmptySet and solution!=s.EmptySet:
        raw=list(next(iter(solution)));symbols=set().union(*(x.free_symbols for x in raw))
        raw=[x.subs({v:0 for v in symbols}) for x in raw];X=s.Matrix(2*q,2,raw)
        assert P*X==s.eye(2)
        for a in range(q):assert s.diag(regular[a],regular[a])*X==X*action[a]
        section=matrix(X)
    characters=[];local=[]
    for tail in itertools.product([-1,0,1],repeat=q-1):
        chi=[1]+list(tail)
        if any(chi[a]*chi[b]!=(0 if mult[a][b]<0 else chi[mult[a][b]]) for a in range(q) for b in range(q)):continue
        characters.append(chi)
        J=s.Matrix.hstack(*(s.eye(q)[:,a]-chi[a]*s.eye(q)[:,0] for a in range(1,q))) if q>1 else s.zeros(q,0)
        powers=[J.cols];B=J
        for degree in range(2,q+2):
            vectors=[]
            for x in J.columnspace():
                L=sum((x[a]*regular[a] for a in range(q)),s.zeros(q))
                vectors.extend(L*y for y in B.columnspace())
            span=s.Matrix.hstack(*vectors) if vectors else s.zeros(q,0)
            basis=span.columnspace();B=s.Matrix.hstack(*basis) if basis else s.zeros(q,0)
            powers.append(B.cols)
            if B.cols==0:break
        if B.cols==0:local.append({'character':chi,'kernel_power_dimensions':powers})
    row={'target_order':m,'target_index':sid,'table':T,'minimal_band':K,'outside':outside,
         'contracted_table_zero_minus_one':mult,'regular_left_matrices':[matrix(x) for x in regular],
         'row_augmentation_matrices':[matrix(x) for x in action],
         'row_representation_rank':s.Matrix.hstack(*(s.Matrix(list(x)) for x in action)).rank(),
         'free_cover':matrix(P),'projective_section':section,'projective':section is not None,
         'rational_characters':characters,'local_residue_Q_witnesses':local,
         'source_classes':wanted[m,sid]['source_classes'],'sources':wanted[m,sid]['sources']}
    records.append(row)
counts=collections.Counter((x['target_order'],x['projective']) for x in records)
source_counts=collections.Counter()
for x in records:
    if x['projective']:
        for m,sid in x['sources']:source_counts[m]+=1
result={'status':'PRODUCED_EXACT_PROJECTIVE_ROW_SECTIONS_PENDING_INDEPENDENT_CHECK',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'hull_scope':info(INPUT),
        'source':info(Path(__file__)),'records':records,'target_counts':{str(k):v for k,v in counts.items()},
        'projective_target_source_counts':dict(source_counts),
        'scope':'A displayed section is a sufficient projectivity certificate for the full row module over the contracted algebra. No local-only target is assumed bounded after quotient. Numerical indecomposability or local proofs are not inferred here.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
link=ROOT/'monoid/certificates/three_by_two_projective_rows.json';assert not link.exists();link.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'counts':result['target_counts'],'projective_source_counts':dict(source_counts),
 'nonprojective':[[x['target_order'],x['target_index'],bool(x['local_residue_Q_witnesses'])] for x in records if not x['projective']]}))
