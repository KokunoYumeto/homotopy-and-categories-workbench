# Countable subcategories preserving totality and exact coefficients

Author reconstruction: GPT-6 Astra Pro, 27 November 2026. Inherited reasoning effort is not separately exposed. No human check is claimed. Sections 1–8 have a complete author proof, a separate root whole targeted check, and an independent statement-only reconstruction by the exit-category worker; its full proof and dated countable-family extension were read here. The later Section 9 is a separate proposed coefficient-profile extension and is excluded from those events. Neither result decides the remaining exactness implication.

## 1. Statement and conventions

A small category is **countable** here when its set of morphisms is countable. A nonempty connected small category A is **total** when, for every covariant set-valued functor F on A, each connected component of the category of elements El_A(F) is weakly contractible. This is the action-component characterization of totality; its equivalence with the definition by final functors is Proposition 2.3 of *Exact, total and filtered small categories*, read together with its complete proof and Lemma 2.2.

For a commutative unital ring R, say A is R-exact if colim_A : Mod(R)^A -> Mod(R) is exact.

**Countable-hull theorem.** Let A be small and total. Let (R_i) be a countable family of commutative rings such that A is R_i-exact for every i. Every countable subcategory B_0 of A is contained in a countable subcategory B of A which is total and R_i-exact for every i. If all hom-sets of A are countable, B can be chosen full. Moreover one may prescribe a finite diagram of arrows witnessing failure of R-exactness, for any additional coefficient ring R; if A is not R-exact, B can be chosen not R-exact.

The last assertion can be imposed simultaneously for countably many additional coefficient rings, by retaining one finite obstruction for each. The special case needed here is one ring, Q.

**Consequence for the remaining question.** There exists a total small category exact over every prime field F_p and not exact over Q if and only if there exists such a category with countably many morphisms. If a counterexample is known to have countable hom-sets, the resulting countable counterexample can be taken to be a full subcategory of it. The general theorem does not assert fullness for an arbitrary A.

We prove the statement using finite witnesses. No preservation of arbitrary colimits by an inclusion is asserted.

## 2. A finite-quiver criterion for exactness

A finite quiver in A consists of a finite set V of vertices, a finite set E of edges, objects a_v for v in V, and arrows f_e : a_s(e) -> a_t(e). Distinct vertices may name the same object; no acyclicity or presentation of a finite category is required.

An R-affine cocone with finitely many targets on this quiver is the following data:

* finitely many objects r_1,...,r_m;
* elements t_(v,j) in R[A(a_v,r_j)] for every v,j;
* for every e,j, the equality t_(t(e),j) f_e = t_(s(e),j);
* for every v, the augmentation identity sum_j eps(t_(v,j)) = 1_R.

Here composition is extended R-linearly, and each group-ring-like free module is the free R-module on the displayed hom-set. The coefficients of different vertices are permitted to have different augmentations at a single target; only the sum over all targets is normalized.

**Finite-quiver criterion.** A is R-exact if and only if every finite quiver in A has such an affine cocone.

**Proof, forward direction.** For each vertex put P_v=R[A(a_v,-)]. Define a natural map

    D : L = direct_sum_(v in V) P_v
        -> direct_sum_(e in E) R[A(a_s(e),-)]

by D(t)_e=t_t(e) f_e-t_s(e). The colimit of each P_v is canonically R, by augmentation: the category a_v/A has the initial object id_(a_v). Consequently colim(D) is the incidence map R^V -> R^E, taking (c_v) to (c_t(e)-c_s(e))_e. The all-ones vector belongs to its kernel.

If colimits are exact, this vector comes from an element of colim ker(D). Every element of a colimit of modules is represented by a finite sum of elements at finitely many objects. Write a representing sum as x_1+...+x_m, with x_j in ker(D)(r_j). Its components are precisely the elements t_(v,j). The pointwise kernel equations give the edge compatibilities, and its image in R^V gives every stated augmentation identity. There is no need to find a common target or to infer one from connectedness.

**Proof, reverse direction.** Colimits are right exact, so it suffices to prove that they preserve monomorphisms. Let N -> M be a pointwise monomorphism of R-module diagrams and let a class z in colim N map to zero in colim M. Choose a finite presentation of z as a sum of classes of elements of N at finitely many objects. The usual generators-and-relations construction of a colimit says that its image is a finite sum of relations M(f)(m)-m. Collect these finitely many arrows, their endpoints and the original support objects into a finite quiver; combine all elements at a repeated vertex when convenient. Thus in direct_sum_v M(a_v) the representative n=(n_v) of z satisfies

    n = sum_(e in E) [ insert_at_t(e)(M(f_e)m_e)
                      - insert_at_s(e)(m_e) ].

