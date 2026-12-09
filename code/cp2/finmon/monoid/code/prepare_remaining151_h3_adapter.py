#!/usr/bin/env python3
"""Guard-only H3 adapter successor, restricted to actual151/order11/S5."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/remaining_faithful_hull_square11')
old=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/code/check_faithful_h3_subset_v2.py')
new=ROOT/'monoid/code/check_remaining151_h3_subset.py'
def ref(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert ref(old)['sha256']=='f5a831a71dc11731211bd4021b3a1c7a99e8875549f8c8e14edc99e5b1228226'
edits=[
 ('assert m==11 and n==3 and s in (3,4,5)','assert m==11 and n==3 and s==5'),
 ("closed_ref=ref(args.closed_receipt); closed=json.loads(args.closed_receipt.read_text())",
  "closed_ref=ref(args.closed_receipt); closed=json.loads(args.closed_receipt.read_text())\n    assert closed['status']=='COMPLETE_EQUAL_ORDER151_UNPRUNED_S5_SQUARE_SCOPE'\n    assert closed['mode']=='actual' and closed['source_classes']==151 and closed['profiles']==[[11,3,5]]"),
 ("assert prod['scope_mode']==scope['scope_mode']=='faithful_three_by_two_hull_square_only_no_higher_homology_or_retract_prunes'",
  "assert prod['scope_mode']==scope['scope_mode']=='faithful_hull_square_only_no_higher_homology_or_retract_prunes'\n    assert prod['source_monoids']==151"),
 ('    sources={}\n    for raw in Path(inputs[\'sources\'][\'path\']).read_bytes().splitlines(keepends=True):',
  '    sources={}; shape_counts={}\n    for raw in Path(inputs[\'sources\'][\'path\']).read_bytes().splitlines(keepends=True):'),
 ('assert int(z[1])==m and int(z[2])==3 and int(z[3])==2',
  "shape=(int(z[2]),int(z[3])); assert int(z[1])==m and shape in ((4,2),(3,3))\n        shape_counts[shape]=shape_counts.get(shape,0)+1"),
 ('assert len(sources)==50 and set(sources)==set(range(50))',
  'assert len(sources)==151 and set(sources)==set(range(151))\n    assert shape_counts=={(4,2):140,(3,3):11}')]
s=old.read_text()
for a,b in edits:assert s.count(a)==1,a;s=s.replace(a,b)
assert not new.exists();new.write_text(s);ast.parse(s);back=s
for a,b in reversed(edits):assert back.count(b)==1;back=back.replace(b,a)
assert back==old.read_text()
root_review=ROOT/'outputs/faithful_h3_adapter_root_review.json';assert ref(root_review)['sha256']=='9bb330fd7af1c34e62561a956d5ec491b651d02662e7175ca65ec4d00517ad92'
result={'status':'PASS_EXACT_SIX_SCOPE_GUARD_EDITS_ACTUAL151_ADAPTER_UNEXECUTED','utc':datetime.now(timezone.utc).isoformat(),
 'program':ref(Path(__file__)),'parent':ref(old),'successor':ref(new),'exact_replacements':edits,
 'inherited_root_adapter_control_review':ref(root_review),'new_input_scope':ref(BASE/'inputs_verified.json'),
 'actual_isomorphism_proof':ref(ROOT/'monoid/sections_remaining_faithful_hulls11_v2.tex'),
 'algorithm_changes':'None: all file hashes, four observed-stage joins, full literal reconstruction, exact line partition, reason-only changes, independent positive-H3 checker and output fields remain identical.',
 'scope':'The successor only accepts a completedactual151/order11/S5 receipt with exact140four-by-two and11three-by-three source shapes. Proper14 and allsmaller-state profiles are rejected by its entry guards. Source prepared and parsed only; no adapter execution or new exclusion claimed.'}
p=BASE/'actual151_h3_adapter_derivation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)));print(json.dumps(ref(new)),flush=True)
