#!/usr/bin/env python3
"""Independent source-binding and finite-input capacity audit; no producer import."""
from pathlib import Path
import hashlib,json,datetime,itertools
ROOT=Path(__file__).resolve().parents[2]
OWN=ROOT/'acyclic'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=['acyclic/code/four17_bisets_bounded.cpp','code/multiobject18_bisets.cpp','converse/scope17/check_four17.cpp','code/check_five18.cpp','code/linear17_elementary_prunes.hpp','code/linear17_cup_producer.hpp','converse/scope18/cup18_producer.hpp','code/derive_multiobject18_engine.py','outputs/multiobject18_engine_derivation.json']
j=json.load((ROOT/'outputs/multiobject18_engine_derivation.json').open())
for a,b in [('producer_parent','producer_parent_sha256'),('producer','producer_sha256'),('checker_parent','checker_parent_sha256'),('checker','checker_sha256')]:assert digest(ROOT/j[a])==j[b]
a=(ROOT/'converse/scope17/check_four17.cpp').read_text();b=(ROOT/'code/check_five18.cpp').read_text()
assert a.replace('n==17','n==18').replace('k=4','k=5').replace('check_four17','check_five18')==b
x=(ROOT/'code/linear17_cup_producer.hpp').read_text();y=(ROOT/'converse/scope18/cup18_producer.hpp').read_text()
assert x.replace('// Exact17-arrow specialization; sole algorithmic change is input-size guard.','// Through18-arrow specialization; sole algorithmic change is input-size guard.').replace('n<=17','n<=18')==y
ledger=Path('/workspace/library-files/FINMON_CP2_work/five18_scope/residual_profiles_v2.tsv')
rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()];assert len(rows)==966
maxima=[0]*5
for h in rows:
 assert len(h)==25 and sum(h)==18
 H=[h[5*i:5*i+5]for i in range(5)]
 assert all(H[i][i]>=1 for i in range(5))
 assert all(H[i][j]==0 for i in range(5)for j in range(i))
 assert all(not(H[i][j] and H[j][k])or H[i][k]for i,j,k in itertools.product(range(5),repeat=3))
 E=[[H[i][j]-(i==j)for j in range(5)]for i in range(5)]
 pairs=sum(E[i][j]*E[j][k]for i,j,k in itertools.product(range(5),repeat=3))
 triples=sum(E[i][j]*E[j][k]*E[k][l]for i,j,k,l in itertools.product(range(5),repeat=4))
 depth=[0]*5
 for j in range(5):depth[j]=max([depth[i]+1 for i in range(j)if H[i][j]]+[0])
 values=[pairs,triples,max(H[i][j]for i in range(5)for j in range(i+1,5)),max(depth),max(h)]
 maxima=[max(a,b)for a,b in zip(maxima,values)]
assert maxima==[57,269,5,3,6]
report={'status':'PASS_TARGETED_SOURCE_DIFF_AND_CAPACITY_AUDIT','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':{f:digest(ROOT/f)for f in files},'derivation_receipt_hashes_match_actual_files':True,'independent_checker_exact_guard_only_diff':True,'cup_header_exact_guard_only_diff':True,'five18_ledger':{'path':str(ledger),'sha256':digest(ledger),'profiles':len(rows),'max_normalized_pairs':maxima[0],'max_normalized_triples':maxima[1],'max_strict_stalk':maxima[2],'max_strict_height':maxima[3],'max_any_hom_including_corners':maxima[4]},'review':['Read every producer diff and the complete new producer, independent checker, and imported headers. All k-dependent profile indexing and loops are dynamic; no old four-object index remains.','The strict-height recursion is valid for the enforced topological object order. The semisimple cut is restricted to height<=3; zero_two_block_products is disabled for k=4/5 by its own first guard.','The action/cross-composition search, orbit weights, stabilizer construction and typed multiplication are unchanged. Cache cost and eviction affect only memoization; every caller retains a shared_ptr before the next cache call, and oversized lists are still returned and enumerated.','The upfront pair count equals the normalized pair basis size; the triple expression counts all normalized triples including corner arrows. Bounds match fixed128-bit pair rows and2048-bit cup rows. Table512, object arrays and arrow character labels safely accommodate n18/k5.','Independent literal checker changes exactly its n18/k5 guards and usage; all scalar cup and H3 verification remains separate from the producer.'],'corrected_preflight_expectation':'An initial audit-only assertion conflated the maximum of all hom sets6 with the maximum strict stalk. The literal independent scan gives strict-stalk maximum5; the source and ledger required no change. No PASS receipt was emitted by that failed audit attempt.','scope':'Source/proof and input capacity audit only. The root-owned exact four17 full-stream/footer/weight regression remains required before production adoption; no18 composition census is inferred.','audit_source_sha256':digest(Path(__file__))}
q=OWN/'outputs/multiobject18_derivative_independent_audit.json';q.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'receipt':str(q),'sha256':digest(q),'capacities':report['five18_ledger']},indent=2))
