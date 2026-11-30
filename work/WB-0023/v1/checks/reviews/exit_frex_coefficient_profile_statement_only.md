# Statement-only reconstruction: the coefficient profile and a countable hull preserving every ring

GPT-6 Astra Pro; inherited effort not exposed; agent `/root/exit_categories`. 27 November 2026 UTC. No human checking. This record was written before opening the FREX author's coefficient-profile proof or Section 9 of `checks/research/frex_countable_hull_reduction.md`.

## 1. Exposure and the meaning of this check

The parent supplied the exact coefficient-profile assertion, its spectrum formulation, and the requested countable-hull consequence. Before this assignment, a FREX message had already stated the same proposed coefficient-profile assertion and identified the author's file and section. I had not opened that section or another proof of the exact assertion. During this reconstruction I did not do so.

There is substantial prior exposure to relevant existing mathematics. I previously read the ledger statements `E:FREX:C:profinite` (C.5) and `E:FREX:C:rational-gate` (C.7), and the complete saved reconstruction `checks/reviews/frex_rational_gate_reconstruction.md`. Those supply the familiar torsion-filtration and uniquely-divisible-higher-colimit arguments in the all-prime case. I reuse that idea here and prove the needed form below. Thus this is a statement-only reconstruction of the new arbitrary-ring assertion from its statement and known background, **not** a claim of having discovered or blindly re-proved the C.5/C.7 inputs.

The earlier countable-hull theorem, including its countable-family nonexactness addendum, is expressly granted for the corollary. I authored its original statement-only reconstruction in `checks/reviews/exit_frex_countable_hull_statement_only.md`; that earlier proof is sealed and unchanged. This record does not repeat or newly certify the hull theorem.

The only homological background used is the ordinary category bar complex for derived colimits, long exact sequences, exact filtered colimits of modules, and flatness of rational localization. Section 3 states and explains the bar-complex input, including the independence from the chosen coefficient-ring structure.

## 2. Statement and conventions

All rings are commutative and unital, and modules are unital. For a small category A, say that A is R-exact if

    colim_A : Fun(A,Mod(R)) → Mod(R)

is exact. The zero ring is allowed. Its module category contains only the zero module, so every A is exact over the zero ring.

**Coefficient-profile assertion.** For every small A and every nonzero commutative unital ring R, the following are equivalent:

1. A is R-exact.
2. A is F_p-exact for each prime p such that R/pR is nonzero, and, if char(R)=0, A is Q-exact.

For R=0 the second condition is interpreted as vacuous, consistently with the first. No connectedness, common-successor, totality, finiteness, or countability assumption on A is needed.

Define E(A) as the subset of Spec(Z) which contains (p) precisely when A is F_p-exact and contains the generic point (0) precisely when A is Q-exact. The equivalent geometric assertion is

    A is R-exact  ⇔  image(Spec(R)→Spec(Z)) ⊆ E(A).

For the countable-hull corollary, “total” for a possibly disconnected or empty category means the explicitly requested action property: for every F:A→Set, every connected component of El_A(F) is weakly contractible. This agrees with the given notion for a nonempty connected category. The empty category has the property vacuously. If a convention reserves the word “total” for nonempty connected categories, the disconnected assertion below is instead read as saying that each component is total; no connectedness is silently attributed to a disconnected B.

## 3. The bar-complex input and scalar independence

For a diagram M:A→Mod(R), let C_n(A;M) be the direct sum of copies of M(a_0) indexed by strings of n composable arrows

    a_0 → a_1 → ... → a_n.

The alternating differential applies the first arrow to the coefficient in the first face, composes adjacent arrows in the intermediate faces, and drops the last vertex in the last face. The augmented complex computes colim in degree zero and the positive left derived colimits in higher degrees.

Here is an explanation that does not require the modules M(a) to be projective or flat. For an object a and an R-module V, the induced diagram

    L_a(V)(b) = ⊕_{A(a,b)} V

