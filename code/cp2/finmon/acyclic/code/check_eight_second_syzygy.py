#!/usr/bin/env python3
"""Literal five-source, full second-syzygy certificates; no search imports."""
from pathlib import Path
import datetime
import hashlib
import json
import sympy as sp

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'acyclic/outputs/eight_second_syzygy_certificates.json'
assert not OUT.exists()

def info(path):
    p = Path(path)
    return {'path':str(p), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'bytes':p.stat().st_size}
def rows(a): return [list(map(int,r)) for r in a.tolist()]
def coords(B, a):
    C, free = B.gauss_jordan_solve(a)
    assert free.rows == 0 and B*C == a
    return C

catalog = Path('/tmp/FINMON_CP2_triangular_inputs/sources_8.tsv')
lines = catalog.read_text().splitlines()
specs = {
    17: ([0,0,0,1],[0,1,0,0],[0,0,1,0]),
    41: ([0,0,1,0],[0,1,0,0],[0,0,0,1]),
    45: ([0,0,1,0],[0,1,0,0],[0,0,-1,1]),
    88: ([0,0,1,0],[0,0,-1,1],[0,1,0,0]),
    98: ([0,0,1,0],[0,0,-1,1],[0,1,0,0])}
records = []
for sid, spec in specs.items():
    f = lines[sid].split('\t')
    assert list(map(int,f[:4])) == [sid,8,2,2]
    word = [int(a,36) for a in f[4]]
    T = [word[8*i:8*i+8] for i in range(8)]
    assert len(word) == 64 and all(0 <= a < 8 for a in word)
    assert all(T[0][a] == T[a][0] == a for a in range(8))
    for a in range(8):
        for b in range(8):
            for c in range(8): assert T[T[a][b]][c] == T[a][T[b][c]]
    K = [int(a,36) for a in f[5]]
    assert K == [1,2,3,4]
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2): assert T[1+2*i+j][1+2*k+l] == 1+2*i+l
    assert all(T[a][k] in K and T[k][a] in K for a in range(8) for k in K)
    row_actors=[]
    for a in range(8):
        actor=[]
        for i in range(2):
            products=[T[a][1+2*i+j] for j in range(2)]
            assert (products[0]-1)%2 == 0 and (products[1]-1)%2 == 1
            assert (products[0]-1)//2 == (products[1]-1)//2
            actor.append((products[0]-1)//2)
        row_actors.append(actor)
    assert ''.join(str(i) for a in row_actors for i in a) == f[6]
    chi_full=[a[1]-a[0] for a in row_actors]
    assert chi_full == [1,0,0,0,0,0,0,0]
    for a in range(8):
        for b in range(8): assert chi_full[T[a][b]] == chi_full[a]*chi_full[b]
    labels=[0,5,6,7]; eye=sp.eye(4); zero=sp.zeros(4,1)
    def elt(a): return zero if a in K else eye[:,labels.index(a)]
    left=[sp.Matrix.hstack(*[elt(T[a][b]) for b in labels]) for a in labels]
    def mul(a,b): return sum((a[i]*(left[i]*b) for i in range(4)),zero)
    one=eye[:,0]; h,z,y=map(sp.Matrix,spec); p=one-h
    basis=sp.Matrix.hstack(one,h,z,y)
    assert abs(basis.det()) == 1
    want=[[one,h,z,y],[h,h,z,zero],[z,zero,zero,zero],[y,y,zero,zero]]
    generators=[one,h,z,y]
    for i,a in enumerate(generators):
        for j,b in enumerate(generators): assert mul(a,b)==want[i][j]
    P0=sp.Matrix.hstack(p,z); P1=sp.Matrix.hstack(h,y)
    image_p=sp.Matrix.hstack(*[mul(eye[:,i],p) for i in range(4)])
    image_h=sp.Matrix.hstack(*[mul(eye[:,i],h) for i in range(4)])
    assert image_p.rank() == image_h.rank() == 2
    coords(P0,image_p); coords(P1,image_h)
    actions0=[coords(P0,A*P0) for A in left]
    actions1=[coords(P1,A*P1) for A in left]
    d=coords(P0,sp.Matrix.hstack(*[mul(P1[:,i],z) for i in range(2)]))
    inclusion=coords(P1,y); aug=sp.Matrix([[1,0,0,0]])*P0
    assert d==sp.Matrix([[0,0],[1,0]])
    assert inclusion==sp.Matrix([0,1]) and aug==sp.Matrix([[1,0]])
    assert d*inclusion==sp.zeros(2,1) and aug*d==sp.zeros(1,2)
    assert d.rank()==inclusion.rank()==aug.rank()==1
    assert d.columnspace()==aug.nullspace() and inclusion.columnspace()==d.nullspace()
    for a in range(4):
        chi=chi_full[labels[a]]
        assert actions0[a]*d == d*actions1[a]
        assert actions1[a]*inclusion == inclusion*chi
        assert aug*actions0[a] == chi*aug
    records.append({'source_index':sid,'literal_table':T,'band':K,
                    'row_actors':row_actors,'row_character':chi_full,
                    'contracted_literal_basis':labels,'h':list(map(int,h)),
                    'z':list(map(int,z)),'y':list(map(int,y)),
                    'basis_determinant':int(basis.det()),'P0_basis':rows(P0),
                    'P1_basis':rows(P1),'P0_left_actions':list(map(rows,actions0)),
                    'P1_left_actions':list(map(rows,actions1)),
                    'inclusion':rows(inclusion),'differential':rows(d),
                    'augmentation':rows(aug),'exact_sequence_dimensions':[1,2,2,1],
                    'literal_products':64,'associativity_equations':512,
                    'quotient_presentation_products':16,
                    'module_linearity_scalar_equations':32})

old_path=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/refined_small_corners/proof_flags_verified.json')
old_scope=json.loads(old_path.read_text())
old=next(x for x in old_scope['orders'] if x['order']==8)
assert old['source']==info(catalog)
previous=old['remaining_indices_before_other_theorems']; assert len(previous)==69
left_path=ROOT/'acyclic/outputs/constant_actor_eight_scope.json'
other=json.loads(left_path.read_text())
assert other['status']=='PASS_EXACT_CONSTANT_ACTOR_ORDER_EIGHT_SCOPE'
assert other['previous_scope']==info(old_path) and other['previous_remaining_indices']==previous
for binding in [other['source'],other['proof'],other['catalog']]:assert info(binding['path'])==binding
removed=sorted(specs)
assert set(removed)<=set(previous) and not set(removed)&set(other['newly_excluded_indices'])
joint=sorted(removed+other['newly_excluded_indices'])
remaining=[i for i in previous if i not in joint]
assert len(joint)==12 and len(remaining)==57
result={'status':'PASS_FIVE_LITERAL_SECOND_SYZYGY_RETURNS_AND_EXACT_ORDER_EIGHT_JOIN',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source':info(Path(__file__)),
        'proof':info(ROOT/'acyclic/notes/eight_second_syzygy_sources.tex'),
        'stable_return_proof':info(ROOT/'acyclic/notes/stable_syzygy_graph_obstruction.tex'),
        'catalog':info(catalog),'previous_scope':info(old_path),'left_identity_scope':info(left_path),
        'records':records,'source_indices':removed,'literal_products':320,
        'associativity_equations':2560,'quotient_presentation_products':80,
        'module_linearity_scalar_equations':160,
        'previous_remaining_indices':previous,'joint_newly_excluded_indices':joint,
        'remaining_indices_after_both_gates':remaining,
        'scope':'Five explicit d=2, r=1 returning projective sequences. All are literal positive witnesses; no failed search removes a source. The distinct seven-source supplement uses its separately proved actual quotient. Running engines remain unchanged.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),
                  'source_indices':removed,'joint_removed':joint,'remaining':len(remaining)},indent=2))
