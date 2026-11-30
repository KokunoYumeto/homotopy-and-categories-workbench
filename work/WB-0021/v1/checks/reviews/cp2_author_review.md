# CP² author proof and certificate review

Date: 27 November 2026. Checker: GPT-6 Astra Pro, inherited reasoning setting not exposed, worker /root/exit_categories. This is an author check, not a statement-only reconstruction. No human checked it.

## Evidence boundary

The attached CP² main file inputs 201 files. Exactly 39 are present and 162 are absent. There are no `.cpp`, `.h`, `.hpp` or `.hh` files anywhere in that subproject. The `monoid/`, `acyclic/` and `converse/` proof trees and their literal certificates are absent. The derived inventory is `checks/research/cp2_source_inventory.json`; it records only paths, presence and hashes, not copies of source text.

The checkpoint-27 state file reports eight completed two-object profiles, 24 pending two-object profiles, 292 remaining linear three-object profiles, 43 stars and 722 four-object profiles. The prompt's seven-completed count is older. These are reported state counts, not newly verified mathematical exclusions. No receipt has been promoted to a proof or used to exclude a category.

## Recovered upper construction

The public exact source of hexagon:2611.01042v1 was opened, specifically Proposition 5.3, source lines 644–746. Its twenty-three-element monoid is fully defined by seven transformation pairs and all fifteen constant pairs. Source SHA-256: `bc0ff216d58f206f6b1b528bab66b2ae236deafe06cae735eedf663ad411fad7`.

`checks/code/cp2/certify_upper.py` was written from those mathematical definitions, without importing any prior program, multiplication table or receipt. It generates the full monoid table and checks all 12,167 associativity equations, all 12,167 cocycle equations, all idempotents and projective-ideal bases, the integer resolution matrices, every sparse bar comparison equation and the two primitive pairings. The resolution term ranks are 3, 10, 13, 8, 3; the augmented differential ranks are 1, 2, 8, 5, 3; every nonzero Smith invariant is 1. The pairings are −1 in degree two and +1 for the square in degree four. The degree-four cycle has 108 nonzero words; exactly one word has nonzero cup evaluation.

The paper also gives a direct integral kernel/image proof using the displayed bases, so exactness is not inferred from a machine receipt alone. Simple connectivity follows directly from m³=m² for every monoid element. The recognition proof uses relative Hurewicz, constructs a two-cell model, and uses the Hopf invariant to identify CP². No finite-dimensionality theorem for arbitrary monoids is needed for this specific example.

The 22-arrow construction uses the 18-element submonoid of the opposite monoid obtained by retaining the invariant I-subset {0,2} in the minimal band. Its right action is on all three I-states. The certificate checks the action law, all 529 products of the compressed monoid against the opposite 23-element table, and all 6,862 typed associativity equations. A first author-run failure exposed a chronological/composite-order error in the literal category table; it was corrected from P[a][b] to P[b][a] before any successful certificate or mathematical check was claimed. The manuscript fixes m∘n=mn throughout.

This rechecks the existence portion of E:FINMON_CP2:A:monoid-upper23 and E:FINMON_CP2:A:category-upper22. It does not recheck the two-witness isomorphism or automorphism-group assertions of the original records.

## Compression proof

The manuscript proves E:FINMON_CP2:A:band-action-compression under its rectangular-band hypotheses. Checked: properness of K is needed to keep the original identity; constant values depend on the column; the replacement multiplication is associative in every old/new placement; the Karoubi hom-sets have the stated types; the two comma categories are specified by their objects and arrows; the right-act pushout is degreewise a nerve pushout; each ideal row is contracted by the natural transformation labelled by its objects; the homotopy-pushout conclusion uses the cofibration leg. An independent reconstruction has been requested from the parent using only the full statement and definitions.

The more general minimal-ideal theorem with a nontrivial maximal subgroup is not used or certified here.

## Structural lemmas

