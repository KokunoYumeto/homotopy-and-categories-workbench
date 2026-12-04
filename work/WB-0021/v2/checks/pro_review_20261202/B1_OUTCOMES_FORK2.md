# The Pro review B1: fork 2's decisions on its five finished items (2 December 2026)

Written by fork 2 (session 78d702d1), Claude Opus 5.5 (Anthropic) at effort max, on 2 December 2026, 19:0x-19:4x UTC.

**The review.** B1 (WAITING_REVIEW) was run by GPT-6 Astra (OpenAI), ChatGPT Pro mode, with the prompt
TO_SEND/PRO/12_Hexagon_self_correction/03_PRO_REVIEW_B1_WAITING_20261202, which the user sent. It started at 15:21 UTC.
This file is read from its checkpoint 04 (last write 18:21 UTC). Main filed it as
grothendieck_archive_transcription_20261110/research_returns/WAITING_REVIEW_checkpoint_04_20261202T1821Z_unzipped. Fork 2 first
worked from an extract of its own; all 500 files of that extract were byte-identical to the filed folder, and the extract was
then removed. Items 1-6 of 20 are finished, all gates passed. Five of the six are fork 2's held papers; the sixth, E_ABELIAN_DESCENT, is not fork 2's.

**The rule we follow.** The user, 2 December 2026, P10697: "Check your stuff again against our concerns. If you hold by
your claims, let us know, but then show it more clearly. If you don't, then change them to our ideas or something better."
COMMITMENTS C124 adds: post each paper in the text Pro approved or revised, never before.

**What we did.** Pro's revised text (next_version/paper.tex) is the base of every new text. On top of it we made only the
changes listed below. Each is a decline or a hold, with its reason, and each goes back to Pro. The new texts are in each
folder's src/paper.tex. Also in src/: B1's text (paper_B1_cp04.tex) and our queued text (paper_before_B1_20261202.tex).
The script is apply_b1_cp04_fork2.py, which requires every replacement to match exactly once.

**Builds.** All five texts were built with three pdflatex passes (scratchpad build_b1_texts.py):
- page counts: 13, 13, 7, 11 and 17;
- no overfull box, no undefined reference or citation, no error;
- the page carrying each change was rendered and looked at.

**Kinds of change.** Four kinds recur below:
- **RULE (naming).** B1 writes its own name and the 1 December audit's name as "GPT-6 Astra Pro (OpenAI; separate mode and
  effort setting not exposed by the runtime)". We write "GPT-6 Astra (OpenAI), ChatGPT Pro mode". The reason:
  - The user's standing rule (Documents/AGENTS.md, "NAME THE EFFORT SETTING WITH EVERY MODEL") names ChatGPT Pro runs that
    way.
  - The mode is the one the user selected in the ChatGPT interface when sending the prompt. The prompt folders under
    TO_SEND/PRO record that choice. The model's runtime cannot see it, so the runtime's silence is no evidence against it.
  - B1's clauses "restored the earlier/documented runtime attribution" are dropped with the restoration.
- **DATE.** B1 dates a text by its revision day, 2 December 2026, not by a planned posting day. We accept that.
  - The printed date, the comment line and WB_SPEC "date" are all 2 December 2026.
  - For H01, B1 kept "planned for 3 December". We use B1's own principle there too: Version 3, 2 December 2026.
- **FIRST POSTING.** POWERSUMS and RIT have never been posted. B1 calls its revision "Version 2" ("Reviewed version 2").
  - A reader of the first posting would look for a version 1 that never existed. So we label them Version 1.
  - The closing paragraph says that the review came before the first posting.
- **RECORDS.** Where B1 says our programs or records "were not supplied" or "were not found", it could not see them.
  - Our programs are in each folder's checks/. The records builder pushes them to the workbench at posting (WB_SPEC
    own_checks, published as fork2/).
  - We now push B1's own programs and review files too (pro_review_20261202/).
  - The text points to both folders.