Extra isolated vertices accommodate support terms absent from an edge. Apply, for each j, the R-linear map direct_sum_v M(a_v) -> M(r_j) whose v-component is M(t_(v,j)). Each edge contribution vanishes, since

    M(t_(t(e),j)) M(f_e) = M(t_(s(e),j)).

Hence sum_v N(t_(v,j)) n_v is zero in M(r_j), and therefore in N(r_j), because the pointwise inclusion is a monomorphism. In colim N, its class equals sum_v eps(t_(v,j))[n_v]. Summing over j gives z, by the normalization, so z=0. This proves exactness.

**Finite obstruction and inheritance.** If A is not R-exact, the contrapositive supplies one finite quiver having no affine cocone in A. Any subcategory containing that quiver also lacks a cocone: all its proposed objects, arrows, coefficients and equations would give a cocone in A. The inclusion of hom-sets induces injections of their free R-modules, so equations valid in the subcategory remain valid in A. This is the precise persistence statement used below.

## 3. Finite presentations of covariant set functors

For an inclusion C subset A, a finite presentation over C consists of finitely many generator objects b_1,...,b_t and finitely many pairs of generating terms. It can be written

    P_C = coeq( coproduct_(nu=1)^s C(c_nu,-)
                 ==> coproduct_(j=1)^t C(b_j,-) ).

For each nu, the two maps are specified by two choices of generator summand and arrows b_j -> c_nu. Thus the presentation is finite category data. Its value at an object c consists of classes of pairs (j,alpha), with alpha:b_j->c, under the equivalence relation generated by the relation pairs postcomposed with arrows c_nu->c.

Replacing each C-hom-set by an A-hom-set gives a functor P_A. More generally there is P_D for every intermediate subcategory C subset D subset A. These are the successive left Kan extensions of the presentation: left Kan extension preserves its coproducts and coequalizer and sends each covariant representable C(b,-) to D(b,-). The explicit quotient description alone suffices for everything below.

An equality of two classes in P_A(a) is witnessed by a **finite** zigzag of generating relation pairs, with specified postcomposition arrows c_nu->a. This finiteness is the elementary definition of the equivalence relation generated by a set of pairs; it involves no compactness theorem and no injectivity of P_C -> P_A.

## 4. The finite lifting lemma

Fix C subset A and a finite presentation P_C. Suppose finitely many simplices of the nerve of El_A(P_A) are specified, with finitely many required identifications among their vertices, arrows and faces. Also suppose a finite portion of this data is required to agree with the image of previously specified simplices in El_C(P_C).

Then there is a subcategory D, obtained by adjoining finitely many objects and arrows of A to C and closing under identities and composition, in which all these data and identifications can be realized in El_D(P_D), with the required agreement.

To prove this, first list the finitely many vertices (a,u). Choose a term (j,alpha:b_j->a) representing each class u. For a vertex in the previously specified portion use a representative of its given P_C class, so that its required lift is fixed. Adjoin all the listed objects, representative arrows and base-category arrows in the simplices.

For every required arrow (a,u)->(a',u') with base arrow f, choose a finite congruence proof of [f alpha]=[alpha'] in P_A(a'). For every required identification of two already listed vertices or face labels choose a finite congruence proof of the corresponding equality. Adjoin every postcomposition arrow appearing in all these proofs and its endpoint. This is still finite data. The relations of the original presentation hold in P_D, and every finite congruence proof now takes place in P_D, so all listed arrows and identifications exist there. Every listed compositional equality holds because D is a subcategory of A closed under composition.

This argument also covers two originally distinct labels whose images in P_A become equal. The finite proof of their equality is included explicitly; no assertion that left Kan extension is faithful or injective is used.

Two applications will be needed:

1. If a finite integral cycle z in the nerve chains of El_C(P_C) bounds in El_A(P_A), select a finite chain w with boundary equal to its image. Choose representatives of its finitely many simplices and finite congruence proofs for all face identifications used to verify the equation d(w)=z. The lemma gives a lifted chain w_D with d(w_D)=z_D.
2. If a finite edge loop in El_C(P_C) becomes nullhomotopic in El_A(P_A), use the usual presentation of the fundamental groupoid of a simplicial set by its edges and triangle relations. A null word is a finite sequence of cancellations and triangle moves; it uses finitely many 2-simplices and identifications. The lemma lifts that finite nullhomotopy.

