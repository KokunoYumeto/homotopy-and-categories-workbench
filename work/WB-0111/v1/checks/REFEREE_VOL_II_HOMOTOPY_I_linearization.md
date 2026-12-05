# Final whole-manuscript nonwriter referee report

**Article:** *Grothendieck’s linearization conjecture for weak test categories*  
**Referee:** GPT-6 Astra (OpenAI), ChatGPT Pro mode  
**Date:** 1 December 2026  
**Effort disclosure:** The session exposes no separate numerical reasoning-effort setting.  
**Role:** Nonwriter referee. I did not draft or edit the manuscript. I supplied objections, precise source locators, and proposed corrections in the ordinary course of refereeing; the author incorporated the corrections. This is a whole-proof review, not the separate statement-only reproof exercise conducted by other workers.

## 1. Recommendation and exact scope

**Recommendation: mathematically acceptable after the corrections recorded below. No unresolved theorem-level error was identified in this review.** This is a positive referee judgment on the arguments and hypotheses actually stated, not a claim of formal verification or a guarantee against undetected errors. The review does not certify publication priority merely from unsuccessful searches.

The article proves a substantial positive theorem for every weak test category over every commutative coefficient ring, including the localized infinity-category and the counit of every specified projective integrator in the ordinary-presheaf setting. It also distinguishes this theorem from the more general monoidal question. The latter is not silently declared solved: the residual ordinary-counit problem remains explicitly open outside the proved ranges. The counterexamples do not contradict the positive theorem, because their failed hypotheses are identified precisely.

The principal corrections requested during this review concerned the scope of a literature description, two short proof passages, and exact archival locators. They have been incorporated and reread. Two additional tensor obstruction results were supplied after the first complete reading; I read both statements and both proofs in full, first in their separate source and then in their final manuscript positions. They are valid and preserve the distinction between strong monoidality on scalar objects and a componentwise copower formula on arbitrary objects.

### Version record

The first assigned source had 6,441 lines and 99 formal statement environments, with SHA-256:

`850e53dfd0883afba520f215422127c3dede1ab3d64af54fd6a2d429b88d6313`

During the continuous reading, archival credit for scans 053–055 and the interval-transfer counterexample were inserted. The completely read intermediate source had 6,495 lines and 100 formal environments, with SHA-256:

`ee81163b9bb19b8a00bf4136f89941b988d10ee21ba99f6ccaf9616fd40edaee`

The final substantive revision reviewed here has 6,659 lines and 102 formal environments, with SHA-256:

`55a3861d8806c13df8ce34198fb2e50fa5f6b39b033a93d6a9e0e84cb8bad3bc`

The final locator-only bibliography update has also been read. The final source of record has **6,660 lines and 102 formal environments**, with SHA-256:

`3be56ab6ec451b6e50c72f4e3cf924653401d0ffe3dfa5f4b5d0da4d0f76dcec`

The per-label TSV uses that final hash and its final line numbering. The two inserted tensor arguments were also read in `output/research/VOL_II_HOMOTOPY_linearization_scalar_tensor_obstructions.tex`, SHA-256 `ffe2a9f2446ca491e14ee918eaf9d57492ea15ec2054a5e9680b22dfa0674670`.

### Reading coverage

I read the source continuously through the introduction, all statements, all proof environments, the intervening unnumbered arguments, all examples, the final open question, the methodological disclosure, and the complete bibliography. The intermediate continuous reading used the successive ranges 1–724, 724–1185, 1186–1601, 1602–2094, 2095–2592, 2593–2985, 2986–3417, 3418–3875, 3876–4327, 4328–4788, 4789–5343, 5344–5804, and 5805–6495. The archival insertion and interval proposition were included in those reads.

For the final revision I inspected the full transformation script `output/code/VOL_II_HOMOTOPY_apply_final_readings.py`, then reread every changed passage in the actual manuscript. These include the enriched-adjunction convention, representable-presheaf convention, finite-product literature statement, restricted-direct-product terminology, explicit inheritance of all hypotheses in both intrinsic infinitary criteria, the Ext¹ argument, the complete expanded pseudo-test remark, both tensor obstruction insertions, the presentation-independence argument, and the archival bibliography. The subsequent empty-fiber sentence, last-vertex citation, and natural transformation controlling the attaching maps were separately read in their final positions. Thus coverage is cumulative continuous reading plus explicit changed-block verification, not a claim to have reread every unchanged line of the final revision a second time.

The final source contains 20 theorems, 31 propositions, 23 lemmas, 11 corollaries, 12 remarks, four definitions, and one question. Definitions and the open question are not misrepresented as proved assertions. The TSV records all 102 labels, including deferred proofs and arguments embedded in remarks. Neither the file hash nor the environment inventory is itself evidence of mathematical correctness; they fix the object and extent of this review.

