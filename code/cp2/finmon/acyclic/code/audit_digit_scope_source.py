#!/usr/bin/env python3
"""Full source review receipt; completion controls remain a separate dependency."""
from pathlib import Path
import ast
import datetime
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
WORK = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_digit_scope')
OUT = ROOT / 'acyclic/outputs/digit_scope_source_independent_review.json'
assert not OUT.exists()


def info(p):
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


def check(ref):
    got = info(Path(ref['path']))
    assert got['sha256'] == ref['sha256']
    if 'bytes' in ref:
        assert got['bytes'] == ref['bytes']


path = WORK / 'derivation.json'
d = json.loads(path.read_text())
assert d['status'] == 'PASS_EXACT_TWO_EDIT_BASE_DIGIT_ACCESSOR_DERIVATION'
assert len(d['replacements']) == 2
for field in ['parent', 'new_source', 'program']:
    check(d[field])
assert d['parent']['sha256'] == 'c9a5e747a88bf6c5af3642cb2be23fdf0f4567e9576eb5b61ecc9a69c22663de'
assert d['new_source']['sha256'] == '7c993f2db48c66f8ca0098259506644532de492fd6f7c59adbdd9a892b7fce8b'
text = Path(d['parent']['path']).read_text()
for replacement in d['replacements']:
    assert text.count(replacement['old']) == 1
    text = text.replace(replacement['old'], replacement['new'])
assert text.encode() == Path(d['new_source']['path']).read_bytes()
assert text.count(d['extracted_actual_declaration']) == 1
remainder = text.replace(d['extracted_actual_declaration'], '')
# Every remaining token use is an immediately indexed lookup; the full source
# read checks that all are double-indexed scalar expressions with no mutation.
assert all(remainder[m.end():].lstrip().startswith('[') for m in re.finditer(r'\bfn\b', remainder))
assert 'fn.resize' not in text
control = ROOT / 'monoid/code/control_digit_scope.py'
assert info(control)['sha256'] == '74557dd55a62ad17160df0489181f9cb60f002bcd1957f6b3f99e051bfd6f21d'
ast.parse(control.read_text())
failure_path = WORK / 'scope_digit_binary_build.exit.json'
failure = json.loads(failure_path.read_text())
assert failure['observed_exit_code'] == 1
for key in ['stdout', 'stderr']:
    check(failure[key])
assert 'Killed signal terminated program cc1plus' in Path(failure['stderr']['path']).read_text()
assert not (WORK / 'complete_verified.json').exists()

result = {
    'status': 'PASS_FULL_TWO_EDIT_DIGIT_ACCESSOR_AND_CONTROL_WRAPPER_SOURCE_REVIEW_CONTROLS_PENDING',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)), 'scope_source': d['new_source'], 'parent': d['parent'],
    'derivation': info(path), 'deriver': d['program'], 'control_source': info(control),
    'prior_full_parent_source_review': info(ROOT / 'acyclic/outputs/combined_small_corner_sources_independent_review.json'),
    'observed_failed_first_build': info(failure_path),
    'failure_stderr': failure['stderr'],
    'full_source_findings': [
        'Exact two-edit reconstruction changes only the encoded-map accessor declaration and removes the full precomputed digit-array initialization. Every other byte of the independent scope checker remains unchanged.',
        'All complete-source fn uses are read-only double indexing in scalar integer expressions. No stored reference, array copy, iterator, size query or mutation relies on the old vector element type.',
        'For every admitted nonnegative code f<S^S and 0<=x<S, the old value is floor(f/S^x) modS. For S8 the maximum code is2^24-1 and maximum shift is21, so the signed nonnegative right shift and mask7 return exactly the same digit without overflow.',
        'For S4 through7 the power table is fully initialized before use and exact integer division/remainder returns the same digit. Coordinates S through7 remain zero, matching the old value-initialized eight-byte arrays. Every composed coordinate is a previously decoded digit and is in range.',
        'The complete control wrapper binds the parent build and both closed S7 controls, extracts the actual new declaration, exhaustively compares all encoded functions and all eight coordinates for S4..8, requires two byte-identical observed builds, and then compares every saved scope field except timing and every stderr byte.',
        'The old full transformation allocation for S8 is134217728 bytes. Removing it changes neither enumeration order nor any mathematical gate, group action, orbit weight or boundary calculation.',
        'The initial compiler was killed and its observed exit is1. This review does not assert that the controls passed or that a usable binary exists; the preserved failed attempt is explicitly bound and a separate closed retry receipt is required.'
    ],
    'required_all_digit_comparisons': 8 * sum(s ** s for s in range(4, 9)),
    'scope': 'Source and exact derivation approval only. No production use or finite completion is inferred until the full controls close successfully and their source/build/stream bindings are independently joined.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT)}, indent=2))
