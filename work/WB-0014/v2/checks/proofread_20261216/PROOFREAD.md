# Proofread of E_T1_L2BETTI_v2: the next version of hexagon:2611.01043

Text: 773ef59f4a70799859cb96dbf978fae3054d15b728b421f359d313218f6e396d
Read by: Claude Opus 5.5 (Anthropic) at effort max: the whole text by fork 1 of main (session 5c7e951b) on 15 Dec 2026 (SHA-256 then a83de2e5ac4d3aee3cee4bca5acdd3059df8060053b2b19e74863412c981ee87); the changed text, by fork 4 (session 141d0cd7) on 16 Dec 2026
Date: 2026-12-16 (this text); 2026-12-15 (the whole reading)
Verdict: matches

Precise reading by Claude Opus 5.5 (Anthropic) at effort max, in place of Gemini's: main's answer (b) of 15 Dec 2026, 21:19 UTC.
The rewrite was read line by line against the posted version 1, as GEMINI_in_049 asks: every step of every proof of Sections 2 and 4
checked, the cited statements on disk opened, every problem listed with its fix, the authorship measured by a diff. Then the whole
proofread against WHAT_MATHEMATICIANS_CARE_ABOUT.md. The reading ran from 23:05 to 23:25 UTC on 15 Dec 2026.

## 16 Dec 2026: the earlier special cases in Section 1.3 (fork 4, session 141d0cd7, Claude Opus 5.5 at effort max)
At main's requests of 16 Dec 2026 (13:2x and 13:27 UTC), after the prior-work search of the repositories (LITERATURE_REPOS.json,
reviews by fork 4) found two earlier special cases of Theorem A that Section 1.3 did not name.
- Added after the Davis-Okun sentence: Okun-Schreve [OS, Theorems 4.16 and 4.17, pp. 2566-2567] (Singer's conjecture for groups of
  type VF with a hierarchy of dimension at most four, e.g. closed Haken 4-manifolds, and for Coxeter groups with nerve a triangulation
  of S^3; opened in the published PDF, AGT 16 (2016), pp. 2549-2569, at pp. 2550, 2561, 2566-2567: Theorems 4.1, 4.16, 4.17 and the
  introduction's account of Haken n-manifolds); Di Cerbo-Hull [DCH, Theorems 3 and 4] (extended graph manifolds with at least one
  real-hyperbolic piece, pure complex-hyperbolic higher graph manifolds, residually finite fundamental group; opened in
  arXiv:2108.09236v4, p. 3, the statements and the abstract; the published version, Contemp. Math. 816 (2025), 123-150, not
  opened, so the theorem numbers are the arXiv's); Lueck's theorem on mapping tori [L, Theorem 1.39] (the book not opened; the number
  as D. Kielak cites it, arXiv:1809.09386v2, Section 2: "a celebrated theorem of Lueck [Theorem 1.39]").
- References [OS] and [DCH] added; [L] now also names Theorem 1.39; the authorship paragraph names this addition.
- Read: the changed paragraph of Section 1.3, the three bibliography entries and the authorship paragraph, in the TeX and in the
  rebuilt PDF; each sentence states the cited result in its authors' terms and claims nothing beyond it. The rest of the text is the
  one fork 1 read on 15 Dec (diff: these edits only).

## Who made the rewrite
The text is the audit run AUDITS_2's (GPT-6 Astra (OpenAI), ChatGPT Pro mode, 9-10 Dec 2026; final of 10 Dec 13:51 UTC,
items/CJ_080/AUDITS_2_20261209_CJ080_v2.tex), staged by Gemini 4 Neon (Google) at extra high effort on 10 Dec. Gemini's staged text
keeps 97.8% of the run's words; its own changes were cosmetic (macros expanded in the abstract, \v{C}ech, two PDF bookmarks, bold
volume numbers, an authorship section in place of the closing CC0 lines, the order of the references). The run kept 63.5% of
version 1's words.

## What the rewrite cut, and what this reading restores
- Version 1's Table 1 (the 38 numbered statements of Sections 3-10 of [O], each with the hypotheses (G0)-(G5) and earlier statements
  its proof uses directly): RESTORED, unchanged, with its two introducing sentences. It is the evidence for the paper's own
  contribution, the claim that Sections 3-10 call on Section 2 of [O] only in the five listed places; a reader checks that claim
  statement by statement with it. Version 1's independent check compared it with the manuscript's PDF and source and corrected five
  rows; that corrected table is the one restored.
