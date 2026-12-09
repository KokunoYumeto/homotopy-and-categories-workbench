# A.4 and A.6: completed monoid and upper-bound audit

This directory is newly authored work by **GPT-6 Astra Pro** in the
FINMON_CP2 run of 25 November 2026. The effort setting was not exposed.
It contains no unchanged copy of an attached source or another author's
paper. The parent task's overall status is separate: this directory
settles A.4 and A.6, not the main minimum-arrow question for all categories.

## Results

**The least monoid order is 23. There is one minimal monoid up to
isomorphism and anti-isomorphism, and two ordinary isomorphism classes,
represented by the monoid and its opposite.** Both are aperiodic and have
trivial automorphism group. FINMON's two listed witnesses are isomorphic,
as are its two listed 22-arrow category witnesses.

The ready manuscript sections are intended to be included in this order:

1. `sections_upper.tex`: full 23-element monoid construction, exact integral
   resolution, primitive cup square, and both 22-arrow categories.
2. `sections_lower.tex`: minimal-ideal coordinates, rational group collapse,
   the band–Tor shift, the band-preserving quotient's surjection on H3,
   rank-one square vanishing, and complete three-row shape gates.
3. `sections_algebra.tex`: the remaining large-band shapes through order 23,
   using a new proof tailored to the actual CP² Tor profile and module
   dimensions. The stronger inherited arbitrary-module four-dimensional
   algebra theorem is not a dependency.
4. `sections_global.tex`: the complete 4×4 action computation and the global
   minimum and classification theorem `A:monoid-minimum23-classification`.

The sections use the parent paper's macros and the independently checked
labels `CP2:C-minimal-corner` and `CP2:C-Knilpotence`. The latter, together
with Atiyah completion, gives the finite-local-group line-bundle obstruction. Bibliography
additions are in `references.bib`; source access and searches are recorded
in `literature_record.md`.

## Literal finite models

`certificates/minimal_monoids.json` holds the complete multiplication
tables of both ordinary minimal monoid classes. The readable tabular files
are `CP23_table.tsv` and `CP23_opposite_table.tsv`. The original model's
full integral homotopy-type certificate is `cp23_candidate_1412.json`,
with independent check `cp23_candidate_1412_verified.json`. The second
FINMON labeling is `cp23_candidate_1651.json`; the exhaustive isomorphism
record is `cp23_isomorphisms.json`.

The complete 22-arrow category tables are `cp22_candidate_1412.json` and
`cp22_candidate_1651.json`. `cp22_verified.json` checks their composition
laws, comparison functors, and explicit isomorphism. Their comparison
functors land in the **32-arrow full Karoubi subcategory on 1 and a
minimal-band idempotent**, not directly in the one-object 23-element
monoid as the prompt's R4 wording suggested. The proof supplies the
actual span of homotopy equivalences and contracts its comma categories.
This correction leaves the 22-arrow upper bound intact.

## Scope and independent computational checks

| Calculation | Complete scope | Result |
|---|---|---|
| 23-element upper model | All 23³ associativity equations; entire integral projective resolution; all normalized cocycle equations and comparison equations | H0=H2=H4=Z, other homology zero; primitive square +1 |
| Both 22-arrow categories | All composable triples, all action and functor equations | 6,862 associativity triples per category; isomorphic witnesses |
| Relation spaces, 3×3 | All 729 actors, every proper relation sum, all row/column permutations | 111 spaces, 13 orbits; opposition not divided out |
| Relation spaces, 3×4 | All 6,912 actors and every proper relation sum | 2,767 spaces, 53 orbits |
| Relation spaces, 3×5 | All 84,375 actors and every proper relation sum | 68,719 spaces, 214 orbits |
| Relation spaces, 4×4 | All 65,536 actors and every proper relation sum | 169,323 spaces, 577 orbits |
| Explicit CP23 hull | All 2,186 closed subsets of the 30-actor allowed hull; every image through order 23 | 1,711 images; 1,160 with integral H2=Z; only two isomorphic CP² candidates |
| Integral resolution prefixes | All new target-rank hulls and required maximal allowed hulls | 129 distinct prefixes independently checked |
| 4×4 ambient cup gates | All seven remaining zero/even-square hulls | One zero square and six even squares, checked on full integral cycle lattices |
| 4×4 bounded images | All allowed closed actor sets through order 23 in hulls 216, 217, 221 | 177,519 closed sets; 18,218 symmetry/opposition orbits with rational H2 rank one |
| Bounded-image cup residuals | All 39 order-22 and four order-23 residual representatives | All 43 primitive degree-two classes have square zero |
| Large-band algebra pairs | Full (2,5)-dimensional indecomposable-multiplicity scope for the line and Nakayama algebras | The only line pair has rank-one balanced form; no Nakayama CP² pair |

