#!/usr/bin/env python3
"""Independent narrow review of the star receipt projection correction.

This imports no census, runner, scope or finalizer module. It reconstructs the
three literal edits and checks every adopted original receipt's five entries
against its literal nine-entry matrix and the frozen source ledger.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
PEER = ROOT / 'converse/scope18'
WORK = Path('/workspace/library-files/FINMON_CP2_work/star18')

def record(path):
    data = path.read_bytes()
    return dict(path=str(path), sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))

parent = PEER/'check_star18_binary_center_join.py'
target = PEER/'check_star18_binary_center_join_v2.py'
assert record(parent)['sha256'] == 'a647aa81cd15f24041ab6551e8ee4be9ee07c790ac359123264c77f98dadec72'
assert record(target)['sha256'] == '8dd0c61ffe33208835f5ead4b439dda3ea88f913180be84645a9fc9f96c1c7e5'
edits = [
    ("    assert r['profile'] == [row[0], row[4], row[8], row[1], row[5], row[2]]",
     "    expected_profile = ([row[0], row[4], row[8], row[1], row[5], row[2]]\n                        if kind == 'linear' else [row[0], row[4], row[8], row[1], row[2]])\n    assert r['profile'] == expected_profile"),
    ("destination = WORK/'star18/star18_binary_center_complete_independent_join.json'",
     "destination = WORK/'star18/star18_binary_center_complete_independent_join_v2.json'"),
    ("(HERE/'star18_binary_center_complete_independent.json').open('x')",
     "(HERE/'star18_binary_center_complete_independent_v2.json').open('x')"),
]
rebuilt = parent.read_text()
for before, after in edits:
    assert rebuilt.count(before) == 1
    rebuilt = rebuilt.replace(before, after)
assert rebuilt.encode() == target.read_bytes()
derivation = json.loads((PEER/'star18_binary_center_finalizer_v2_derivation.json').read_text())
assert derivation['exact_replacements'] == [dict(before=a, after=b) for a,b in edits]
for field, path in [('parent',parent), ('corrected',target), ('deriver',PEER/'derive_star18_binary_center_join_v2.py'), ('original_star_runner',PEER/'run_star18.py')]:
    assert derivation[field] == record(path)

runner = (PEER/'run_star18.py').read_text()
assert "profiles = [(h[0],h[4],h[8],h[1],h[2]) for h in rows]" in runner
assert "'status':'CHECKED_COMPLETE', 'index':index, 'profile':profiles[index]" in runner
ledger = PEER/'star18_residual_profiles_v2.tsv'
selected = PEER/'star18_residual_profiles_five_center_four.tsv'
assert record(ledger)['sha256'] == 'a1a79ce5e51548ce80d18d5f70bf4f38a7a55c54f800c5f5afde5cbd4497c19f'
assert record(selected)['sha256'] == 'ca0843f84048f05be2b29afbe1b3eff4a550b6bcdda50bad8165c2077b444b73'
rows = [tuple(map(int, line.split())) for line in ledger.read_text().splitlines()]
selected_rows = [tuple(map(int,line.split())) for line in selected.read_text().splitlines()]
assert len(rows) == len(set(rows)) == 61
assert len(selected_rows) == len(set(selected_rows)) == 40
indices = [rows.index(row) for row in selected_rows]
assert 52 in indices and 53 in indices
indices = [i for i in indices if i not in (52,53)]
assert len(indices) == 38
checked = []
for i in indices:
    path = WORK/f'profile_{i:04d}.complete.json'
    receipt = json.loads(path.read_text())
    h = rows[i]
    assert len(h) == 9 and sum(h) == 18
    assert all(h[j] == 0 for j in (3,5,6,7))
    expected = [h[0],h[4],h[8],h[1],h[2]]
    assert receipt['status'] == 'CHECKED_COMPLETE' and receipt['index'] == i
    assert tuple(receipt['profile_matrix']) == h
    assert receipt['profile'] == expected and len(receipt['profile']) == 5
    assert receipt['profile_input_sha256'] == record(ledger)['sha256']
    checked.append(dict(index=i, matrix=h, expected_profile=expected, receipt=record(path)))

result = dict(status='PASS_EXACT_THREE_EDIT_CORRECTION_AND_ALL38_ORIGINAL_STAR_RECEIPT_PROJECTIONS',
              utc=datetime.now(timezone.utc).isoformat(),
              reviewer='GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
              source=record(target), parent=record(parent), checker=record(Path(__file__)),
              deriver=record(PEER/'derive_star18_binary_center_join_v2.py'),
              derivation=record(PEER/'star18_binary_center_finalizer_v2_derivation.json'),
              original_runner=record(PEER/'run_star18.py'),
              parent_source_review=record(ROOT/'acyclic/outputs/star18_binary_center_finalizer_independent_review.json'),
              original_ledger=record(ledger), selected_ledger=record(selected),
              original_receipts=checked,
              scope='The only executable validation change uses the original star runner five-entry projection for star receipts and retains the six-entry projection for linear receipts. Both output names are separately versioned. Every other byte of the previously reviewed finalizer is preserved. All38 adopted original receipt projections pass; this narrow audit does not substitute for the separate complete stream/source/proof join. Prior failed attempt and sources remain unchanged.')
out = ROOT/'acyclic/outputs/star18_binary_center_finalizer_v2_independent_review.json'
with out.open('x') as stream:
    stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(status=result['status'], original_receipts=len(checked), receipt=record(out))))