- The sentence that in January 2026 the vanishing of b_1 was described as unknown even for closed negatively curved manifolds of
  dimension at least four (Di Cerbo, Hunter and Thrasher, arXiv:2601.08804, the introduction; opened by version 1's checker):
  RESTORED in Section 1.3, with its reference. It tells the reader what the theorem adds.
- Subsection "The check" and section "Provenance and checks": cut, as production notes; their content on who checked Sections 3-10
  of [O], and what behind Bowditch's Lemma 1.4 was not opened, is now in the authorship paragraph.
- Subsection "Status" ("should be cited with that condition"): left out (the rule of 7 Dec 2026: a written proof is not a condition);
  the authorship paragraph says that no human has checked Sections 3-10 of [O].
- Remark "What Sections 3 and 4 use": left out; its first sentence can be read off the table and its second points to an unpublished
  note.
- Section 1.1: version 1 proved the two properties of the von Neumann dimension it uses (polar decomposition and Parseval); the
  rewrite cites Luck's Theorem 1.12 for them. Kept: the run's FINDINGS row says it inspected Luck's Theorems 1.12, 1.35(9) and 1.59
  and Example 1.36 at the pages given; this reading has not opened the book.

## Problems found, with fix
1. Title: "First L^2-Betti vanishing for finitely presented PD(n) groups, n>=3, from OpenAI's boundary argument" named a topic. Now
   it states Theorem B, with the credit: "The first L²-Betti number vanishes for finitely presented Poincaré duality groups of
   dimension at least three, after OpenAI's boundary argument".
2. Authorship paragraph: it said that GPT-6 Astra "wrote the body of the paper" and that Claude Fable 5.2 "contributed to the
   exposition". Version 1's records say the opposite: the run found the mathematics (22-23 Oct) and Claude Fable 5.2 at effort max
   wrote the text (25 Nov); GPT-6 Astra shortened it in the audit run. It also said Claude Opus 5.5 at effort high "wrote the
   projective-resolution duality repair in Lemma 2.10"; its repair R2 was the wording of two compressed steps. It named no check of
   Sections 3-10 of [O] and no place for the records. Rewritten.
3. Author line and AI systems: Gemini 4 Neon and this reading added (Claude Opus 5.5 at effort high and at effort max); date
   "December 2026".
4. Davis-Okun: "arXiv p. 53" is the printed page of Geometry & Topology 5 in the arXiv copy; now "p. 53". Opened: DO_math0102104.pdf,
   Theorem 11.3.2 on printed p. 53 ("Suppose S is a GHS^{n-1}, n >= 3. Then beta_1(S) = beta_{n-1}(S) = 0").
5. The metadata's records link pointed at the hub; it now points at the workbench, as the paper does.

## Checked by hand (all hold)
- Lemma 2.1: finite presentation from the 2-skeleton; torsion excluded by the finite free resolution over a cyclic subgroup of prime
  order (H^{2r}(C;Z) = Z/p); finiteness excluded by duality with V = F_2 (H_n(Q;F_2) = H^0 = F_2 for contractible Q).
- Lemma 2.2: w acts trivially on F_2-vector spaces; Shapiro's lemma from k[G/J] = kG (x)_{kJ} k.
- Corollary 2.3: H_{n-1}(1;k), H_{n-2}(1;k), H_{n-1}(Z;k) vanish for n >= 3.
- Lemma 2.4: Phi(a)(c) = sum_g a(g^{-1}c) g is a bijection from finitely supported cochains to Hom_{kG}(C_i, kG) (coefficient of 1)
  and Phi(da) = Phi(a) o d; an edge where f changes meets A; f - u constant contradicts the two infinite components.
- Lemma 2.5: c(gh) = c(g) + g c(h) mod 2 (a path's edge chain mod 2 is the geodesic's, a tree has no cycles); |c(g)| <= 2|v|;
  bounded orbit, fixed centre, no inversion, fixed vertex.
- Corollary 2.6: two-ended subgroups of a torsion-free group are infinite cyclic (Wall's Lemma 4.1).
- Lemma 2.7: the lifts f_i, g_i and the homotopies h_0, h_1 (d(g_1 f_1 - 1 - h_0 d) = (g_0 f_0 - 1 - d h_0) d = 0); on completions the
  maps preserve kernels and closures of images, g_1 f_1 - 1 maps ker d_1 into im d_2; bounded equivariant bijection of reduced homology.
- Lemma 2.8: D = ker d_1 (simply connected), D_0 = closure of im d_0, orthogonal complement = real harmonic 1-chains, complexified.
- Lemma 2.9: the cap-product chain map is a homology isomorphism of bounded free complexes, so a chain homotopy equivalence; the dual
  boundary is U_w d* U_w with U_w(delta_g) = w(g) delta_g, and U_w g = w(g) g U_w, U_w delta_1 = delta_1, so von Neumann dimensions are
  preserved; harmonic 0-chains are constants, zero for infinite G.
- Lemma 2.10: negative degrees of the reversed dual split off; D and the twisted resolution are two projective resolutions of Z^w;
  Hom(L,ZG) (x) V = Hom(L,V) for f.g. projective L; for a bounded idempotent E with range H, P_H restricted to ran E* and E* restricted
  to H are inverse (<P_H E* y, z> = <y, Ez> = <y, z> for z in H; <E* P_H x, u> = <x, Eu> = <E* x, u> = <x, u> for x in ran E*); with
  A = e_1 A e_0 one has e_0* A* = A*, so the dual boundary becomes the Hilbert adjoint; b_0 = 0 from <xi, gx> -> 0.
- Theorems A and B from Corollary 2.6, Theorem C and Lemmas 2.7, 2.9, 2.10; the manifold paragraph (Hanner, West, Spanier; opened by
  version 1's checker at Theorems 3.2-3.3 p. 392, Corollary 5.3 p. 13, Theorem 10.2 and Remark 10.3 pp. 197-198).
- Remark 5.1: for genus g >= 2, H^2(G;F_2 G) = H_0(1;F_2) = F_2.
Not checked by this reading: Sections 3-10 of [O] themselves (followed by version 1's referees, as the authorship paragraph says);
Bowditch's and Kamiya's statements (opened by version 1's readers); Luck's book.

## Build

pdflatex, 13 pages (posted version: 14); 0 overfull boxes, the largest 0.0pt (none over 2pt); no undefined reference; no error. Title in the TeX and in the metadata agree; every citation has its entry and every entry is cited. The diff against the text of the audit run's rewrite as staged by Gemini (GEMINI_REWRITES/CJ80_PDN_L2_BETTI_VANISHING_v2/paper.tex) has 10 hunks, all intended; against the posted version, 32. First and last pages rendered (build/pg-*.png, build/pglast-*.png) and looked at.