The relation-space producer uses exact rational row reduction. Its
independent checker uses double differences and direct tensor-basis
expansion, verifies each orbit and every hull's actor span, and checks
closure under every proper join. Hyperplane joins are settled by a stated
dimension argument. This is a complete relation lattice, not a bounded
coordinate sample.

The bounded-image producer grows closures and performs binary column
elimination. Its independent checker uses a work-list closure procedure,
reconstructs the boundary matrices as rows, checks all consecutive
composites, performs row elimination, and verifies the producer's listed
independent columns. All discarded closed sets remain in the scope
streams. The rational rank filter is certified by the raw-row norm bound
and Hadamard's inequality at the explicitly checked prime 65521.

The projective checker reconstructs every idempotent summand and action.
It proves exactness by saturated images, integral Smith invariants, and
complementary kernel ranks, independently of the constructor's kernels.
Its bar comparison check includes generator supports and every basis
translate. Cup contents are computed on saturated integral cycle bases.

`certificates/complete_monoid_audit_verified.json` is the final dependency
and digest audit. It does not replace the individual mathematical
certificates; it verifies that the completed records and compressed
streams are present and internally consistent.

## Timings and reproducibility

Individual timing fields are stored in the verification JSON files.
The explicit CP23-hull producer took about 496 seconds and its independent
checker about 432 seconds. The completed 3×5 relation-lattice checker took
191 seconds. The resumed 4×4 constructor took 614 seconds after its saved
state, and its full independent checker took 922 seconds. The 4×4
projective-prefix construction took 500 seconds. The three bounded-image
producers took approximately 2.84, 5.03, and 3.25 seconds; their independent
checks took approximately 5.53, 8.14, and 5.27 seconds. These are wall-clock
times of the recorded runs, not promises of performance elsewhere.

Programs require Python 3, NumPy, python-flint, and a C++20 compiler.
The final audit records the exact installed versions. The human-readable
reproduction commands are in `REPRODUCE.md`. Complete scope and homology
streams are gzip-compressed; `bounded4_stream_manifest.json` gives every
compressed and uncompressed SHA-256, byte count and row count.

## Corrections and interrupted attempts

The first 4×4 lattice run aborted when the workspace filesystem filled
during a progress write. A restarted run was externally interrupted after
processing 248 of 538 discovered orbit representatives. Both incomplete
logs and a saved state are retained, explicitly named as attempts. The
later resumed constructor completed the entire lattice, and the
independent checker started from its final certificate and checked all
of it. No interrupted prefix contributes an unproved scope assertion.

The disk-full event also truncated an edit of the projective checker at
8,192 bytes. The complete authored file was restored and the checks were
rerun. Subsequently one exact 4×4 prefix, orbit 429, exceeded the checker's
conservative bound for using int64 in a matrix product. The checker
stopped before performing an unsafe product. An exact FLINT integer
fallback was added; the unchanged prefix then passed. The failed attempt
is preserved in `projective_prefix_superseded_attempts.json`; the final
129-certificate batch has zero failures.

Earlier proof-note wording that called the second 22-arrow check pending
was superseded after both witnesses and their isomorphism were verified.
The earlier checkpoint's global-minimality gap was closed by the complete
4×4 computation and the target-specific large-band proof. The final
manuscript sections contain the completed statements, while the event
ledger preserves the actual history.

## Later category gates and independent finite-nerve checks

The full mixed `(5,5,7)` two-object profile is now excluded in
`sections_mixed5.tex`. Its 504 finite scopes have an independent action-orbit
exhaustion check and an independent literal cup check; both pass. The analytic
fixed-state, one-column and single-double-core reductions were separately
hostile-checked by the converse agent and the root agent. The proof of the
last reduction uses a semilinear row-swap on an explicit P5 resolution.