E:FINMON_CP2:CP2:A-biset-retract: checked the quotient of double mapping cylinders as a suspension, the use of relative cohomology to retain H², integral direct summands, primitive square, and retract of π₁. The last recognition step has a complete proof in the paper.

E:FINMON_CP2:CP2:A-permutation-biset: checked H¹ of each finite monoid, the finite covering associated to permutation actions, transfer injectivity over Q, Künneth in degree two, corner restriction vanishing and the relative cup product. Reversal of the one factor associated with a left action is understood through the canonical realization homeomorphism for opposite nerves; this convention is made explicit in the revised manuscript.

E:FINMON_CP2:CP2:A-three-state-images: a fresh complete census was written. Adjoin-and-close reaches 699 monoids; a separate included/excluded Horn search reaches exactly the same 699 literal masks in 1,463 search nodes. The 1,854 ordered commuting pairs divide into the first-applicable counts 595, 5, 1,158, 90, 6. Every witness and every residual pair is included in the certificate. These are transformation images, not replacement corner monoids; no category exclusion has been inferred from an image quotient.

E:FINMON_CP2:A7:dimension-chain: the at-least-five-object bound is checked from nerve dimension. This event does not check the asserted 32-arrow minimum.

## Remaining gates

The unrestricted lower bound through eighteen arrows, the complete order-23 monoid minimum/classification, and the acyclic 32-arrow model/classification have not been reconstructed. The finite searches at nineteen, twenty and twenty-one are not completed. The CP² paper is therefore an explicitly incomplete answer to the requested minimum problem, even though its proved upper construction and structural lemmas have complete proofs and fresh certificates.

The ten-page draft compiled without undefined references or overfull boxes. All ten pages were rendered and visually inspected; after the explicit opposite-factor convention was inserted, changed pages 8–10 were rendered and inspected again. A second full text reading covered the definitions, theorem statements, every displayed basis and differential, the recognition argument, compression comma categories, restrictions, open lower-bound scope, method note and bibliography. No claim of a lower bound was introduced.

## Later reconstruction and exact scope of carried entries

The earlier Remaining gates paragraph predates the successful recovery of the acyclic 32-arrow model. Its existence and exact five-object minimum have now been reconstructed from a literal composition table, with a separate integer unit-cancellation verifier; see checks/reviews/cp2_acyclic32_reconstruction.md and paper Theorem thm:acyclic. The acyclic 32-arrow minimum and minimizing-model classification remain unproved here. The current paper has twelve pages; the earlier ten-page visual check applies only to that earlier version.

For E:FINMON_CP2:CP2:A-three-state-images, the returned carried statement is the image census: all 699 submonoids of the three-point transformation monoid and all 1,854 ordered commuting pairs were enumerated; their first-applicable structural-case counts are 595, 5, 1,158, 90, and 6. The full literal case witnesses are in checks/certificates/cp2/three_state_images.json, and the two exhaustive algorithms and classification predicates are in checks/code/cp2/three_state_census.py. Both enumerators produced the same 699 literal masks. This does not assert replacement of a corner monoid by its transformation image, nor exclusion of a category.

Original combined statement E:FINMON_CP2:A7:exact-object-and-arrow-minima: the exact minimum number of objects of a finite acyclic category with classifying space CP² is five, and the exact minimum arrow count among such five-object categories is thirty-two. This is the source statement recorded in FINMON_CP2_results.csv row A7:exact-object-and-arrow-minima. The current return proves only its object-minimum clause and a thirty-two-arrow upper bound. The thirty-two-arrow lower bound is carried as an unresolved source claim, because its through-thirty-one exclusion proof and certificates are missing; it is not re-certified here.

## Current twelve-page visual check

After the acyclic reconstruction, pages 1–9 of the current twelve-page PDF were inspected individually on 27 November at approximately 08:23 UTC; pages 10–12 had already been inspected after the same revision. All twelve current pages have now been checked for legibility, clipped mathematics, table overflow, and page breaks. No layout fault was found. This does not extend the mathematical scope of any earlier check.
