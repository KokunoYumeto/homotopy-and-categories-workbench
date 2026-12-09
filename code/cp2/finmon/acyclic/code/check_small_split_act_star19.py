#!/usr/bin/env python3
"""No-import literal and cardinality replay for the three split-act star cuts."""
from pathlib import Path
import datetime, hashlib, itertools, json

ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
HERE=ROOT/'converse/scope19'
OUT=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/small_split_act_star19_independent_001.json')

def info(p):
    p=Path(p); b=p.read_bytes()
    return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}

def verify(r):
    p=Path(r['path']); assert info(p)==r, p
    return p

proof=HERE/'small_split_act_stars.tex'
assert info(proof)['sha256']=='9cc7880394de615eba7a30381f19d71921c94d04ad1083051aaa03e967b606d0'
literal_path=HERE/'small_split_act_partitions_literal.json'
literal=json.loads(literal_path.read_text())
assert info(literal_path)['sha256']=='57cbaf599ce62cb0856525acf99a8180002a9eba8fb67e126375b10532af6ccf'
assert literal['proof']==info(proof)
for r in literal['dependencies']: verify(r)
cases=[]; natural=0
for c in range(2,5):
    maps=[v for v in itertools.product((0,1),repeat=c) if min(v)!=max(v)]
    for left in maps:
        for right in maps:
            # Independent BFS, retaining every vertex and repeated incidence.
            graph=[set() for _ in range(4)]
            for j in range(c):
                a,b=left[j],right[j]+2; graph[a].add(b);graph[b].add(a)
            seen=set(); components=[]
            for v in range(4):
                if v in seen: continue
                seen.add(v); queue=[v]
                for x in queue:
                    for y in graph[x]:
                        if y not in seen:seen.add(y);queue.append(y)
                components.append(sorted(queue))
            components.sort()
            same=(right==left or right==tuple(1-x for x in left))
            assert len(components)==(2 if same else 1)
            if same:
                bij=[right[left.index(x)] for x in (0,1)]
                for actor in itertools.product(range(c),repeat=c):
                    values=[{left[actor[j]] for j in range(c) if left[j]==x} for x in (0,1)]
                    if any(len(x)!=1 for x in values):continue
                    values_r=[{right[actor[j]] for j in range(c) if right[j]==x} for x in (0,1)]
                    assert all(len(x)==1 for x in values_r)
                    ls=[next(iter(x)) for x in values];rs=[next(iter(x)) for x in values_r]
                    for x in (0,1):assert bij[ls[x]]==rs[bij[x]];natural+=1
            cases.append({'columns':c,'binary_maps':[list(left),list(right)],'same_partition':same,'core_quotient_classes':components,'with_one_transient_quotient_size':len(components)+1})
assert cases==literal['binary_partition_pairs']
ternary=[]
for projection in itertools.product((0,1),repeat=3):
    if min(projection)==max(projection):continue
    for actor in itertools.product(range(3),repeat=3):
        values=[{projection[actor[j]] for j in range(3) if projection[j]==x}for x in (0,1)]
        if any(len(x)!=1 for x in values):continue
        induced=[next(iter(x))for x in values]
        for j in range(3):assert induced[projection[j]]==projection[actor[j]];natural+=1
        ternary.append({'binary_column_map':list(projection),'column_actor':list(actor),'binary_actor':induced})
assert ternary==literal['ternary_to_binary_actor_cases']
assert natural==literal['naturality_equations']==5782
budgets=[]
for m in range(1,14):
    for r in range(3,m):
        for c in range(2,m):
            for g in range(1,m):
                outside=m-r*c*g
                if outside<1:continue
                if g>1:assert (m,r,c,g,outside)==(13,3,2,2,1)
                if m<13:
                    assert g==1
                    if c>2:assert (r,c)==(3,3)
                budgets.append({'monoid_order':m,'rows':r,'columns':c,'group_order':g,'outside':outside})
assert budgets==literal['complete_minimal_ideal_budgets'] and len(budgets)==23

