#!/usr/bin/env python3
"""Independent exact-derivation, catalog, control-stream and binding audit."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import gzip
import hashlib
import itertools
import json

parser = argparse.ArgumentParser()
parser.add_argument('--include-nine', action='store_true')
args = parser.parse_args()
assert args.include_nine, "This derivative audits the closed forced-nine join."
ROOT = Path(__file__).resolve().parents[2]
RUNS = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
WORK = RUNS / 'nilpotent_four_corner'
OUT = ROOT / 'acyclic/outputs'


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def rec(path):
    p = Path(path)
    return {'path': str(p), 'sha256': sha(p), 'bytes': p.stat().st_size}


def read(path):
    return json.loads(Path(path).read_text())


bound = {}


def bind(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            p = Path(value['path'])
            item = rec(p)
            assert item['sha256'] == value['sha256'], str(p)
            assert 'bytes' not in value or item['bytes'] == value['bytes'], str(p)
            bound[str(p)] = item
        for child in value.values():
            bind(child)
    elif isinstance(value, list):
        for child in value:
            bind(child)


derivation_path = WORK / 'engine_derivation.json'
derivation = read(derivation_path)
assert derivation['status'] == 'PASS_EXACT_THREE_EDIT_FOUR_CORNER_GATE_DERIVATIONS'
assert len(derivation['source_derivations']) == 2
bind(derivation)
for item in derivation['source_derivations']:
    text = Path(item['parent']['path']).read_text()
    assert len(item['replacements']) == 3
    for replacement in item['replacements']:
        assert text.count(replacement['old']) == 1
        text = text.replace(replacement['old'], replacement['new'])
    assert text.encode() == Path(item['new_source']['path']).read_bytes()

catalog = ROOT / 'outputs/monoid_census/monoids_4_ordinary.tsv'
tables = [[int(c) for c in line[:16]] for line in catalog.read_text().splitlines()[1:]]
assert len(tables) == 35
nil_table = [0,1,2,3,1,1,2,1,2,1,2,1,3,1,2,1]
catalog_rows = []
for index, table in enumerate(tables):
    assert len(table) == 16 and all(0 <= x < 4 for x in table)
    at = lambda a, b: table[4*a+b]
    assert all(at(0, a) == at(a, 0) == a for a in range(4))
    assert all(at(at(a,b),c) == at(a,at(b,c)) for a,b,c in itertools.product(range(4), repeat=3))
    ideal = set(range(4))
    for x in range(4):
        ideal &= {at(at(a,x),b) for a,b in itertools.product(range(4), repeat=2)}
    rows = {tuple(sorted({at(x,a) for a in range(4)})) for x in ideal}
    columns = {tuple(sorted({at(a,x) for a in range(4)})) for x in ideal}
    structural = []
    literal = []
    for e, f, a in itertools.permutations(range(1,4)):
        if (at(a,a) == e and all(at(a,u) == u and at(u,a) == e for u in [e,f])
                and all(at(u,v) == v for u,v in itertools.product([e,f], repeat=2))):
            structural.append([e,f,a])
    for q in itertools.permutations(range(1,4)):
        p = (0,) + q
        if all(at(p[a],p[b]) == p[nil_table[4*a+b]] for a,b in itertools.product(range(4), repeat=2)):
            literal.append(list(p))
    assert bool(structural) == bool(literal)
    catalog_rows.append({'index': index, 'minimal_shape': [len(rows),len(columns),len(ideal)//len(rows)//len(columns)],
                         'nonprojective_target': len(columns)>1,
                         'nilpotent_structural_witnesses': structural, 'nilpotent_literal_isomorphisms': literal})
nonprojective = [x for x in catalog_rows if x['nonprojective_target']]
exceptional = [x['index'] for x in nonprojective if x['nilpotent_literal_isomorphisms']]
assert len(nonprojective) == 6 and exceptional == [29]

control_path = WORK / 'p5_n4_s8_nilpotent.complete_verified.json'
control = read(control_path)
assert control['status'] == 'PASS_COMPLETE_P5_NILPOTENT_EIGHT_STATE_CONTROL'
bind(control)
assert control['derivation'] == rec(derivation_path)
assert len(control['builds']) == 4
for build in control['builds']:
    assert build['execution']['observed_exit_code'] == 0
assert control['builds'][0]['binary']['sha256'] == control['builds'][1]['binary']['sha256']
assert control['builds'][2]['binary']['sha256'] == control['builds'][3]['binary']['sha256']

old_prefix = RUNS / 'p5_nine_control_s8'
new_prefix = WORK / 'p5_n4_s8_nilpotent'
old_scope = [json.loads(line) for line in Path(str(old_prefix)+'.scope.jsonl').read_text().splitlines()]
new_scope = [json.loads(line) for line in Path(str(new_prefix)+'.scope.jsonl').read_text().splitlines()]
assert new_scope == [r for r in old_scope if r['monoid_index'] == 29]
assert len(new_scope) == 24
assert all(r['raw_actions'] == r['orbit_weight_sum'] for r in new_scope)

counts = {'actions': 0, 'certificates': 0}
hashes = {key: hashlib.sha256() for key in counts}
with gzip.open(str(old_prefix)+'.actions.tsv.gz','rb') as old_actions, \
     gzip.open(str(old_prefix)+'.certificates.tsv.gz','rb') as old_certificates, \
     gzip.open(str(new_prefix)+'.actions.tsv.gz','rb') as new_actions, \
     gzip.open(str(new_prefix)+'.certificates.tsv.gz','rb') as new_certificates:
    assert old_actions.readline() == new_actions.readline() == b'right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n'
    assert old_certificates.readline() == new_certificates.readline() == b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
    for line in old_actions:
        fields = line.rstrip(b'\n').split(b'\t')
        assert len(fields) == 8
        retained = int(fields[4]) >= 2
        certificate = old_certificates.readline() if retained else None
        assert not retained or certificate
        if int(fields[1]) != 29:
            continue
        assert new_actions.readline() == line
        counts['actions'] += 1
        hashes['actions'].update(line)
        if retained:
            assert new_certificates.readline() == certificate
            counts['certificates'] += 1
            hashes['certificates'].update(certificate)
    assert old_certificates.read() == new_actions.read() == new_certificates.read() == b''
assert counts == {'actions':17560, 'certificates':7213}
assert counts == control['exact_regression']['counts']
assert {key:h.hexdigest() for key,h in hashes.items()} == control['exact_regression']['ordered_uncompressed_sha256']


def join_complete(data, states):
    bind(data)
    p = data['producer']
    c = data['independent_checks']
    scope, literal, link = (c[key]['result'] for key in ['scope','literal','stream_join'])
    assert p['status'] == 'COMPLETE' and p['profile'] == [5,4,states]
    assert data['producer_execution']['observed_exit_code'] == 0
    assert read(data['producer_execution']['stdout']['path']) == p
    for name, check in c.items():
        assert check['execution']['observed_exit_code'] == 0 and check['result']['status'] == 'PASS'
        if name != 'stream_join':
            assert read(check['execution']['stdout']['path']) == check['result']
    for key in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:
        assert p[key] == scope[key]
    assert p['retained'] == literal['records'] == link['retained_literal_categories_matched']
    assert p['state_orbits'] == link['action_orbits_read']
    assert p['square_zero'] == scope['retained_zero_square'] == literal['square_zero']
    assert p['positive_H3'] == scope['retained_positive_H3'] == literal['positive_H3']
    assert p['unexcluded'] == literal['unexcluded_records'] == 0
    required = {8:24,9:54}[states]
    assert scope['enumerated_scopes'] == required
    assert p['analytic_scope_gates']['four_corner_graph_chains'] == 5*required
    assert p['all_target_monoids'] == 35 and p['nonprojective_targets'] == 6
    return {'states':states, 'finite_scopes':required, 'raw_actions':p['raw_actions'],
            'state_orbits':p['state_orbits'], 'literal_certificates':p['retained'],
            'square_zero':p['square_zero'], 'positive_H3':p['positive_H3']}


joins = [join_complete(control, 8)]
nine_path = WORK / 'p5_n4_s9_nilpotent.forced_complete_verified.json'
if args.include_nine:
    nine = read(nine_path)
    assert nine['status'] == 'PASS_COMPLETE_JOINTLY_ORIENTED_P5_NINE_STATE_WITH_GRAPH_CHAIN_GATE'
    joins.append(join_complete(nine, 9))

receipt = {
    'status':'PASS_FULL_P5_NILPOTENT_ENGINE_CONTROL_AND_RUNNER_REVIEW' + ('_AND_CLOSED_NINE_JOIN' if args.include_nine else ''),
    'utc':datetime.now(timezone.utc).isoformat(),
    'source':rec(ROOT/'monoid/code/run_p5_nine_nilpotent.py'),
    'review_checker_source':rec(Path(__file__)),
    'derivation':rec(derivation_path),
    'control':rec(control_path),
    'nine_complete':rec(nine_path) if args.include_nine else None,
    'full_read_findings':[
        'Both complete engines and all three edits per engine were read. The new predicate is after every old analytic gate and changes no endomorphism/action/orbit enumeration.',
        'The producer tests all nine products among e0,e1,a; the checker independently tests all identity-fixing isomorphisms to the explicit nilpotent table. They agree on all35 catalog entries and leave exactly index29 among the six nonprojective corners.',
        'The four-corner graph-chain theorem applies to every other target because the opposite source is P5 of order5, and any hypothetical CP2 model has bounded rational homology. Target columns-one cases use actual exact orbits and the order-seven act theorem.',
        'The producer uses forward closure for centralizers and propagated target multiplication; the scope checker uses core-orbit maps and fixed-order target action assignment, then checks every orbit and exact weight sum.',
        'The source action, target left action, and literal multiplication have the correct right/left order. The independent normalized H1/H2 rank formulas and capacities are correct at S8/S9.',
        'The full runner was read. It binds original inputs and normal forms, exact derivative bytes, proof reviews, two byte-identical fresh builds per engine, observed exits, and separate scope/literal/exact-stream checks.',
        'The full S8 old nilpotent subsequence and all24 scope rows were independently compared byte-for-byte; all old gate counters remain unchanged.',
        'A potential survivor aborts the zero-survivor completion path while preserving files. No stopped original S9 scope is used as a premise; jointly oriented scope remains explicitly distinguished from an unrestricted isolated profile.'
    ],
    'catalog':rec(catalog), 'all35_catalog_tests':catalog_rows,
    'exact_eight_regression':{'scope_rows':24,'counts':counts,'ordered_uncompressed_sha256':{k:h.hexdigest() for k,h in hashes.items()}},
    'complete_joins':joins,
    'bound_files':list(bound.values()),
    'scope':'Source/control/runner review and exact closed receipt joins only. The 18-arrow joint orientation still needs its independent full profile join; no active incomplete stream is adopted.'
}
name = 'p5_nilpotent_engines_independent_review_forced_nine.json'
target = OUT/name
with target.open('x') as stream:
    stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'receipt':rec(target),'complete_joins':joins,'bound_files':len(bound)}))
