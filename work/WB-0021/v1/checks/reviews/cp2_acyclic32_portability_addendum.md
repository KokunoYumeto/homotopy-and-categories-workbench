# Addendum to the sealed literal acyclic32 reconstruction

27 November 2026. This addendum records post-seal bibliographic precision and portability only. It does not alter the sealed proof or claim a further independent reproof.

## Sealed originals

The completed independent reconstruction was sealed before any author proof or archived certificate was read. Its original files remain unchanged:

| Original file | SHA-256 |
|---|---|
| checks/reviews/cp2_acyclic32_statement_only_request.md | 285463e9f5bf626f6021bdaf4e178a4adb0552312141c0a155e7de83023c3111 |
| checks/reviews/cp2_acyclic32_statement_only.md | c3129c30a373b29cbed530af3d093facd6e0b526dbd3c1ca24f40709af9866a5 |
| checks/research/cp2_acyclic32_blind/verify.py | 88ce797107b65023b5a9c08dd053de26ba095b198fa956b5e93cb3f7e817290b |
| checks/research/cp2_acyclic32_blind/certificate.json | 955876b99ddf94c33418b06e7a0ecc184fd72e875049a718e3b539e0c01c6785 |
| checks/research/cp2_acyclic32_blind/summary.json | 1660b48334fcdd536f44efeee9f25b81b87af0f3325125ade0d24b6e486a197c |
| checks/research/cp2_acyclic32_blind/seal.sha256 | 63ab4f08b5160213fedf288c48a82884f211ebccc4d15852f12e2998ea4b3451 |

## Hurewicz citation precision

Hatcher's Theorem 4.32 (printed p.366) includes both the absolute and simply connected relative group isomorphisms. Theorem 4.37 (p.371) explicitly identifies the canonical relative Hurewicz map; p.370 states its naturality. Since the subspace used here is S², its fundamental-group coinvariants are the relative group itself. The precise combined citation for §6 is therefore Theorems 4.32 and 4.37, with the naturality discussion on p.370. The number 4.32 was not a citation to an unrelated theorem.

Before sealing, I opened Theorem 4.32's full displayed statement, the Corollary 4.33 search passage, Example 4.45, and the Hopf-invariant discussion and Proposition 4B.1. Search results for Theorem 4.37 also appeared, but its complete canonical-map statement and p.370 naturality passage were opened specifically only after sealing, in response to the root reader's bibliographic query. The natural canonical-map version used in the proof was a stated standard mathematical input, not an independently reproved theorem.

Reference: Hatcher, A. (2002). *Algebraic topology*. Cambridge University Press. Author-hosted electronic edition: https://pi.math.cornell.edu/~hatcher/AT/AT.pdf. No original-byte hash was obtained; web-extracted passages were consulted.

## Portable verifier and evidence

The portable program is

    checks/code/cp2/verify_acyclic32_statement_only.py

Its SHA-256 is

    f70a4ccc13c5688c78d0e53e813504faf72fa5bcc1d954fd29378418957dd036

It differs from the sealed source only in the output-directory assignment and creation of that directory. It places the results in

    checks/certificates/cp2/acyclic32_statement_only/

The same relative layout works in a separately prepared paper under its checks/ directory. The verifier has been run from the deliverable root. Its generated certificate and summary are byte-for-byte identical to the sealed originals, including the hashes in the table above. No mathematical code was changed for portability.

The portable certificate directory also contains byte-for-byte copies of the literal statement request, sealed report, original verifier, and original seal. These are named statement_only_request.md, sealed_statement_only.md, original_verify.py, and original_seal.sha256. The original seal intentionally records original project-relative paths; the hash table above supplies the portable correspondence. This preserves the original evidence even if a presentation copy of a review receives path localization.

Reproduction from the deliverable root is:

    python checks/code/cp2/verify_acyclic32_statement_only.py

Python 3 and NumPy are required. Expected output: simplex counts (5,27,89,128,64), 155 integral unit cancellations, reduced ranks (1,0,1,0,1), cup-square pairing 1, and all assertions passing. The complete certificate additionally records and verifies the chain inclusion, projection, and chain-homotopy identities.

## Post-seal exposure and event scope

For packaging only, after sealing I read the CP2 BUILD.md, STATEMENTS.tsv and CHECK_EVENTS.tsv, and the staging/preparation scripts. Thus I saw result identities and summaries of earlier checks after completion. I did not open main.tex, an author proof, an archived mathematical program, or an archived mathematical certificate. This metadata exposure played no part in the sealed reconstruction.

New check events are staged under the existing model32 and exact-object-and-arrow-minima identities, with the latter explicitly restricted to the exact object count five. The associated computation establishes the five-object upper witness; the object lower bound is the independent nerve-dimension proof. No arrow minimum, exhaustive classification, or new source theorem is claimed. Standard Hurewicz, Whitehead, Hopf, normalized-chain and cup-product facts remain granted at the exact scope stated in the report.

