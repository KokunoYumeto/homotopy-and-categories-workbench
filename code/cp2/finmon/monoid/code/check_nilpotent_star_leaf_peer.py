#!/usr/bin/env python3
"""Independent F-first nilpotent-action enumeration and hostile star review."""
from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import collections,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews');OUT.mkdir(exist_ok=True)
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
proof=ROOT/'converse/scope19/star_nilpotent_four_leaf.tex'
assert ref(proof)['sha256']=='27ad4c8450495804b0c554beeeb8ffa38f725fd7f97e82d88b55c6a402a08abd'
other_path=ROOT/'converse/scope19/nilpotent_star_leaf_complexes_literal.json'
assert ref(other_path)['sha256']=='a36bca7d0e71fe9c5dee402ccb9c1dd15fb8473b2794333207831e8c2db0d139'
other=json.loads(other_path.read_text());expected={(x['states'],tuple(tuple(f) for f in x['actors'])):x for x in other['actions']}
assert len(expected)==247
records=[];counts=collections.Counter();equations=0
for n in range(1,5):
 functions=list(product(range(n),repeat=n))
 def compose(a,b):return tuple(a[b[x]] for x in range(n))
 for f in functions:
  p0=compose(f,f)
  if compose(f,p0)!=p0:continue
  U=sorted(set(p0));outside=[x for x in range(n) if x not in U]
  assert all(p0[u]==f[u]==u for u in U)
  for values in product(U,repeat=len(outside)):
   p1=list(range(n))
   for x,y in zip(outside,values):p1[x]=y
   p1=tuple(p1)
   if compose(p1,f)!=p0:continue
   for a in (p0,p1):
    for b in (p0,p1):assert compose(a,b)==b;equations+=n
    assert compose(f,a)==a and compose(a,f)==p0;equations+=2*n
   assert compose(f,f)==p0;equations+=n
   H=[[int(f[x]==y) for y in outside] for x in outside]
   d1=[[int(p1[x]==u)-int(p0[x]==u) for u in U[1:]] for x in outside]
   for i in range(len(outside)):
    for j in range(len(outside)):assert sum(H[i][k]*H[k][j] for k in range(len(outside)))==0;equations+=1
    for j in range(len(U)-1):assert sum(H[i][k]*d1[k][j] for k in range(len(outside)))==0;equations+=1
   if len(U)==1:case='common_singleton_core'
   elif not any(any(v) for v in H):case='zero_H_direct_periodic_summands'
   else:
    assert n==4 and len(U)==len(outside)==2
    assert sum(any(v) for v in H)==1
    if any(any(v) for v in d1):case='rank_one_H_acyclic_edge'
    else:assert p1==p0;case='rank_one_H_actual_core_retract'
   commuting=0
   for g in functions:
    if not all(compose(g,a)==compose(a,g) for a in (p0,p1,f)):continue
    commuting+=1;assert all(g[u] in U for u in U)
    if case=='rank_one_H_actual_core_retract':assert compose(g,p0)==compose(p0,g)
   key=(n,(p0,p1,f));old=expected.pop(key)
   assert old['fixed_core']==U and old['outside']==outside and old['H_columns']==H and old['d1_columns']==d1
   assert old['case']==case and old['commuting_state_maps']==commuting
   counts[n,case]+=1;records.append({'states':n,'F':list(f),'P0':list(p0),'P1':list(p1),'core':U,'case':case,'commuting_maps':commuting})
assert not expected and len(records)==247
assert counts[4,'rank_one_H_acyclic_edge']==counts[4,'rank_one_H_actual_core_retract']==24
deps=[ROOT/'monoid/sections_nilpotent_four_small_states.tex',ROOT/'acyclic/notes/nilpotent_four_idempotent_action_v2.tex',
 ROOT/'converse/scope18/star18_frontier.tex',ROOT/'converse/scope18/affine_act_gates.tex']
result={'status':'PASS_FULL_NILPOTENT_STAR_PROOF_AND_INDEPENDENT247_ACTIONS',
 'utc':datetime.now(timezone.utc).isoformat(),'identity':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit',
 'program':ref(Path(__file__)),'proof':ref(proof),'full_read_dependencies':[ref(p) for p in deps],'peer_literal_input':ref(other_path),
 'method':'Enumerate F first; setP0=F² and requireF³=F²; enumerate all retractionsP1 onto imP0 satisfyingP1F=P0. This imports no peer enumeration code.',
 'literal_actions':247,'equations':equations,'case_counts':[{'states':n,'case':c,'actions':v} for (n,c),v in sorted(counts.items())],
 'independently_reconstructed_actions':records,
 'hostile_proof_findings':[
  'Collapsing rationally acyclicBN is a rational homology/ring equivalence. Identifying the two leaf points adds one circle naturally and preserves all products in degreesatleast2.',
  'After leaf merging the actual reduced augmented right-R complex hasK0=ker(QS plusQU toQ), Kj=D, d1=(0,P1-P0), and allhigherdifferentialsH. No formal graph model is substituted.',
  'ForHzero the infinitely many actual direct summandsD[j] force all derived coinvariants ofD acyclic under boundedness. The actualcore inclusion is then a rational ring equivalence; boundedness transfers to the ordinaryS-disjoint-U actcone.',
  'ForrankHone the exact kernel quotient on the isolated full edge is the two-term one-dimensional complexD/imH toker(QUtoQ). Nonzero differential makes thatactualedge rationallyacyclic, so collapsing it in the star gives a suspension and cupzero.',
  'The remaining rankone branch hasP1=P0 asfunctions and an actual equivariant core retraction on thewholecut. Its suspension quotient and splitrationalH2/H4 preserve the hypotheticalCP2 ring; this is an actualretract, not an assumed persistence of periodic homology.',
  'The bounded-eleven ordinary-act theorem applies to arbitrary nonemptystatecount and requires only boundedrationalhomology, which the actual comparisons supply. No degreeone claim after leaf identification is needed.'
 ],'scope':'Full mathematical peer review of the stated star theorem and independent exact small-leaf action classification. No unperformed star finite scope is inferred.'}
p=OUT/'nilpotent_star_leaf_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
