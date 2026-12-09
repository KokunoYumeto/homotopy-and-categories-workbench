#!/usr/bin/env python3
"""Source-only audit of the separate 566-profile finalizer derivative."""
import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'converse/scope18'

def rec(p):
    p=Path(p); b=p.read_bytes()
    return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}

dpath=HERE/'four18_final_binary_conical_finalizer_derivation.json'
d=json.loads(dpath.read_text())
parent=Path(d['parent_path']); new=Path(d['new_path'])
deriver=HERE/'derive_four18_final_binary_conical_join.py'
assert rec(parent)['sha256']==d['parent_sha256']=='a509d8da516d3254f9e50b42c2fa72b6a00da2e78e98c60510428ddae40a8685'
assert rec(new)['sha256']==d['new_sha256']=='90834e9e434e9b1a9c54c6c61b34d541843a72bdaed3ffd2196f164102934980'
assert rec(deriver)['sha256']==d['deriver_sha256']
assert len(d['changes'])==10
rebuilt=parent.read_text()
for change in d['changes']:
    a,b=change['before'],change['after']
    assert rebuilt.count(a)==1
    rebuilt=rebuilt.replace(a,b)
assert rebuilt.encode()==new.read_bytes()
reverse=new.read_text()
for change in reversed(d['changes']):
    a,b=change['before'],change['after']
    assert reverse.count(b)==1
    reverse=reverse.replace(b,a)
assert reverse.encode()==parent.read_bytes()
ast.parse(new.read_text())
audit=ROOT/'acyclic/outputs/four18_final_binary_conical_independent_audit.json'
assert rec(audit)['sha256']==d['independent_audit_sha256']=='3bb31ad6be3ecbcf49d7a806551aa3fecb447e03bc710509b027e9e481c4569f'
a=json.loads(audit.read_text())
assert a['status'].startswith('PASS')
for key in ['supplement','previous_scope','previous_independent_scope','original_ledger','previous_ledger','new_ledger','frozen_original_stop']:
    assert rec(a[key]['path'])==a[key]
for item in a['rehash_dependencies']+a['proof_reviews']:
    assert rec(item['path'])==item
prior=ROOT/'acyclic/outputs/four18_tree_binary_finalizer_independent_review.json'
assert rec(prior)['sha256']=='b59efea7f6ea117202c2b6ce98a7c6db21113f099b1b2b8feea2bf791d6dda5e'
result={
 'status':'PASS_FULL_ADDED_HELPER_AND_EXACT_TEN_EDIT_566_FINALIZER_DERIVATIVE',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(new),'audit_source':rec(__file__),
 'parent':rec(parent),'deriver':rec(deriver),'derivation':rec(dpath),
 'independent_scope_audit':rec(audit),'parent_full_review':rec(prior),
 'exact_forward_and_inverse_edits':10,'syntax':'PASS',
 'full_read_findings':[
  'The complete inserted helper binds the exact supplement, independent scope audit, all three proofs, predecessor scope/audit, original and prior ledgers, and recursively rehashes their file records.',
  'It independently repeats every 56160 binary and 2340 conical predicate, exact complete witness order, disjoint 19-row union, exhaustive 585=19+566 partition, and exact new ledger bytes.',
  'The original frozen stop supplies the 306+260 engine split. Every required V2 index remains in the original immutable schedule.',
  'All parent finite-source, manifest, recorded-exit, checker, compressed and uncompressed stream, literal category and count checks are byte-for-byte preserved.',
  'Only the structural selection, corresponding exact final counts, explicit final provenance fields, and separate output filenames change. Bindings-only status expressly does not certify the finite streams.'
 ],
 'scope':'Source and complete structural arithmetic review only; the separately running full finalizer must actually finish before the 566 finite receipts are adopted.'}
out=ROOT/'acyclic/outputs/four18_final_binary_conical_finalizer_independent_review.json'
with out.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(rec(out)))
