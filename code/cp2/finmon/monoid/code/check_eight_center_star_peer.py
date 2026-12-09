#!/usr/bin/env python3
"""Independent small-chain reconstruction and hostile proof record for star86."""
from pathlib import Path
from fractions import Fraction
from itertools import product
from datetime import datetime, timezone
import hashlib, json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews/eight_center_star_verified.json')
PROOF = ROOT/'converse/scope19/eight_center_binary_three_leaf.tex'
LITERAL = ROOT/'converse/scope19/eight_center_binary_three_leaf_literal_v2.json'
assert not OUT.exists()

def ref(p):
    b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

assert ref(PROOF)['sha256'] == '0c51e772dd2826081962e40e8ab1c8ab34cd131b425c53d2d7cb298df93030ed'
assert ref(LITERAL)['sha256'] == '63367de39125fb9e7fdc288382d06bec2c4552543fa46fd4d318a54e0a9aa54b'
parent = json.loads(LITERAL.read_text())
equations = 0

def matrix(columns, n):
    return [[columns[j][i] for j in range(len(columns))] for i in range(n)]

def basis(i, n):
    return [int(j == i) for j in range(n)]

def subtract(a, b):
    return [x-y for x, y in zip(a, b)]

def multiply(a, b):
    return [[sum(a[i][k]*b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]

def same(a, b):
    global equations
    assert len(a) == len(b)
    for x, y in zip(a, b):
        assert len(x) == len(y)
        for u, v in zip(x, y):
            assert u == v
            equations += 1

def rank(a):
    a = [[Fraction(x) for x in row] for row in a]
    pivot = 0
    for j in range(len(a[0])):
        k = next((k for k in range(pivot, len(a)) if a[k][j]), None)
        if k is None:
            continue
        a[pivot], a[k] = a[k], a[pivot]
        scale = a[pivot][j]
        a[pivot] = [x/scale for x in a[pivot]]
        for k in range(pivot+1, len(a)):
            scale = a[k][j]
            a[k] = [x-scale*y for x,y in zip(a[k],a[pivot])]
        pivot += 1
        if pivot == len(a):
            break
    return pivot

def permutation_matrix(f, n=None):
    if n is None:
        n = len(f)
    return matrix([basis(i, n) for i in f], n)

def compose(f, g):
    return tuple(f[g[x]] for x in range(len(g)))

def twice(a):
    n = len(a)
    return [[a[i % n][j % n] if i//n == j//n else 0
             for j in range(2*n)] for i in range(2*n)]

elts = [None] + list(product(range(2), repeat=2))
index = {x: i for i,x in enumerate(elts)}
table = [[index[b if a is None else a if b is None else (a[0], b[1])]
          for b in elts] for a in elts]
assert table == parent['P5_table']
for a,b,c in product(range(5), repeat=3):
    assert table[table[a][b]][c] == table[a][table[b][c]]

# Right-projective resolution: (eR)^2 -> R -> eR -> Q.
d2 = matrix([basis(i, 5) for i in range(1,5)], 5)
d1 = matrix([[-1,1]] + [[0,0] for _ in range(4)], 2)
aug = [[1,1]]
same(multiply(d1,d2), [[0]*4 for _ in range(2)])
same(multiply(aug,d1), [[0]*5])
assert (rank(d2),rank(d1),rank(aug)) == (4,1,1)
for a in range(5):
    whole = permutation_matrix(tuple(table[x][a] for x in range(5)))
    row = permutation_matrix(tuple(table[x][a]-1 for x in (1,2)))
    same(multiply(whole,d2),multiply(d2,twice(row)))
    same(multiply(row,d1),multiply(d1,whole))
    same(multiply(aug,row),aug)
assert parent['right_projective_resolution'] == {'d2':d2,'d1':d1,'augmentation':aug}

# Derive the two-state fixed core and its lone transient directly from actors.
unit = (0,1,2)
P = ((0,1,0),(0,1,1))
left = [unit] + [P[j] for i,j in elts[1:]]
for a,b in product(range(5),repeat=2):
    assert compose(left[a],left[b]) == left[table[a][b]]
boundary1 = matrix([subtract(basis(left[2][t],2),basis(left[1][t],2))
                    for t in range(3)],2)
boundary2 = matrix([basis(t,3) for copy in range(2) for t in range(2)],3)
lift = matrix([basis(t,4)[:2]+[-x for x in basis(t,2)] for t in range(2)],4)
quotient1 = [[0,0,1]]
quotient2 = [[0,0,-1,0],[0,0,0,-1]]
interval = matrix([[-1,1]],2)
same(multiply(boundary1,boundary2),[[0]*4 for _ in range(2)])
same(multiply(boundary2,lift),[[0]*2 for _ in range(3)])
same(multiply(quotient2,lift),[[1,0],[0,1]])
same(multiply(quotient1,boundary2),[[0]*4])
same(multiply(aug,interval),[[0]])
assert rank(interval) == 1 and rank(lift) == 2
corner_aug = [[1,1,0,0],[0,0,1,1]]
same(multiply(corner_aug,lift),[[1,1],[-1,-1]])
tensor = parent['tensor_complex']
assert tensor == {'d2':boundary2,'d1':boundary1,'core_cycle_lift':lift,
 'quotient_degree2':quotient2,'quotient_degree1':quotient1,
 'interval_boundary':interval,'corner_projection_on_core_cycles':multiply(corner_aug,lift)}

maps = list(product(range(3),repeat=3))
centralizer = [f for f in maps if all(compose(f,p)==compose(p,f) for p in P)]
assert set(centralizer) == {unit,(0,0,0),(1,1,1)}
for f in centralizer:
    whole = permutation_matrix(f)
    core = permutation_matrix(f[:2])
    transient = [[int(f[2] == 2)]]
    same(multiply(whole,boundary2),multiply(boundary2,twice(core)))
    same(multiply(core,boundary1),multiply(boundary1,whole))
    same(multiply(twice(core),lift),multiply(lift,core))
    same(multiply(transient,quotient1),multiply(quotient1,whole))
    same(multiply(core,interval),multiply(interval,transient))
    same(multiply(aug,core),aug)
assert list(map(list,centralizer)) == parent['right_commuting_actors']
for n in (2,3):
    constants = [tuple([i]*3) for i in range(n)]
    central = [f for f in maps if all(compose(f,k)==compose(k,f) for k in constants)]
    key = 'two_constant_core_centralizer' if n == 2 else 'three_constant_core_centralizer'
    assert list(map(list,central)) == parent[key]
    assert set(central) == ({unit,*P} if n == 2 else {unit})

target = [[(b if a else b) if b else a for b in range(3)] for a in range(3)]
surjections = []
for images in product(range(3),repeat=4):
    f = (0,)+images
    if set(f) == {0,1,2} and all(f[table[a][b]] == target[f[a]][f[b]] for a,b in product(range(5),repeat=2)):
        surjections.append(list(f))
assert surjections == parent['all_P5_to_R3_surjections'] and len(surjections) == 2
budget = [[r,c,g] for r,c,g in product(range(1,9),repeat=3)
          if r>=2 and r*c*g<8 and c*g>2]
assert budget == [[2,1,3],[2,3,1]] == parent['exact_remaining_minimal_ideal_budgets']
binary_c3 = [f for f in product(range(2),repeat=2) if compose(compose(f,f),f)==(0,1)]
assert binary_c3 == [(0,1)]

dependencies = [ROOT/p for p in (
 'monoid/sections_mixed5.tex',
 'converse/scope18/star18_frontier.tex',
 'converse/scope19/six_center_binary_trivial_leaf.tex',
 'converse/scope18/trivial_extreme_corner_retract.tex',
 'converse/scope18/affine_act_gates.tex')]
findings = [
 'The first-U degree2 to U degree1 subcomplex is an actual equivariant acyclic pair. Its quotient is QU[2] plus the exact augmented interval; the cycle lift(v,-v) is equivariant.',
 'Derived M coinvariants preserve this direct-sum comparison. The interval augmentation gives the BM H2 factor; lifted core cycles lie in its kernel and augment onto the BP5 H2 factor. Hence the corner projections are jointly onto.',
 'The binary no-fixed-state act is transitive. A minimal right ideal of size at most two maps onto it and therefore identifies with it. Its action category is an actual retract of the regular contractible action category.',
 'The one-row case uses exact rational source orbits and a genuine wedge of bounded ordinary act cones. The remaining center budget is exactly(2,1,3) or(2,3,1); the local-C3 case has no fixed-point-free binary core.',
 'For the unique ternary right-band core, idempotence makes every band actor constant on the whole stalk. The full-core or one-retraction left images give actual trivial-corner or proper-cut reductions.',
 'With both left retractions present the leaf action space is connected. Rationally acyclic leaves use the connected-leaf-constant lemma; P5 uses the new joint H2 surjection. Both force zero corner restrictions and hence zero global squares.',
 'Every actual CP2 retraction invokes the already adopted <=18 exclusion with integral direct summands and primitive square. No hypothetical boundedness transfer through a nonretract is used.'
]
result = {'status':'PASS_HOSTILE_STAR86_PROOF_AND_INDEPENDENT_LITERAL_RECONSTRUCTION',
 'utc':datetime.now(timezone.utc).isoformat(),
 'model':'GPT-6 Astra Pro','effort_setting':'not exposed',
 'program':ref(Path(__file__)),'proof':ref(PROOF),'literal_companion':ref(LITERAL),
 'dependencies_re_read_or_previously_fully_reviewed':[ref(p) for p in dependencies],
 'associativity_equations':125,'matrix_scalar_equations':equations,
 'transformation_space':27,'P5_to_R3_surjections':surjections,'remaining_budget':budget,
 'full_hostile_proof_findings':findings,
 'scope':'Only the stated star profile(8,1,5;2,3) and its opposite. No whole19 scope or finite search completion is inferred.'}
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(ref(OUT)))
print(json.dumps({'status':result['status'],'matrix_scalar_equations':equations}),flush=True)
