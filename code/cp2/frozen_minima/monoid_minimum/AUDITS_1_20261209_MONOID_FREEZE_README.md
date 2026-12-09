# Protected monoid-minimum freeze

Worker identity: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

## Scope

The worker's independent proof establishes the lower bound \(23\) and exactly two ordinary equality classes, exchanged by opposition. Root acceptance is a separate review step. The earlier attainment freeze and the five-object acyclic minimum freeze remain unchanged.

Start with `AUDITS_1_20261209_MONOID_MINIMUM_PROOF.md`. It is self-contained apart from clearly identified primary human background: the finite minimal-ideal structure, Quillen's Theorem A, Miller's Sullivan theorem with its correction, and the standard topology already used in the attainment proof.

The key global computation reduces to \(141\) affine ambients over \(\mathbb F_3\). Two different closure traversals agree on \(465294\) bounded submonoids. The degree-two filter leaves \(314449\), and \(267336\) explicit square primitives reduce them to \(69\) labeled cases. Explicit isomorphisms give \(23\) ordinary classes. Their final classification comprises \(18\) subgroup-character exclusions, \(2\) zero-rational-degree-two cases, \(2\) even-square cases, and the attained class in the chosen opposition orientation.

The quotient lifting argument is essential. The proof does not assume that passing to faithful actions preserves the homotopy type. In particular, the \(21\)-element even-square quotient is excluded upstairs by an integral degree-two isomorphism and minimal-ideal counting. The subgroup-character cases are excluded upstairs by surjective subgroup lifting and Miller's theorem.

## Review order

1. Read the mathematical proof, especially the affine reduction, square cochain formula, subgroup quotient lemma, and integral pullback argument.
2. Read `AUDITS_1_20261209_global_monoid_verification_result.json` for the complete check scopes and eight rejected adverse controls.
3. Inspect `AUDITS_1_20261209_pair_classification_certificate.json` for the surviving cases, explicit element bijections, exact rank minors, and finite-subgroup characters.
4. Inspect the two finite exact prefixes in `AUDITS_1_20261209_even_square_certificate_result.json`. Their scope ends at degree \(5\); no termination is asserted or needed.
5. Consult `AUDITS_1_20261209_monoid_reproduction_receipt.json` for the fresh-directory regeneration and the \(19\) byte-identical core outputs.

The ordinary integral attainment proof and its certificate are included as copies of the worker's own previously frozen work. The original anonymous input files and downloaded human texts are not packaged here.

## Reproduction

The driver regenerates the entire global certificate in a new directory. It refuses to write into its own directory or an existing destination, thereby preserving this freeze. It needs Python with NumPy and SymPy, and a C++ compiler. Exact versions and flags are recorded in `AUDITS_1_20261209_monoid_certificate_environment.json`.

Run the driver from this freeze and pass a destination that does not yet exist:

```bash
python AUDITS_1_20261209_reproduce_monoid_certificate.py --destination /workspace/scratch/5deb5e3cdb4f/tmp/w18_protected_minima/AUDITS_1_20261209_reproduction_review
```

The generated explicit definition of the attained monoid is sufficient for the positive isomorphism check. If the original anonymous literal table remains at its authorized temporary path, the program additionally checks equality with that input. No submitted proof, prior census, or external checker is used.

The driver builds the ambients from finite affine spaces, regenerates all bounded submonoids, solves and independently checks square primitives, verifies coverage by breadth-first traversal, constructs explicit survivor isomorphisms, proves the finite subgroup and even-square obstructions, and reruns the must-fail controls. It compares every core output for which a frozen counterpart is present.

## Failure controls and exposure

The \(18\)-element example with a primitive square is retained as a failure control for the rejected auxiliary square-only lower bound. Its exact finite prefix includes an integral fourth cycle on which the square evaluates to \(-1\). It is not claimed to be a projective-plane model. The unfinished resolution of the \(21\)-element case was never treated as a completed homology proof; the final exclusion is the checked integral even-square identity.

`AUDITS_1_20261209_ATTEMPTS.md`, `AUDITS_1_20261209_EXPOSURES.md`, and `CHECK_EVENTS.tsv` preserve the failed approaches, exact source scope, earlier unsolicited snippets, and honest check types. No submitted W18 minimum proof has been read by this worker. The unrestricted finite-category problem remains parked.