## 2. Mathematical assessment

### 2.1 The hypotheses are separated correctly

The central distinction is between normalization on the scalar unit and normalization on every scalar module. Exactness of the scalar embedding and its two adjoints does not, by itself, promote the first normalization to the second. The explicit two-component derived defect and the three-component monoidal counterexample establish that point without relying on a hypothetical failure of infinite exactness. Conversely, when exact coproducts are available, the free-resolution argument legitimately promotes unit normalization to all scalar modules.

The manuscript also keeps three different compatibility assertions separate: enriched additivity of adjunctions, strong monoidality on pairs of scalar objects, and compatibility of tensoring an arbitrary object with scalar copowers. The last is used only when it is explicitly assumed or proved. This is especially important in the ordinary-counit criteria and in the obstruction section. The final explicit statement that both adjunctions are k-linear removes a potential ambiguity in the copower identification.

The interval assumption is used in its full form: a universally monic unit-to-interval map and vanishing of the entire derived scalar image after tensoring. Positive-degree vanishing alone is insufficient, and dropping monicity destroys the suspension argument. The final counterexamples verify both failures. The proofs do not assume right exactness of tensor simply to identify the suspension cokernel.

### 2.2 Finite comparison and stabilization

The finite-roof calculus, graph factorizations, and conservativity arguments have the required pushouts and weak monomorphisms. The low-degree coproduct calculation correctly uses finite support to obtain injectivity in every degree; surjectivity in degree one comes from Ext¹ restriction injectivity, without an AB4 hypothesis. The final direct splitting argument makes that last step self-contained while retaining Argudín Monroy’s credit.

The scalar-target, projective-source, and suspended-source comparisons do not assume the faithfulness they later prove. The extension-class conventions, including the negative sign in the boundary roof, are consistent with the interval extension. Desuspension uses the stated projectivity and scalar splitting; it does not pretend that every morphism in the localization is an actual morphism before a suitable roof has been chosen. The faithfulness proof for suspension uses the quotient by morphisms factoring through acyclic objects and a valid cancellation argument.

For bounded targets over arbitrary rings, the proof lifts the actual derived k-invariant in the Postnikov step. It does not replace a general complex by a sum of its homology objects. The separate finite-projective-amplitude statement is appropriately stronger on the source than merely having bounded homology. These distinctions matter over rings of infinite global dimension.

The passage to a triangulated stabilization invokes standard cofibration-category machinery. I checked the relevant part of Schwede’s proof and the complete published correction, rather than assuming that a theorem stated for stable cofibration categories applied verbatim to the intermediate category. The proof of the triangle axioms is available in the pointed setting to the extent required, with additivity supplying the sign and suspension becoming invertible after stabilization. The manuscript’s acknowledgment of the correction is necessary and correct (Schwede, 2013, Appendix A, especially Theorem A.12; Schwede, n.d.). This is an explicit foundational import; it is not a new unproved theorem hidden inside the argument.

### 2.3 Infinite realization and intrinsic operations

The weighted-sum argument controls tails using increasing suspensions and the specified tensor compatibility. It does not claim that derived scalar homology preserves arbitrary native coproducts. The hereditary splitting application is limited to the appropriate coefficient situation.

The all-ring implication “fullness implies essential surjectivity” is sound. Degree-separated stalks have the same direct sum and product in the scalar derived category; the retract and shift construction realizes the required zero-differential object. The subsequent cycle-boundary sequence handles a general connective complex. The cone argument deriving faithfulness from fullness is also valid.

The intrinsic coproduct and product criteria refer to universal properties in the localization. They do not identify those objects with native sums or products in the abelian category. The proofs use the finite comparison theorem to control both relevant neighboring Hom terms. In particular, the telescope and inverse-tower arguments do not discard possible derived-limit terms. Exactness of products in the scalar module category is used legitimately, and the inverse tower is degreewise eventually constant where that property is asserted. The final wording explicitly inherits all hypotheses of the bounded comparison theorem.

### 2.4 Contractible embeddings, weak test categories, and groups

The proof that enough projectives force exact products in the ambient abelian category is correct: one lifts a projective cover of the desired product through each coordinate epimorphism. Closure of the contractible class under products does not assume that the interval tensor preserves products; coordinate maps and their retractions suffice.

The coresolution construction uses the stated cogenerating class, bounded replacements, split transition epimorphisms, and exact countable products. The derived-limit identification is justified. The subsequent realization and fullness proofs keep ordinary maps, derived morphisms, and localization roofs distinct. Exact native coproducts give the alternate positive proof without requiring the product-class route.

