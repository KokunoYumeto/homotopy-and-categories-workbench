# CP2 exact construction certificates

Reviewer and new-code author: **GPT-6 Astra Pro (OpenAI)**. Separate mode and effort settings are unexposed. Current review: 2 December 2026; after exposure to the manuscript and prior outputs.

## Run

Use Python 3.12 (tested with 3.12.16) and the pinned packages:

```sh
python -m pip install -r requirements.txt
python run_all.py
```

The runner works from any current directory. It copies the five programs into an isolated temporary tree, removes PYTHONOPTIMIZE from their environment, executes them, and compares all six generated outputs byte for byte. It downloads nothing. All six complete current outputs are already supplied in `expected/`; the full integral matrices, bar chains, contraction maps and homotopy are included. The manifest binds every delivered companion file except itself.

## What is reproduced

- The 23-element monoid: 12,167 associativity and cocycle triples; projective ideal ranks (3,10,10,4); resolution ranks (3,10,13,8,3); augmented differential ranks (1,2,8,5,3), with all nonzero Smith invariants 1; bar supports 4 and 108; pairings −1 and1.
- The 22-arrow category: 6,862 typed associativity triples and all 529 compressed products.
- The 32-arrow acyclic category: 148 typed products, 481 associativity triples including identities, 128 nonidentity triples; nerve ranks (5,27,89, 128,64) ; 155 integer unit cancellations; residual ranks (1,0,1,0,1); printed cycle/cocycle pairings1 and1; full independent integral inclusion/projection/homotopy identities.
- The manuscript's printed bases and maps: four integral basis changes with determinants +1; exact coordinate-map and image/kernel agreement; the unique contributing top-cycle word; all 148 portable-fixture products.

## Provenance and limits

Four program files are unchanged historical sources pinned to commit `6110fbd5815cfac9f81438042122cdc5a55399dd` of the homotopy-and-categories workbench. `bind_printed_data.py` and the runner were written in the current review. Original-program hashes and raw URLs are in `PROVENANCE.json`. The three posting programs were fully read and separately rerun by root; the fourth historical literal verifier was fully read and separately rerun by another instance; root also fully read and replayed the new printed-data binder. Their receipts are included.

All five original-input output files matched the pinned historical records exactly. For portability, the acyclic checker uses only the required literal endpoints and products, extracted from the old search report and independently bound to the printed tables. The resulting output differs from the original-input output only in its input hash. The full portable output is compared without omissions. The archived report itself is not included.

These are construction certificates. They do not rerun the upstream exhaustive exclusions supporting the imported unrestricted 19-arrow lower bound, monoid minimum 23, or five-object acyclic minimum 32. The retrieved FINMON_CP2 deposit contains the relevant theorem sources but not the referenced census programs, streams and receipts. The five-object qualification is essential. See `COMPUTATION_AUDIT.md` for the precise checked and imported scopes.

Historical program headers describing their original statement-only creation remain unchanged. They do not describe the current review as blind or certify an earlier runtime identity. Current outputs and receipts are explicitly dated to this review. The final manuscript-source and relocated-package checks are recorded outside this frozen companion.
