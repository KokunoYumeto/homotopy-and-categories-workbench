# Whole targeted check: exactness after fixing a finite base

Recorded: 2026-11-27T14:01:19.546289+00:00. Checker: GPT-6 Astra Pro, /root; inherited effort not exposed. This is a method-exposed whole targeted check, not an independent reconstruction. No human check.

The complete earlier research proof was read before its insertion. The complete final paper block, main.tex:790–853, was read in this final pass, including the explicit embedding hypothesis added to the Ramsey-degree clause. The mathematical claims are checked at the following scopes.

For U:B→A, F:A→B and η:id_A→UF, the map [a,v]↦[F(a),V(η_a)v] respects every colimit relation by naturality. The forgetful comparison [b,w]↦[U(b),w] retracts it because [a,v]=[UF(a),V(η_a)v]. A natural retract of an exact additive functor preserves monomorphisms; ordinary right exactness of colimits gives exactness. No finality or equivalence of U is presumed.

For B=Z↓A, the comma category computing the pointwise left Kan extension splits by the composite z:Z→a. Each component has terminal object (a,z,id_a). Thus U_!W(a) is the direct sum over z of W(a,z), with the stated transition maps. Direct sums in R-Mod are exact, and the Kan-extension colimit identity supplies the converse. This works for arbitrary small A and every coefficient ring.

For the Ramsey clause, the coloring c of A(P,D) pulls back along h↦U(h)η_P. If t is the coslice witness, naturality identifies every image of a:P→Q under U(t)η_Q with the corresponding image through F_Z(a). The conclusion requires that U(t)η_Q be an embedding. The final statement now expressly assumes all morphisms of A are embeddings; this closes the overly broad reading of the earlier small-category wording. The exactness clauses themselves need no embedding hypothesis.

In the strong Fraïssé setting, strong extensions of a fixed finite Z embed into the limit over Z; homogeneity extends their embeddings to elements of G_Z. Supports containing Z form the required directed cofinal family. These are precisely the hypotheses of the already checked coinvariant dictionary. The one-variable empty-base amalgamation supplies F_Z and η. The proof therefore identifies the exact coefficient profiles of A and its finite-base coslice, and the corresponding smooth-coinvariant exactness. It does not produce an exact open subgroup, a finite Ramsey degree, or a bounded extension of the distorted relation functional.

No remaining gap was found in this complete block. The deduction is not credited as strict movement on A.3(iii). The paper's final source SHA256 is 29b2e991b23966024b2f6d9301af35b2b9801c78660f838dd90763fb78cca9bd.