The five P5-source profiles of total sixteen are proved in
`sections_p5_baseline.tex`. All target monoids of the required orders are
included before the stated analytic gates. The five retained streams have
63,491 independently checked obstructions. The remaining source-six/seven/eight profiles are now completed in
`sections_triangular_profiles.tex`; the complete one-/two-object bound is
proved in `sections_two_object_baseline.tex`. This does not assert a complete
unrestricted category lower bound. Full stream manifests are in `certificates/mixed5/` and
`certificates/p5_small_targets/`.

The acyclic agent's 47-arrow and improved 42-arrow five-object models also
have independently reconstructed integral nerve and cup certificates here.
Their homology is Z in degrees 0,2,4 and zero otherwise, with primitive square.
The root checks their fundamental-group presentations separately.

## Complete one- and two-object baseline through sixteen arrows

`sections_two_constants.tex` proves the arbitrary-order two-constant-image
obstruction, with a full nonsplit extension-boundary argument. The eight
remaining finite triangular searches have 1,312,691 state-orbit records and
731,808 retained literal obstructions. Independent scope enumeration,
literal bar checks, and a third exact table/record linker all pass.
`certificates/triangular_runs/manifest.json` contains the complete profile
counts, hashes, dependency mapping and receipts. All used normal forms and
source coordinates are in `certificates/triangular_inputs/`.

The ninth profile `(6,3,7)` is settled analytically by the converse agent's
right-zero-three graph theorem. Its optional direct search hit an explicit
centralizer guard and is archived under `incomplete_m6_n3_s7` as
`INCOMPLETE_NOT_USED`; no partial computation is a premise.

`sections_two_object_baseline.tex` joins the monoid bound, strong-support
reduction, identity padding, small-state analytic gates and all finite
profiles. Its independent arithmetic inventory has exactly 55 positive-source
triples of total 16, with 15 residual finite profiles. Thus no category with
at most two objects and at most 16 arrows has type CP². The three-object
part of the unrestricted baseline is outside this section's claim.

The latest 39-arrow five-object model also passes this directory's independent
integral check: nerve f-vector `(5,34,128,192,96)`, boundary ranks
`(4,30,97,95)`, all nonzero Smith invariants one and primitive square `+1`.

## Seventeen-arrow extension: completed new source results

`sections_p5_four_states.tex` proves the full-core wedge splitting and
the at-most-four-state acyclic-opposite P5 gate, and reduces the order-eight
opposite-corner scope to the complete 1,205 two-sided-band tables.

`sections_positive_nine.tex` proves the complete order-nine positive-H2
source classification: 8,044 rectangular-band classes and the two C2-Rees
classes. The new independent source checker uses reverse assignments with
no domain propagation and exact augmentation tensors. All five complete
source scopes pass. The two C2-Rees sources have complete independently
counted four/five-state acts, and all four corresponding seventeen-arrow
biset pieces pass independent scope, literal cup and exact table-join checks.
Their 1,001 state orbits leave 332 tables, all excluded.

`certificates/positive_nine/manifest.json` collects those completed results
and points to the separately completed two 8,044-band-source biset checks.
`sections_seventeen_retract.tex` proves the literal central-actor retract
gate used only in new seventeen-arrow runs. Stopped small-memory attempts
are retained as `INCOMPLETE_NOT_USED`; only full verified replacements may
certify a completed finite profile. The complete two-object17 exclusion is now proved in
`sections_two_object_seventeen.tex`.

## Further completed seventeen-arrow profiles

All four new P5-source profiles `(5,4,8)`, `(5,6,6)`, `(5,7,5)`, and
`(5,8,4)` are proved in `sections_p5_seventeen.tex`. The complete
independent scope, literal and exact-link receipts cover 813,886 retained
tables, all excluded. The manifest is `certificates/p5_seventeen/manifest.json`.
`sections_two_object17_scope.tex` gives the exact complete arithmetic and
structural reduction to seventeen new finite profiles. All of its finite dependencies are now joined in
`sections_two_object_seventeen.tex`.

The latest 38-arrow five-object candidate has also passed the independent
integral checker: f-vector `(5,33,117,166,80)`, boundary ranks `(4,29,87,79)`,
all nonzero Smith invariants one, integral homology `(Z,0,Z,0,Z)`, and
primitive square `+1`. Its separate simple-connectivity proof is supplied
by the root/acyclic agents.

## Complete one- and two-object bound through seventeen arrows