For the first application one may use unnormalized simplicial chains, avoiding any issue concerning newly degenerate simplices. Their homology equals that of the normalized chains because the degenerate subcomplex has its standard contracting homotopy. The chain equation is an equality in a free abelian group, and requires only finitely many cancellations. For the second application all paths are edge paths with formal inverses, so a finite edge-and-triangle witness computes exactly the fundamental group of the nerve realization.

## 5. The closure construction

Choose a nonempty countable initial subcategory C_0 containing B_0. If a prescribed nonexact coefficient ring is involved, also adjoin the finite obstruction quiver from Section 2 and generate a subcategory. For countably many such rings this remains countable.

Inductively suppose C_m is countable. Perform the following countably many tasks in A.

**Connectivity.** For every pair of objects of C_m choose a finite zigzag of arrows in A joining them and adjoin that data. Such a zigzag exists because A is connected.

**Exact coefficients.** For every finite quiver in C_m and every coefficient ring R_i choose an affine cocone in A by Section 2. Adjoin its finitely many target objects and the finitely many arrows in the supports of all its t_(v,j). There are countably many pairs (quiver,i), even if some R_i is uncountable: one witness is chosen per quiver and ring, rather than one per arbitrary tuple of scalars.

**Totality witnesses.** There are countably many finite presentations P_Cm. Each of these has countable values and a countable category of elements, because C_m has countably many morphisms. It follows that there are countably many finite integral positive-degree cycles in its nerve chains and countably many finite edge loops.

For each such cycle or loop, extend the finite presentation to P_A. Since A is total, every component of El_A(P_A) is weakly contractible. Thus every image positive-degree cycle bounds, and every image edge loop is nullhomotopic. Choose a finite chain filling or a finite edge-and-triangle nullhomotopy, respectively. Section 4 supplies finitely many additional objects and arrows making this witness valid already in the corresponding enlarged presentation. Adjoin all these data.

Let C_(m+1) be the subcategory generated by C_m and all the chosen data. It has countably many morphisms, since the set of finite strings in a countable set of arrows is countable. Put B=union_m C_m. This is a subcategory with countably many morphisms. It is nonempty and connected, by the first set of tasks.

If A has countable hom-sets, replace each C_m after each enlargement by the full subcategory on its chosen countable object set. It is still countable. The same tasks and proofs apply. The union of these full subcategories is full: any pair of its objects lies in one stage, and all their A-arrows are already in that stage.

## 6. Verification of exactness

Every finite quiver in B lies in some C_m, because it uses finitely many arrows. Its selected R_i-affine cocone lies in C_(m+1), for every i. Hence B satisfies the finite-quiver criterion over each R_i and is R_i-exact.

Every retained finite obstruction quiver still has no affine cocone in B, by Section 2, so the prescribed nonexactness survives. This proof does not compare arbitrary B-colimits with A-colimits; it compares the exact finite witness criterion.

## 7. Verification of totality for every set diagram

Let F:B->Set be arbitrary; its values need not be countable. We show that every component of El_B(F) is simply connected and has zero positive integral homology.

Take first a finite edge loop in El_B(F), or a finite positive-degree integral cycle in its unnormalized nerve chains. In the cycle case include all simplices occurring in the finite chain and all their faces, down to vertices; in the loop case include its finite vertices and edges. This is finite data. Choose m so that every base-category object and arrow used by these simplices, including the necessary composites, lies in C_m.

Build a finite presentation P over C_m as follows. Give one generator x_(a,u) at a for each distinct element-vertex (a,u) in that finite data. For every arrow f:(a,u)->(b,v) used in the data, impose the relation P(f)x_(a,u)=x_(b,v), encoded by one relation representable at b. A finite list of arrows and their composites suffices. There is then a natural map P_B->F carrying each generator to u, because all these relations hold in F.

The original finite loop or cycle lifts to an actual loop or cycle in El_Cm(P). In the cycle case, faces that cancel use the same base arrow strings and the same initial label (a,u); these are represented by the same generator, and the imposed arrow relations ensure the face compatibilities. Thus the chain is already a cycle before extending to A or B. No equality holding only in F is silently used: all finite label identifications needed for the specified data were built into this presentation. A generator is indexed by the distinct vertex (a,u), so repeated occurrences of that vertex are identified from the outset.

