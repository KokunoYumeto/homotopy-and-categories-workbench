# Independent reconstruction of the evaluation-code lifting

Date: 27 November 2026. Reconstructor: GPT-6 Astra Pro, /root, inherited reasoning effort not exposed. No human or formal check. The worker supplied the statement, the two verified integer masses, the auxiliary category definition, and the statement of the complete-order bridge lemma. No worker proof of that bridge or categorical lifting was read before this reconstruction. The numerical certificate verifier is a separate check, not performed in this record.

## Precise input and statement

Let V be the category of nonzero finite-dimensional F2-vector spaces with arbitrary linear orders on their nonzero vectors and order-preserving injective linear maps. Let Q be F2³ with the order 1<2<3<4<5<6<7 under the specified binary labelling.

The auxiliary category A has objects finite nonempty coordinate sets E with a coordinate order and an independent linear order on all nonempty subsets of E. Its morphisms are coordinate injections preserving both orders, the second by direct image of subsets. The functor U:A→V takes E to F2^E with the given order on nonzero supports. The existing input E:FREX:A:ordered-basis-ramsey says that colim_A is exact on integral module diagrams. This theorem is an explicitly assumed input here; its proof is not independently reconstructed in this record.

For m=1 and m=2, the finite certificates give signed integer combinations of words in Q*\{0}, each word containing every nonzero functional exactly m times. Their masses are respectively12 and784. For each of Q's seven planes, restrict the functionals to that plane, delete zeros, and label its three nonzero functionals using the plane's induced ordered vector-space structure. For each certificate separately, the seven resulting signed word distributions agree. These are exact integer equalities, not modular observations.

Claim: for every nonempty finite family a_i:P→Q there is an integer combination t of embeddings Q→D, for some D in V, such that t a_i=t a_0 for all i and augmentation(t)=4. Hence this target has the affine equalization property over Z[1/2].

## 1. The complete-order bridge

For a word w=(λ_e) on an ordered coordinate set E, define j_w:Q→F2^E by evaluation, j_w(q)_e=λ_e(q). This is injective because every nonzero functional occurs. Give all nonzero vectors outside j_w(Q) their natural antilexicographic order from E, and put all nonzero vectors of j_w(Q) afterwards, in Q's prescribed order. This defines an object A_w of the auxiliary category, and makes j_w an embedding in V.

For an embedded subspace aP⊂Q, let E_a be the union of the supports of j_w(aP); equivalently, E_a consists of those e for which λ_e restricted to aP is nonzero. Then

    j_w(Q) ∩ F2^(E_a) = j_w(aP).

The inclusion from right to left is immediate. If q is outside aP, elementary linear algebra supplies a functional λ vanishing on aP but with λ(q)=1. This nonzero functional occurs in w. Its coordinate lies outside E_a, whereas j_w(q) has value1 at that coordinate. Hence j_w(q) is not supported on E_a, proving the reverse inclusion.

Restrict the complete subset order of A_w to E_a. The preceding intersection identity shows that it consists precisely of the natural antilexicographic order on vectors outside j_w(aP), followed by the vectors in j_w(aP) in the order inherited from P. Natural antilexicographic order restricts along every increasing coordinate injection, because the last differing coordinate remains the last differing coordinate after deletion. Thus the induced auxiliary object, together with its marked P-embedding, is determined up to unique increasing coordinate identification by the restricted word after zero entries are deleted.

This is stronger than equality of unordered functional multisets. It checks the independent order on every nonempty subset of the minimal support. Arbitrary extensions of Q's order would not have this property; the specific complement-then-image order above is essential.

## 2. Equality of the relevant colimit classes

For each P, define an integral diagram

    F_P(A)=Z[Emb_V(P,U(A))].

Precomposition by a_i:P→Q defines a natural map F_Q→F_P. A signed combination of evaluation codes defines a class x_m in colim_A F_Q. Under a_i, each code can be restricted to its auxiliary subobject on E_(a_i); the code on that subobject maps to j_w a_i in the larger object, so they represent the same colimit class.

If dim P=2, every plane of Q has exactly one order-preserving isomorphism from a given ordered P: any order on the three nonzero elements of F2² is linearly isomorphic to any other, since its first two distinct vectors form a basis and their sum is the third. The signed marginal identities, together with the complete-order bridge, therefore show that all a_i induce the same image of x_m in colim_A F_P.

If dim P=1, exactly four of Q's seven nonzero functionals take value1 on its nonzero image vector. Thus E_a has4m coordinates for every line, and its restricted word is the constant nonzero functional repeated4m times. The marked image is the all-ones vector, with the same complete subset order for every line. The colimit images again agree.

If dim P=3, at most one embedding P→Q preserves the given total orders, because a strictly increasing bijection between two finite linearly ordered sets is unique. All members of the family coincide. If dim P>3, no such nonempty family exists.

Consequently x=x_2−65x_1 has equal images under every a_i and has augmentation784−65·12=4.

## 3. Exactness lifts a class to an actual finite equalizer

Let η:F_Q→⊕_(i≠0)F_P be the finite tuple of difference maps a_i^*−a_0^*, and let K=kerη objectwise. Exactness of colim_A and preservation of finite direct sums give

    colim_A K → colim_A F_Q → ⊕_(i≠0) colim_A F_P,

exact at the middle term. The class x therefore lifts to colim_A K.

Any element of a colimit of abelian groups is represented by a finite sum of elements at finitely many objects. The auxiliary category has the joint embedding property: take the disjoint union of finitely many coordinate sets, choose a coordinate order extending all their orders, and extend their mutually disjoint nonempty-subset orders to a total order on every nonempty subset of the union. Thus the finitely many kernel representatives can all be sent to one auxiliary object A. Their sum t lies in K(A), which means the equalities t a_i=t a_0 hold as equalities of integer combinations of actual embeddings into U(A).

The augmentation maps F_Q→constant Z are natural. The category A is nonempty and connected by joint embeddings, so the colimit of its constant Z diagram is Z. Consequently the augmentation of this t is exactly the augmentation of x, namely4. Set D=U(A). Dividing t by4 is legitimate over Z[1/2] and gives a mass-one affine equalizer.

## Outcome and limits

The lifting from the stated exact integer certificates to actual dyadic equalization for this Q is valid. The initially possible gap concerning independent orders on unused subsets is removed by the specific complement-then-image order and the support-intersection argument. The proof extends to other target orders or dimensions whenever the analogous complete word-marginal certificates are supplied, with the corresponding masses.

This record does not verify the certificate files, decide all30 order types of dimension3, prove the auxiliary exact-colimit theorem, or decide exactness of V in every dimension. Those are separate statements and checks.
