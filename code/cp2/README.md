# CP^2: programs and certificate records

These are the programs and certificate records for the paper *The least monoid model of the complex projective plane has
twenty-three elements* (hexagon:2611.01426, version 4). Below, for each statement of the paper, you find the folder, the
programs, the command that runs them and the output they should give.

Requirements: Python 3 with numpy, sympy, python-flint and z3-solver; a C++20 compiler (g++ -std=c++20), with zlib and
OpenSSL's libcrypto for the two checkers in `finmon/monoid/code`.

Layout:

- `upper_and_acyclic32/` holds the upper bounds and the 32-arrow acyclic model. Run its commands from `upper_and_acyclic32/`,
  because the programs find `certificates/cp2/` relative to their own place.
- `finmon/` holds the monoid-minimum audit (`finmon/monoid`) and the five-object acyclic search (`finmon/acyclic`). Run its
  commands from `finmon/`: `finmon/monoid/REPRODUCE.md` calls this directory FINMON_CP2.
- `frozen_minima/` holds the independent derivations of the two minima, frozen with SHA-256 records
  (`*_FREEZE_SHA256.json`).
  - Their file names keep the prefix `AUDITS_1_20261209_`, because the drivers and the freeze records use those names. The
    paper names the programs without the prefix.
  - Files over 5 MB are gzipped. Run `gunzip` on them before running or comparing anything.
  - `monoid_freeze_supplement_01/` restores `classify_pair_survivors.py`, which the monoid freeze omitted. Its README and
    provenance record say this.
- `MANIFEST.tsv` gives the path, size, SHA-256 and source record of every file here.

Line endings: on Windows, Python writes JSON with CRLF line endings, so a rewritten file's SHA-256 differs from the one
recorded here. After the conversion `tr -d '\r'` it is identical.

## 1. Upper bounds: the 23-element monoid and the 22-arrow category

From `upper_and_acyclic32/`:

```
python code/cp2/certify_upper.py
python code/cp2/verify_compression_independent.py
python code/cp2/three_state_census.py
```

Expected output:

- `certify_upper.py` prints JSON with:
  - `monoid_order` 23 and `category_arrows` 22;
  - `resolution_ranks` [3, 10, 13, 8, 3] and `differential_ranks` [1, 2, 8, 5, 3];
  - `cup_pairings` [-1, 1];
  - `category_associativity_equations` 6862 and `sparse_cycle_sizes` [4, 108];
  - `certificate_sha256` 6914fe42a44aa624497a6d01dd66054df363fa87b510147ba82a70591ef45c67.

  It writes `certificates/cp2/upper22_certificate.json`, the file recorded here.
- `verify_compression_independent.py` writes `code/cp2/finite_algebra_result.json`. The file it writes is identical to the
  one recorded here (SHA-256 39ef0d178b55bffba8bc626e93968053859ac221ace8aee2145720d74db4736c).
- `three_state_census.py` prints `monoids` 699, `commuting_pairs` 1854, `counts` [595, 5, 1158, 90, 6], `horn_nodes` 1463
  and `sha256` 1970267c20809961df63e36381ca9dec4c3761d07f9079acfe8ffc11c73ace33. It writes
  `certificates/cp2/three_state_images.json`.

The monoid audit constructs and checks the same monoid and category with its own programs: `cp23_construct.py`,
`cp23_check.py`, `cp22_category.py` and `cp22_check.py`. Their commands are in `finmon/monoid/REPRODUCE.md`, section "Upper
monoid and fixed-hull candidates", and their outcomes are in rows `A:monoid-upper23` and following of
`finmon/monoid/results.csv`.

## 2. The 32-arrow acyclic model

From `upper_and_acyclic32/`:

```
python code/cp2/check_acyclic32.py certificates/cp2/acyclic32_reconstructed.json check_out.json
python code/cp2/verify_acyclic32_statement_only.py
python code/cp2/reconstruct_acyclic32.py rebuilt.json
python code/cp2/check_acyclic32.py rebuilt.json rebuilt_check.json
```

Expected output:

- `check_acyclic32.py` on the recorded model prints:
  - `status` PASS_ACYCLIC32_BY_LITERAL_UNIT_CONTRACTIONS and `associativity_equations` 481;
  - `f_vector` [5, 27, 89, 128, 64];
  - `contractions_by_degree` [4, 23, 65, 63], `remaining_chain_ranks` [1, 0, 1, 0, 1] and
    `all_remaining_differentials_zero` true;
  - `alpha_y` 1 and `square_z` 1.
- `verify_acyclic32_statement_only.py` checks the sealed statement-only reconstruction in
  `certificates/cp2/acyclic32_statement_only/`. It prints JSON with:
  - 148 composable pairs and 481 associativity triples, counting identities (128 without);
  - 155 unit cancellations;
  - `cup_square_on_H4_generator` 1;
  - `certificate_sha256` 4d95a92b9672d0eb327582afbd023848a861e564dc72e30ba4aefbbfadc64a0c.
- `reconstruct_acyclic32.py` rebuilds a 32-arrow model with the z3 solver and prints `ranks [4, 23, 65, 63] torsion []` and
  PASS. The model it returns can be labelled differently from the recorded one; `check_acyclic32.py` gives the same counts
  on it.

Give `reconstruct_acyclic32.py` an output path: without one it overwrites the recorded certificate.

## 3. The monoid minimum 23 and the two equality classes

(a) The hull enumeration and the prefix and cup suite are in `finmon/monoid/code`. The suite comprises:

- `relation_lattice.py` and `relation_lattice_check.py`;
- `projective_prefix_check.py` and `attach_bar_comparison.py`;
- `cp23_hull.py`, `cp23_hull_check.py`, `cp23_candidates.py` and `cp23_isomorphisms.py`;
- `bounded4_prepare.py`, `bounded4_enumerate.cpp`, `bounded4_check.cpp`, `bounded4_input_check.py` and
  `bounded4_residual_cups.py`.

Run them from `finmon/` in the order of `finmon/monoid/REPRODUCE.md`. Its sections give the commands one by one, starting
with `python monoid/code/relation_lattice.py 3 3`. The outcome of each statement is a row of `finmon/monoid/results.csv`,
with its status and the certificate it rests on. `finmon/monoid/README.md` describes the audit.

(b) The independent derivation over F_3 is in `frozen_minima/monoid_minimum`. Run it in a new directory, as the
supplement's README says:

```
mkdir review
cp frozen_minima/monoid_minimum/* review/
cp frozen_minima/monoid_freeze_supplement_01/AUDITS_1_20261209_classify_pair_survivors.py review/
gunzip review/*.gz
python review/AUDITS_1_20261209_reproduce_monoid_certificate.py --destination fresh
```

The driver compiles and runs 21 commands (`mod3_ambient_pairs.py`, `pair_submonoids.cpp`, `pair_square.cpp`,
`pair_square_census.cpp`, `verify_pair_coverage.cpp`, `verify_square_primitives.cpp`, `pair_survivor_analysis.py`,
`subgroup_obstructions.py`, `even_square_certificate.py`, `classify_pair_survivors.py` and the controls). It then compares
19 outputs with the frozen ones. The run's record is `AUDITS_1_20261209_monoid_reproduction_receipt.json`: every command
succeeded and every output matched.

The result is in `AUDITS_1_20261209_pair_classification_certificate.json` and `MONOID_FREEZE_README.md`:

- 141 affine ambients over F_3;
- 465,294 bounded submonoids, on which two traversals agree;
- 314,449 left after the degree-two filter;
- 267,336 square primitives, which reduce them to 69 labelled cases;
- 23 ordinary classes: 18 excluded by subgroup characters, 2 with zero rational degree-two products, 2 by even squares, and
  the attained class.

`AUDITS_1_20261209_survivor_homology.py` is run the same way, after the driver. `AUDITS_1_20261209_monoid_resolution.py
INPUT --output OUT` gives the integral resolution of the attained monoid: order 23, cup square -1. Its recorded result names
its input by `input_sha256`.

## 4. The five-object acyclic minimum 32

The minimum combines two results: no five-object acyclic category with at most 31 arrows has the homotopy type of CP^2 (row
`A7:through31`), and the 32-arrow model of section 2 does (row `A7:model32`). Both rows are in `finmon/acyclic/results.csv`.
`finmon/acyclic/notes/A7_progress.md` describes the search.

(a) The search runs from `finmon/`. Compile `acyclic/code/search_five_v15.cpp`, and compile the two checkers in
`monoid/code` with `-lz -lcrypto`. Then run:

```
search_five_v15 31 STEM
check_universal_short_prunes STEM.universal_prunes.jsonl.gz --out STEM.universal_prunes.verified.json --expected-arrows 31
check_partial_long_prunes STEM.partial_long_prunes.jsonl.gz --out STEM.partial_long_prunes.verified.json --expected-arrows 31
python acyclic/code/finish_v15_closed_run.py STEM 31 --run-build O2-noinline
```

What each step does:

- `search_five_v15` writes `STEM.tables.jsonl.gz`, `STEM.universal_prunes.jsonl.gz`, `STEM.partial_long_prunes.jsonl.gz` and
  `STEM.profiles.jsonl`, and prints a status line.
- The two checkers, written separately from the search, check every prune record.
- `finish_v15_closed_run.py` runs `audit_scope_v15.py`, which regenerates the hom profiles independently, and the provenance
  join.
- `profile_gates.py LARGEST OUTPUT` enumerates the hom profiles and their gates on their own.
- `compare_partial_subtree_cover.py OLD NEW` is the regression of the partial-prefix pruning against the earlier version.

Expected outcome, as recorded for the closed run of 25 November 2026 (`finmon/acyclic/CHECK_EVENTS.tsv`, `A7:through31`):

- the two checker receipts PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE and PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX;
- then COMPLETE_SCOPE_AND_PROVENANCE, with 8,567 profiles, 110 of them left after the theorem gates, 1,067,734 universal-prune
  records and 13,074,446 partial-prefix records, and zero retained tables.

(b) The independent profile and prefix checkers are in `frozen_minima/acyclic_minimum`:

```
python AUDITS_1_20261209_category_profile_certificate.py --output profile.json
python AUDITS_1_20261209_prefix_obstruction.py --output prefix.json
```

Their recorded results are `AUDITS_1_20261209_category_profile_certificate_result.json` and
`AUDITS_1_20261209_prefix_obstruction_result.json`:

- 3,003 weak-composition hom profiles tested, 16 retained;
- six prefix regimes;
- each with its must-fail controls.

`AUDITS_1_20261209_category_arithmetic.py INPUT --output OUT` recomputes the 32-arrow model's simplex counts, Betti numbers,
155 unit cancellations and cup square 1. Its recorded result names its input by `input_sha256`.
`ACYCLIC_MINIMUM_PROOF.md` is the written argument.