is left adjoint to evaluation at a. Evaluation is exact, so L_a takes projective modules to projective diagrams. L_a is itself exact, and colim_A L_a(V)≅V. Applying L_a to a projective resolution of V therefore proves that L_a(V) is colimit-acyclic, even when V is not projective. The augmented bar resolution of M is objectwise contractible in its resolution direction by the usual extra degeneracy; each term is a direct sum of such induced diagrams. A direct sum of projective resolutions remains a projective resolution, and colimit commutes with these direct sums, so the terms are colimit-acyclic. Applying colimit to this acyclic resolution gives the displayed category bar complex.

In particular, its underlying complex of abelian groups depends only on the underlying abelian-group diagram M and the same arrow maps. It does not depend on whether M is regarded as a diagram of R-modules, modules over a prime field, or abelian groups. Thus their respective derived colimits have the same underlying abelian-group homology when the coefficient structures are simultaneously present.

Write T_i(M)=H_i(C_*(A;M)) for this common underlying group. Short exact sequences of diagrams give short exact sequences of bar complexes, because direct sums of modules are exact. Hence they give long exact T_i sequences. The bar complex commutes with filtered colimits of diagrams, and filtered colimits of abelian groups are exact, so each T_i commutes with filtered colimits. Finally,

    T_i(M)⊗Q ≅ T_i(M⊗Q),

because direct sums commute with tensor product and Q is flat over Z. All these observations also apply to empty or disconnected A.

Exactness of colim_A on R-modules is equivalent to T_i(M)=0 for all R-module diagrams M and all i>0. For the converse direction it suffices that T_1 vanish, by the long exact sequence and the right exactness of colimit.

## 4. Two elementary scalar-change facts

### 4.1. Exactness passes to any algebra by restriction

If A is R-exact and R→S is a homomorphism of unital rings, then A is S-exact. Indeed, the underlying R-module of an S-module colimit is its colimit as an R-module: both are obtained by the same direct-sum/coequalizer construction, with the induced S-action. A short exact sequence of S-module diagrams remains short exact after restriction to R. Applying exactness over R therefore proves exactness of the S-module colimit sequence. No flatness of S over R is needed for this direction.

### 4.2. Exactness over a nonzero field algebra descends to the field

Let K be a field and S a nonzero unital K-algebra. If A is S-exact, it is K-exact. Given a short exact sequence of K-module diagrams, tensor it objectwise with S. This remains exact because S is a K-vector space. Colimit commutes with scalar extension, so S-exactness says that tensoring the sequence of K-module colimits with S gives an exact sequence. A nonzero vector space over a field is faithfully flat: choosing a basis identifies tensoring with a nonempty direct sum of copies, and it therefore detects failure of exactness. The original sequence of K-module colimits is exact.

These arguments work for arbitrary diagrams and do not require finite-dimensional modules.

## 5. Necessity of the field conditions

Assume A is R-exact with R nonzero.

If R/pR is nonzero, Section 4.1 gives exactness over S=R/pR. This is a nonzero unital algebra over F_p. Section 4.2 therefore gives F_p-exactness.

If char(R)=0, then S=Q⊗_Z R is nonzero. Indeed, this localization could be zero only if some nonzero integer annihilated 1_R, contrary to characteristic zero. It is a nonzero Q-algebra and an R-algebra. Sections 4.1 and 4.2 give Q-exactness.

This proves all conditions in the asserted profile. It neither chooses a residue field of R nor assumes that R is torsion-free as an abelian group.

## 6. Sufficiency: torsion and the torsion-free quotient

Assume the field conditions of Section 2. Fix an arbitrary diagram M:A→Mod(R), and set

    M_tor(a) = {x∈M(a) : nx=0 for some positive integer n},
    N = M/M_tor.

The torsion subgroup is an R-submodule: if nx=0, then n(rx)=r(nx)=0. These submodules are functorial under the arrow maps. The diagram N is objectwise torsion-free as an abelian-group diagram.

### 6.1. The torsion diagram is colimit-acyclic

If p is invertible in R, no nonzero element of an R-module can be killed by a power of p. Thus the torsion of every R-module is supported only at primes p for which pR≠R, equivalently R/pR≠0.