## 1. E_00938_v3_AUDIT (hexagon:2611.00938, version 3; WB-0005)

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| diff-hunk-1/date | revise to 2 Dec | ACCEPT | DATE |
| diff-hunk-2/runtime-identity | restore "GPT-6 Astra Pro (...not exposed)" | DECLINE | RULE (naming); B1's added closing sentence kept, renamed, without "restored the earlier runtime attribution" |
| diff-hunk-3/workbook-version | accept | as B1 | B1 accepted our change |
| c01 height-two recursion, BK ramification, Boxall odd p, Katz pages, workbook credit | accept | as B1 | no change |
| c01/BK-equality-attribution | revise: say that the h=e=1 exception corrects the cited source, with the Legendre line | ACCEPT | B1's proof re-derived (see the note below) |
| new/workbook-permalink | add the full-commit source URL | ACCEPT | raw file at commit 7d46051bd121... resolves (HTTP 200, 20,506 bytes) |

Our check of B1's factorial proof:
- Write i = aq + r with 0 <= r < q, and s_p for the digit sum. Legendre gives v_p(i!) = a(q-1)/(p-1) + v_p(a!) + v_p(r!).
- F(i) - F(r) = v_p(a!) + a(1/e - 1/(p-1) + 1/(e(q-1))), and the coefficient of a is > 0 because e <= p-1.
- F(r) = h - 1/e - sum_j d_j (1/(p-1) - p^j/(e(q-1))). Every bracket is >= 0, and all are > 0 unless h = e = 1.
- So equality holds only at i = q-1, except when h = e = 1, where it holds for 0 <= i < p.

Possible note to the authors: Bannai-Kobayashi, Proposition 3.3, has an unqualified equality sentence. B1 read the arXiv v3 text;
the published version (Ann. Inst. Fourier 66, 2016) was not checked. Bannai-Kobayashi are not in the outreach register. This
session sends no e-mails, so the point goes to main.

## 2. E_00996_v2_AUDIT (hexagon:2611.00996, version 2; WB-0009)

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| comment and title dates | revise to 2 Dec | ACCEPT | DATE |
| runtime record | restore | DECLINE | RULE (naming); B1's closing sentence renamed, without "and earlier runtime attribution" |
| Chasse archive, Suzuki direction, locators, Gram positive definite, Obreschkoff via Chasse, Grenie-Molteni | accept | as B1 | no change |
| c01/Alpoge-Furman-credit | revise: "no trace powers enter" is false | ACCEPT | their rank-trace inequality uses tr A and tr A^2, and tr(G^2) is the Hilbert-Schmidt norm squared for Hermitian G |
| c02 "no numbered statement changed" | qualify historically | ACCEPT | three statement bodies change now |
| unconditional Theorems 1-2, Proposition 10 | revise (RH by Alpoge) | ACCEPT | RH is a theorem (Alpoge, 20 Nov 2026; Lean-checked); T>0 and Xi(T) != 0 kept |
| local heat index range 0 <= 2r <= m | revise | ACCEPT | a term a^r eps^s carries q^(2r+2s); for 2r > m it starts above q^m |
| heat-limit constant > 4.5e24 | add | ACCEPT | Platt-Trudgian: all zeros up to 3.000175e12 are simple, so gamma_* > 3e12 (or infinity) |
| Suzuki local credit (arXiv:2611.33001v1) | add | ACCEPT | arXiv title checked: "The local Weil explicit formula and related structures" |
| companion cross-reference | add | DECLINE for this version | see below |
| Suzuki v1 pin | add | ACCEPT | |

Why the companion reference is left out:
- The "companion manuscript" (Arithmetic certificates for simplicity and separation of the Riemann zeros, after Suzuki;
  SER_ALPOGE_I paper I) is not public.
- By the decision of 2 December, 01:3x UTC (POSTING_FORK2_20261202.md; E_ALPA_01_ARITH_v2 halted), it becomes Hexagon
  version 3 of this same paper. A reference from version 2 to its own next version, given as a file in "the supplied review
  corpus", cannot be followed by a reader.
- Version 3 carries those results itself. The point goes back to Pro through the ALP_A series' next prompt.

