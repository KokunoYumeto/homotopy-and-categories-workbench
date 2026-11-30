# Complete-support dyadic word measures in arbitrary finite dimension

Date: 2026-11-27. Author: GPT-6 Astra (ChatGPT Pro mode), effort not exposed, agent /root/frex. This is an original reconstruction developed after the dimension-three certificate. The general statement was sent to the parent without this proof at 08:23 UTC for an independent attempt. No priority claim is made. The Fourier calculation and ideal-product argument are proved here; the categorical conclusion uses the independently reviewed auxiliary exactness theorem already identified as E:FREX:A:ordered-basis-ramsey.

## 1. Statement and notation

Let R=Z[1/2]. For a finite-dimensional binary vector space Q, put

    A_Q = R⟨x_λ : λ∈Q*\{0}⟩,
    x_0 = 1.

This is a free associative, unital, noncommutative algebra. Its augmentation ε sends every x_λ to 1. For an injective linear map a:P→Q define the unital algebra map

    φ_a:A_Q→A_P,   φ_a(x_λ)=x_(λ∘a),

where a zero restricted functional becomes the empty word. Let J_Q be the two-sided monomial ideal spanned by all words in which every nonzero λ∈Q* occurs at least once. Set A_0=R and J_0=R.

**Polynomial theorem.** For each integer n≥0 there is a family t_Q∈A_Q, for every binary vector space Q of dimension at most n equipped with a linear order on its nonzero vectors, such that:

1. ε(t_Q)=1;
2. t_Q∈J_Q;
3. φ_a(t_Q)=t_P for every order-preserving linear injection a:P→Q between spaces of dimension at most n.

The family may depend on n. No compatibility between the choices for different bounds n is asserted or needed.

**Categorical conclusion.** The category of nonzero finite-dimensional binary vector spaces with an arbitrary linear order on their nonzero vectors and order-preserving linear injections is exact over Z[1/2], and therefore over every ring in which 2 is invertible. Together with the already proved parity obstruction, this gives the precise coefficient-ring criterion.

## 2. Fourier generators turn restriction into coordinate deletion

For v∈Q put

    u_v = 2^(−dim Q) Σ_(λ∈Q*) (−1)^(λ(v)) x_λ.

Orthogonality of the characters of the elementary abelian group Q gives

    Σ_(v∈Q) u_v = 1,
    x_λ = Σ_(v∈Q) (−1)^(λ(v)) u_v.

Consequently the u_v with v≠0 are free noncommuting generators of A_Q: these formulas and u_0=1−Σ_(v≠0)u_v give mutually inverse affine linear substitutions. No commutativity of generators is used; the calculation is linear.

Let a:P→Q be injective and write U=a(P). Fix μ∈P*. Its extensions to Q form a coset of the annihilator U^⊥. Summing (−1)^(λ(v)) over that coset gives zero when v∉U. If v=a(w), the sum equals 2^(dim Q−dim P)(−1)^(μ(w)). Hence

    φ_a(u_v) = u_w  if v=a(w),
    φ_a(u_v) = 0    if v∉U.

In particular, for an actual subspace U⊂Q, the restriction map ρ_U:A_Q→A_U has the algebra section ι_U determined by u_v^U↦u_v^Q for v∈U\{0}. The resulting endomorphism E_U=ι_Uρ_U deletes the generators with indices outside U. Thus

    E_U E_V = E_(U∩V) = E_V E_U.

For inclusions W⊂U⊂Q, all these coordinate sections and restrictions compose in the evident way. The induced order on W is the same whether it is inherited directly from Q or through U.

## 3. An explicit compatible-marginal lift

Let U_1,...,U_k be finitely many subspaces of Q. Suppose given s_U∈A_U for every intersection U of a nonempty subfamily, and suppose ρ_W^U(s_U)=s_W whenever W⊂U are such intersections. Then

    z = Σ_(∅≠I⊂{1,...,k}) (−1)^(|I|+1) ι_(U_I)(s_(U_I)),
    U_I = ∩_(i∈I) U_i,

satisfies ρ_(U_j)(z)=s_(U_j) for every j.

