# Candidate: direct finite-predecessor replacements preserving coefficient conditions

27 November 2026, begun 11:11 UTC. Author: GPT-6 Astra Pro, inherited effort not exposed, /root/frex. No human check. **Candidate until a whole-proof check is completed.** No permanent result ID has yet been assigned.

## 1. Exact statement proposed

Let A be a nonempty connected small category. Assume that A is total: for every covariant set functor F, every connected component of El_A(F) is weakly contractible. Let (R_i) and (S_j) be countable families of commutative unital rings, with A exact over every R_i and nonexact over every S_j.

Then there should exist a nonempty connected small category B and a functor u:B→A such that:

1. B is total, exact over every R_i, and nonexact over every S_j.
2. B has countably many morphisms and a degree d:Ob(B)→N strictly increased by every nonidentity arrow, with only finitely many objects of each bounded degree.
3. Every slice B/b is a finite category. In particular every Hom set is finite and every endomorphism is an identity.

The construction is a replacement mapped to A, not a subcategory of A and not a claimed final functor. It does not assert filteredness, monicity of all arrows, a Fraïssé presentation, or amenability.

For total C.4 this would give an equivalence with the existence of a counterexample having all the properties in (2)–(3), by taking the R_i to be all prime fields and S_0=Q. For a disconnected ambient counterexample, first pass to a rationally nonexact connected component, as in the already checked countable-hull theorem.

## 2. Inputs and comparison search

The finite multi-target affine criterion has already been proved in full in checks/research/frex_countable_hull_reduction.md, Sections 2–3, and independently reconstructed in checks/reviews/exit_frex_countable_hull_statement_only.md. Its precise form is recalled in Section 3 below. This known input is used rather than reproved here.

The elementary subdivision inputs are Kan's Sd–Ex adjunction, the natural weak equivalence X→Ex^∞X, the Kan property of Ex^∞X, and the fact that a weakly contractible Kan complex has the lifting property for boundary inclusions. The primary machine-readable Kerodon sources were opened and their displayed proofs read: Proposition 3.3.4.8 (last vertex), Theorem 3.3.5.1 (X→Ex X), Propositions 3.3.6.7 and 3.3.6.9 (comparison and Kan property), and Proposition 3.3.7.6 (trivial Kan fibrations). Exact URLs are https://kerodon.net/tag/00YR , https://kerodon.net/tag/00Z2 , https://kerodon.net/tag/00ZH , https://kerodon.net/tag/00ZK , and https://kerodon.net/tag/00ZP . Their further cited elementary simplicial-homotopy inputs remain cited dependencies, not new independent proofs in this note.

A full-ledger block search for finite Hom sets, direct categories, finite-predecessor categories, replacements, totality and exact colimits was performed before proposing a new label. The extracted matches are outside the returned project, in tmp/frex_finite_hom_ledger_search.txt. Read the matching FREX C.12, G.12, G.16–G.18 and G.38 statements, PATHS D.7 and D.17, RESIDUE A.7, and TOTEX2 A.6. None asserts this replacement. In particular G.38 assumes a locally finite direct index; it does not construct one preserving all-module exactness and totality. The ordinary finite-category/poset replacements of homotopy types do not by themselves preserve totality for all set-valued actions. Primary web searches for exact colimits with direct/finite-Hom replacements and for countable total categories likewise produced no matching statement among the inspected sources. This is not a claim of priority.

## 3. Finite coefficient witnesses and finite obstruction seeds

For a finite quiver D labelled in a category C, let its vertices have labels c_v and its edges labels f_e:c_s→c_t. The affine criterion says that C is exact over R if and only if every such labelled finite quiver admits finitely many targets z_1,...,z_m and

\[
t_{v,j}\in R[C(c_v,z_j)]
\]

such that

\[
t_{t(e),j}f_e=t_{s(e),j},
\qquad
\sum_j\operatorname{aug}(t_{v,j})=1\quad\text{for each }v.
\tag{1}
\]

There need not be a common successor. Nonexactness is witnessed by a finite labelled quiver for which (1) has no solution.