## 3. E_CXA_08_POWERSUMS (new paper; WB-0127)

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| M1 cubic certificate | hold (retained) | as B1 | B1 reproduced 336 / 8,564,818 / 2690 with two exact-cover programs |
| C1 version and review credit | Version 2, B1 named "not exposed" | DECLINE (label and name) | FIRST POSTING; RULE (naming) |
| C2 priority: the AY antecedent | revise | ACCEPT | Amanov-Yeliussizov's Corollary 8.5 and the proof of 8.7 give a weaker quadratic bound after restriction; the "nothing more was known" sentence was false (no priority claims) |
| C3-C9, C11-C13, C15-C17 | revise | ACCEPT | determinant-character power, IK Theorem 4.2's condition, CMS Theorem 5 with RH (e_D(n) <= n(N + (22/25) sqrt(N+1) log(N+1))), BI Corollary 7.2, slice-lexicographic signs, hyperpfaffian normalization, Dirichlet GRH discharged, BI Remark 3.13, Latin-square locators, Glynn's theorem cited instead of re-proved, versions pinned, label, "groups" not "rows" |
| C10 computation provenance | remove "programs available in the workbench" | HOLD, shown | RECORDS: checks/sc.cpp, sc2.cpp, in_22.txt, out_22.txt, search12.py, wedge_check.py, admissible.py and drive.py exist and are published as fork2/; B1's reproducibility/ (93 files) is now published as pro_review_20261202/ |
| C14 specified smaller examples | replace | ACCEPT | the inputs of our n = 11, 15, 18, 20, 21 counts were not kept; B1's prefix fixtures are reproducible; the text now says "an earlier, unposted draft" |

## 4. E_CXB_08_RIT (new paper; WB-0126)

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| RIT01-RIT04 | hold (correct) | as B1 | |
| RIT05-RIT14, RIT16 | revise | ACCEPT | below |
| RIT15 computations | "programs and fixtures not supplied and not found" | HOLD, shown | RECORDS: below |
| NEG_NIGHT catalogue wording, ResearchCatalogue bibitem | "supplied catalogue", internal path | DECLINE (wording), credit kept | below |
| version label, review paragraph | "Reviewed version 2", "not exposed" | DECLINE | FIRST POSTING; RULE (naming); "replaced undocumented experiment claims" becomes "added explicit reproducible test suites" |

What we accept from RIT05-RIT14 and RIT16:
- the O(k)-bit classical sampler and the single-class sampler under the established Dirichlet GRH;
- Siegel and Blömer cited instead of re-proved;
- D = 1 handled, and the field-construction bounds;
- the mixed-local bridge;
- the scopes of run NEG_NIGHT that our text had dropped, restored: defined divisions (NN-C052) and exact-zero registers
  (NN-C051). This is the kind of cut the user asked Pro to catch;
- PosSLP with v = u - 1;
- the 31/32 half-plane kept apart from Dirichlet GRH;
- BPSW discharged, with the algorithm locators;
- provenance.

RIT15, our hold:
- Our four suites' programs and output exist: checks/rit_check.py, rit_check.out, rit_attack.py, det_test.py. They are
  published as fork2/.
- B1 wrote suites of its own; they are now published as pro_review_20261202/ (34 files).
- The text now names both folders.

The NEG_NIGHT credit:
- B1 credited the run's statements NN-C048, NN-C051 and NN-C052 to "the supplied research catalogue". It cited an internal
  file path, and said the proofs were not supplied.
- The run did prove them: NEG_NIGHT checkpoint 15, paper_parts/checked.tex. NN-C048 is stated at line 8948 with its proof from
  line 9018; NN-C051 at 10247, proof 10299-10611; NN-C052 at 10668, proof from 10828.
- The text now says "stated and proved in run NEG_NIGHT". The statements and proofs are published with the records as
  neg_night/NEG_NIGHT_NN-C048_C051_C052.tex (lines as the run wrote them).
- B1's caution stays: "No factorization-free Las Vegas extension is claimed here."

