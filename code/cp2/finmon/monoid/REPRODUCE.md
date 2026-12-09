# Reproduction of the monoid audit

Run from the enclosing FINMON_CP2 directory. All programs are newly
authored and read only their stated inputs; no inherited FINMON program
or unpublished source certificate is imported. Python requires NumPy and
python-flint. The C++ programs require C++20. The recorded installed
versions are in `certificates/complete_monoid_audit_verified.json`.

All paths below are relative to FINMON_CP2. Fresh runs may have different
timing fields and gzip timestamps; the mathematical tables, scope counts,
and verified conclusions are the reproducible objects. Each fresh run
recomputes its own digests.

## Upper monoid and fixed-hull candidates

```bash
python monoid/code/cp23_construct.py
python monoid/code/cp23_check.py
python monoid/code/cp23_hull.py
python monoid/code/cp23_hull_check.py
python monoid/code/cp23_candidates.py
python monoid/code/cp23_check.py --certificate cp23_candidate_1412.json
python monoid/code/cp23_check.py --certificate cp23_candidate_1651.json
python monoid/code/cp23_isomorphisms.py
python monoid/code/cp22_category.py --certificate cp23_candidate_1412.json
python monoid/code/cp22_category.py --certificate cp23_candidate_1651.json
python monoid/code/cp22_check.py
python monoid/code/minimal_monoid_tables.py
```

`cp23_construct.py` directly implements the displayed resolution.
`cp23_candidates.py` reconstructs both candidates with the separate generic
kernel-and-cover algorithm. The original control reconstruction files are
redundant checks of that algorithm and are not additional dependencies of
the proof. They can be recreated by calling `cp23_candidates.build` on
the actors and balanced matrix of `cp23_literal.json`, with
`maxdegree=5, with_bar=True` for `cp23_generic_control`, or
`maxdegree=5, with_bar=False` for `cp23_prefix_control`.

## Complete relation lattices and exact integral prefixes

```bash
python monoid/code/relation_lattice.py 3 3
python monoid/code/relation_lattice_check.py 3 3
python monoid/code/relation_lattice.py 3 4
python monoid/code/relation_lattice_check.py 3 4
python monoid/code/relation_lattice.py 3 5
python monoid/code/relation_lattice_check.py 3 5
python monoid/code/relation_lattice.py 4 4
python monoid/code/relation_lattice_check.py 4 4
python monoid/code/hull_prefixes.py 3 3
python monoid/code/hull_prefixes.py 3 4
python monoid/code/hull_prefixes.py 3 5
python monoid/code/hull_prefixes.py 4 4
python monoid/code/hull_character_prune.py hull_3x3_11.json
python monoid/code/hull_character_prune.py hull_3x4_38.json
python monoid/code/hull_character_prune.py hull_3x5_198.json
python monoid/code/hull_character_prune.py hull_3x5_200.json
python monoid/code/check_prefix_batch.py
python monoid/code/character_prune_check.py
```

For interrupted runs, `relation_lattice.py` accepts `--state PATH` and
`hull_prefixes.py` accepts `--resume`. The complete independent checkers
still check the final scope from the beginning. A state file alone is not
a completeness certificate.

The 3×4 even-square certificate was built by calling
`cp23_candidates.build` with the actors and balanced matrix from
`hull_3x4_40.json`, name `hull_3x4_40_cup`, `maxdegree=5`, and
`with_bar=True`. It may also be recreated from the exact prefix by
`attach_bar_comparison.py hull_3x4_40.json`; the latter stores the same
mathematical comparison in gzip form. Check the original stored JSON by

```bash
python monoid/code/projective_prefix_check.py hull_3x4_40_cup.json
```

## The complete 4×4 bounded-image scope

```bash
python monoid/code/bounded4_prepare.py 216 217 221
python monoid/code/bounded4_input_check.py 216 217 221
g++ -std=c++20 -O3 monoid/code/bounded4_enumerate.cpp -o /tmp/FINMON_CP2_bounded4_enumerate
g++ -std=c++20 -O3 monoid/code/bounded4_check.cpp -o /tmp/FINMON_CP2_bounded4_check
```

For each `H` in `216`, `217`, and `221`, run the following commands after
replacing each `H` by that integer:

```bash
/tmp/FINMON_CP2_bounded4_enumerate monoid/certificates/bounded4_H_input.txt /tmp/FINMON_CP2_bounded4_H_scope.tsv /tmp/FINMON_CP2_bounded4_H_homology.tsv > /tmp/FINMON_CP2_bounded4_H.out 2>&1
/tmp/FINMON_CP2_bounded4_check monoid/certificates/bounded4_H_input.txt /tmp/FINMON_CP2_bounded4_H_scope.tsv /tmp/FINMON_CP2_bounded4_H_homology.tsv > monoid/certificates/bounded4_H_verified.json 2> /tmp/FINMON_CP2_bounded4_H_check.out
```