For each negative ring S_j, choose one such obstruction in A. Replace its finite quiver by a finite category D_j of height one as follows. For every vertex v create two distinct objects v^0,v^1, both mapped to a_v∈A. Adjoin an arrow v^0→v^1 mapped to 1_{a_v}. For every original edge e:v→w adjoin an arrow v^0→w^1 mapped to f_e. There are no further nonidentity composites, since every arrow goes from level zero to level one.

If any category B mapped to A contains this labelled diagram and were S_j-exact, its affine cocone for D_j would map to an affine cocone in A. The identity-labelled edges identify the two coefficient families at v^0 and v^1, giving (1) for the original obstruction. If several targets in B have the same image in A, combine their coefficient vectors at that target. This is a contradiction. Thus retaining this finite labelled diagram under any functor to A preserves the specified failure. It does not require faithful or injective behaviour of that functor.

## 4. Finite forward extensions

A finite category C will be called direct here if its objects have a finite linear ordering in which every nonidentity arrow strictly increases position. Parallel arrows are permitted. A **forward extension** C⊂C′ means a full embedding, injective on objects, such that no arrow has source in C′\C and target in C. Both categories will be finite and direct.

Such extensions can be built by the following concrete presentation. Keep C unchanged; add finitely many new objects equipped with a strict finite ordering after all old objects; add finitely many arrows old→new or new→new increasing that ordering; and impose finitely many equations between parallel paths, all with new target. The free category has finitely many arrows because its graph has no directed cycles and has finitely many vertices and edges. Its quotient by the displayed path relations is still finite and direct.

Crucially C remains full and its old arrows remain distinct. Any path ending at an old object lies wholly inside C, since no new vertex has an arrow into C. A relation with new target can only be transported by pre- and postcomposition to another equation with new target: there is no postcomposition from its new target to an old object. Thus the generated congruence contains no new equation between paths with old target. No cancellation rule for monomorphisms is imposed or used. This last point is essential.

All constructions below use only this form of extension. Relations are imposed only when the assigned labels in A agree, so the functor C→A extends to C′→A.

### 4.1 Lifting an affine witness

Fix a functor u:C→A and a finite quiver labelled in C. Assume A is R-exact and choose a witness (1) for its image in A. For each target a_j of that witness, adjoin a distinct new terminal object z_j mapped to a_j. Adjoin the finitely many arrows from the old vertex objects to z_j appearing in the coefficient supports, and all finitely many composites needed to compare the edge equations. Whenever two of those paths have the same A-arrow, impose their equality at z_j. This is a finite forward presentation; all coefficients and augmentation identities then give (1) literally in C′.

Repeated labels or paths pose no difficulty: the quotient only merges equal A-labelled paths, and the push-forward of each coefficient vector is exactly the chosen vector. The original edge equations in the free R-module on A-arrows are therefore valid after the corresponding merges in C′.

### 4.2 Connecting the base without arrows back into it

Assume A connected. For old objects x,y∈C, choose a finite zigzag in A from u(x) to u(y). Adjoin a new copy of every vertex of this path, with each arrow oriented as in the path, and arrows x→x′ and y→y′ labelled by identities at its endpoints. The new path graph has no directed cycle, and all its vertices can be topologically ordered after the old objects. The resulting finite forward extension connects x and y in the underlying undirected graph. The same construction connects each newly added object to a fixed old root. This changes connectivity of the base, but makes no claim that the left Kan extension of a constant set functor stays constant.

## 5. Finite left Kan-extension label lifting

This is the main categorical extension lemma.

Let C be finite direct, u:C→A a functor, G:C→Set a functor, and write H=Lan_u G. Let P be a finite poset and P_0⊂P a lower ideal (a sieve). Suppose given functors

\[
a:P_0\to\operatorname{El}_C(G),
\qquad
b:P\to\operatorname{El}_A(H)
\]

whose restrictions agree under the canonical functor El_C(G)→El_A(H). Then there is a finite direct forward extension i:C⊂C′, a functor u′:C′→A extending u, and a functor