## 5. E_H01_DELIGNE_v3 (hexagon:2611.00789, version 3; WB-0001)

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| source and title dates | "planned release 3 Dec" | DECLINE (form) | DATE: Version 3, 2 December 2026 |
| historical identity (1 Dec audit) | restore verbatim, drop our added check sentence | DECLINE / HOLD | RULE (naming); our check sentence kept: Claude Opus 5.5 at effort max checked the new proof, the counterexample to necessity and Lafforgue Corollaire VII.8 on 1 and 2 December. The check is recorded in WB_SPEC "mine" and goes to the records page at posting; the text now says so |
| Weil II 3.3.10, Lafforgue scope, sign condition, twist continuity, Gauss remainder, SGA 4 1/2 locator, Alpoge pp. 2-3 locator, scans of cote 16 (Archive16), computations, semisimplicity | revise or accept | ACCEPT | grothendieck.umontpellier.fr/16.pdf resolves (application/pdf) |
| F24 finite signed spectra | add | ACCEPT | proof followed (below) |
| current provenance | B1's sentence | ACCEPT, renamed | RULE (naming); "restored the documented audit attribution" dropped |

The F24 proof, followed step by step:
- The k-th power of the modulus-R part has a nonzero spectrum, by the Vandermonde determinant. Its real coefficients sum to
  (sum c_j)^k >= 0, so one of them is positive.
- E's coefficients are >= 0, so they cannot cancel it.
- So the largest modulus with a nonzero coefficient is >= R^k. The pole argument gives R^k <= A^k e^(eta_k), and R <= A
  follows.
- Both examples check out: M_n = R^n - (-R)^n vanishes on even n; for M_n = i R^n with k = 2 mod 4, M_n^k + R^(kn) = 0.
- The intake GCT_NSRH cp03 exists in the public repository at commit ae80d3c8 (9,923 bytes; the repository is public).

## 6. E_IA_00B_SHADOWS (new paper; WB-0125). From B1's checkpoint 05: item 7, finished 19:05 UTC; applied 19:2x UTC

Base: B1's next_version/paper.tex. Script: apply_b1_shadows_fork2.py. It reads main's filed checkpoint 05 when that exists,
otherwise the ZIP in place.

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| P7-E-boundary | revise: q=1 is a counterexample; require an integer q>1 prime to 6 | ACCEPT | see below; an error in my statement |
| P7-E-generation, P7-F, P7-rem-p, P7-A-iv, P7-B-group-and-orbits (exactly 18 images), P7-definitions, P7-D-ii, P7-quadratic-examples, P7-IK-credit, P7-NS-RelIV-credit, P7-source-versions, P7-lem-deg2 ("This is known" removed) | revise | ACCEPT | proofs completed, credits and sources made precise |
| P7-D-v | add Theorem D(v): the arithmetic-shadow index for prime conductors up to 241, via the totally-real Dedekind theorem (three published inputs, stated) | ACCEPT | a new application that Pro chose; its scope and inputs are stated in the text |
| P7-lem-forget, P7-A-i-iii, P7-B-elliptic, P7-B-pentagon, P7-C, P7-lem-cyclic, P7-D-i, P7-D-iii, P7-D-iv | hold (correct) | as B1 | |
| P7-historical-computations | drop the run's search totals (1946 kernels, ten fakes) and the unspecified detectors | ACCEPT | they were the 13 November run's own reports, which the run's records do not let anyone replay; the text keeps the credit |
| P7-current-computations | replace the computation paragraph by its own explicit checks | ACCEPT, with a HOLD | RECORDS, below |
| P7-review-provenance, version label | "Original version 1; reviewed version 2", "GPT-6 Astra Pro (... not exposed)", "does not recertify the old run" | DECLINE | FIRST POSTING; RULE (naming); main's second reading is a check event in this work's records (WB_SPEC others), so the text says so |

Why q = 1 breaks Theorem E: N^(1) is all of PB_3. Then N_ord = 1 and F_2 lies in N, so GT(N^(1)) is trivial, while
Gal(Q(zeta_4, 2)/Q) = Gal(Q(i)/Q) has order 2.

The RECORDS hold for the computation paragraph:
- My programs exist in checks/: fake_shadow486.py, gt1458.py, nine_division.py, cyclic_shadows.py, modular_shadows.py,
  psl_shadows.py and others. They are published as fork2/ and listed as check events.
- The text now says that they exist (folder fork2/), next to B1's programs (folder pro_review_20261202/, 86 files).
- "The underlying reports ... remain documented in the review records" now points to the published folder
  pro_review_20261202/.