Then construct and check every residual square and archive the streams:

```bash
python monoid/code/bounded4_residual_cups.py 216 217 221 > /tmp/FINMON_CP2_bounded4_residual_cups.out
python monoid/code/bounded4_archive.py
```

The independent C++ checker can also read the decompressed delivered
streams directly; it does not need to rerun the producer. The input checker
must be run first to certify the literal input against all actors.

## The seven ambient square gates and the algebra calculation

```bash
python monoid/code/attach_bar_comparison.py hull_4x4_223.json hull_4x4_359.json hull_4x4_448.json hull_4x4_454.json hull_4x4_455.json hull_4x4_495.json hull_4x4_499.json
python monoid/code/five_dimensional_pairs.py
python monoid/code/audit_manifest.py
```

Every call of `attach_bar_comparison.py` and
`bounded4_residual_cups.py` immediately invokes the independent
`projective_prefix_check.py` on its newly written compressed certificate.
That checker may also be run separately on any `.json` or `.json.gz`
projective certificate. The final audit checks the individual pass records
and every delivered scope stream's compressed and uncompressed digests.

The final dependency audit expects the delivered collection of 129 prefix
records, including the early 3×4 cup-prefix entry. If rebuilding that entry
only as gzip rather than its original uncompressed form, retain or recreate
the original `hull_3x4_40_cup.json` before running `check_prefix_batch.py`.
This is a manifest-format requirement, not a mathematical assumption.

## Mixed (5,5,7) and the P5-source sixteen-arrow profiles

From the deliverable root, compile the newly authored action searches and
independent scope checkers. The cup producer and literal verifier are the
separately authored root tools named in each manifest.

```bash
g++ -O3 -std=c++17 monoid/code/mixed5_bisets.cpp -lz -o /tmp/mixed5_bisets
g++ -O3 -std=c++17 monoid/code/mixed5_scope_check.cpp -lz -o /tmp/mixed5_scope_check
g++ -O3 -std=c++17 code/check_p5_bisets.cpp -lz -o /tmp/mixed5_literal_check
/tmp/mixed5_bisets outputs/p5_bisets/right_acts_7.tsv outputs/monoid_census/monoids_5_ordinary.tsv /tmp/mixed5 1 12
/tmp/mixed5_scope_check outputs/p5_bisets/right_acts_7.tsv outputs/monoid_census/monoids_5_ordinary.tsv /tmp/mixed5.actions.tsv.gz
/tmp/mixed5_literal_check /tmp/mixed5.certificates.tsv.gz
python monoid/code/p5_eight_normal_forms.py
g++ -O3 -std=c++17 monoid/code/p5_small_targets.cpp -lz -o /tmp/p5_small_targets
g++ -O3 -std=c++17 monoid/code/p5_small_scope_check.cpp -lz -o /tmp/p5_small_scope_check
g++ -O3 -std=c++17 code/check_p5_bisets_all_sizes.cpp -lz -o /tmp/p5_literal_check_all_sizes
```

For each `(S,N)` in `(4,7),(5,6),(6,5),(7,4),(8,3)`, the right-action
input is `outputs/p5_bisets/right_acts_S.tsv`, except that `S=8` uses
`monoid/certificates/p5_small_targets/right_acts_8.tsv`. Substitute that
input path and the two integers in the following commands:

```bash
/tmp/p5_small_targets S N RIGHT_INPUT outputs/monoid_census/monoids_N_ordinary.tsv /tmp/p5_nN_sS
/tmp/p5_small_scope_check S N RIGHT_INPUT outputs/monoid_census/monoids_N_ordinary.tsv /tmp/p5_nN_sS.actions.tsv.gz
/tmp/p5_literal_check_all_sizes /tmp/p5_nN_sS.certificates.tsv.gz
```

The manifests enumerate the complete output streams, inputs and their hashes.
The analytic omissions are proved in `sections_mixed5.tex` and
`sections_p5_baseline.tex`; the latter explicitly identifies the remaining
unrestricted triangular baseline obligations. The searches do not use a
homology-isomorphic replacement as if it were a literal corner.

## Independent five-object candidate check

```bash
python monoid/code/check_acyclic47.py
python monoid/code/check_acyclic47.py --source acyclic/outputs/five_object_cp2_seed40_candidate_1.json --expected-arrows 42
```