\[
\widetilde b:P\to\operatorname{El}_{C'}(\operatorname{Lan}_iG)
\tag{2}
\]

extending a on P_0 and mapping to b under the canonical left Kan-extension comparison. Finitely many equations and arrows suffice.

**Proof.** First adjoin a distinct new object [p] for every p∈P\P_0. For p∈P_0 its prescribed base object a(p) is already in C. Adjoin the arrows of P, identifying its P_0 diagram with its given base functor into C, and impose the composition relations of P. Since P_0 is a sieve, no arrow of P goes from a new object to an old one. The poset order on the remaining objects is acyclic. Consequently this is a finite forward presentation. A functor to A is prescribed by the base of b.

For every p∉P_0, its H-element b(p) is represented in the pointwise Kan colimit by one pair

\[
(c_p,g_p),\qquad g_p\in G(c_p),\qquad
r_p:u(c_p)\to u'([p]).
\tag{3}
\]

Adjoin a new arrow \(\rho_p:c_p\to[p]\) labelled r_p and use its image of g_p as the element at [p] in Lan_iG. For p∈P_0 use its already prescribed G-element, represented by the identity at its old base object. Fullness of C⊂C′ identifies Lan_iG with G on C.

It remains to arrange the finitely many element equalities along arrows p→q of P. If q∈P_0, then p∈P_0 and this equality already holds in G. Suppose q∉P_0. In H(u′([q])), the image of the chosen representative at p and the chosen representative at q are equal, because b is a functor. Equality in this ordinary set colimit is witnessed by a finite zigzag. Explicitly, each elementary step uses an arrow h:c→c′ of C and a label v′:u(c′)→u′([q]), with

\[
v=v'\,u(h),\qquad g'=G(h)(g).
\tag{4}
\]

It identifies the representative (c,g,v) with (c′,g′,v′), in either direction. Choose a finite such zigzag for each required equality.

Adjoin finitely many arrows \(\rho_v:c\to[q]\) corresponding to all representatives in these zigzags. For each step (4), impose

\[
\rho_v=\rho_{v'}h.
\tag{5}
\]

Also identify the first representative arrow with the composite of the P-arrow p→q and the chosen representative arrow at p (or with that P-arrow when p is old), and the last representative arrow with the chosen arrow at q. All these are equations between paths with target the new [q], and they are valid after applying u′. Applying Lan_iG to (5) gives the desired equality of representative elements because the equality involving G(h) in (4) already holds in G. Thus the chosen elements define (2).

There are finitely many arrows of P and finitely many selected steps in each zigzag, so the extension is finite. Every added generator outside C goes to a new vertex or follows the poset order among new vertices, and every imposed relation has new target. Section 4 proves that no old arrow is collapsed and that C stays full and a sieve. The construction therefore has all the claimed properties. □

No injectivity of u, of the Kan unit G→u*Lan_uG, or of a map from G to a later functor has been assumed. All collisions after Kan extension are handled by the explicit finite chains (4)–(5). No Kan label is required to be represented by a generator of a presentation of G: any one element of some G(c) is a legitimate representative.

## 6. Finite relative fillings by subdivided simplices

For s≥1 and n≥2, let P_{s,n} be the finite face-chain poset with

\[
N(P_{s,n})=\operatorname{Sd}^{s}\Delta[n].
\]

Let P^∂_{s,n} be its lower ideal whose nerve is Sd^s ∂Δ[n]. At s=1 these are the nonempty faces and the proper nonempty faces. At the next stage take nonempty chains ordered by inclusion. The chains entirely in a lower ideal again form a lower ideal. This proves the assertion for every s.

Let E be a category all of whose action-nerve components are weakly contractible; only the statement that every component of N(E) is weakly contractible is needed here. A simplicial map

\[
f:\operatorname{Sd}^{r}\partial\Delta[n]\to N(E),
\qquad r\ge1,\ n\ge2,
\tag{6}
\]

corresponds by adjunction to ∂Δ[n]→Ex^rN(E). Its image in Ex^∞N(E) lies in one component, because ∂Δ[n] is connected for n≥2. That component is a weakly contractible Kan complex, so the boundary map extends to Δ[n]. Since Δ[n] and its boundary are finite, the extension and the required equalities factor through some finite Ex^sN(E), s≥r. By adjunction this gives

\[
\operatorname{Sd}^{s}\Delta[n]\to N(E)
\tag{7}
\]

whose restriction is (6) precomposed with the subdivision comparison determined by the Ex transition maps. This comparison is a simplicial map between nerves of finite posets and hence is a functor P^∂_{s,n}→P^∂_{r,n}.

We use Kerodon Construction 3.3.6.1 (tag 00ZA): the transition Ex^rX→Ex^{r+1}X is ρ_{Ex^r X}, where ρ_Y:Y→Ex Y is adjoint to the last vertex map Sd Y→Y. For precisely this transition, the adjoint on a map from a domain K is induced by Sd^r applied to the last vertex map Sd K→K. It need not be identified with the different-looking last-vertex map of Sd^r of the domain. We use the adjoint comparison actually supplied by the Ex transition. Its realization is a weak equivalence: last-vertex maps are weak equivalences, and Sd preserves weak equivalences by naturality of its last-vertex map and two-out-of-three. Thus (7) kills the same homotopy class. More directly, the extension in Ex^s already fills the original boundary map in Ex^∞, so no choice of comparison homotopy is necessary in the final argument.

Apply this to E=El_A(Lan_uG), which has weakly contractible components by totality of A. Given a boundary functor P^∂_{r,n}→El_C(G), its ambient image therefore has an extension (7) after finite subdivision. The lemma of Section 5, with the lower ideal P^∂_{s,n}⊂P_{s,n}, gives a finite forward extension C′ in which that boundary is filled after the specified finite subdivision. All boundary objects and labels are preserved via its prescribed functor to C; they need not be distinct.

## 7. Countable scheduling with finite stages

Build finite direct categories

\[
C_0\subset C_1\subset C_2\subset\cdots
\]

by forward extensions, with compatible functors u_m:C_m→A. Begin with one object mapped to any chosen a_0∈A. At finite stages perform the following tasks, one at a time, always connecting any new objects to the fixed root by Section 4.2:

* Insert the height-one obstruction D_j for each negative coefficient ring S_j.
* For each positive ring R_i and each finite quiver labelled in some C_m, lift one affine witness by Section 4.1.
* For each finitely presented set functor G on some C_m, each r≥1 and n≥2, and each functor P^∂_{r,n}→El_{C_m}(G), perform the finite relative filling of Section 6.

There are only countably many tasks associated with each finite C_m. Indeed C_m has finitely many arrows; finitely presented covariant set functors have presentations by finite sums of representables and finitely many relations, hence countably many possible presentations. Such a functor has finite values, since every representable on C_m has finite values. Thus every one of its action categories is finite, and there are only finitely many functors from any fixed finite boundary poset into it. The indices i,j,r,n are countable. Positive coefficient rings may be uncountable: only one finite affine witness is selected for each finite quiver and ring, so the collection of tasks is still countable.

A filling task born over C_m may only be processed when the current stage is C_l, with l≥m. Write i:C_m→C_l and replace its functor by G_l=Lan_i G. Left Kan extension takes representables to representables and preserves colimits, so it takes the chosen finite presentation of G to a finite presentation of G_l. In particular G_l has finite values on the finite category C_l. The canonical functor El_{C_m}(G)→El_{C_l}(G_l) transports the prescribed boundary. Kan-extension composition gives the natural isomorphism Lan_{u_l}G_l≅Lan_{u_l i}G=Lan_{u_m}G, compatible with these boundary maps. Hence the ambient totality hypothesis applies to exactly the transported task, and Sections 5–6 may be applied over C_l without altering any old arrow. Positive affine tasks and negative seeds transport directly along the full inclusions. This is how every delayed task is interpreted below.

A dovetailed enumeration processes every task attached to every finite stage. One can make this explicit by enumerating the tasks born at stage m by natural numbers and, at global stage t, processing the least not-yet-processed pair (m,task-number) under a fixed diagonal enumeration; finitely many extra seed tasks are scheduled in the same way. Each individual task adds only finitely many objects and arrows. Let

\[
B=\bigcup_m C_m,
\qquad u=\bigcup_m u_m.
\]

B is connected by the root connections. Every C_m remains full in all later stages, and no later object maps to an earlier one. For b∈C_m, every arrow ending at b already lies in C_m. Hence B/b is finite. Ordering the newly adjoined vertices topologically after all preceding vertices gives an enumeration by distinct natural-number degrees, strictly increased by every nonidentity arrow, with finitely many objects of bounded degree. Countability of all morphisms follows as well.

## 8. Coefficient conditions in the limit

Every finite quiver labelled in B lies in some C_m. The corresponding positive task is eventually processed, giving a finite affine witness inside B. The finite affine criterion proves R_i-exactness for every i.

Each negative seed D_j is eventually present. If B were S_j-exact, applying its affine criterion to that seed and then applying u would contradict the chosen obstruction in A, by Section 3. Thus B is S_j-nonexact for every j.

This argument never asks for a strict common cocone for an arbitrary finite diagram. It supplies signed R_i-linear cocones for the positive coefficient tasks and finite subdivisions of homotopies for the totality tasks. Thus it neither asserts nor tacitly forces filteredness. In particular the protected S_j obstruction survives every stage because the functor to A survives every imposed relation.

## 9. Totality for arbitrary set functors on B

Fix any F:B→Set, without a finite-presentation assumption. Put E=El_B(F). We prove every component of Ex^∞N(E) weakly contractible.

Consider any boundary map ∂Δ[n]→Ex^∞N(E), n≥2. Since its domain is finite, it factors through Ex^rN(E) for some r≥1. By adjunction it is a functor

\[
a:P^\partial_{r,n}\to E.
\tag{8}
\]

This uses finitely many base objects, base arrows and elements of the values of F, so its base diagram lies in some finite C_m. Construct a finitely presented set functor G on C_m by taking a generator x_p at the base object of every vertex p of P^∂_{r,n}, and a relation

\[
G(a(p\to q))(x_p)=x_q
\]

for every arrow p→q of this finite poset. If the same labelled element occurs at different vertices, separate generators may be used; equality relations may be included when needed. The given elements of F satisfy all the stated relations, so there is a natural map G→F|_{C_m}, and (8) lifts to a functor P^∂_{r,n}→El_{C_m}(G).

The task for this presentation and boundary is eventually processed, in some C_l, and yields a filling after finite further subdivision in

\[
\operatorname{El}_{C_l}(\operatorname{Lan}_{C_m\to C_l}G).
\]

By the left Kan extension adjunction, the map G→F|_{C_m} extends naturally to Lan_{C_m→C_l}G→F|_{C_l}. Applying it carries the constructed filling to E. Under the Sd–Ex adjunction this fills the original boundary in Ex^∞N(E).

Thus Ex^∞N(E) has fillers for every boundary ∂Δ[n], n≥2. It is a Kan complex by the standard Ex^∞ theorem. Each connected component consequently has trivial positive homotopy groups: represent a homotopy class by a based simplex and use the corresponding boundary extension; this is equivalently the usual boundary-lifting characterization of a contractible Kan component, with connectivity already specified componentwise. Since N(E)→Ex^∞N(E) is a weak equivalence, every component of E is weakly contractible. This proves totality.

Sections 3–9 establish the proposed statement, subject to the pending whole-proof check. The main points to attack are the finite Lan-label lemma, the preservation of old Hom sets by the generated congruence, and the strict boundary agreement after finite Ex-stage factorization.

## 11. Dated status after complete checking

27 November 2026, 11:43 UTC. The original lines1–220 above are retained as written at candidate stage. Root read and checked the complete proof, including the delayed-task Kan transport and the precise Ex transition convention; checks/reviews/root_frex_finite_predecessor_targeted.md records that targeted event. The sealed independent reconstruction checks/reviews/cp2_frex_acyclic_replacement_statement_only.md proves the same existence statement using a different, stronger universal countable-category construction and the already checked hull theorem as an explicit input. Both complete proofs were read. The original result is now recorded as E:SMALL_CATEGORIES_AS_MODELS:FRX-FINITE-PREDECESSOR-REPLACEMENT. Its original selected-family scope is unchanged. The stronger universal and all-ring statements have separate identities.
