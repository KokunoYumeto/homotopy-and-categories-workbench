#!/usr/bin/env python3
"""Source-bound hostile review, with an independent complete T2-image check."""
from pathlib import Path
from itertools import product
from fractions import Fraction
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews/linear_trivial_middle_action_verified.json')
PROOF = ROOT / 'converse/scope19/linear_trivial_middle_action.tex'
assert not OUT.exists(), 'Preserve immutable previous review'

def ref(p):
    b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

assert ref(PROOF)['sha256'] == '70dfc958ae4bb440935f846fb032d3773d00d0d6ddc65d91c6e535b660d6aba7'
maps = list(product(range(2), repeat=2))
identity = (0, 1)
swap = (1, 0)
constants = {(0, 0), (1, 1)}

def comp(a, b):
    return tuple(a[b[x]] for x in range(2))

rows = []
equations = 0
for mask in range(1 << len(maps)):
    image = {f for i, f in enumerate(maps) if mask & (1 << i)}
    if identity not in image:
        continue
    if any(comp(a, b) not in image for a in image for b in image):
        continue
    fixed = [x for x in range(2) if all(f[x] == x for f in image)]
    centralizer = [f for f in maps if all(comp(f, g) == comp(g, f) for g in image)]
    equations += len(maps) * len(image) * 2
    if fixed:
        branch = 'common_right_fixed_state'
        assert image in ({identity}, {identity, (0, 0)}, {identity, (1, 1)})
    elif constants <= image:
        branch = 'both_constants_left_action_trivial'
        assert centralizer == [identity]
    else:
        branch = 'permutation_image_rational_section'
        assert image == {identity, swap}
        assert set(centralizer) == {identity, swap}
        q = [Fraction(1, 2), Fraction(1, 2)]
        for f in image | set(centralizer):
            push = [sum(q[x] for x in range(2) if f[x] == y) for y in range(2)]
            assert push == q
            equations += 2
        assert sum(q) == 1
        equations += 1
    rows.append({'image': [list(f) for f in sorted(image)],
                 'fixed_states': fixed,
                 'centralizer': [list(f) for f in centralizer],
                 'branch': branch})
assert len(rows) == 6
counts = {name: sum(r['branch'] == name for r in rows) for name in
          ['common_right_fixed_state', 'both_constants_left_action_trivial',
           'permutation_image_rational_section']}
assert list(counts.values()) == [3, 2, 1]

findings = [
    'The quotient is an actual category functor: right-B triviality on Y gives mu(y,bx)=mu(y,x); the A action and long compositions descend to B\\X.',
    'In the strict-object bar, the relative comparison has precisely V+, U+[1], (T tensor V+)[1], (T tensor U+)[2]. The source-corner and long-edge faces factor through U0, and the last-corner face kills V+.',
    'Naturality of the two-direction Eilenberg-Zilber maps respects these faces. The remaining square is the tensor of Cone(U+ to V+) and Cone(T to Q), with the ordinary total-complex Koszul signs.',
    'H0(U+)=0 follows from the left-action orbit augmentation and a first-quadrant A-bar filtration. H0(V+)=H1(V+)=0 uses the finite-monoid rational H1 theorem. No vanishing of H1(U+) is assumed.',
    'The first cone is 2-connective and the second is 1-connective because Y is nonempty. Over Q their tensor has zero homology in degrees at most 2. The actual comparison therefore gives H2 isomorphism, with no projectivity, flatness beyond the field, or boundedness premise.',
    'A common right-fixed arrow and the singleton long arrow give the two stated actual natural transformations. Both block restrictions vanish, so the relative-suspension product obstruction applies.',
    'Both binary constants force the entire left centralizer to be the identity. The actual trivial-cut H2 comparison and the categorical affine interval construction have exactly the stated hypotheses, even with an arbitrary source block.',
    'In the permutation case the half-sum and singleton vector define a genuine augmentation section of (N,D)-bimodules. All X-arrows send the half-sum to the singleton vector. Applying the two bar directions yields a rational chain section of the projection to BN times BD.',
    'The resulting H2 map onto the two corner summands is surjective; equivalently their joint H2-cohomology pullback is injective. Mayer-Vietoris then forces both restrictions of every degree-two collage class to vanish. No set-theoretic fixed state or target boundedness is silently required.',
    'The three displayed nineteen-arrow profiles satisfy the proved singleton-long and binary-adjacent conditions. Their inventory indices are not independently recomputed by this receipt; the theorem itself is independent of those labels.'
]
result = {
    'status': 'PASS_FULL_HOSTILE_LINEAR_TRIVIAL_MIDDLE_AND_BINARY_LONG_PROOFS',
    'utc': datetime.now(timezone.utc).isoformat(),
    'model': 'GPT-6 Astra Pro', 'effort_setting': 'not exposed',
    'program': ref(Path(__file__)), 'proof': ref(PROOF),
    'dependencies_re_read': [ref(ROOT / p) for p in (
        'converse/scope18/linear18_large_corners.tex',
        'converse/high_objects/local_lemmas.tex')],
    'dependency_scope': 'Complete relevant trivial-cut, trivial-middle/singleton-long, and categorical affine-act proofs; this is not a claim to rerun their earlier finite certificates.',
    'binary_transformation_monoids': rows,
    'binary_image_branch_counts': counts,
    'literal_transformation_and_section_scalar_checks': equations,
    'full_hostile_mathematical_findings': findings,
    'scope': 'The two displayed general theorems and their three-profile corollary. No full nineteen-arrow inventory or unfinished finite stream is certified.'
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(ref(OUT)))
print(json.dumps({'status': result['status'], 'binary_image_branch_counts': counts,
                  'scalar_checks': equations}))