By the construction of C_(m+1), the image of this loop is nullhomotopic, or the image of this cycle bounds, in the category of elements of the same presentation extended to C_(m+1). Extending further to B and applying the natural map P_B->F gives the required nullhomotopy or filling of the original finite witness in El_B(F).

Every homology class is represented by a finite chain, and every fundamental-group class of a nerve realization is represented by a finite edge loop. Therefore every component of El_B(F) is simply connected and has trivial positive integral homology. Its realization is a CW complex. The Hurewicz theorem inductively gives vanishing of every higher homotopy group: a first nonzero homotopy group in degree n>=2 would map isomorphically to H_n. Hence each component is weakly contractible. As F was arbitrary, B is total.

This proves the theorem and its counterexample reduction. The separate statement-only reconstruction uses universal finite simplicial diagrams in place of homology and fundamental-group tests.

## 8. Scope, antecedents and literature comparison

The theorem preserves the abstract category and its set/module functors. It makes no identification with continuous group coinvariants, and no assertion about a Fraisse limit, finite hom-sets not already present, rigidity, amalgamation, or amenability. In particular it supplies no new implication in the already countable Fraisse question A.3(iii).

The countable family of rings can be (F_p) over all primes. Choosing R=Q then gives the precise C.4 reduction. This is a size reduction for a hypothetical counterexample, not the construction of one and not proof of rational exactness.

Search and actual comparison before assigning a new identifier:

* Searched every TeX result ledger file for countable subcategories, countably many morphisms, Loewenheim/Skolem, countable hulls, and finite presentations with totality. A further block-level search collected every result containing countability and totality/asphericity/exact-colimit terminology. The complete matching extraction is retained outside the returned tree at tmp/frex_countable_ledger_search.txt.
* Existing E:PRETOT:A:semisimplicial-tests gives finite-presentation tests for totality of a semisimplicial element category. Its complete statement was read; it is an antecedent for finite-presentation detection, but does not assert simultaneous total/exact countable subcategory closure. No use of its proof is necessary here.
* Existing E:DER_LOCALIZERS:A42 gives countable primary sphere-null CW subcomplex hulls. Its complete statement was read; the ambient objects and closure conditions differ. The unrelated countable PD-model/localization reductions in the ledger do not imply this statement.
* Existing E:TOTEX2:CD:unresolved gives a particular countable total category refuting compact inverse-limit strengthening; it is not the present general reduction.
* Primary source *Exact, total and filtered small categories*, https://hexagonmath.org/pdf/2611.01026v1, Proposition 2.3 and Lemma 2.2, printed pp.3-4, were opened and read in full on 27 November 2026. The action-component characterization is the explicit known input; this proof independently supplies all finite exactness and closure arguments. The source distinguishes this meaning of totality from the unrelated diagonal-asphericity condition used for test categories.
* Web searches for the exact phrases "exact colimits" with "countable subcategory", "totally aspherical" with countable subcategory, and "total asphericity" with finite presentations returned no matching theorem in the inspected primary-source results. This limited negative search is not a claim of exhaustive novelty.

## 9. Coefficient profiles: a further proposed corollary

This section was derived after Sections 1-8 and was not included in the initially transmitted bare statement. Its algebra is a generalization of the torsion-filtration and rationalization calculation already used in the known all-prime result. It requires a separate scope in any check event.

For any small category A, put

    E(A) = { eta in Spec(Z) : A is exact over Q }
           union { (p) in Spec(Z) : A is exact over F_p }.

Here eta denotes the generic point; the first displayed set is either {eta} or empty.

**Coefficient-profile proposition.** For any commutative unital ring R, A is R-exact if and only if the image of Spec(R)->Spec(Z) is contained in E(A). Equivalently, the required conditions are F_p-exactness for each prime p such that R/pR is nonzero and Q-exactness if R has characteristic zero. For the zero ring both conditions are empty and exactness is automatic.

**Necessity.** If A is R-exact and R->K is a homomorphism to a field, restriction of scalars sends an exact diagram of K-modules to an exact diagram of R-modules. The underlying R-module of its K-colimit is its R-colimit: the colimit relation submodule is stable under all K-scalars since each transition map is K-linear. Hence A is K-exact. If k_0 is the prime field of K, tensoring a diagram over k_0 with K commutes with colimits and preserves and reflects monomorphisms, because K/k_0 is faithfully flat. Thus K-exactness implies k_0-exactness.