For weak test categories, the pointwise interval/cosieve constructions provide the actual acyclic embeddings required by the abstract theorem. Acyclicity on representables is propagated by the stated projective resolutions. The counit conditions applied to a point and to the relevant category with a new initial object provide exactly the homological hypotheses, for arbitrary k. There is no hidden strong Whitehead condition in this proof.

The group application appropriately uses the additive form of the embedding theorem. The action by a centralizing element of infinite order supplies the split difference map on coinduced coefficients. The homological identity induced by inner conjugation is justified by the universal delta-functor argument. The manuscript does not assert an interval for the ordinary diagonal tensor on group modules; it explicitly explains why that would fail. The finite-support meaning of the restricted direct product is now unambiguous. The cited homeomorphism-group sources support the claimed examples, with Mather’s historical credit retained (Sankaran & Varadarajan, 1990; Fournier-Facio et al., 2023).

The expanded pseudo-test example now supplies the formerly compressed nerve calculation. Mixed chains begin at an object of S and then stay in the simplex category. Their marked vertex propagates uniquely. Empty marked-vertex fibers retain their isolated vertex. The natural transformation from the marked-vertex section to the forgetful functor makes the attaching-map comparison coherent up to a specified homotopy. The last-vertex map is covered by the exact HTT propositions. The abelian comparison and the obstruction to an acyclic embedding then follow as written.

### 2.5 Infinity-category comparison

The comma-category lemma is valid without a false preservation hypothesis on its target functor: the defining arrow is carried to the target of the colimit by the colimit structure maps, and mapping spaces identify the asserted colimit. The use of cofibration categories yields finite colimits and the required countable coproducts in the localization under the hypotheses actually assumed.

The projective-generation argument has a precise source. Higher Algebra Theorem 1.3.3.8 gives the required universal property of functors from the connective derived category, and Lemma 1.3.3.11(2), Proposition 1.3.3.16, and Lemma 1.3.3.17 provide the realization and left-completeness inputs. Ramzi, Sosnilo, and Winges’s Theorem 2.6 supplies the localization statement in the required cofibration-category form. I checked these exact statements and their printed proofs, except for HA Theorem 1.3.4.4, for which I checked the statement and its role only.

The construction of the coherent inverse and its augmentation does not reduce an infinity-categorical assertion to a bare homotopy-category equivalence. The augmentation is obtained by the stated universal property and comma construction, its scalar image is identified, and conservativity is then used on the actual transformation. The manuscript also refrains from extending this infinity-category conclusion to the product-class hypothesis alone without the additional argument it would require.

### 2.6 The specified projective integrator and purity criteria

The exact realization lemma uses first-quadrant double complexes with finite diagonals. The ordinary-counit criterion distinguishes the given ordinary right adjoint from its derived replacement. The reduction to projective disk families is explicit; it does not infer a coproduct statement from separate disk tests.

The finite coresolution arguments are finite dimension shifts. They require a uniform finite length at the point where it is used. Neither an unbounded pure-injective resolution nor merely testing injective coefficients is substituted for that condition. The relative injectivity of disk families is correctly used to split the relevant maps after the chosen right adjoint.

In the auxiliary coefficient-family argument, a componentwise pure sequence is a filtered colimit of split sequences using the product of the filtered indexing categories. Under the ordinary choice conventions in use, that product is filtered and each component projection is cofinal. The proof then uses exactness and coproduct preservation of the specified auxiliary functor. It does not assume these properties for an unrelated tensor functor.

The represented-test and FP-infinity arguments reduce to pure-acyclic complexes of projectives and then to a periodic flat module. Benson and Goodearl’s Theorem 2.5 has exactly the needed unrestricted flatness/projectivity hypothesis; no finite-generation or finite-length hypothesis is imported. I read its proof and supporting Section 2 argument. The corresponding conclusions in the manuscript are justified.

The scalar-descent theorem survives the nonflat-extension case. The evaluationwise projective augmented resolutions split before scalar extension; the balanced tensor comparison is then valid, and the detection map is pure for the stated scalar reason. Coinduction is not claimed to preserve arbitrary scalar purity over the auxiliary ring. The separate counterexample to precisely that tempting claim is correct.

The countable-ring input agrees with Jensen and Lenzing, Corollary 7.44 and Theorem 7.47. The finite-dimensional Noetherian input agrees with Nakamura and Yoshino’s Theorem 9.2 and Remark 9.3: the relevant finite coresolution is ordinary exact, and the manuscript does not falsely require the whole coresolution to be pure exact. The filtered-projective-interval argument correctly factors the unit map at a stage, uses the cofinal undercategory, and obtains split evaluation maps before passing to the filtered colimit.

