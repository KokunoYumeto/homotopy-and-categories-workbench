#!/usr/bin/env python3
"""Source-bound full hostile review of the bounded-order-twelve act theorem."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
PROOF = ROOT / 'monoid/sections_bounded_twelve_acts.tex'
OUT = WORK / 'bounded_twelve_acts_independent_review_001.json'


def ref(p):
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=sha256(b).hexdigest())


assert not OUT.exists()
assert ref(PROOF)['sha256'] == 'a7273796c7f41cb4a52febf7d903889d6a3c42fa8a90fa569e6fa9557c973672'
shapes = [(r, c, q) for r in range(3, 13) for c in range(2, 13)
          for q in range(1, 13) if r * c + q <= 12]
families = {}
for r, c, q in shapes:
    families[(r, c)] = max(q, families.get((r, c), 0))
assert families == {(3, 2): 6, (3, 3): 3, (4, 2): 4, (5, 2): 2}
assert 3 * 2 * 2 + 1 == 13
tor_dimensions = []
for a in (1, 2):
    for b in (1, 2):
        dim = min(a, b) + min(3 - a, b) - b
        assert dim == min(a, b, 3 - a, 3 - b) == 1
        tor_dimensions.append(dict(a=a, b=b, positive_degree_Tor_dimension=dim))
old_receipt = ROOT / 'converse/scope18/forced_three_row12_checked.json'
old = json.loads(old_receipt.read_text())
old_source = ROOT / 'converse/scope18/check_forced_three_row12.py'
old_certificate = ROOT / 'converse/scope18/forced_three_row12.json'
assert old['status'] == 'PASS_COMPLETE_INDEPENDENT_FORCED_ORDER12'
assert old['profiles'] == 24 and old['raw_tables'] == old['projective_row_certificates'] == 27
assert ref(old_source)['sha256'] == old['checker_sha256']
assert ref(old_certificate)['sha256'] == old['certificate_sha256']
record = dict(
    status='PASS_FULL_HOSTILE_BOUNDED_TWELVE_ORDINARY_ACTS',
    utc=datetime.now(timezone.utc).isoformat(), source=ref(Path(__file__)), proof=ref(PROOF),
    full_mathematical_read=True,
    dependencies=[ref(ROOT / p) for p in [
        'monoid/sections_algebra.tex', 'sections/three_state_reductions.tex',
        'converse/high_objects/local_lemmas.tex', 'converse/scope18/affine_act_gates.tex',
        'converse/scope18/twelve_five_state.tex']],
    reused_complete_projective_row_receipt=ref(old_receipt),
    reused_complete_projective_row_source=ref(old_source),
    reused_complete_projective_row_certificate=ref(old_certificate),
    findings=[
        'The nonsemisimple local algebra of dimension at most three has residue Q: nonzero J/J2 is a unital residue module, forcing at least twice the residue dimension. If J2=0, a nonprojective module has a nonzero semisimple first syzygy; minimal resolutions over the local algebra give Tor persistence in every sufficiently shifted degree.',
        'If J2 is nonzero, the two-dimensional radical has one-dimensional square and zero cube. One lift of J/J2 generates the radical, so the algebra is Q[x]/(x3). Its nonfree cyclic summands have the stated nonzero periodic Tor. The nonlocal degree-three cases are also covered by the reread nonlocal-four argument.',
        'Every right minimal-band core orbit is individually M-invariant. A full orbit has one state per column, and every outside actor applies the same global column map in each orbit.',
        'The constant-action relation identifies exactly equal column labels across the full core orbits. It cannot identify transient states, and its closure under outside actors adds no different-column identifications. Its integral kernel has the displayed independent difference basis.',
        'Each difference orbit is the actual right ideal module eZM, not merely a module of the same dimension. It is projective; the long exact Tor sequence gives an isomorphism in Tor degrees at least two, hence act-cone homology degrees at least three. This supplies both boundedness transfer and H4 comparison.',
        'For one surviving column value, band-fixed implies M-fixed, and the action-bar section makes all degree-two classes relative. Suspension products then vanish.',
        'For two surviving column values, equality is invariant under every right actor and left multiplication preserves columns. Thus the monoid column quotient is an actual congruence, the state action factors through it, and the reread augmentation presentation identifies the actual H2 pullback. The target three-row/five-outside obstruction is unconditional, so no boundedness is transferred through this quotient.',
        'For three surviving values, any original partial column orbit would identify two of those values. Therefore every original core orbit is full, exactly the hypothesis needed for the projective kernel. Constant-act compression is an actual equivalence with the same contracted algebra, whose dimension is at most three; bounded Tor persistence gives zero H4.',
        'The complete twelve-element size list has precisely the four displayed families. Nontrivial minimal groups cost at least thirteen elements, while at most two minimal rows and zero corner H2 were handled before this list.',
        'The two-column four-outside and three-row six-outside dependencies have the required state-independent scopes. The latter uses the already closed, rehashed 27-table projective-row calculation, not an unverified larger contracted-algebra assertion.',
        'Exact projective opposite-corner coinvariants give the actual orbit functor and a rational ring equivalence. They preserve boundedness; both order-two monoids have the required projective trivial right module. The displayed (12,1,6) and (12,2,5) consequences follow without a new finite census.'
    ],
    complete_minimal_band_shape_tuples=shapes,
    truncated_cubic_Tor_sanity=tor_dimensions,
    scope='Full mathematical review and exact arithmetic/source bindings. The previous 27-table certificate is rehashed, not described as a fresh numerical rerun. No nineteen-arrow budget inventory or snapshot is changed by this receipt.')
with OUT.open('x') as f:
    json.dump(record, f, indent=2)
    f.write('\n')
print(json.dumps(dict(status=record['status'], receipt=ref(OUT))))
