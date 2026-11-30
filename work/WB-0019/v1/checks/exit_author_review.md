# Exit-category proof audit — 27 November 2026

Checker: GPT-6 Astra Pro, /root/exit_categories, inherited effort not exposed. This is an author-level targeted proof check, not an independent reconstruction. No human check.

## Existing result discovered beyond the intake summary

The ledger contains E:EXIT_TOWER:C.1, C.2 and C.3. The full text in the attached sections/C.tex, lines 5–79, proves the all-stable theorem requested as open. C.2 gives the whole normalized outgoing lift category; C.3 says smooth exactly for target (0,3). This run rewrites and checks those existing results. It does not label their all-n consequence new.

## Checked points

1. E:BISITE:F.15 and E:EXIT_TOWER:A.4: checked right source cosets, conjugation compatibility, composition and EI property. The geometric input is Jansen 2023, Construction 3.18 and Corollary 6.6; her exact source was opened.
2. E:EXIT_TOWER:C.1: checked that exactly one component can destabilize; tail and bridge cannot coexist; contracting it preserves stability of all adjacent components. The image on twists is surjective and has only deletion or a two-to-one coordinate block. Surjectivity of the whole forgetful group is obtained by isotopy extension.
3. E:EXIT_TOWER:C.2: checked every object normalization, the adjustment a -> a d using a source twist, the vertical isomorphism a^{-1}, and the exact triangle equation. Morphisms are H/Delta_s, and their composition is well-defined because Delta_t lies in Delta_s for s containing t. The initial object exists in each nonexceptional case; if the bridge image is smoothed there is one object with automorphism group Z.
4. E:EXIT_TOWER:C.3 and E:BISITE:F.16: checked nonsmoothness in all stable targets using an essential curve doubled around the new point. In genus zero use partition {1,2}|{3,...,n}. No other target of an obstructing lift can have curves because its curves must lie in a translate of the two-curve source, both of which survive forgetting. Checked the opposite variance.
5. Incoming properness: checked normalization to the refinement poset. Read Kent–Leininger–Schleimer 2009, Section 2, Theorem 7.1 and proof in Section 7.2 from TeX. The peripheral additions are leaves; cutting a fixed sigma reduces to one variable component; a destabilized pair of pants has no essential refinement. No counterexample found.
6. Jansen's all-type exit result already appears in E:EXIT_TOWER:A.7. The proposed inference from failure of infima to nonexistence of an exit-category description is false. The explicit (2,1) pair in the paper was checked directly: two distinct two-edge maximal common lower bounds. This checks that part of E:EXIT_TOWER:A.2, not its entire finite-positive-case classification.
7. The locality proof is a coordinate-level consequence of C.1–C.2: H=Z^s plus Z(1,-1), with Delta_s=Z^s. It therefore identifies the global obstructing category with the normal plumbing category and cancels every spectator coordinate.

## Sources and text status

The source TeX of Jansen 2308.09551v2 and Kent–Leininger–Schleimer math/0611241v2 was read. Maltsiniotis, Asphericity structures, smooth functors, and fibrations, Proposition 3.3 and Example 3.17, was read in the author's English PDF. The all-type geometric theorem is cited as Jansen's theorem, not re-proved here.

The initial environment lacked the pdfLaTeX format and font maps; after the central toolchain repair the standalone text compiled in two passes. All eight pages of the first rendered PDF were visually inspected: no clipping, unreadable equations, or intrusive overflow. The expert reading checked the definitions and every proof in the rendered text; the newcomer reading checked the opening, variance explanations, proof overview and examples. The bibliography and method note were then corrected, rebuilt, and pages 7–8 inspected again. No overfull boxes were reported.

## Independent reconstruction

The separate worker linear_theorem reconstructed the genus-zero nonsmoothness statement without opening either inherited proof or this manuscript. Its full record is checks/reviews/linear_worker_exit_independent.md. It checked the complete lifting groupoid, including exclusion of extra fiber targets, and obtained the transitive action groupoid with stabilizer Z. This review covers genus-zero nonsmoothness only, not all-genus properness or Jansen's geometric theorem. The checker was GPT-6 Astra Pro with inherited effort not exposed; this is a same-model check, not a human or different-model check.

## Latest record-link rendering and F.17 audit

The latest record-link version of pages 7–8 was visually inspected on 27 November at approximately 08:23 UTC; layout and bibliography are legible with no clipping. The complete F.17 targeted geometric-direct-image audit, including the exact point-fibre and closed-boundary scope and the coefficient hypothesis, is recorded in checks/reviews/exit_f17_geometric_audit.md. It does not assert arbitrary exit-category pullbacks.