The finite-Hom, product-preserving-embedding, and outer-chain criteria each use their own finiteness hypotheses. Finite projective scalar morphism modules, a degreewise finite projective resolution, compactness of the unit and interval, and existence of a countable scalar form are not conflated.

### 2.7 Explicit constructions and boundary examples

The two-component category has the asserted pointwise kernels and cokernels, free objects, products, and actual coproduct construction. The alternating projective resolution produces the stated even-degree scalar defect. The nonzero defect over every field is not based on a finite-field cardinality mistake. The failure of AB4 is exhibited by a specific kernel of the native coproduct map.

The two new scalar tensor obstructions are correct. A functional on the direct sum of copies of V* extends to the full product; its class in E(V tensor W) has the same nonzero image in every coordinate. That cannot land compatibly in E(V) tensor W, whose elements have finite support. For the second result, the natural Ext² identification converts a hypothetical exact scalar tensor factor into the forbidden map. Projective degree-zero stalks remain projective in the connective chain category, so the same Ext² argument applies there without assuming that its tensor is induced from a tensor on the original category.

The unitization and three-component tensor constructions require care. I checked the free-object multiplication table, the surviving interchange cases, the relation maps, the presentation extension, the unit, and the associativity/symmetry compatibility. The final presentation-independence wording is more accurate than saying that arbitrary two-term presentations have lifts unique up to homotopy. The construction uses the available forward double-dual strength and never assumes its nonexistent reverse. The chain interval and scalar-derived comparison use finite totalizations where claimed.

The non-AB5 and non-AB4 square-zero examples satisfy the hypotheses they are intended to preserve. The compactness example separates compact unit/interval data from finite projective amplitude. The infinite Koszul coefficient test is exact and kills injectives, but its nonzero value on a pure-injective coefficient prevents an invalid extension of the conclusion.

The Boolean-ring countertest uses Aoki’s positive-degree construction with the degree-zero issue explicitly isolated and repaired. Its sum-to-product cone has the claimed homology: on injectives the surviving terms occupy separated degrees, whereas on the distinguished coefficient the quotient of a product by a direct sum is nonzero. Osofsky’s bound supplies the finite projective resolutions needed for the representability assertion. The manuscript correctly refrains from turning this coefficient-functor countertest into an unconstructed counterexample to the full monoidal ordinary-counit problem.

The weighted-star example has the asserted exact scalar functor, interval realization, and obstruction to a flat interval embedding. The countable-scalar-form obstruction uses two characters agreeing on the proposed countable scalar subring but yielding different star fibers; the simple-projective/Ext¹ invariant distinguishes those fibers. The pointwise rank variation, nonprincipal ultrafilter, and finite-support calculation are used with their actual quantifiers.

Finally, the interval-comparison example is internally correct. The differential is a derivation for the specified multiplication on I; its augmentation kernel is a contractible disk, so tensoring with every connective complex preserves the augmentation equivalence. Adding a separate k[2] summand produces I′ with endpoint-preserving comparisons in both directions and a noninvertible augmentation. I′ is asserted to be an augmented complex, not an augmented commutative DGA. That scope matters. The source note’s opposite arrow directions and ambiguous completion notation do not support a stronger historical accusation, and the final text does not make one.

## 3. Objections, proposed corrections, and disposition

| ID | Original concern | Proposed correction | Final disposition |
|---|---|---|---|
| R1 | Maltsiniotis Example 1.5.9(d) was described as closure under “products,” without the source’s finite qualification. | Say “finite products.” | Corrected and reread. |
| R2 | The degree-one coproduct argument relied on the AB3 portion of an externally cited proof, although the needed proof is very short. | Assemble pullback splittings into a section of the original extension, retaining source credit. | Corrected and reread; no AB4 assumption is introduced. |
| R3 | The pseudo-test remark compressed the nerve homotopy-pushout assertion and its compatibility with replacements. | Give the mixed-chain/marked-vertex argument, retain isolated empty fibers, specify the attaching-map homotopy, and cite the last-vertex theorem exactly. | Corrected and reread in full. |
| R4 | The archival bibliography omitted several scans now used in the text. | Include 045–049, 053–055, 076, and 081, with scan and manuscript pagination distinguished. | Corrected and reread. |
| R5 | Newly inserted tensor assertions required a full independent check rather than inheritance of another reader’s verdict. | Read both proofs and check naturality, Ext² dimension shifts, and the chain-stalk assertion. | Completed; both results pass. |
| R6 | The new HTT citation expands beyond the bibliography’s previously listed proposition range. | Add Propositions 4.1.1.3(3) and 4.2.3.14 to that entry. | Corrected and reread in the final 6,660-line source. |

