#!/usr/bin/env python3
"""Freeze current monoid progress without rebinding mutable ledger paths."""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
MON = ROOT / 'monoid'
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/checkpoint23')
OUT.mkdir(exist_ok=False)
now = datetime.now(timezone.utc).isoformat()

def ref(path):
    p = Path(path)
    data = p.read_bytes()
    return {'path': str(p), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

bindings = {
    'whole_ten_root': ('outputs/ten_three_six_complete_root_review.json', '8d4fe76309a8b8f8e4fa2ab2be85087de9f8918cfb3f8058b1441d33558abfd7'),
    'whole_ten_peer': ('acyclic/outputs/ten_three_six_complete_independent_review.json', '5fd75639e0cc1e0a5d104f3c2a3701c15ab69e3667dc141225a11e0a8700aee1'),
    'two_budget_snapshot': ('monoid/certificates/two_object19_2_complete_snapshot.json', '63afa039fdc9849ae8945fdaf65f0d77ee79ea21890f9c9264ca73f824f62247'),
    'hull_root': ('outputs/three_by_two_hulls11_root_review.json', '5d676be14ef56fea417628714e868ff46c6eb11dd07237f0ff6a541ba10b4f72'),
    'hull_peer': ('acyclic/outputs/three_by_two_faithful_hulls11_independent_review.json', '416280cc4a4b04e5941ceb7f73cf302acde577da90d96b96b280e8210d9d083b'),
    'fixed_state_peer': ('acyclic/outputs/faithful_hull_fixed_states_hostile_review.json', '269d4c79e3841294cf27f0e710194301e79659cbd6a6551536be496f08752756'),
}
checked = {}
for key, (path, digest) in bindings.items():
    checked[key] = ref(ROOT / path)
    assert checked[key]['sha256'] == digest, (key, checked[key])
inputs = ref(OUT.parent / 'faithful_hull_square11/inputs_verified.json')
assert inputs['sha256'] == '83f413b06f9d09ba0e0bba3c18bd1307675839a373c62519f35f7e35aec0bdfa'

events = [
    ('CP2:A-oriented-nineteen-ten-three-six', 'root and independent whole-budget closure', 'PASS: root actual0/a321ed and peer actual0/91a655. Both full source/proof and closed 55-source S6 plus 14 averaged-group joins agree; root8d4fe763...abfd7 and peer5fd75639...0aee1. Two of32 two-object19 budgets are closed; no global19 claim.'),
    ('CP2:A-three-by-two-faithful-hulls-through11', 'full proof and independent complete actor-hull census', 'PASS: root actual0/a33efd independently checks3214 subsets; peer actual0/38391a uses closure-adjoining DFS. Both obtain101 ordinary hulls,10615 products,110117 associative equations and all51 old hulls. Root5d676be1...b4f72,peer416280cc...d083b. This is an input cover, not a collage exclusion.'),
    ('CP2:A-hull-square-fixed-state', 'full all-field proof and literal small-act census review', 'PASS: actual bridge section and relative cup-zero argument; peer actual0/aea59f independently obtains0,1,1,2,5 no-fixed band-act forms on1..5states and2088 equations. Peer269d4c79...752756; root5d676be1...b4f72. No boundedness or higher homology premise.'),
    ('CP2:A-three-by-two-eleven-finite-square-cover-inputs', 'literal input preparation and positive-control extraction', 'PASS: closed input receipt83f413b0...bdfa binds101 tables, all-zero proof flags, complete states2..5 normal forms and all eight historical positive-H3/nonzero-square records. Producer preparation exited before context recovery; its wrapper exit is not re-invented. Fresh readback actual0/37e963 confirms closed receipt. New square-only engines and finite exclusion remain pending.'),
]
with (MON / 'CHECK_EVENTS.tsv').open('a') as f:
    for sid, kind, outcome in events:
        f.write('\t'.join([sid, now, 'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/monoid_audit', kind, outcome]) + '\n')

with (MON / 'results.csv').open(newline='') as f:
    reader = csv.DictReader(f); fields = reader.fieldnames; rows = list(reader)
for row in rows:
    if row['id'] == 'CP2:A-oriented-nineteen-ten-three-six':
        row['notes'] = 'Full root and independent whole-budget joins PASS; 157131 band classes and14 group classes covered. Root8d4fe763...abfd7; peer5fd75639...0aee1.'
    if row['id'] == 'CP2:A-oriented-nineteen-nine-three-seven':
        row['notes'] = 'Root and independent peer whole joins PASS. This is one of the two currently closed budgets among the initial32.'
existing = {r['id'] for r in rows}
new = [
    dict(id='CP2:A-three-by-two-faithful-hulls-through11', statement='Exactly101 faithful positive-H2 actor-image hulls with minimal3x2 band occur through order11', status='Proved', where_proved='monoid/sections_three_by_two_faithful_hulls11.tex', depends_on='Complete compatible actor hulls; two/three-value balanced-functional split; two independent enumerations', manuscript_pages_settled='', notes='Order counts1,5,16,29,50. Complete input cover only; no finite collage exclusion is claimed.'),
    dict(id='CP2:A-hull-square-fixed-state', statement='A source-fixed state gives all-field zero second products opposite R3; no-fixed3x2 band forms on1..5states number0,1,1,2,5', status='Proved', where_proved='monoid/sections_faithful_hull_fixed_states.tex', depends_on='Actual bridge section; relative products; full small-state permutation census', manuscript_pages_settled='', notes='Root and independent peer full proof/data checks PASS.'),
    dict(id='CP2:A-three-by-two-eleven-finite-square-cover', statement='Square-only finite verification for101 faithful hulls on every induced state size1..5', status='Open', where_proved='monoid/sections_three_by_two_faithful_hulls11.tex', depends_on='Integral band quotient; complete101-hull input; new unpruned square-only engines', manuscript_pages_settled='', notes='Inputs are complete. Engines/controls are in preparation. Positive targetH3 and CP2-only proper-retract pruning are prohibited; all eight known nonzero-square controls must remain visible.'),
]
for row in new:
    assert row['id'] not in existing
    rows.append(row)
with (MON / 'results.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)

snapshots = {}
for name in ('CHECK_EVENTS.tsv', 'results.csv'):
    p = OUT / name
    p.write_bytes((MON / name).read_bytes())
    snapshots[name] = ref(p)
status = {
    'status': 'FROZEN_PREPARATION_CHECKPOINT_NOT_A_GLOBAL_NINETEEN_CLOSURE',
    'utc': now, 'model': 'GPT-6 Astra Pro', 'effort': 'not exposed',
    'program': ref(__file__), 'global_bound': [19, 22],
    'two_object19_initial_budgets': 32, 'closed_budgets': [[9,3,7],[10,3,6]],
    'pending_budgets': 30, 'bindings': checked,
    'faithful_hull_square_inputs': inputs,
    'square_engine_state': 'Preparation only; no new finite production launched or exclusion claimed.',
    'square_engine_required_controls': 'All eight former positive-H3/nonzero-square records must produce reason4; no proper-retract or target-H3 omission; every induced state size1..5 covered.',
    'immutable_ledger_snapshots': snapshots,
}
p = OUT / 'status.json'
p.write_text(json.dumps(status, indent=2) + '\n')
logical = MON / 'certificates/checkpoint23_monoid_status.json'
assert not logical.exists()
logical.symlink_to(p)
print(json.dumps(ref(logical)))