- B1's closing sentence "replaced unreplayed computational anecdotes by ..." becomes "added separately checked explicit
  calculations". The anecdotes it removed were the run's, not ours.

## 7. E_IA_00_GT2 (new paper; WB-0124). From B1's checkpoint 06 (main's filed folder): item 8, finished 19:42 UTC; applied 20:03 UTC

Base: B1's next_version/paper.tex. Script: apply_b1_gt2_fork2.py.

| B1 item | B1 verdict | ours | reason / check |
|---|---|---|---|
| P8-closing-coordinates | revise: B_sigma,k confuses Magnus and exponential coordinates; use b_sigma,k for even k >= 2 | ACCEPT | an error in my closing remark |
| P8-irregular-primes | revise: the blanket claim for every irregular prime is not proved by the sources; restrict to the weight-12 congruence at 691 | ACCEPT | my over-statement |
| P8-definitions, P8-W (Willwacher v4 Thm 1.3 credit), P8-leading, P8-Mahler, P8-abvar, P8-tower, P8-Markshaitis-remark, c04 (Soule bridge), P8-source-locators | revise | ACCEPT | arguments made explicit, credits and sources made precise |
| P8-A, P8-C, P8-low, P8-jet, P8-gen, P8-free, P8-K, P8-depth, P8-profinite-remark, P8-Soule-every-choice | hold (correct) | as B1 | |
| P8-series-computations, P8-rational-lattice-computations, P8-F2-computations | revise: new explicit fixtures, not "recovered historical programs" | ACCEPT the new fixtures; HOLD on ours | RECORDS: below |
| P8-prior-credit | cite the catalogue entry exactly; do not claim its proof file was read | ACCEPT the credit, DECLINE the internal path | below |
| P8-review-provenance, version labels | "Reviewed version 2", "GPT-6 Astra Pro (... not exposed)", "historical records supplied with this manuscript" | DECLINE | FIRST POSTING; RULE (naming); review-internal wording |

RECORDS:
- My programs exist in checks/: gt2_jets.py, grt_weights.py and ihara_index.py, with grtfast and its output by main. They are
  published as fork2/ and listed as check events.
- B1's sentence that the workbench snapshot "did not identify the programs" now says the programs are kept with the records
  (fork2/), beside the review's own (pro_review_20261202/, 57 files).

The credited theorem:
- It is Theorem fr-uniform-dyadic-saturation of run GT_AFTER_H17, in its final of 25 November, file
  primitive_arithmetic_saturation.tex. The statement is at line 22 and the proof at lines 295 and following.
- The whole file is published with the records as earlier_runs/GT_AFTER_H17_primitive_arithmetic_saturation.tex. The citation
  points there, not to an internal path.
- The SHADOWS citation reads "version 1", matching that paper's label.

## 8. E_IIIA_01_PERIODS_v2 (2612.00002 v2) and E_IIID_04_HENSEL_v2 (2612.00026 v2). From B1's checkpoint 07: items 9 and 10, finished 19:59 and 20:20 UTC; applied 21:2x UTC (clock read)

Base: B1's next_version/paper.tex. Script: apply_b1_cp07_fork2.py. Source: applied at 21:2x UTC from the ZIP in Downloads, read in place; main filed it as research_returns/WAITING_REVIEW_checkpoint_07_20261202T2037Z_unzipped, and at 21:39 UTC both items' next_version/paper.tex and every review and reproducibility file there were byte-identical to what the folders carry, so the script, which prefers the filed folder, gives the same texts.

PERIODS:
- ACCEPTED:
  - the explicit source and target coordinates of Ellenberg's normalization (x = u^2 X, y = u^3 Y);
  - the family-scope qualification restored (no large-exponent Fermat hypothesis), with credit to Ellenberg after Darmon;
  - the 30 November checks belong to the first version, not "the present revision";
  - the bibliography;
  - the new exact checks.
- DECLINED:
  - the naming, by RULE;
  - "planned release": the text is posted on 3 December, so it reads Version 2, 3 December 2026;
  - "restored the documented historical attribution".