I additionally verified the author’s six comprehension changes: enriched adjunctions, the representable convention, finite-support group terminology, explicit inheritance of all comparison hypotheses, and the corrected explanation of presentation independence. None weakens a hypothesis required by a proof.

No unresolved mathematical objection remains. The treatment of standard derived-category, cofibration-category, Dold–Kan, and infinity-category foundations remains that of a research article with explicit imported theorems. This report does not call the article an axiomatic reconstruction of all those foundations. The new arguments themselves are written out, and their external dependencies are identifiable.

## 4. Novelty and credit

The independent searches used the field’s terminology—weak test categories, homologically pseudo-test categories, homotopical Dold–Kan correspondence, linearization of homotopy types, projective integrators, pure-injective coresolutions, and periodic flat modules—rather than relying only on the draft’s chosen titles. Current primary records were checked on 1 December 2026, including Hubert’s February 2026 article, the thesis, Guetta’s published paper, and Carcacía-Campos’s November 2026 preprint. The search did not locate an earlier theorem with the complete all-weak-test/all-coefficient/infinity-category/specified-integrator scope asserted here. This is a bounded literature-search conclusion, not proof that no such result exists.

Hubert’s Theorem 5.14 assumes the strong Whitehead condition in the stated test-category theorem and treats integral coefficients. His thesis already gives examples beyond that condition. The draft properly credits both facts and must continue to do so; absence of the Whitehead condition in an individual example is not, by itself, the novelty of the present article (Hubert, 2025, Remark 4.4.10 and §§5.5.17–5.5.19; Hubert, 2026, Theorem 5.14).

The archival attribution is appropriately differentiated. The typescript raises linearization and distinguishes homology equivalences from underlying-set weak equivalences. The appended notes supply interval and normalization formulations and the integrator/ordinary-counit program. The exact realization calculation is credited to scans 053–055. The all-scalar normalization of one passage is not merged with the unit-only list in another. The handwritten appended notes are described as undated rather than assigned an invented chronology.

Carcacía-Campos’s master-monoid theorem concerns realization of all homotopy types and explicitly distinguishes this from the weak-test property. His one-object strict-test examples use a different endomorphism-monoid construction. Guetta’s groupoidal comparisons concern presheaves of groupoids, with the extra hypothesis on the converse weak-test implication. Neither source supplies the abelian linearization result proved here, and the manuscript does not imply otherwise (Carcacía-Campos, 2026, §§5.2, 5.4–5.5; Guetta, 2025, Theorems 7.3 and 7.11).

The purity and periodicity results are used as credited theorems, not recast as new discoveries. The Boolean-ring ingredient and the endpoint qualification are explicitly attributed to Aoki. I found no passage in the manuscript presented as original that merely repeats a long third-party source passage. This is a reading-based assessment, not an exhaustive text-similarity search against all literature.

## 5. Exact external-source reading ledger

The following ledger distinguishes statement checks, complete printed proof checks, and limited contextual reads. A “printed proof read” does not mean that every theorem cited recursively inside that proof was itself reproved or read. Local author sources and scans are primary content; a public OCR reproduction of a book has a different transcription reliability from a publisher PDF, which is identified explicitly below. No unopened proof is counted as read.