supp_path=HERE/'star19_small_split_act_supplement.json'
assert info(supp_path)['sha256']=='a9efcee32684b27b5915ccf7c560c430265ace88640bf32a8fc7972bb1be4464'
supp=json.loads(supp_path.read_text())
prior_path=verify(supp['previous_scope']);prior=json.loads(prior_path.read_text())
old=verify(supp['previous_ledger']);new=verify(supp['new_ledger'])
assert prior['new_ledger']==supp['previous_ledger']
assert supp['proof']==info(proof) and supp['literal_data']==info(literal_path)
lines=old.read_bytes().splitlines(keepends=True)
assert len(lines)==68
tests=[];proved=[];remaining=[];ids=[]
labels=['CP2:A-star-thirteen-two-binary-stalks','CP2:A-star-twelve-binary-ternary-stalks']
for i,(oid,line) in enumerate(zip(prior['remaining_original_indices'],lines)):
    h=[int(x) for x in line.split()];assert len(h)==9 and sum(h)==19
    assert all(h[z]==0 for z in (3,5,6,7)) and all(h[z]>0 for z in (0,1,2,4,8))
    witnesses=[]
    for swap in (False,True):
        j,k=(2,1) if swap else (1,2)
        p=[h[0],h[3*j+j],h[3*k+k],h[j],h[k]]
        a,b,c,s,t=p
        hits=[max(b,c)<=2 and max(s,t)<=2 and a<=13,
              (b,c,s)==(1,1,2) and a<=12 and t<=3]
        test={'previous_index':i,'original_index':oid,'leaf_swap':swap,'profile':p,'matches':dict(zip(labels,hits))}
        tests.append(test)
        for label,hit in zip(labels,hits):
            if hit:witnesses.append({'leaf_swap':swap,'profile':p,'proof':label})
    if witnesses:proved.append({'previous_index':i,'original_index':oid,'hom_matrix':h,'witnesses':witnesses})
    else:remaining.append(line);ids.append(oid)
assert tests==supp['tested_leaf_predicates'] and 2*len(tests)==supp['predicate_boolean_count']==272
assert proved==supp['proved_rows'] and [x['original_index']for x in proved]==[89,90,91]
assert ids==supp['remaining_original_indices'] and len(ids)==supp['remaining_profiles']==65
assert b''.join(remaining)==new.read_bytes()
assert supp['proved_profiles_total']==1548-65==1483
for field in ('unchanged_numerical_ledger','required_numerical_original_indices','required_numerical_local_indices','proof_redundant_numerical_original_indices'):
    assert supp[field]==prior[field]
verify(supp['unchanged_numerical_ledger'])
assert supp['remaining_large_corner_original_indices']==[85,86]
assert len(supp['required_numerical_original_indices'])==63
assert set(ids)==set(supp['required_numerical_original_indices'])|{85,86}
deps=literal['dependencies']+[info(ROOT/'converse/high_objects/local_lemmas.tex')]
result={'status':'PASS_FULL_SPLIT_ACT_STAR_PROOF_AND_INDEPENDENT_SCOPE',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':info(__file__),
 'proof':info(proof),'literal_data':info(literal_path),'supplement':info(supp_path),
 'previous_scope':info(prior_path),'original_ledger':info(old),'new_ledger':info(new),
 'full_read_dependencies':deps,'partition_pairs':len(cases),'naturality_equations':natural,'minimal_ideal_budgets':len(budgets),
 'predicate_booleans':272,'proved_rows':proved,'remaining_original_indices':ids,
 'required_numerical_original_indices':supp['required_numerical_original_indices'],
 'remaining_large_corner_original_indices':[85,86],
 'mathematical_review':[
 'All four statements and complete proofs were read. A binary fixed-point-free rectangular-band act is one core orbit; equal column partitions give an actual equivariant leaf fold, and distinct partitions give the connected all-vertex bipartite incidence graph.',
 'Identifying the trivial leaves gives the original star wedged with a circle. The general two-row product obstruction, two-outside boundedness theorem, and constant-action H2-surjection have no H1-vanishing hypothesis; the added circle does not invalidate their use.',
 'The group/order budgets force the stated rectangular bands. Binary representable arm deletion is an actual homotopy equivalence. Rational CP2 recognition is used only after an actual retraction or this actual deletion.',
 'For the binary/ternary case the core has two or three points. The full column orbit maps equivariantly to the binary arm; equal binary partitions merge into the ternary arm. Distinct partitions collapse exactly the four core states under the constant-action quotient, with the one transient separate, giving a binary quotient whose cup-zero property transfers by H2-surjectivity.'
 ],'scope':'Three mathematical star exclusions and their exact separate68-to65 partition. The63 numerical profiles and two large-corner profiles remain separate obligations; no finite completion is claimed.'}
assert not OUT.exists();OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(info(OUT)),flush=True)