If R/pR is nonzero, a maximal ideal of R/pR supplies such a K of characteristic p. If R has characteristic zero, its rationalization R tensor Q is nonzero; a maximal ideal of that ring supplies such a K of characteristic zero. These give every claimed necessary field condition.

**Sufficiency.** Use the ordinary coefficient bar complex C_*(A;M), with degree n equal to the direct sum of M(a_0) over all strings a_0->...->a_n. Its homology computes the left derived colimits, and it commutes with filtered colimits of diagrams. The same formula, with its natural R-action, computes the R-module derived colimits. Thus it suffices to prove acyclicity of the underlying abelian coefficient bar complex in every positive degree, for every R-module diagram M.

If A is F_p-exact, every diagram of abelian groups killed by p is acyclic. Induction using 0->pT->T->T/pT->0 makes every diagram killed by a fixed power of p acyclic. Every p-primary torsion diagram is the filtered union of its subdiagrams T[p^n], so is acyclic. Direct sums over p then show that any torsion diagram supported on primes p with R/pR nonzero is acyclic.

For the given M let T be its objectwise abelian torsion subdiagram. If R/pR=0, then p is a unit in R, so multiplication by p is an automorphism of every M(a). Thus T has no p-primary component. The preceding paragraph applies to T.

Put N=M/T. It is pointwise torsionfree and embeds in N_Q=N tensor Q. The quotient U=N_Q/N is torsion. If p is a unit in R, multiplication by p is bijective on N; it follows that U has no p-torsion: if p(x+N)=0 with x in N_Q, write px=n and choose n' in N with pn'=n; torsionfreeness of N_Q gives x=n'. Hence U is supported on the same permitted primes and is acyclic.

If R has positive characteristic then every R-module is torsion, so M=T and the proof is already complete. If R has characteristic zero, the assumed Q-exactness makes N_Q acyclic. The long exact sequence of 0->N->N_Q->U->0 gives H_n(A;N)=0 for n>0, including n=1 because H_2(A;U)=0 and H_1(A;N_Q)=0. The sequence 0->T->M->N->0 now gives H_n(A;M)=0 for every n>0. This proves R-exactness.

Finally, (p) lies in the image of Spec(R) precisely when R/pR is nonzero, and eta lies in that image precisely when R tensor Q is nonzero, equivalently when R has characteristic zero (with the zero ring handled separately). This proves the spectral formulation.

**Complete-profile countable-hull corollary.** Every total small category A and countable subcategory B_0 admit a countable total subcategory B containing B_0 such that, for every commutative ring R, B is R-exact if and only if A is R-exact. If A has countable hom-sets, B can be full.

For the proof, there are only countably many prime fields, including Q. In the construction of Sections 1-7 preserve exactness for those prime fields over which A is exact, and retain a finite obstruction quiver for every remaining prime field. The resulting B has E(B)=E(A). Apply the coefficient-profile proposition to both categories. This adds no cardinality assumption on the collection of coefficient rings.

For a disconnected A, make the preceding argument componentwise as follows. Select the countably many components meeting B_0 and, for every prime field over which A is nonexact, one additional component with that failure. In each selected component apply the connected theorem to its part of B_0 and to the complete prime-field exactness profile of that component. The union of these countably many hulls is countable and total. Every field over which A is exact is exact on each selected hull, hence on their union; every missing field fails on one selected hull, hence on their union. Thus the union has the full profile E(A). If A is empty, take B empty; if no component was selected and A is nonempty, one arbitrary component can be selected. Fullness when hom-sets are countable holds componentwise, and there are no arrows between distinct components.

The geometric content is literal: coefficient exactness is determined by the subset E(A) of Spec(Z). This subset need not be open or constructible for an arbitrary A. The total-category question asks whether, for total A, E(A) can contain every closed point while omitting eta. The proposition alone imposes no condition that decides that question.


**Dated checking status for Section9, 27 November 2026, 11:43 UTC.** The coefficient-profile proposition and complete-profile hull corollary have now received complete targeted readings and a separate reconstruction from their statements, with prior exposure to the known C.5/C.7 torsion calculation disclosed. The existing countable-hull theorem was an explicit input for the corollary. See checks/reviews/exit_frex_coefficient_profile_statement_only.md and checks/reviews/root_frex_coefficient_profile_whole_check.md. They are recorded separately as E:SMALL_CATEGORIES_AS_MODELS:FRX-COEFFICIENT-PROFILE and E:SMALL_CATEGORIES_AS_MODELS:FRX-PROFILE-TOTAL-HULL; this does not broaden the earlier hull check events.
