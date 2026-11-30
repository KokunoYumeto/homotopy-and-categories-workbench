# Whole proof checks: coefficient profile and all-ring countable hull

27 November 2026, 11:41 UTC. GPT-6 Astra Pro, root; effort not exposed. No human check.

I read the complete coefficient-profile proof in Section 9 of `checks/research/frex_countable_hull_reduction.md` and subsequently all 194 lines of `checks/reviews/exit_frex_coefficient_profile_statement_only.md`. This is a targeted proof check. The latter record is a reconstruction from the statement with its prior exposure to the earlier C.5/C.7 torsion arguments expressly documented; I do not relabel that earlier exposure as blind.

For an arbitrary small category A, the precise profile is: A is exact over a commutative unital ring R if and only if it is exact over every F_p with R/pR nonzero, and over Q when char(R)=0. The zero ring is treated separately and satisfies the condition vacuously. No totality, connectedness or finiteness assumption is used in this assertion.

The category bar complex computes higher colimits on arbitrary module diagrams, not only flat or projective values. The reconstruction explains this using induced diagrams, projective resolutions of their values, and an objectwise split bar resolution by colimit-acyclic terms. The underlying abelian-group complex is independent of the available scalar structure. Long exact sequences, exact filtered colimits and rational scalar extension are therefore used legitimately.

Necessity follows by restriction to R-algebras and faithful flat descent along a nonzero algebra over a field. In particular R/pR need not be a field, and R itself need not be torsion-free. Rational localization is nonzero exactly when the nonzero unital ring has characteristic zero. The proof does not silently assume the existence of a preferred residue field.

For sufficiency, torsion subdiagrams have only nonunit-prime torsion. Filtration by bounded exponents, primary decomposition and the filtered union of the subdiagrams killed by n! prove their acyclicity. For the torsion-free quotient N, the sequence 0→N→N→N/pN→0 makes all positive higher colimits uniquely p-divisible at every nonunit prime; invertible primes act invertibly directly. Thus these higher colimits are Q-vector spaces. Rational exactness annihilates them in characteristic zero; in positive characteristic the torsion-free quotient is already zero. The author uses an equivalent rationalization-and-torsion-quotient argument. Both cover all positive degrees, including the degree-one endpoint.

The spectrum formulation follows by checking the fibers over (p) and the generic point (0) of Spec(Z). Nonzero R/pR and nonzero Q⊗R are precisely the conditions for those fibers to have points. No assertion that the exactness profile is stable under generization is made or needed.

The all-ring countable-hull consequence tests only the countable family {Q}∪{F_p}. The previously checked hull theorem preserves both successes and failures in this family; the profile theorem then preserves every commutative ring at once. For disconnected A, components meeting the specified countable subcategory are retained, together with one failing component for each failed test field. Componentwise hulls are united; exactness of direct sums and extension by zero prove the componentwise criterion. This repairs the initially implicit connectedness restriction. The empty category and empty initial subcategory are handled explicitly; the nonempty case adds an arbitrary component if otherwise none was selected.

The whole proofs pass at these scopes. The coefficient profile does not establish the missing implication that all closed points force the generic point for a total category. The hull consequence grants the separately verified countable-hull theorem, whose proof is not re-certified by this record.
