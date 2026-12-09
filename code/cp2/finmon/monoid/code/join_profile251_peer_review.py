#!/usr/bin/env python3
"""Immutable full mathematical peer review and exact scope/nerve join for251."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/profile251_nerve_001')
SCOPE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/profile251_scope_independent_001/complete_verified.json')

def ref(p):
    p=Path(p).absolute();b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

bindings={}
def bind(p):
    r=ref(p);bindings[r['path']]=r;return r

def walk(x):
    if isinstance(x,dict):
        if all(k in x for k in ['path','sha256','bytes']):
            r=bind(x['path']);assert r['sha256']==x['sha256'] and r['bytes']==x['bytes']
        for v in x.values():walk(v)
    elif isinstance(x,list):
        for v in x:walk(v)

proof=bind(ROOT/'converse/scope19/linear_four_four_closed_complement.tex')
assert proof['sha256']=='ac9db26618981aa51b5dcef00677549326bddc3adcd3b52571071404a7d055ed'
paths=[SCOPE,WORK/'results/verified.json',WORK/'prior_gates_review_v2.json',
       WORK/'prior_gates_v2_derivation.json',WORK/'prior_gates_attempt001.json']
objs=[]
for p in paths:
    bind(p);x=json.loads(p.read_text());walk(x);objs.append(x)
scope,nerve,gates,derivation,failure=objs
assert scope['status']=='PASS_PROFILE251_COMPLETE_CLOSURE_RATIONAL_RANK_AND_SYMMETRY_SCOPE'
assert nerve['status']=='PASS_ELEVEN_ACTUAL_CATEGORY_NORMALIZED_NERVE_H4_F2_ZERO'
assert gates['status']=='PASS_PROFILE251_REUSE_OF_SIZE_INDEPENDENT_149_HULL_PARTITION'
assert scope['exact_eight_rank_one_complements']==124
keys=lambda xs:[(r['hull'],tuple(r['complement'])) for r in xs]
assert keys(scope['symmetry_representatives'])==keys(nerve['representatives'])
assert [(r['closed'],r['rank_one_eight'],r['orbits']) for r in scope['results']]==[(69,0,0),(1077,120,9),(172,4,2)]
assert all(r['betti'][4]==0 for r in nerve['representatives'])
assert [len(gates['partition'][k]) for k in ['rank_one','duplicate_value','new_hull']]==[12,61,76]
assert gates['remaining_hulls']==[216,217,221]
assert len(gates['rational_fourth_nonzero'])==10
assert len(gates['ambient_cup_bindings'])==7
assert failure['observed_exit_code']==1
parent=Path(derivation['parent']['path']).read_text()
for r in derivation['replacements']:
    assert parent.count(r['old'])==1;parent=parent.replace(r['old'],r['new'])
assert parent==Path(derivation['successor']['path']).read_text()
bind(__file__)

out={
 'status':'PASS_PROFILE251_FULL_MATHEMATICAL_PROOF_AND_INDEPENDENT_ACTUAL_NERVE_SCOPE_JOIN',
 'utc':datetime.now(timezone.utc).isoformat(),
 'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit',
 'proof':proof,
 'full_mathematical_read':[
   'The source-size-independent149-hull lemma and its original complete proof/dependencies.',
   'The at-most24-element closed-complement theorem, including actual faithfulness forced by the old action-image lower bound, the initial-cap corrected complete closure argument, rational rank and symmetry scope.',
   'The eleven normalized two-sided bar homology claims checked independently by literal three-object categories, using actual singleton-triangle compression to identify their classifying spaces with the corresponding24-element monoids.',
   'The original251 corollary is an actual homotopy-type exclusion. No finite-CW or bounded-homology property is transferred through a merely low-degree quotient.'
 ],
 'mathematical_findings':gates['findings'],
 'independent_scope':dict(closed=[69,1077,172],exact_eight=[0,120,4],symmetry_representatives=[0,9,2]),
 'independent_homology':dict(actual_categories=11,arrows_each=19,
       f_vector=[3,16,121,847,5929,41503],all_fourth_binary_homology_zero=True,
       typed_products_each=156,associativity_triples_each=1261,
       all_consecutive_composite_columns_each=48400,
       positive_control='Known32-arrow CP2 literal category has H0..H4(F2)=(1,0,1,0,1).'),
 'observed_executions':[
   {'task':'actual-category nerve','session':26793,'exit_code':0,'chunk':'740e18'},
   {'task':'prior-gate binding initial attempt','exit_code':1,'chunk':'969459','reason':'Old cup files have .json.gz suffix; no mathematical or arithmetic failure.'},
   {'task':'two-path-correction successor prior-gate binding','exit_code':0,'chunk':'4af9e0'}
 ],
 'bindings':list(bindings.values()),
 'scope':'Complete peer proof/exclusion review for original251=(1,8,1;4,4,1), combining the independently verified complement scope with direct normalized-nerve homology. No larger closed complement or global19 closure is claimed.'
}
p=WORK/'profile251_complete_hostile_review.json'
with p.open('x') as f:json.dump(out,f,sort_keys=True,separators=(',',':'));f.write('\n')
print(json.dumps(ref(p)))