`sections_two_object_seventeen.tex` proves that every finite category with
at most two objects and classifying space of type CP² has at least18
arrows. The complete `certificates/two_object17_manifest.json` joins all21
residual positive-source rows, all21 distinct new finite pieces, and every
analytic/prior/opposite-scope dependency. It is marked
`PASS_COMPLETE_TWO_OBJECT_SEVENTEEN_SCOPE`.

The new finite pieces contain26,752,578 biset state orbits and11,965,998
retained literal categories. All are excluded:11,875,860 by an explicit
zero-square primitive and90,138 by positive third mod-two homology. The
independent scope checks also validate3,628,491 explicit proper-biset
retraction records. The theorem has an at-most-two-object hypothesis;
the remaining unrestricted category scope is owned by the root/converse
parts of the project.

The proof receipts are immutably snapshotted in `certificates/seventeen_receipts/`.
Every action-to-table match consumes the exact complete streams through EOF.
A final large-source linker was replaced by a memory-bounded streaming
join after exit137; the unsuccessful prefix is unused. The scalar and
word-parallel literal checkers also both completed the final `(8,3,6)`
profile and agree on all1,469,720 records and equation counts.

## Eighteen-arrow work: exact current frontier

The new `sections_coned_three_states.tex` excludes both remaining large coned-three-state star profiles, `(5,1,8,1,3)` and `(8,1,5,1,3)`, without an order-eight action catalog. The full typed proof received an independent hostile mathematical check. A proposed graph shortcut for two fixed P5 core states was withdrawn before use; the proof uses the explicitly displayed projective module summand instead.

The fresh `sections_two_object18_scope.tex` and `certificates/two_object18_inventory.json` give the exact arithmetic frontier: 78 positive-source budgets, 28 after small-corner/cross gates, and 25 new finite profiles after the three further analytic exclusions. The new strong-support and order-two-corner extensions are stated with their full proofs and received an independent hostile mathematical PASS. None of these25 new finite profiles is presently marked complete. The order-ten positive source catalog and the large opposite-corner input reductions remain explicit dependencies.

The new `sections_p5_five_states.tex` extends the acyclic-opposite P5 gate to five states by a full-core subcollage and eigenspace argument. Its full proof received an independent hostile mathematical PASS; it reduces `(5,8,5)` to the complete1205 two-sided-band order-eight target tables but does not certify a finite profile. All seventeen-arrow certificates and streams are unchanged. Closed-stream relocation is documented by exact hashes and atomic same-path symlinks in `certificates/closed_stream_relocations.json`; no checkpoint ZIP was moved or modified.

## Complete positive source catalog at order ten

The separate `sections_source10_complete.tex` completes every source input at order ten: **157,145 ordinary positive-H2 classes**, comprising157,131 minimal-band classes and14 classes with minimal local group C2. The exact complete receipt is `certificates/source10_complete_manifest.json`. All six band catalogs passed independent exhaustive reverse-order product searches, and the C2 source links were separately reconstructed from their actor data. The first large checker failure remains recorded and is not a premise. The completed compact checker ran629.542seconds and checked10,981,773 literal positive tables. Root independently read the full mathematical scope and the producer/checker/final-join implementations and recorded PASS.

The new `sections_six_eight_four.tex` contains the proposed complete analytic reduction of the last large opposite-corner input gap, including an exact relative chain complex for the nilpotent six-element source. It is currently awaiting independent hostile mathematical review. The25 eighteen-arrow finite biset profiles remain separate computational obligations.

The complete six-element-source theorem in `sections_six_eight_four.tex` has now received an independent full hostile mathematical PASS. It closes the remaining `(6,8,4)` large-opposite input reduction to all1205 two-sided-band order-eight tables. The nilpotent case uses an exact relative kernel, not a spectral-sequence survival assertion. Together with the complete source10 catalog, all source and target input reductions for the25-profile eighteen-arrow frontier are now established; the new finite biset searches remain to be completed.

## First completed eighteen-arrow finite piece

The complete P5/P5 eight-state portion is proved in `sections_p5_double_eighteen_complete.tex`:74,351 labelled actions,22,352 state orbits,8,406 retained categories, each with a checked zero-square primitive. Independent scope/literal/exact-link checks, an exact seven-state control, an acyclic-agent full source review and the root independent final join all pass. The mixed-five unpruned producer is still active; the full `(5,5,8)` profile is not yet closed.