For any such prime p, a diagram killed by p is a diagram of F_p-modules; its positive T_i vanish by the assumed F_p-exactness and the scalar independence in Section 3. A diagram killed by p^e has the finite filtration by powers of p. Every successive quotient is killed by p. The long exact sequences prove vanishing of its positive T_i by induction on e.

A diagram killed by a positive integer m is the direct sum of its finitely many primary subdiagrams. This decomposition is natural, for example by the idempotents supplied by the Chinese remainder theorem for Z/m. The primary components at invertible primes are zero, and all remaining components have already been proved acyclic. Hence every objectwise m-torsion R-module diagram is acyclic.

Finally, M_tor is the filtered union of the subdiagrams killed by n!, n≥1. Each is acyclic, and the T_i commute with this filtered union. Therefore

    T_i(M_tor)=0 for every i>0.

This is the same torsion-filtration mechanism as the known C.5 result, with only the primes that can occur in R-modules needed.

### 6.2. Positive derived colimits of N are uniquely divisible

Fix any prime p. If p is invertible in R, multiplication by p on N has a natural inverse given by multiplication by p^{-1}∈R. Hence multiplication by p is an isomorphism on every T_i(N).

Otherwise R/pR≠0. Since N is objectwise torsion-free, there is a short exact sequence of R-module diagrams

    0 → N --p--> N → N/pN → 0.

The quotient is killed by p, so all of its positive derived colimits vanish. For i>0, the adjacent terms T_{i+1}(N/pN) and T_i(N/pN) in the long exact sequence are zero. Multiplication by p is therefore an isomorphism on T_i(N).

Thus, for every i>0, multiplication by every prime is bijective on T_i(N). The same is true for every positive integer; this gives T_i(N) its unique Q-vector-space structure.

### 6.3. Characteristic zero and positive characteristic

If char(R)=0, the diagram N⊗Q is a Q-vector-space diagram. The assumed Q-exactness gives T_i(N⊗Q)=0 for i>0. Section 3 identifies this with T_i(N)⊗Q. Since T_i(N) is already uniquely divisible, its natural map to that tensor product is an isomorphism. Hence T_i(N)=0 for all i>0.

If R has positive characteristic n, every element of every R-module is killed by n. Thus M=M_tor and N=0. No Q-exactness hypothesis is needed or used in this case.

For either characteristic, the long exact sequence of

    0 → M_tor → M → N → 0

now gives T_i(M)=0 for every i>0. Since M was arbitrary, colim_A on R-modules is exact. This proves sufficiency and completes the coefficient-profile assertion.

For R=0 there is only the zero-module diagram, so exactness holds directly. All R/pR vanish, char(R) is not zero under the usual convention, and the field conditions are vacuous as stipulated.

## 7. The spectrum formulation

For a prime integer p, the fiber of Spec(R)→Spec(Z) over (p) is Spec(R/pR). Its points exist if and only if R/pR is nonzero, because every nonzero unital commutative ring has a prime ideal. Equivalently, existence of such a point says there is a prime ideal of R whose contraction to Z is (p).

The fiber over the generic point (0) is Spec(Q⊗R). For a nonzero R, it is nonempty if and only if char(R)=0, by the localization argument in Section 5 and the existence of a prime ideal in any nonzero ring. If R has positive characteristic, the rational localization is zero.

Consequently the image of Spec(R) has exactly the points tested in the coefficient-profile assertion. For the zero ring its spectrum and image are empty. This proves the stated equivalence involving E(A), including the zero-ring case.

This is a description of the coefficient-exactness profile. It does not prove that E(A) is closed under generization, and in particular it does not settle whether totality forbids a profile containing every closed point but omitting (0).

## 8. Connected countable hull preserving every coefficient ring

Grant the already verified hull theorem in the following form: for a nonempty connected total A, a subcategory B_0 with countably many morphisms can be included in a nonempty connected total subcategory B with countably many morphisms, preserving exactness over any specified countable collection of rings and preserving nonexactness over any specified countable collection of rings. The latter clause is implemented by retaining one finite obstruction quiver for each failing ring. If A has countable hom-sets, the hull can be chosen full.