These reconstruct the finite nerve, all integral boundary matrices, Smith
invariants, saturated kernels, the pulled-back two-cocycle and its square.
They deliberately leave fundamental-group verification to the separately
recorded root presentation checker.

## General triangular sixteen-arrow scopes and exact linkage

```bash
python monoid/code/triangular_band_inputs.py
g++ -O3 -std=c++17 monoid/code/triangular_bisets.cpp -lz -o /tmp/triangular_bisets
g++ -O3 -std=c++17 monoid/code/triangular_scope_check.cpp -lz -o /tmp/triangular_scope_check
python monoid/code/two_object16_inventory.py
python monoid/code/check_acyclic47.py --source acyclic/outputs/five_object_cp2_generated39_candidate.json --expected-arrows 39
```

The complete run profiles are `(8,4,4),(7,5,4),(6,6,4),(8,3,5),
(7,4,5),(6,5,5),(7,3,6),(6,4,6)`. The two C++ tools print their exact
argument syntax when called without arguments. Inputs and runtime-to-delivery
path mappings are recorded in `certificates/triangular_runs/manifest.json`.
The complete generated source-coordinate and band-normal-form inputs are
in `certificates/triangular_inputs/`; rerunning the input constructor uses
the separately proved complete positive-H2 source catalogs under
`outputs/positive_corners/`. After each action run, independently check its
compressed action stream with `triangular_scope_check`, and its full literal
certificate stream with `check_p5_bisets_all_sizes`. Despite that verifier's
filename, its tests use the supplied arbitrary two-object multiplication
table and do not assume a P5 corner.

`join_biset_streams.py --help` documents the separate exact stream linker.
For a general triangular profile it consumes `--sources`,
`--right-actions`, `--left-actions`, `--target-catalog`, `--certificates`,
and `--m`, `--n`, `--s`. For a P5-source profile replace the first two input
options by `--p5-band-input`. It reconstructs each retained typed category
and checks its table and exclusion reason byte for byte in the literal
stream, with simultaneous EOF. Every finished mixed/P5/general profile
has a stored `stream_join_verified.json` receipt.

`archive_triangular.py` verifies all completed receipts and gathers the
newly authored inputs, scope streams, literal certificates and receipts.
Its ninth-profile section preserves the explicit guard-stopped attempt
as unused diagnostic data, and identifies the analytic replacement.

## New complete order-nine source scope and C2-Rees pieces

```bash
g++ -O3 -std=c++17 monoid/code/positive_corners_nine.cpp -o /tmp/positive_corners_nine
g++ -O3 -std=c++17 monoid/code/check_positive_nine.cpp -o /tmp/check_positive_nine
```

For `(R,C)` in `(2,2),(2,3),(3,2),(2,4),(4,2)`, run the producer as
`/tmp/positive_corners_nine R C 9 PREFIX`, then the completely separate
checker as `/tmp/check_positive_nine R C PREFIX`. The outputs include all
tables before the H2 filter, not only the positive source list.

```bash
python monoid/code/triangular17_nine_inputs.py
python monoid/code/rees_c2_nine_acts.py
python monoid/code/check_rees_c2_core_strata.py
g++ -O3 -std=c++17 monoid/code/rees_c2_bisets.cpp -lz -o /tmp/rees_c2_bisets
g++ -O3 -std=c++17 monoid/code/rees_c2_biset_check.cpp -lz -o /tmp/rees_c2_biset_check
python monoid/code/run_rees_c2_checks.py
```

The last runner performs all four complete nontrivial-minimal-group pieces,
including independent scope, literal and exact-linkage checks. Its explicit
commands and inputs are retained in each verification receipt. Source and
right-act manifests record every full-scope count and digest.

`triangular17_*` and `p5_seventeen_*` are separately named extensions;
no completed sixteen-arrow program was modified to obtain the new scopes.
`verify_seventeen_jobs.py` promotes only a completed producer footer with
PASS scope, literal and exact-linkage receipts. The current new17 profile
streams may include running/guard-stopped attempts, which are not lower-bound
premises until a completed replacement has all three checks.

## Seventeen-arrow complete-scope checking

The proof publisher `archive_seventeen.py --require-all` requires every one
of the 21 residual positive-source rows, including all opposite-P5 and both
C2-Rees dependencies. It snapshots the independent receipts before writing
a complete manifest. `write_completed_two_object17_section.py` refuses to
write the final theorem unless that complete manifest passes.

