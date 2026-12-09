#!/usr/bin/env python3
"""Independent source/capacity binding for the reviewed star18 derivative.

No producer, runner, scope predicate, or certificate checker is imported.
This records the complete targeted source/proof review, not a complete census.
"""
from pathlib import Path
import datetime
import difflib
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
DISK = Path('/workspace/library-files/FINMON_CP2_work/star18')

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p):
    return json.loads(p.read_text())

derivation_path = ROOT/'converse/scope18/star18_engine_derivation.json'
d = load(derivation_path)
files = {}
for kind, new_name in [('producer', 'star18_bisets.cpp'), ('checker', 'check_star18.cpp')]:
    old = ROOT.parent/d[kind+'_parent']
    new = ROOT/'converse/scope18'/new_name
    assert digest(old) == d[kind+'_parent_sha256']
    assert digest(new) == d[kind+'_sha256']
    observed = ''.join(difflib.unified_diff(old.read_text().splitlines(True),
                                          new.read_text().splitlines(True),
                                          fromfile=d[kind+'_parent'],
                                          tofile='FINMON_CP2/converse/scope18/'+new_name))
    assert observed == d[kind+'_unified_diff']
    files[str(old)] = digest(old)
    files[str(new)] = digest(new)
old_checker = (ROOT/'converse/scope17/check_star17.cpp').read_text()
assert old_checker.replace('check_star17 CERTIFICATES', 'check_star18 CERTIFICATES').replace('n==17&&', 'n==18&&') == (ROOT/'converse/scope18/check_star18.cpp').read_text()

ledger_path = ROOT/'converse/scope18/star18_residual_profiles_v2.tsv'
assert digest(ledger_path) == 'a1a79ce5e51548ce80d18d5f70bf4f38a7a55c54f800c5f5afde5cbd4497c19f'
rows = [tuple(map(int,line.split())) for line in ledger_path.read_text().splitlines() if line.strip()]
assert len(rows) == len(set(rows)) == 61
maxima = {'pairs': 0, 'triples': 0, 'quadruples': 0, 'stalk': 0, 'corner': 0}
for h in rows:
    assert len(h) == 9 and sum(h) == 18
    assert h[3] == h[5] == h[6] == h[7] == 0
    assert h[1] > 0 and h[2] > 0
    assert all(1 <= h[4*i] <= 7 for i in range(3))
    E = [[h[3*i+j]-(i==j) for j in range(3)] for i in range(3)]
    P = E
    for degree, name in [(2,'pairs'),(3,'triples'),(4,'quadruples')]:
        P = [[sum(P[i][k]*E[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        maxima[name] = max(maxima[name], sum(map(sum,P)))
    maxima['stalk'] = max(maxima['stalk'], h[1],h[2])
    maxima['corner'] = max(maxima['corner'], h[0],h[4],h[8])
assert maxima['pairs'] == 100 and maxima['triples'] == 650 and maxima['stalk'] == 6
assert maxima['pairs'] <= 128 and maxima['triples'] <= 2048 and 18*18 <= 512

regression_path = DISK/'regression17_profile1_verified.json'
r = load(regression_path)
assert r['status'] == 'PASS_EXACT_OLD_NEW_STAR17_REGRESSION'
assert r['all_generator_fields_equal'] and r['full_ordered_uncompressed_stream_equal']
assert r['uncompressed_bytes'] == 592104
assert r['generator']['hom_orbit_candidates_written'] == r['previous_independent_checker']['records'] == 1486
assert r['generator']['square_zero'] == 1445 and r['generator']['third_positive'] == 41
assert r['new_producer_sha256'] == digest(ROOT/'converse/scope18/star18_bisets.cpp')
assert r['new_binary_sha256'] == digest(DISK/'star18_bisets')
for p in [derivation_path, ledger_path, regression_path, DISK/'star18_bisets',
          ROOT/'converse/scope18/star18_engine_scope.md',
          ROOT/'converse/scope18/cup18_producer.hpp',
          ROOT/'acyclic/outputs/star18_scope_v2_independent_audit.json']:
    files[str(p)] = digest(p)
out = {
    'status': 'PASS_TARGETED_STAR18_SOURCE_DERIVATION_AND_SCOPE_REVIEW',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'reviewer': 'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
    'scope': 'Complete actual producer/checker and exact diff read; full scope proof read. No complete18 census inferred.',
    'profiles': len(rows), 'independently_recomputed_capacities': maxima,
    'review_findings': [
        'Two independent bisets have no strict-strict composition; fixing actor labels gives one category for each pair.',
        'Action stabilizer-chain and both action installation orders are unchanged; product of state-orbit sizes recovers labelled tables.',
        'Every cached list is complete before cache policy runs. Oversized lists are returned uncached. SS owns its shared_ptr before UU can evict it; TransformSpace references remain heap-stable.',
        'Only memoization ownership changes. No branch, action, certificate, or table is omitted by the8MiB threshold. Overflow guards abort before publishing any wrapped count.',
        'The center-left and both-leaves-right projectivity cuts give the stated actual orbit models; all relevant corners remain at most7 for the bounded ordinary-act theorem.',
        'Each zero-block predicate is budget-independent: singleton join, semisimple relative height1, or edge cardinality at most5. H2(F2)=0 implies H2(Q)=0.',
        'Independent checker changes only its usage and exact18-arrow guard; it verifies every literal associativity equation, cocycle, primitive, and the claimed positive H3 test.'
    ],
    'exact17_regression': {'bytes': 592104, 'records': 1486, 'square_zero': 1445, 'positive_H3': 41},
    'file_sha256': files,
    'audit_source_sha256': digest(Path(__file__).resolve())
}
target = ROOT/'acyclic/outputs/star18_derivative_independent_audit.json'
assert not target.exists()
target.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'status':out['status'],'profiles':len(rows),'capacities':maxima,'receipt':str(target)}))