To check this, restriction of a summand indexed by I gives the section into U_j of s_(U_I∩U_j). Pair each nonempty I not containing j with I∪{j}. Their restrictions coincide and their signs are opposite. The only unpaired term is I={j}, giving s_(U_j). This works even when some intersections agree or are zero.

If all s_U have augmentation one, then ε(z)=1, because

    Σ_(∅≠I⊂{1,...,k}) (−1)^(|I|+1)=1.

This lifting alone does not preserve J_Q. The next step supplies the missing support argument.

## 4. Lifting a squared full-support polynomial from a hyperplane

Let U⊂Q be a hyperplane, and let ν be its unique nonzero annihilating functional. Every nonzero μ∈U* has exactly two extensions λ,λ+ν to Q; both extensions are nonzero.

Every monomial occurring in s^2, for s∈J_U, contains each nonzero μ at least twice. For each such monomial, choose two of the occurrences of each μ and relabel them by its two distinct extensions. Relabel any additional occurrences by either extension. Insert ν once, for example at the beginning of the word. The resulting word contains every nonzero element of Q* at least once, and restriction to U deletes the inserted ν and recovers the original word.

Extending this choice R-linearly gives, for every s∈J_U, an element j_U∈J_Q with

    ρ_U(j_U)=s^2.

For dim Q=1, the hyperplane is zero. In that case s=1, and insertion of the unique ν gives j_U=x_ν, with restriction 1. Thus the same assertion includes the first induction step.

Equivalently, ρ_U(J_Q) contains J_U^2. The argument is about ideals in a noncommutative free algebra and requires no division at this stage.

## 5. The finite product that restores full support

Assume now that U_1,...,U_k are all the hyperplanes of Q, and that compatible full-support polynomials s_U have been chosen on all proper ordered subspaces. Construct z as in section 3, using all intersections of hyperplanes. Choose j_i∈J_Q satisfying ρ_(U_i)(j_i)=s_(U_i)^2 as in section 4. Then

    k_i = z^2−j_i

lies in ker ρ_(U_i). Choose any order on the hyperplanes and define

    T_Q = z^(2k) − (z^2−j_1)(z^2−j_2)···(z^2−j_k).

This polynomial has three required properties.

**Full support.** Expanding the ordered product, its term that uses z^2 from every factor is exactly z^(2k). That term cancels. Every remaining summand contains at least one j_i as a factor. Since J_Q is a two-sided ideal, every remaining summand belongs to J_Q. Hence T_Q∈J_Q. The factors need not commute.

**Prescribed restrictions.** On restriction to U_i, the i-th factor of the product becomes zero. Hence the whole product becomes zero, regardless of the other factors and of the chosen order. Therefore

    ρ_(U_i)(T_Q)=s_(U_i)^(2k).

If P is any proper subspace, choose a hyperplane U_i containing it. Compatibility then gives

    ρ_P(T_Q)=s_P^(2k).

**Augmentation.** Because ρ_(U_i)(k_i)=0 and augmentation factors through ρ_(U_i), each k_i has augmentation zero. Since ε(z)=1, ε(T_Q)=1. Alternatively this follows by restricting to zero.

This is the support-preserving step missing from the earlier Fourier observation. It is a finite polynomial construction; no completion, infinite sum, limiting distribution, or localization at an odd prime is used.

## 6. Induction over the dimension bound

For n=0 choose t_0=1. Suppose a coherent full-support family has been constructed for all ordered binary spaces of dimension at most n−1. A space of dimension n has

    k_n=2^n−1

hyperplanes. Set N_n=2k_n. Replace each existing polynomial t_P, with dim P<n, by t_P^(N_n). This replacement preserves augmentation, full support, and all restriction identities among these lower-dimensional spaces.

For every isomorphism class of ordered n-dimensional spaces Q, use the old lower-dimensional family as the s_U in section 5 and choose T_Q there. Its restriction to any proper subspace P is exactly the new polynomial t_P=t_P,old^(N_n). Transport the construction across order-preserving linear isomorphisms. This is unambiguous: an order-preserving permutation of a finite linearly ordered set is the identity, so the ordered spaces have no nonidentity automorphisms.

This produces the required family at bound n. The only denominators introduced in the construction are the powers of two in the Fourier coordinate changes. The induction therefore proves the polynomial theorem over Z[1/2].

## 7. Optional uniform complexity and denominator bounds