```bash
python monoid/code/triangular17_band_inputs.py
g++ -O3 -std=c++20 monoid/code/triangular17_bisets.cpp -lz -o /tmp/triangular17_bisets
g++ -O3 -std=c++20 monoid/code/triangular17_scope_check.cpp -lz -o /tmp/triangular17_scope_check
g++ -O3 -std=c++20 monoid/code/triangular17_large_end_bisets.cpp -lz -o /tmp/triangular17_large_end_bisets
g++ -O3 -std=c++20 monoid/code/triangular17_retract_scope_check.cpp -lz -o /tmp/triangular17_retract_scope_check
g++ -O3 -std=c++20 monoid/code/triangular17_full_retract_bisets.cpp -lz -o /tmp/triangular17_full_retract_bisets
g++ -O3 -std=c++20 monoid/code/triangular17_nine_full_retract_bisets.cpp -lz -o /tmp/triangular17_nine_full_retract_bisets
g++ -O3 -std=c++20 monoid/code/triangular17_full_retract_scope_check.cpp -lz -o /tmp/triangular17_full_retract_scope_check
g++ -O3 -std=c++20 monoid/code/check_literal_bisets_stack.cpp -lz -o /tmp/check_literal_bisets_stack
```

The generic producer/checker arguments are `M N S SOURCES.tsv BAND_DIR
TARGET.tsv PREFIX`. Use the ordinary seventeen producer for the nine scopes
without a `_retract` or `_large_end` suffix in the complete producer-count
TSV. The `(6,4,7)` scope uses `triangular17_large_end_bisets` and the
`triangular17_retract_scope_check`. The `(7,3,7)` scope uses the full-retract
producer/checker. The two order-nine scopes use the nine-source full-retract
producer and the same full-retract scope checker. For `(7,3,7)`, use the
additional normal forms in `certificates/triangular17_inputs`; for source
order nine use `certificates/positive_nine/sources_9.tsv` and that directory
as the band input directory. Other source coordinates and band inputs are
in `certificates/triangular_inputs`. Paths here are relative to `monoid/`.

The allocation-free literal checker retains every equation of the original
root checker. The changes are a constant-character diagnostic argument and
a five-slot stack array for boundary faces. Complete comparison receipts
cover both square-zero and positive-H3 records. Run it directly on each
finished `.certificates.tsv.gz` file.

For the full-retract and other general scopes, `join_biset_streaming.py`
accepts `--m --n --s --sources --right-actions --target-catalog
--left-actions --certificates --out`. It retains one right action at a time,
checks contiguous/monotone IDs, reconstructs every retained full table,
matches its exclusion reason, and consumes all gzip streams through EOF.
Its complete comparison with the earlier materialized linker is recorded
in `certificates/streaming_join_comparison.json`. The original materialized
order-nine attempt exited137 before producing a receipt; it is unused.

```bash
g++ -O3 -std=c++20 monoid/code/p5_seventeen_targets.cpp -lz -o /tmp/p5_seventeen_targets
g++ -O3 -std=c++20 monoid/code/p5_seventeen_scope_check.cpp -lz -o /tmp/p5_seventeen_scope_check
python monoid/code/p5_eight_corner_inputs.py
g++ -O3 -std=c++20 monoid/code/p5_eight_corner.cpp -lz -o /tmp/p5_eight_corner
g++ -O3 -std=c++20 monoid/code/p5_eight_corner_check.cpp -lz -o /tmp/p5_eight_corner_check
python monoid/code/two_object17_inventory.py
python monoid/code/archive_p5_seventeen.py
python monoid/code/archive_seventeen.py --require-all
python monoid/code/write_completed_two_object17_section.py
```

The four P5-source profiles are `(5,4,8),(5,6,6),(5,7,5),(5,8,4)`. Their
producer/checker syntax is the same `S N RIGHT_INPUT TARGET_INPUT PREFIX`
pattern as the sixteen-arrow P5 programs; the scope checker takes the
action stream in its final argument. The eight-order target input is the
complete 1205-table file, not the positive-H2 subset. P5 exact stream joins
use `join_biset_streams.py --p5-band-input` as before.

The final publisher expects the runtime directory names recorded in each
manifest. In a fresh extraction, map those names to the corresponding
delivered `monoid/certificates/` folders before running the publisher, or
use the direct checker commands with the delivered file paths. Timings
and gzip byte hashes can change on fresh generation; all finite scope
counts, literal equations and ordered mathematical table digests are checked
again. Interrupted or redundant orchestration runs are never premises.

The optional `check_literal_bisets_word.cpp` checker groups the exact
degree-four primitive equations into 17-bit words. Its formula, domains
and normalization are proved in `literal_checker_optimization.md`; complete
scalar-stream and deliberately perturbed mismatch-set comparisons are
recorded separately. Compile with the same C++20/zlib flags. It retains
the full literal category, low homology and positive-H3 checks. A word
receipt is accepted only after a complete run, exactly as for the scalar
checker.
