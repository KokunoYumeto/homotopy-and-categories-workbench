# Local transport under empty-base functorial amalgamation

2026-11-27, 13:25 UTC. GPT-6 Astra Pro, inherited effort not exposed, agent /root/frex. This is a complete elementary deduction recorded during the remaining A.3(iii) investigation. It does not produce an exact subgroup and is not credited as strict movement on that question. The checked manuscript is unchanged. No independent proof check is claimed here.

## Comparison with the supplied results

The full supplied results directory and entry table were searched for coslices, under-categories, local exactness, exact open subgroups, base-extension transport, and functorial/exactness combinations. The relevant existing results actually read are E:FREX:A:coinvariants (A.1), E:FREX:A:open-subgroups (A.29), E:FREX:A:metrizable-umf-exact (A.23), and the fixed-base functorial-amalgamation construction in notes/ordered_vector_bridge.tex. The first two identify category exactness with smooth coinvariants and give descent to open subgroups. A.23 supplies the separate sufficient hypothesis of amenability and a metrizable universal minimal flow. No separately labelled converse from one open stabilizer under FA-empty was found among the searched records. The following is a direct consequence, not a historical priority claim or a new answer to A.3(iii).

## A categorical retract calculation

Let A and B be small categories, let U:B->A and F:A->B be functors, and suppose there is a natural transformation eta:id_A->UF. For every ring R and diagram V:A->R-Mod, there are natural maps

    colim_A V --s_V--> colim_B VU --r_V--> colim_A V

with r_V s_V=id. On a representative v in V(a), define

    s_V[a,v]=[F(a), V(eta_a)(v)].

For f:a->a', naturality gives UF(f) eta_a=eta_a' f, so this respects all colimit relations. The map r_V is the ordinary comparison induced by U: it sends [b,w] to [U(b),w]. Its composite with s_V sends [a,v] to [UF(a),V(eta_a)(v)], which is exactly [a,v] in colim_A V. Both maps are natural in V.

Consequently exactness of colim_B over R implies exactness of colim_A over R. Indeed restriction U* is exact, and colim_A is a natural retract of the exact functor colim_B U*. Alternatively, for a pointwise monomorphism V->W, if x in colim_A V maps to zero, then s_V(x) maps to zero under the injective map colim_B VU->colim_B WU. Thus s_V(x)=0 and x=r_V s_V(x)=0. Right exactness of every module colimit finishes the argument. The direction eta:id->UF is essential; a transformation in the reverse direction does not supply this retract.

For fixed Z in A, let B=(Z downarrow A), with U the forgetful functor. Its objects are actual arrows z:Z->a, and an arrow (a,z)->(a',z') is an f:a->a' satisfying fz=z'. For a B-diagram W define

    (U_! W)(a)=direct_sum_{z:Z->a} W(a,z).

An arrow f:a->a' sends the z-summand by W(f) to the fz-summand. This is the left Kan extension: the relevant comma category over each z has the terminal object (a,z,id_a). The formula also verifies the adjunction directly. Direct sums of module diagrams are exact, so U_! is exact, and

    colim_B W = colim_A U_! W.

Thus exactness of A always implies exactness of Z downarrow A, without amalgamation assumptions.

## Application of FA-empty

The precise input used from empty-base functorial amalgamation is this: for each fixed Z, there is a functor F_Z:A->(Z downarrow A) with natural embeddings eta_X:X->U F_Z(X). It is functorial only in X. No functoriality in Z, symmetry, simultaneous amalgam of several variable factors, or set-theoretic disjointness is used in the retract calculation.

The preceding two calculations therefore give, for every coefficient ring R,

    A is R-exact if and only if Z downarrow A is R-exact.

The implication from right to left has a direct finite-family formulation. Given a_i:P->Q, apply F_Z. If a finite R-linear combination t of arrows out of F_Z(Q) has augmentation one and satisfies t F_Z(a_i)=t F_Z(a_0), forget Z and precompose each term by eta_Q. Naturality gives

    t eta_Q a_i = t U F_Z(a_i) eta_P
               = t U F_Z(a_0) eta_P
               = t eta_Q a_0.

The resulting combination has augmentation one, including if identical arrows combine. This is a transport of one already available simultaneous equalizer. It does not synchronize different pair equalizers.

## Interpretation for open pointwise stabilizers