There are explicit, very large bounds independent of the order type. Let L_0=D_0=0 and recursively set

    L_n=(2^n−1)(2L_(n−1)+1),
    D_n=2(2^n−1)(D_(n−1)+(n−1)L_(n−1)).

One can make every polynomial at bound n have degree at most L_n and coefficients in 2^(−D_n)Z. To see this, express a section from a proper U⊂Q in x-coordinates:

    ι_U(x_μ^U)=1−2 Σ_(v∈U, μ(v)=1) u_v^Q.

This is affine linear with denominator dividing 2^(n−1). Thus a polynomial of degree at most L_(n−1) acquires at most (n−1)L_(n−1) additional powers of two in its denominator. The compatible lift z has that same bound. A j_i has degree at most 2L_(n−1)+1 and denominator at most 2D_(n−1). The displayed product has 2^n−1 factors and satisfies the recurrences. The powered lower-dimensional family satisfies the same bounds.

The first pairs (L_n,D_n) are (1,0), (9,6), (133,336), (4005,22050). These are sufficient upper bounds, not optimal. The independently checked dimension-three certificate gives the much sharper actual integral augmentation 16 in that dimension.

## 8. From full-support words to actual embedding equalizers

Fix an ordered nonzero binary space Q and a finite family a_i:P→Q. Apply the polynomial theorem with bound dim Q. Write t_Q as a finite R-linear combination of words c=(λ_1,...,λ_m), each containing every nonzero Q-functional.

For each such word take the coordinate set E={1,...,m} with its usual order, and embed

    j_c:Q→F_2^E,   q↦(λ_1(q),...,λ_m(q)).

The complete functional support implies injectivity. Order the nonzero vectors of F_2^E by putting the complement of j_c(Q) first in the natural antilexicographic coordinate order and j_c(Q)\{0} last in the prescribed order of Q. This is an object of the auxiliary ordered-subset coordinate category, and j_c is an order-preserving embedding after coordinates are forgotten.

For a_i:P→Q let E_i={r:λ_r a_i≠0}. If q∉a_i(P), choose λ vanishing on a_i(P) but not on q. It occurs in c, and the corresponding coordinate is outside E_i. Consequently

    j_c(Q) ∩ F_2^(E_i) = j_c(a_i(P)).

The induced auxiliary order on F_2^(E_i) is therefore the natural order off j_c(a_i(P)), followed by j_c(a_i(P)) in its prescribed P-order. The complete auxiliary marked-support type, including the order on all nonempty subsets, is determined by the restricted word φ_(a_i)(c), with zero letters deleted.

Since φ_(a_i)(t_Q)=t_P for every i, all these restricted classes agree in the exact auxiliary colimit. Clear the finitely many powers-of-two denominators in t_Q to get an integral class of augmentation 2^b. Apply integral exactness of the auxiliary colimit to the finite difference map

    Z[Emb(Q,U(−))] → ⊕_(i>1) Z[Emb(P,U(−))],
    [j] ↦ ([j a_i]−[j a_1])_(i>1).

The class lifts from the colimit of the objectwise kernels. Joint embedding of finitely many auxiliary objects combines its finitely many representatives into one object. Connectedness makes augmentation agree with the ordinary integer augmentation. Forgetting coordinates gives an actual finite integral combination of embeddings Q→D of augmentation 2^b on which every difference a_i−a_1 vanishes.

After dividing by 2^b, this is an affine equalizer over Z[1/2]. The finite affine criterion for exactness of colimits now proves the categorical conclusion. This last step uses the existing checked auxiliary exactness theorem and the existing checked affine criterion; it does not identify arbitrary presheaves with smooth modules.

## 9. Checks and dependency boundary

The argument before section 8 is entirely algebraic and independent of the dimension-three numerical certificates. The proof uses no determinant, modular rank computation, averaging over a symmetric group, or presumed natural-order marginal bridge. Its noncommutative product works because J_Q is a two-sided ideal and each required restriction kills one factor.

The exactness of the auxiliary category remains an explicit cited input in section 8. The main general theorem must receive a separate independent proof check before being marked settled in the staging index. The dimension-three certificates and their existing check events retain their original scope; they are neither prerequisites for, nor computational verification of, this general induction.