Two further reviewed structural tools are ready: `sections_p5_row_independent.tex` computes the negative sign on the actual relative core pair and excludes the specified row-independent right acts; `sections_two_object18_orientation.tex` allows all25 fresh profiles to use a no-global-fixed-state positive source, provided the reverse P5-target scopes are included. The latter is a joint orientation convention and does not turn an isolated restricted profile receipt into an unrestricted exclusion.

## Jointly oriented twenty-two-profile frontier

The fully reviewed `sections_small_source_oriented.tex` reduces the new frontier from25 to22 ordered profiles, while retaining all four reverse P5 target pieces. The separately named engines and controls in `sections_oriented18_computation.tex` cover band-source pieces with at most eight states. The nine-state P5 piece and nontrivial-local-group source pieces at orders9/10 remain explicit separate obligations. The complete9/4/4 control reproduces every old count and four complete decompressed streams exactly; the wide literal checker also passes a140-pair control and six rejecting corruptions.

The full unpruned mixed-eight producer, literal and exact-link checks finished. Its redundant fixed-order scope checker was intentionally interrupted with observed exit130 and no completion claim; a separately reviewed checker now uses the proved five-form row-independent omission and exhausts the other1008 scopes while consuming the entire original stream.

## Eighteen-arrow update, 14:18 UTC

The exact current partial join closes five of the22 jointly oriented budgets: (5,5,8), (5,6,7), (5,7,6), (6,7,5), and (7,7,4). The first is an unrestricted profile theorem; the other completed budget pieces retain their stated orientation hypothesis. All34 nontrivial-minimal-group source pieces in the five source9/10 budgets also have full independent closure; their band portions remain separate. The current manifest lists every pending budget explicitly and makes no global eighteen-arrow exclusion claim. The separate P5 nine-state engine passed its exact full eight-state control and is running the required nine-state profile.

### 2026-11-25 15:33 UTC coverage update

The exact current two-object18 join has nine of twenty-two jointly oriented budgets complete, with thirteen pending. The new (8,5,5) piece includes P5 among all43 required opposite corners and checks all566127 retained tables. The original6/5/7 scope process was observed to exit−9; it is explicitly incomplete and is not a premise. Separately, the literal32-arrow five-object candidate passed the fresh generic integral nerve, primitive square and fundamental-group checker. Its full certificate and receipt are `certificates/acyclic32_candidate0003_independent.*`.

### 2026-11-25 15:52 UTC coverage update

The exact joint orientation now has thirteen complete budgets and nine pending. New closures include the controlled replacements for (6,6,6) and (6,5,7), the original (8,4,6) pipeline, and both band and local-C2 source pieces for (9,5,4). Their manuscript sections and immutable full receipts are included. The finite and proved row-sign portions remain separately counted. The P5/four-corner graph-chain refinement passed its complete eight-state exact-subsequence control; its nine-state residual is still running at this timestamp. The general18-arrow exclusion remains unproved.

## Two-object18 update, 16:28 UTC

The exact current join now completes14 of22 jointly oriented budgets. The new nine-state P5 piece is proved in `sections_p5_nine_graph_complete.tex`: all372 scopes are accounted for, and all71601 retained literal tables have checked square primitives. Eight budgets remain; no global eighteen-arrow exclusion is claimed. The independently checked local/projective graph-source witnesses are complete through order10, and their new action-engine control is pending. An interrupted unfiltered7/3/8 producer is explicitly recorded as incomplete.

## Two-object18 update, 16:37 UTC

The current exact join completes15 of22 budgets. `sections_oriented18_nine_four_five.tex` supplies the new full9/4/5 result, including both C2 sources. Seven budgets remain. The separately controlled graph-source engines have passed the exact old-census regression and malformed-input checks; no new eighteen-arrow profile is inferred from that control alone.

## Two-object18 update, 16:40 UTC

The current manifest completes16 of22 jointly oriented budgets. The new7/4/7 proof is `sections_oriented18_seven_four_seven.tex`; its full action stream is partitioned between independently enumerated and mathematically excluded rows, with all literal squares checked. Six budgets remain:6/4/8,7/3/8,8/3/7,9/3/6,10/3/5,10/4/4. No global eighteen-arrow exclusion is claimed.
