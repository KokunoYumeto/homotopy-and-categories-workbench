#!/usr/bin/env python3
"""Independent literal and one-row scope review; imports no producer code."""
from pathlib import Path
import datetime, hashlib, itertools, json

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
HERE = ROOT / 'converse/scope19'
OUT = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs/binary_adjacent_three_corners_independent_review.json')

def ref(p):
    p = Path(p); b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def bind(r):
    assert ref(r['path']) == r, r['path']
    return r

def canonical(T):
    n = len(T); words = []
    for tail in itertools.permutations(range(1,n)):
        q = (0,) + tail; inv = [q.index(i) for i in range(n)]
        words.append(tuple(inv[T[q[i]][q[j]]] for i in range(n) for j in range(n)))
    return min(words)

def mul(T, u, v):
    w = [0] * len(T)
    for i, a in enumerate(u):
        for j, b in enumerate(v): w[T[i][j]] += a*b
    return w

proof = HERE / 'binary_adjacent_three_corners.tex'
assert ref(proof)['sha256'] == 'a27508de34010991fba34d455249d8765bc65cd981b9a5afc4eb7358d27aa721'
litp = HERE / 'binary_adjacent_three_corners_literal.json'; lit = json.loads(litp.read_text())
assert lit['status'] == 'PASS_LITERAL_THREE_CORNER_BINARY_ATTACHMENT_DATA'
for x in [lit['program'],lit['proof'],lit['previous_failed_shortcut'],*lit['catalogs']]: bind(x)

# Fresh complete monoid tables through three, then ordinary-isomorphism comparison.
classes = {}; examined = 0
for n in (1,2,3):
    classes[n] = set()
    for vals in itertools.product(range(n), repeat=(n-1)**2):
        T = [[i if j==0 else j if i==0 else 0 for j in range(n)] for i in range(n)]
        for (i,j), v in zip(itertools.product(range(1,n),repeat=2), vals): T[i][j] = v
        examined += 1
        if all(T[T[a][b]][c] == T[a][T[b][c]] for a,b,c in itertools.product(range(n),repeat=3)):
            classes[n].add(canonical(T))
    assert len(classes[n]) == (1,2,7)[n-1]
    actual = [r for r in lit['catalog_rows'] if r['order']==n]
    assert len(actual) == len(classes[n])
    assert {canonical(r['table']) for r in actual} == classes[n]
    for r in actual:
        T = r['table']; e = r['idempotent']; assert T[e][e] == e
        ideals = [{T[T[i][x]][j] for i,j in itertools.product(range(n),repeat=2)} for x in range(n)]
        K = set.intersection(*ideals); assert sorted(K) == r['minimal_ideal'] and e in K
        left = {T[i][e] for i in range(n)}; right = {T[e][i] for i in range(n)}
        corner = {T[T[e][i]][e] for i in range(n)}
        assert sorted(left)==r['Me'] and sorted(right)==r['eM'] and sorted(corner)==r['eMe']
        group = all(any(T[x][y]==0==T[y][x] for y in range(n)) for x in range(n))
        assert r['source_case'] == ('group' if group else 'actual_extreme_reduction' if left==corner else 'L3')
        assert r['sink_case'] == ('group' if group else 'actual_extreme_reduction' if right==corner else 'R3')

# The two projective resolutions, literally on the asserted module sides.
module_eq = 0
for r in lit['resolutions']:
    T = r['table']; unit = [1,0,0]; a = [1,-1,0]; delta = [0,-1,1]
    assert mul(T,a,a)==a and r['degree1_idempotent']==a
    assert r['degree1_basis']==[a] and r['degree0_basis']==[[0,1,0],[0,0,1]]
    assert r['differential_image']==delta and r['ranks_d_aug']==[1,1]
    for i in range(3):
        ei = [int(j==i) for j in range(3)]
        act = lambda v: mul(T,ei,v) if r['side']=='left' else mul(T,v,ei)
        assert act(a)==([1,-1,0] if i==0 else [0,0,0])
        assert act(delta)==([0,-1,1] if i==0 else [0,0,0]); module_eq += 2
        for v in r['degree0_basis']:
            w=act(v); assert w[0]==0 and sum(w)==1; module_eq += 1
    assert sum(delta)==0 and delta[1]!=0
assert module_eq == lit['module_action_equations'] == 24

# Exhaust all 16 ordered actor pairs on two labelled states.
binary_tests=0
for row,res in zip(lit['binary_action_cases'],lit['resolutions']):
    T=res['table']; good=[]
    for p,q in itertools.product(itertools.product(range(2),repeat=2),repeat=2):
        F=[(0,1),p,q]; okay=True
        for i,j,x in itertools.product(range(3),range(3),range(2)):
            wanted=T[j][i] if row['side']=='right' else T[i][j]
            if F[i][F[j][x]] != F[wanted][x]: okay=False
        binary_tests+=1
        if okay: good.append([list(f) for f in F])
    assert good==row['all_binary_actions'] and len(good)==3

# Partitions obtained from all functions into four labels, canonically relabelled.
def normalize(word):
    labels={}; out=[]
    for v in word:
        if v not in labels: labels[v]=len(labels)
        out.append(labels[v])
    return tuple(out)
