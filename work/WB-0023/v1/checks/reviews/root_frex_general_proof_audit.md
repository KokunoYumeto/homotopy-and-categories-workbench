# General dyadic exactness: full proof and dependency audit

Date: 27 November 2026. Checker: GPT-6 Astra Pro (ChatGPT Pro mode), root, effort not exposed. No human check. This is a targeted proof check, subsequent to the separately preserved reconstruction in `root_frex_general_dyadic_reconstruction.md`; it is not a statement-only check.

## Author's complete polynomial construction

I read all nine sections of `checks/research/frex_general_dyadic_polynomials.md` and the corresponding argument in the paper. The Fourier substitution is an invertible affine change of noncommuting generators over Z[1/2]. The annihilator character sum proves the asserted restriction rule, including the zero subspace. The sections in Fourier coordinates compose on intersections. In the inclusion–exclusion lift, terms indexed by a nonempty set not containing a fixed hyperplane cancel with the term obtained by adjoining that hyperplane. The singleton term is the required marginal. Augmentation is one.

The author's support repair is different from the ideal-power construction I reconstructed. For a hyperplane U, every nonzero functional of U has exactly two nonzero extensions, and the unique nonzero annihilator of U is a third kind of letter, deleted on restriction. In a word from the square of a full-support polynomial, choose two occurrences of each restricted functional, label them by its two extensions, and insert the annihilator once. This constructs a full-support lift j_U of the square. The dimension-one case is valid too: the square on the zero subspace is 1 and its lift is the single nonzero letter.

For h hyperplanes and a compatible lift z, the expression

    z^(2h) − product_U (z² − j_U)

is a full-support polynomial. The product is ordered; commutation is not used. Its expansion has exactly one term with no j_U factor, namely z^(2h), which cancels. Each remaining term belongs to the two-sided full-support ideal. Restriction to U kills its corresponding factor, so the marginal is the 2h-th power of the old polynomial on U. Each factor has augmentation zero. Updating every lower-dimensional polynomial by the same exponent 2h preserves all lower restriction identities. Rigidity of a finite total order makes transport between representatives unambiguous. Thus the induction is coherent for every fixed dimension bound. It does not claim a single family compatible as the bound grows.

The degree and denominator recurrences in section 7 also check: Fourier sections are affine linear with denominator dividing 2^(n−1); insertion/relabeling introduces no denominator. The first pairs are (1,0), (9,6), (133,336), (4005,22050). They are upper bounds, not minimum augmentations.

## Passage to embeddings

I checked the full categorical passage for words with arbitrary positive multiplicities. For a subspace P of Q and a complete word, the coordinate support of P meets the evaluation copy of Q exactly in P: a vector outside P is separated by a functional vanishing on P, and that functional occurs in the word. The induced order on the entire coordinate subspace is therefore the canonical order for the restricted word, not merely the order on its evaluation copy. Polynomial naturality gives equality in the auxiliary colimit. Exactness applied to the finite difference map lifts this class to objectwise kernels. Joint embedding combines its finite representatives; connectedness preserves augmentation. Clearing only powers of two gives an integral equalizer of power-of-two augmentation. This verifies every step of section 8, subject to the explicitly cited auxiliary Ramsey theorem below.

## Ordered-subset Ramsey input

Primary source opened in machine-readable form: Hubička, J., & Nešetřil, J. (2019), *All those Ramsey classes (Ramsey classes with closures and forbidden homomorphisms)*, Advances in Mathematics, 356, 106791. DOI: https://doi.org/10.1016/j.aim.2019.106791. Version https://arxiv.org/src/1606.07979v4, source archive SHA-256 `eca78a78060c817110e2c7635663e2eac0159f683330fa06bcc96d918bc1505a`. Relevant source: `ramsey.tex`, lines 3372–3427; Theorem 4.46, printed pp. 75–76. I read the definitions, exact theorem, and its incidence-closure proof; I also read the statement of its cited Theorem 2.11. I do not claim an independent re-proof of the latter's general partite-construction theorem.

The theorem explicitly permits an independent linear order on every relation's tuple set. This matches the needed hypothesis. For a target with b points, encode each nonempty subset of size at most b by its increasing list padded to length b by its last entry. Different subsets give different tuples. In a Ramsey target, the order induced on the canonical tuples that occur is a partial specification of a total subset order and can be extended. Every encoded copy of the full target retains every one of its subset comparisons. Every smaller source copy inside it is also an encoded copy: all its canonical tuples occur and every other b-tuple was absent already in the encoded full target. Hence a monochromatic encoded target gives a monochromatic target for the original subset category. This checks the particular reduction, rather than substituting a Ramsey theorem for point orders alone.

Amalgamation of both orders is valid: the two total orders agree on common points, and their total subset orders agree on precisely the subsets of the common set. Each pair of agreeing linear orders has a common extension on the union; new mixed subsets can be inserted afterward. The class has joint embedding and countably many finite types. The finite affine criterion and the circle-valued character proof of Ramsey-implies-integral-exactness in the paper were read in full. Their application therefore gives the stated auxiliary exactness.

## Necessity of inverting two

I read all of the existing `ours/FREX/notes/ordered_vector_obstruction.tex`, including the target-independent coordinate argument. Its five planes are 123, 167, 257, 347, and 365 in the reference order 1<2<3<4<6<5<7. All are correctly ordered linear images. In an auxiliary natural binary order, the comparison indicator is the leading-coordinate functional of the difference, evaluated at the larger comparison argument. The four comparison terms reduce to ε_3(7)+ε_7(3), which equals the indicator that 4 lies between 3 and 7. Thus their sum with that indicator vanishes. On a common plane map the five test functions sum to one: the two duplicate comparisons cancel, and the median indicator is the sum of the two comparisons against the middle argument. Applying these functions to a hypothetical augmentation-one equalizer gives 0=1.

The same calculation works in every nonzero commutative ring of characteristic two, not only the field F2. If 2 is not invertible in R, R/2R is nonzero. An affine equalizer over R would descend to one over R/2R, where the calculation contradicts augmentation one. This proves the negative direction for exactly the coefficient-ring scope used in the new theorem. No bounded-dimensional enumeration is used as a proof for arbitrary targets.

## Outcome

The author's explicit support-restoring product, the full finite-dimensional induction, the general embedding bridge, and the coefficient-ring necessity pass this targeted audit. The cited Ramsey theorem has been opened at its exact hypotheses and proof, and the application to ordered subsets is checked. The existing parity result remains credited to its original statement; the new positive direction does not alter its provenance. The separate blind reconstruction attempt is still pending and must not be relabeled as completed by this audit. General amenability-to-rational-exactness and total prime-field-to-rational transfer remain outside this theorem.