| Source | Primary content actually opened/read | Scope and consequence |
|---|---|---|
| Grothendieck, cote 134-8 | Images of scans 005–006, 045–049, 053–055, 076, and 081; archive catalogue. | Relevant typescript and handwritten passages visually inspected. These are exact local scopes, not a reading or full transcription of the entire archival file. The readable comparison prose/diagram on 081 supports only the restrained source discussion. |
| Hubert (2026) | Author TeX `input/literature/works/2602.09674/dktheta.tex`: abstract/introduction, weak-test definition, homologically pseudo-test definition/examples, Theorem 5.14 and its whole proof, following Quillen-equivalence remark; primary arXiv record. | The strong Whitehead hypothesis, integral setting, and extent of the preceding result are verified. No claim to have read every proof in the paper. |
| Hubert (2025) | Primary thesis extraction `tmp_sources/linearization_audit/Hubert2025.txt`: Proposition 4.4.9 and proof, Remark 4.4.10, §§5.5.15–5.5.19, including the relevant reflexive-globe and non-Whitehead arguments; primary arXiv record. | Existing non-Whitehead examples verified. §1.6 is cited by the article, but was not separately read in full in this referee pass; this report does not claim otherwise. |
| Maltsiniotis (2005) | `tmp_sources/Maltsiniotis2005.txt`: Theorem 1.5.6 and proof, Corollary 1.5.7 and proof, Remark 1.5.8, Examples 1.5.9(a–e), and the introduction’s simplex-category comparison passage. | Exact finite-product qualification and interval criterion checked. The entire book was not read. |
| Argudín Monroy (2022) | Author TeX `tmp_sources/ArgudinMonroy1904.12182/yonedaext.tex`: the complete Ext¹ coproduct proposition proof and the AB3 paragraph following the general theorem. | The injectivity part uses coproducts but not exact coproducts; the author’s final inserted direct argument matches it. Higher Ext assertions outside that scope were not imported. |
| Schwede (2013) and correction | Author source `tmp_sources/Schwede1201.0899/source.tex`, entire proof of Theorem A.12; complete five-page author correction in `tmp_sources/linearization_audit/Schwede_Correction.txt`. | Triangle construction and corrected existence/naturality steps checked. The rest of the p-order paper was not read. |
| Krause (2007) | Author source `tmp_sources/Krause0511047/source.tex`, §1.6 in full. | Hereditary splitting argument checked. The manuscript also supplies its own needed specialization. |
| Lurie (2017), HA | `tmp_sources/HA2017.txt`, Theorem 1.3.3.8 and printed proof, Lemmas 1.3.3.9–1.3.3.11, Propositions 1.3.3.12–1.3.3.16, Lemma 1.3.3.17 and their printed arguments; statement of Theorem 1.3.4.4; author PDF record. | Projective generation, realizations, and left completeness checked. The proof of 1.3.4.4 was not read and is not certified as read. |
| Lurie (2009), HTT | Author sources `chap4sec4-examples.tex`: Propositions 4.4.2.6–4.4.2.7 and printed argument; `chap4sec2-decomposition.tex`: Lemma 4.2.3.13 and Proposition 4.2.3.14 with complete printed proofs; `chap4sec1-cofinal.tex`: Proposition 4.1.1.3 with complete printed proof. | Colimit generation and the exact last-vertex/cofinality locator verified. Numbering was checked against the source auxiliary labels. |
| Ramzi et al. (2025) | Author TeX `tmp_sources/RSW2503.11338/categorified_motives_merged_noBGT.tex`, relevant §2 including Definition 2.5 and all of Theorem 2.6 and proof; primary arXiv record. | Cofibration-category localization, finite colimits, and coproduct conditions checked. |
| Cisinski (2026 updated author edition) | `tmp_sources/CisinskiCatLR.txt`: Propositions 7.5.6 and 7.7.1, complete printed proofs; author PDF dated 30 July 2026. | Exact functor descent and products of localizations checked. Recursive dependencies in the book are not all reopened. |
| Benson & Goodearl (2000) | `tmp_sources/linearization_audit/BensonGoodearl2000.txt`: §2, Lemmas 2.1, 2.3, 2.4, Proposition 2.2, and Theorem 2.5 through the end of its proof, pp. 47–51. | The periodic-flat-module theorem’s unrestricted hypothesis is verified. Lemma 2.1’s own cited outside proof is not claimed as read. |
| Jensen & Lenzing (1989) | Public reproduction of the author book, preserved as `Jensen_Lenzing_1989_web_excerpt_countability.txt` and `..._149_157.txt`: Propositions 7.29, 7.36, 7.43, Corollary 7.44, Theorem 7.45, Corollary 7.46, Theorem 7.47, including the printed proof chain and surrounding definitions. | Countable-ring pure quotient and pure-global-dimension statements verified. OCR contains typographical degradation; no claim of a clean publisher-text transcription. The countable specialization used here is unambiguous. |
| Nakamura & Yoshino (2018) | Author final TeX `tmp_sources/linearization_completeness/Nakamura_Yoshino_final.tex`, §9 introductory argument, Theorem 9.2 and Remark 9.3 in full; published PDF source checked. | Finite ordinary exact pure-injective coresolution range verified. The theorem is deduced there from earlier results not all read in this pass; this is not a full-paper proof audit. |
| Aoki (2026) | Author TeX `tmp_sources/linearization_audit/C20/Aoki2411.05995.tex`: construction, Proposition 2.5 and full proof, relevant nonvanishing theorem/lemma and complete proof, Boolean-ring subsection including global-dimension corollary, self-injective-dimension proposition and proof, and proof of Theorem B; current primary publication record. | Relevant positive-degree construction and degree-zero limitation checked. The manuscript’s independent endpoint treatment is necessary and adequate. |
| Osofsky (1968) | Publisher PDF extraction `tmp_sources/linearization_audit/C20/Osofsky1968.txt`, §1 through Theorem 1.3 and Corollary 1.4 with printed proofs, pp. 316–318; preceding definitions read. | Cardinality/global-dimension estimate checked. Outside results cited by the article’s preliminary lemmas are not claimed as reopened. |
| Fournier-Facio et al. (2023) | Author TeX `tmp_sources/FFLM2111.04305/binate.tex`: definitions and Theorem 3.4, Proposition 3.11 with full proof, Example 3.12(1); primary journal source. | Group examples verified. Theorem 3.4 refers to Varadarajan’s theorem instead of proving it there; I do not claim to have read a nonexistent proof in this paper or the original Varadarajan theorem. Appendix A is not counted as read in this pass. |
| Sankaran & Varadarajan (1990) | Publisher extraction `tmp_sources/BerrickVaradarajan.txt` (the filename is misleading): introduction, Theorem 1.5 and complete printed proof, surrounding conditions, and Remark 1.9(i), pp. 84–86. | Compact-support homeomorphism example and historical credit verified. The proof refers to earlier lemmas and prior pseudo-mitotic acyclicity; this is not a recursive verification of all group-homology foundations. |
| Carcacía-Campos (2026) | Author TeX `input/literature/works/2611.32655/Monoide_Maestro_arXiv_final_2.tex`, §§5.2–5.5: master-monoid theorem, failure-of-asphericity proposition/corollaries, full-transformation-monoid and primitive-recursive-monoid results, all displayed proofs; primary arXiv version record. | The article’s comparison to the newest nearby result is accurate. Earlier construction lemmas cited inside those proofs were not all read. |
| Guetta (2025) | Author TeX `tmp_sources/Guetta2209.13346/PresheavesGroupoids.tex`, first comparison proposition and Theorem 7.3 with proofs, Theorem 7.11 with proof and following qualification/corollary; primary arXiv and journal records. | Forward weak-test implication and qualified converse checked. The earlier supporting lemmas were not all reopened. |
| Stacks: resolutions and Ext | Machine-readable primary source, snapshot `a04446e`: Tag 0643 statements and printed duality references; Tag 06XP definitions, Yoneda-extension lemma and printed proof, Ext¹ specialization and splicing description. | Exact formal scope checked. Dual injective-resolution proofs referred to by Tag 0643 were not all separately read. |
| Stacks: infinite constructions and cogenerating classes | Tag 05T6 and the complete proof of its dual, the left-resolution lemma; 07KC complete printed proof; 07DA full remark; 0A5K definition and relevant colimit/homology/compactness lemmas with printed proofs. | Resolution, product, stalk sum/product, and telescope inputs checked. Uniqueness omitted in the printed 07KC proof also follows by descending the diagonal/product adjunction, since both functors preserve quasi-isomorphisms under the stated exactness hypothesis. |
| Stacks: purity, Koszul, flatness, Dold–Kan | Tags 058K and 058L complete printed proofs; 062F, 0BQZ, 0AUW statements and complete printed proofs; 019G statement and initial inverse construction. | Purity and relevant Koszul/flatness calculations checked. The whole Dold–Kan proof was not read. Tags 04VB, 05QC, 0149, and 01D8 are ordinary foundational references in the manuscript; their full printed proofs were not reopened in this pass, and no such claim is made. |