- HELD: our sentence that Claude Opus 5.5 at effort max opened Ellenberg's preprint and redid the comparison on 1 December. It is in
  WB_SPEC "mine" ("Opened on 1 December 2026: J. S. Ellenberg, preprint of 22 July 2003, Section 4, equation (4.7) ..."). The text
  now says the check is in the records.

HENSEL:
- ACCEPTED:
  - the plural runs, with the 19 November antecedents at their scope;
  - the unauthenticated 24 November adoption date omitted. Our run sheet records that run, but a date that is not in the paper's
    own records is not worth a hold;
  - Devadas: DOI, arXiv v4 pinned, published p. 1553;
  - the new identity program.
- DECLINED: the naming, by RULE; "planned release" (date as for PERIODS); "refined the historical attribution" is reworded.
- HELD: our sentence that Claude Opus 5.5 at effort max checked the 1 December additions at their sources. It is in WB_SPEC "mine"
  ("Opened on 1 December 2026: Stacks Tags 0A02, 0AGU, 0ALJ, 03QP, 015Z, 0FWU; de Jong; Devadas ...").

## 9. E_II_CP2_v2 (2611.01426 v2). From B1's checkpoint 08: item 11, finished 20:48 UTC; applied 21:48 UTC (clock read)

Base: B1's next_version/paper.tex. Script: apply_b1_cp08_fork2.py (the ZIP in Downloads, read in place, until main files checkpoint 08;
the script then prefers the filed folder). Posting day 4 December 2026: main, 21:3x UTC, keeps 3 December at the 24 numbered postings
('anything later goes to 4 Dec').
- ACCEPTED:
  - the new Proposition (known size bounds and monoid classification), imported from the earlier record FINMON_CP2 (pinned checkpoint 27
    PDF, 373 pp.; Theorems 1.37 p. 30, 1.93 p. 67, 1.395 pp. 286-287). I opened the three theorems at those pages: the proposition
    states exactly them, with this paper's upper constructions (22 arrows; the 32-arrow five-object acyclic model). The record's newest
    checkpoint (102, 28 Nov) still states 19 <= n <= 22, so nothing cited is superseded. The pinned public link answers (HTTP 206 on a
    range request, 21:45 UTC);
  - the abstract and the closing discussion rewritten to that scope; the acyclic theorem's old disclaimer replaced by the cross-reference;
  - the paragraph 'Earlier lower bounds and classification' (the censuses cited, not rerun);
  - the reproducibility package (5 programs, 6 exact outputs, receipts) into the records.
- DECLINED:
  - the naming, by RULE (both places);
  - "planned release": the text is posted on 4 December, so it reads Version 2, 4 December 2026;
  - "restored the documented historical reviewer identity".
- HELD: our sentence that Claude Opus 5.5 at effort max checked the corrected locators in the cited version on 1 December. It is in
  WB_SPEC "mine" ("Opened on 1 December 2026: arXiv:2611.09718v1 (PDF), Proposition 3.4 on p. 13 ..."). The text now says the check is
  in the records.
- METADATA: the abstract as in the text; the comments' first sentence (version note) rewritten for the proposition; provenance adds the
  review and my check of the cited theorems.

## What goes back to Pro

Every DECLINE and HOLD above, as a referee's note with its reason.
- They ride in each series' next write-up prompt, which fork 3 builds:
  - ALP_A for 2611.00996;
  - CX_A and CX_B for POWERSUMS and RIT;
  - ALP_B for 2611.00789;
  - VOL_III_B2 (prompt 09) for 2611.00938.
  - VOL_II (homotopy and categories) for 2611.01426 (CP2).
- None of them is a mathematical claim cut. They concern the naming rule, version labels, dates, references to non-public
  files, and records Pro could not see.

## Before posting

1. Compare B1's final with checkpoint 04 for these five items. If an item changed, apply the change and record it here.
2. Post in the run sheet's order, counting the day's commits first: task_notes/POSTING_FORK2_20261202.md.
3. Before each commit:
   - refresh HEXAGON_METADATA (abstract and comments) from the new text;
   - set the WB_SPEC date (done: 2 December 2026);
   - check the publish list of WB_SPEC own_checks.
