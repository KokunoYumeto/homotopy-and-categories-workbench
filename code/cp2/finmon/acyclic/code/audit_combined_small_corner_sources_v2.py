#!/usr/bin/env python3
"""Full source-review receipt and exact independent derivative reconstruction."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
DER=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_small_corners/engine_derivations.json')
OUT=ROOT/'acyclic/outputs/combined_small_corner_sources_independent_review.json'

def rec(p):
 p=Path(p);b=p.read_bytes()
 return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def match(r):assert rec(r['path'])==r,r

d=json.loads(DER.read_text());match(d['program']);match(d['unchanged_graph_flag_scope'])
for p in d['proofs']:match(p)
assert [len(x['replacements'])for x in d['source_derivations']]==[7,9]
for entry in d['source_derivations']:
 match(entry['parent']);match(entry['new_source'])
 a=Path(entry['parent']['path']).read_text()
 for edit in entry['replacements']:
  assert a.count(edit['old'])==1
  a=a.replace(edit['old'],edit['new'])
 assert a.encode()==Path(entry['new_source']['path']).read_bytes()
 for edit in reversed(entry['replacements']):
  assert a.count(edit['new'])==1
  a=a.replace(edit['new'],edit['old'])
 assert a.encode()==Path(entry['parent']['path']).read_bytes()
assert d['source_derivations'][0]['new_source']['sha256']=='cfb6d2f383ae68e4ca5c0eb0e374836d17419664b9c9be4900310f48de9117fd'
assert d['source_derivations'][1]['new_source']['sha256']=='c9a5e747a88bf6c5af3642cb2be23fdf0f4567e9576eb5b61ecc9a69c22663de'

# Verify the two new nil-corner predicates on every literal order-four table.
target=ROOT/'outputs/monoid_census/monoids_4_ordinary.tsv'
lines=target.read_text().splitlines();assert len(lines)==36
canonical=[[0,1,2,3],[1,1,2,1],[2,1,2,1],[3,1,2,1]]
import itertools
nil_indices=[]
for index,line in enumerate(lines[1:]):
 flat=list(map(int,line.split('\t')[0]));assert len(flat)==16
 T=[flat[4*i:4*i+4]for i in range(4)]
 direct=False
 for u in range(1,4):
  for v in range(1,4):
   if u==v:continue
   a=6-u-v
   direct|=(T[a][a]==u and all(T[a][i]==i and T[i][a]==u and all(T[i][j]==j for j in(u,v))for i in(u,v)))
 iso=False
 for perm in itertools.permutations((1,2,3)):
  p=(0,)+perm
  iso|=all(T[p[i]][p[j]]==p[canonical[i][j]]for i in range(4)for j in range(4))
 assert direct==iso
 if direct:
  nil_indices.append(index)
  assert sum(T[a][a]!=a for a in range(1,4))==1
assert nil_indices==[29]

# The expanded input guard remains within both literal linear-algebra capacities.
capacities=[]
for m in range(5,11):
 for n in(3,4):
  for s in range(4,9):
   if m+n+s not in(17,18) or(n==4 and not(s==4 or m==6)):continue
   a,b=m-1,n-1
   f2=a*a+b*b+s*(a+b)
   f3=a**3+b**3+s*(a*a+a*b+b*b)
   assert f2<=256 and f3<=2048
   capacities.append({'profile':[m,n,s],'normalized_pairs':f2,'normalized_triples':f3})
result={
 'status':'PASS_FULL_COMBINED_SMALL_CORNER_SOURCE_REVIEW_EXACT_SEVEN_NINE_EDITS_CONTROLS_SEPARATE',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(__file__),'derivation':rec(DER),
 'producer':d['source_derivations'][0]['new_source'],'checker':d['source_derivations'][1]['new_source'],
 'deriver':d['program'],'parents':[x['parent']for x in d['source_derivations']],
 'proofs':d['proofs'],'graph_flag_derivation':d['unchanged_graph_flag_scope'],
 'full_cup_header_read':rec(ROOT/'converse/scope18/cup18_producer.hpp'),
 'target_catalog':rec(target),'all35_nil_predicate_comparisons':'PASS','nil_target_index':29,
 'capacity_checks':capacities,'max_pairs':max(x['normalized_pairs']for x in capacities),
 'max_triples':max(x['normalized_triples']for x in capacities),
 'full_read_findings':[
  'Both complete new sources and the full exact deriver were read. Forward and inverse reconstruction leave every unrelated action search, canonicalization, orbit weight, literal check and stream operation unchanged.',
  'The producer scalar fixed-point equation e(me)=me is exactly Me=eMe; the checker independently compares the two literal sets. Both exclude only nonidentity idempotents.',
  'The producer centrality multiset comparison ax+xe=xa+ex is precisely (a-e)x=x(a-e). The checker independently accumulates signed basis coefficients. Their congruence predicates describe exactly the sole-pair quotient, including a equal to the identity.',
  'N3 whole-source graph omissions use the unchanged verified flags. For N4 with at most4states the same whole-source omission combines the five graph targets with the separately proved nil-target small-state theorem. M≤10 and total17/18 are enforced before these cuts.',
  'For the six-element involution sources, a²=1 forces the outside row action to be a permutation, and its character is projective over QC2. The exact row-independent band test and N≤4 satisfy every hypothesis of the existing sign theorem.',
  'The nil-target image restriction is applied only after literal nil-corner recognition and M≤11,S>4 guards. Propagated assignment and fixed-order assignment each reject only a permanently assigned idempotent F, equivalent in every completion to F=P0. It precedes raw counting and is invariant under state conjugacy, so the restricted orbit weights remain exact.',
  'Producer and checker use the same explicit gate priority but independently determine the new table predicates. The checker matches all required right/left streams, tests absence of records in omitted source/band scopes, and fails closed if any older row-sign omission unexpectedly remains.',
  'The independent checker retains its256-bit pair basis, and the cup producer its2048-bit triple basis. Every newly accepted input profile is within those capacities; no silent truncation is introduced.'
 ],
 'scope':'Source and proof-to-code review only. Exact closed control subsequences, reproducible builds, independent scope counts, full literal checks and reviewed production wrappers remain separate prerequisites for adopting any new completed budget.'}
with OUT.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(rec(OUT)))