## 6. Edge cases and limits of the verdict

The reading explicitly considered zero coefficients, empty presheaf values and empty marked-vertex fibers, arbitrary infinite projective ranks, finite as well as infinite fields, finite versus unbounded homology, nonflat scalar extensions, a pure map over k that is not pure over an auxiliary ring, degree-zero endpoints in the Boolean source, nonexact native sums, products of acyclic projectives, and the use of ordinary choice in functional extension and ultrafilter arguments.

For a nonzero coefficient ring, the hypothesis that a category’s nerve has the homology of a point excludes the empty category. For the zero ring the module-valued assertions are trivial; no nonzero class is claimed in a construction that explicitly assumes a field or k different from zero. The comparison counterexample uses rational coefficients as stated. The star obstruction uses its specified Boolean scalar ring and does not purport to apply uniformly to every base ring.

The article is long and technically demanding, but its proof overview, separate finite and infinite sections, and repeated distinctions among scalar normalization, ordinary counits, and tensor purity give a reader an adequate route through it. The two added tensor results belong naturally beside the earlier obstruction and do not alter the positive theorem. No additional experimental algebra calculation is required to resolve a remaining concern from this review; the decisive checks are the written naturality, homology, and coherence arguments.

The outstanding mathematical question is the one the article expressly leaves open: whether the ordinary counit is always invertible in the general stated monoidal projective setting beyond the proved criteria. This report neither closes it nor treats the boundary examples as a solution.

## 7. Primary references and retrieval links

The source ledger above is the controlling record of what was actually read. These links identify the works rather than extending that reading scope.