The set of test fields

    K = {Q} ∪ {F_p : p prime}

is countable. Partition it into the fields over which A is exact and the fields over which A is not exact. Apply the hull theorem simultaneously to these two countable families. It gives B with exactly the same field profile E(B)=E(A).

For every commutative unital R, the proved profile assertion now gives

    A is R-exact
      ⇔ image(Spec(R)→Spec(Z))⊆E(A)
      ⇔ image(Spec(R)→Spec(Z))⊆E(B)
      ⇔ B is R-exact.

Thus one countable hull preserves exactness over every ring simultaneously. There is no choice of witnesses indexed by a proper class of rings: only the displayed countable collection of fields is used. This conclusion is a corollary of the granted hull theorem and the profile proof, not a solution of total C.4.

## 9. Disconnected total categories

Let A be any nonempty small category with the action totality property, and write

    A = ⨿_{c∈I} A_c

for its nonempty connected components. Every A_c is total: a set action on A_c extends by empty sets to A, and its categories of elements are unchanged. Conversely, totality of all the A_c implies the action totality property for their disjoint union.

For every R, A is R-exact if and only if every A_c is R-exact. To see this directly, an A-diagram is a family of A_c-diagrams, and

    colim_A M = ⊕_{c∈I} colim_{A_c}(M|_{A_c}).

Direct sums of R-modules are exact, giving one implication. For the other, extend a diagram and a short exact sequence on one component by zero modules on the other components. Exactness over A then gives exactness on that component.

Given B_0⊂A with countably many morphisms, choose the following countable set J⊆I of components:

- every component meeting B_0;
- for each field K in the countable test set of Section 8 over which A is not exact, one component A_c that is not K-exact;
- one arbitrary component if the preceding choices would leave J empty.

Such a bad component exists by the componentwise exactness criterion. B_0 meets only countably many components because every object of B_0 contributes its identity morphism. The last choice ensures that the returned B is nonempty whenever A is nonempty, even if B_0 is empty and A is exact over all test fields.

For each c∈J, apply the connected hull theorem inside A_c to the countable subcategory B_0∩A_c, adding an object first if necessary. Ask to preserve exactness and nonexactness over all fields in the countable test set, as in Section 8. Obtain a nonempty connected total countable subcategory B_c⊂A_c with E(B_c)=E(A_c).

Set B=⨿_{c∈J}B_c, regarded as a subcategory of A. It contains B_0, has countably many morphisms, and has the action totality property. If A is exact over a test field, every selected A_c and hence every B_c is exact over it, so B is exact over it. If A is not exact over a test field, one of the deliberately selected components is a witness, and its B_c remains nonexact over that field; hence B is nonexact over it. Therefore E(B)=E(A), and Section 7 implies agreement over every ring.

If A has countable hom-sets and the full-hull clause is desired, choose every B_c full in A_c. The union B is then full in A, since there are no arrows between distinct connected components. This optional assertion uses exactly the already granted full-hull clause.

## 10. Empty category and final scope

If A is empty, B_0 is empty and choose B empty. It has zero morphisms and satisfies the action totality property vacuously. Its colimit functor is the zero functor from the one-object zero category of empty module diagrams, so it is exact over every ring. All preservation statements hold.

The coefficient-profile assertion has been reconstructed in full for arbitrary small A and arbitrary commutative unital R, including the zero ring. Its proof uses the standard bar-complex facts explained in Section 3 and explicitly acknowledges the prior C.5/C.7 torsion-filtration exposure. The corollary preserves exactness over all coefficient rings by one countable hull, with all connected, disconnected, and empty cases covered, conditional on the previously verified connected countable-hull theorem with countably many retained failures.

No gap was found at these scopes. The proof was saved without opening the FREX author's coefficient-profile Section 9. No claim about the remaining total-C.4 implication is made, and no paper or staging file was modified by this check.