parts=sorted({normalize(w) for w in itertools.product(range(4),repeat=4)})
assert len(parts)==15
records=[]; compatible=zero=0
for u in parts:
    v=[0]*(max(u)+1)
    for i,coef in enumerate((1,-1,-1,1)): v[u[i]]+=coef
    s=u[0]==u[1] and u[2]==u[3]; t=u[0]==u[2] and u[1]==u[3]
    assert (all(x==0 for x in v)) == (s or t); zero += s or t
    left_rel=[(u[2*i+j],u[j]) for i,j in itertools.product(range(2),repeat=2)]
    right_rel=[(u[2*i+j],u[2*i]) for i,j in itertools.product(range(2),repeat=2)]
    ok=all(len({y for x,y in rel if x==k})==1 for rel in (left_rel,right_rel) for k in range(len(v)))
    if ok:
        P=dict(left_rel); Q=dict(right_rel); compatible+=1
        assert all(P[P[x]]==P[x] and Q[Q[x]]==Q[x] and P[Q[x]]==Q[P[x]] for x in P)
        assert all(sum(v[x] for x in P if P[x]==k)==0 and sum(v[x] for x in Q if Q[x]==k)==0 for k in P)
    records.append({'values_u00_u01_u10_u11':list(u),'rectangle_vector':v,'ignores_S':s,'ignores_T':t,'reset_maps_well_defined':ok})
assert records==lit['four_value_partitions'] and zero==3 and compatible==7

sp=HERE/'linear19_binary_adjacent_supplement.json'; sup=json.loads(sp.read_text())
for key in ('program','proof','literal_data','previous_scope','previous_ledger','capacity_partition','new_ledger','unchanged_numerical_ledger'): bind(sup[key])
old=json.loads(Path(sup['previous_scope']['path']).read_text())
raw=Path(sup['previous_ledger']['path']).read_bytes().splitlines(keepends=True)
assert len(raw)==len(old['remaining_original_indices'])==633
tests=[]; proved=[]; remain=[]; keepbytes=[]
for pos,(index,line) in enumerate(zip(old['remaining_original_indices'],raw)):
    h=list(map(int,line.split())); assert len(h)==9 and sum(h)==19 and h[3]==h[6]==h[7]==0
    witnesses=[]
    for opposite,order in ((False,(0,1,2)),(True,(2,1,0))):
        a,b,c=[h[4*i] for i in order]
        x,y,z=(h[1],h[5],h[2]) if not opposite else (h[5],h[1],h[2])
        p=[a,b,c,x,y,z]; hit=(b==1 and max(a,c)<=3 and (x,y)==(2,2))
        tests.append({'previous_index':pos,'original_index':index,'opposite':opposite,'profile':p,'matches':hit})
        if hit: witnesses.append({'opposite':opposite,'profile':p,'proof':'CP2:A-small-endpoints-binary-adjacent-nineteen'})
    if witnesses: proved.append({'previous_index':pos,'original_index':index,'hom_matrix':h,'witnesses':witnesses})
    else: remain.append(index); keepbytes.append(line)
assert tests==sup['tested_orientation_predicates'] and proved==sup['proved_rows']
assert [x['original_index'] for x in proved]==[379]
assert remain==sup['remaining_original_indices'] and len(remain)==632
assert b''.join(keepbytes)==Path(sup['new_ledger']['path']).read_bytes()
assert sup['canonical_full_linear_profiles']==4368 and sup['proved_profiles_total']==4368-632
cap=json.loads(Path(sup['capacity_partition']['path']).read_text())
cp=next(r for r in cap['parts'] if r['support']=='linear')
assert set(cp['capacity_original_indices'])-{379}=={137}
assert 379 not in cp['engine_original_indices'] and 379 not in cp['large_original_indices']
assert len(cp['engine_original_indices'])==sup['numerical_profiles']==617
assert sup['remaining_large_corner_original_indices']==cp['large_original_indices']

review={
 'status':'PASS_FULL_BINARY_ADJACENT_PROOF_LITERAL_AND_EXACT_SCOPE_REVIEW',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'reviewer':'GPT-6 Astra Pro; effort not exposed; acyclic_models',
 'source':ref(Path(__file__)), 'proof':ref(proof), 'literal_certificate':ref(litp),
 'supplement':ref(sp),'previous_scope':sup['previous_scope'],'original_ledger':sup['previous_ledger'],
 'new_ledger':sup['new_ledger'],'capacity_partition':sup['capacity_partition'],
 'unchanged_numerical_ledger':sup['unchanged_numerical_ledger'],
 'fresh_identity_table_candidates':examined,'ordinary_monoid_classes':[len(classes[n]) for n in (1,2,3)],
 'module_action_equations':module_eq,'binary_actor_pairs':binary_tests,'rectangle_partitions':15,
 'zero_rectangle_partitions':zero,'compatible_reset_partitions':compatible,
 'tested_orientation_predicates':1266,'proved_rows':proved,'remaining_original_indices':remain,
 'proved_profiles':1,'remaining_profiles':632,'live_engine_profiles_unchanged':617,
 'full_proof_review':[
  'The two explicit projective resolutions have the stated sides, exactness and natural biset comparison.',
  'Constant binary actions have H1=Q, not zero. The proof retains both such edge terms.',
  'The actual strict-object filtration has the sole degree-four term H2(F); its only possible differential is the displayed rectangle cycle in H2(K).',
  'No degree-three chain enters the projective complex for K; a zero H2(K) class is therefore exactly a zero rectangle vector in QU.',
  'When composition ignores S, H1(F) kills precisely the adjacent A summand in the degree-two edge quotient, naturally under inclusion. The H0(F) term has injective edge boundary.',
  'Both global second classes then restrict to zero on the chosen full two-object block and opposite corner, so the relative two-block product argument applies.',
  'The endpoint corollary uses actual strict-arrow reductions only for nongroup projective extreme corners; the complete small-corner catalog leaves the stated L3/R3 pair.'
 ],
 'scope':'Only the separate original379 proof row is removed. No numerical engine, live schedule or finite completion is changed or claimed.'
}
assert not OUT.exists(); OUT.write_text(json.dumps(review,indent=2)+'\n')
print(json.dumps({'receipt':ref(OUT),'proved_original_indices':[379],'remaining':632}),flush=True)