- Aoki, K. (2026). On cohomology of locally profinite sets. *Proceedings of the London Mathematical Society, 132*(5), e70159. https://doi.org/10.1112/plms.70159
- Argudín Monroy, A. (2022). The Yoneda Ext and arbitrary coproducts in abelian categories. *Glasgow Mathematical Journal, 64*(2), 277–291. https://doi.org/10.1017/S0017089521000070
- Benson, D. J., & Goodearl, K. R. (2000). Periodic flat modules, and flat modules for finite groups. *Pacific Journal of Mathematics, 196*(1), 45–67. https://doi.org/10.2140/pjm.2000.196.45
- Carcacía-Campos, I. (2026). *One monoid to realize them all: A master monoid for homotopy types*. arXiv. https://arxiv.org/abs/2611.32655
- Cisinski, D.-C. (2026). *Higher categories and homotopical algebra* (updated author version, July 30). https://cisinski.app.uni-regensburg.de/CatLR.pdf
- Fournier-Facio, F., Löh, C., & Moraschini, M. (2023). Bounded cohomology and binate groups. *Journal of the Australian Mathematical Society, 115*(2), 204–239. https://doi.org/10.1017/S1446788722000106
- Grothendieck, A. (1983, with undated appended notes). *Pursuing Stacks, chapter VII: Linearization of homotopy types*. Montpellier archive, cote 134-8. https://grothendieck.umontpellier.fr/134-8.pdf
- Guetta, L. (2025). Presheaves of groupoids as models for homotopy types. *Algebraic & Geometric Topology, 25*(7), 3833–3874. https://doi.org/10.2140/agt.2025.25.3833
- Hubert, L. (2025). *Correspondances de Dold–Kan homotopiques* [Doctoral thesis, Aix-Marseille Université]. https://arxiv.org/abs/2505.08321
- Hubert, L. (2026). *A homotopical Dold–Kan correspondence for Joyal’s category Θ and other test categories*. https://arxiv.org/abs/2602.09674
- Jensen, C. U., & Lenzing, H. (1989). *Model theoretic algebra: With particular emphasis on fields, rings, modules*. Gordon and Breach. ISBN 9782881247170. Public reproduction consulted: https://www.scribd.com/document/730279707/Model-Theoretic-Algebra-Jansen
- Krause, H. (2007). Derived categories, resolutions, and Brown representability. In *Interactions between homotopy theory and algebra* (Contemporary Mathematics, Vol. 436, pp. 101–139). American Mathematical Society. https://doi.org/10.1090/conm/436/08405
- Lurie, J. (2009). *Higher topos theory*. Princeton University Press. https://arxiv.org/abs/math/0608040
- Lurie, J. (2017). *Higher algebra* (September 18 version). https://people.math.harvard.edu/~lurie/papers/HA.pdf
- Maltsiniotis, G. (2005). *La théorie de l’homotopie de Grothendieck* (Astérisque, Vol. 301). Société Mathématique de France.
- Nakamura, T., & Yoshino, Y. (2018). Localization functors and cosupport in derived categories of commutative Noetherian rings. *Pacific Journal of Mathematics, 296*(2), 405–435. https://doi.org/10.2140/pjm.2018.296.405
- Osofsky, B. L. (1968). Upper bounds on homological dimensions. *Nagoya Mathematical Journal, 32*, 315–322. https://doi.org/10.1017/S002776300002674X
- Ramzi, M., Sosnilo, V., & Winges, C. (2025). *Every motive is the motive of a stable infinity-category*. https://arxiv.org/abs/2503.11338
- Sankaran, P., & Varadarajan, K. (1990). Acyclicity of certain homeomorphism groups. *Canadian Journal of Mathematics, 42*(1), 80–94. https://doi.org/10.4153/CJM-1990-005-0
- Schwede, S. (2013). The p-order of topological triangulated categories. *Journal of Topology, 6*, 868–914. https://doi.org/10.1112/jtopol/jtt018
- Schwede, S. (n.d.). *Correction to: The p-order of topological triangulated categories*. https://www.math.uni-bonn.de/~schwede/Correction-Topological.pdf
- The Stacks Project Authors. (2026). *The Stacks Project*. Exact tags and source scopes are listed above. https://stacks.math.columbia.edu/

## Closing version note

The final LurieHTT bibliography entry was read after its locator-only update. It now includes Propositions 4.1.1.3(3), 4.2.3.14, and 4.4.2.6–4.4.2.7. The final source was rehashed as `3be56ab6ec451b6e50c72f4e3cf924653401d0ffe3dfa5f4b5d0da4d0f76dcec`, 6,660 lines. The accompanying file is `VOL_II_HOMOTOPY_I_final_nonwriter_referee_proof_scope.tsv`, with exactly one row for each of the 102 formal labels. No manuscript edit was made by this referee. The report is closed against that source, with no unresolved mathematical objection from this review.