In the strong Fraisse setting, fix an actual finite strong Z in M. The category Z downarrow A is equivalent to the category of finite strong substructures containing Z, with arrows extending the identity on Z. To see this, embed any abstract extension of Z into M over Z by the extension property; an isomorphism over Z identifies it with its image. Arrows between such images extend to automorphisms of M fixing Z. The directed poset of actual finite strong subsets containing Z is cofinal among finite strong supports. The same filtered-limit/coinvariant proof as A.1 therefore identifies exactness of this category with exactness of smooth R[G_Z]-coinvariants.

Under FA-empty, exactness of G is consequently equivalent to exactness of G_Z for every fixed finite strong Z. If additionally every open subgroup is some G_Z, it is equivalent to exactness of any one open subgroup. The forward implication is also already contained in A.29.

Thus a counterexample under the A.3(iii) hypotheses has no open subgroup with exact smooth rational coinvariants. By the separately cited A.23, and amenability of open subgroups, it has no open subgroup with metrizable universal minimal flow. The external metrizability theorem is only a cited input here; its complete dependency chain is not a new check event. This observation narrows how a candidate can be sought locally, but the missing existence of a suitable exact subgroup is entirely unchanged.

## A parallel finite-color calculation

When all morphisms of A are embeddings, the same functorial transport works for ordinary finite embedding Ramsey degrees. Suppose F_Z(P) has Ramsey degree at most d in Z downarrow A. For a target Q, take a witness (R,z_R) for F_Z(P), F_Z(Q) and the chosen number of colors. Given a coloring c of A(P,R), color each h:F_Z(P)->(R,z_R) by c(U(h) eta_P). An embedding t:F_Z(Q)->(R,z_R) using at most d colors gives the embedding U(t) eta_Q:Q->R. Its P-subcopies use at most d colors, because every a:P->Q lifts to F_Z(a) and naturality identifies the two colors. Hence P has Ramsey degree at most d in A.

In particular, a Ramsey coslice would force A itself to be Ramsey. This calculation supplies no bound on the degree of F_Z(P) and does not establish a Ramsey expansion from FA-empty.

## Recorded checks

The author read and checked the complete argument, including the orientation of eta, the direct-sum Kan extension, the fixed-base group interpretation and the finite-color calculation. The source comparison in line 7 was completed before assigning the scoped identity E:SMALL_CATEGORIES_AS_MODELS:FREX-LOCAL-EXACTNESS-TRANSPORT. No claim of historical priority or main-question movement is attached to that identity.

The parent /root reported a complete reading of the original lines 1–61 and a passing targeted proof check: the retract, exact coslice left Kan extension, FA-empty input, open-stabilizer interpretation and finite-color transport all hold at the stated scope. The parent had already received the method and therefore this is a method-exposed targeted check, not an independent reconstruction. A.23 and its external metrizability input remain cited rather than newly audited. Both author and parent used GPT-6 Astra Pro with inherited effort not exposed; no human check is claimed.

## General-literature screening and paper integration

At13:35 UTC, general web searches used the exact query families “exact colimits coslice functorial amalgamation,” “exact left Kan extension discrete opfibration,” and “exactness colimit retract functor.” The returned results concerned general algebraic Kan extensions, colimit exactness and standard Kan-extension definitions; no result was adopted as a new dependency of the calculation. This was a bounded search screen, not a comprehensive priority investigation or a full proof reading of every returned source. The statement is an elementary consequence of a natural retract and the standard pointwise left Kan formula, both proved explicitly above. Its staging identity records this deduction within the present project and makes no historical novelty claim.

At13:36–13:41 UTC the complete categorical, stabilizer and finite-color assertion was integrated as Proposition6.2 in the manuscript, omitting the separately cited A.23/metrizability observation. The source was freshly built twice, and the inserted text and all changed PDF pages were checked. The updated whole-manuscript review records the exact incremental scope and byte hashes. The remaining A.3(iii) existence/boundedness question is unchanged.

For the standard Kan-extension background, the author then opened Riehl's author-hosted *Category Theory in Context*, second-edition draft, https://emilyriehl.github.io/files/context.pdf, and read Theorem6.2.1, formula(6.2.2), and its complete displayed proof on printed pp227–229 (PDF pages247–249). This is a source check of the standard formula, not a broader theorem or a historical novelty claim; the explicit retract and specialization are given above. Earlier categorical prerequisites were not re-audited.

At13:46 UTC the parent read the complete inserted paper proposition and proof, affirmed the exactness assertions, and requested an explicit embedding-category hypothesis for its Ramsey-degree clause. The clause and this note now state that all morphisms of A are embeddings. The mathematical construction is unchanged. The author reread the clarification and fresh-build output; the scope of the earlier recorded root check is not enlarged to an unseen subsequent version.
