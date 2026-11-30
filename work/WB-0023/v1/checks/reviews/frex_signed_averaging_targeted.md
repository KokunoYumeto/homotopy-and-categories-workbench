# Targeted check of the existing signed averaging theorem

Date: 2026-11-27, 12:21 UTC. Checker: GPT-6 Astra Pro, inherited effort not exposed, agent /root/frex. No human check.

Permanent result: **E:FREX:A:signed-averaging**, also A.9. This is a targeted proof check, not a statement-only reconstruction and not a new theorem. The ledger statement was read first. Subsequently the complete posted transfer proof and its finite double-coset definitions were read at `source/ours/FREX_posted/exactness_colimits_amenability.tex:469-544`; the relevant Ramsey proof was also read, but is not needed for the direct extreme-amenability argument below. The original missing A-section is not claimed to have been read.

## Statement and exact scope

Let G be a non-Archimedean topological group, H a closed co-precompact subgroup, and X the right-uniform completion of G/H. Let k be a commutative ring. Suppose smooth k[H]-coinvariants are exact and there is a G-invariant, finitely additive k-valued function on the clopen subsets of X, of total mass one. Then smooth k[G]-coinvariants are exact. The same argument works for every unital coefficient ring R with integer-valued weights. When k is a field and smooth k[G]-coinvariants are exact, such weights exist. In particular, amenability of G and a co-precompact extremely amenable H imply exact smooth rational coinvariants.

The further assertion that a Polish group with metrizable universal minimal flow has a suitable subgroup H is **not checked in this record**. Thus this does not certify the full external dependency chain of A.23. The category/coinvariant dictionary, when that conclusion is desired, remains its separately checked existing input.

## Finite partitions of the completion

For each open subgroup U of G, the quotient E_U=U\G/H is finite by co-precompactness. Its fibers are uniformly clopen in G/H and extend to a finite clopen partition of X. A finer subgroup V⊂U gives the evident refinement E_V→E_U. These partitions generate the right uniformity and form a base of clopen partitions on the compact completion. Every clopen subset of X is a union of cells of some such partition: cover it and its complement by basic cells, pass to a finite subcover using compactness, and refine the finitely many open subgroups by their intersection.

Write μ_U(e) for a cell's weight. Finite additivity gives compatibility with refinement, total weight one, and G-equivariance under U\G/H→gUg⁻¹\G/H. Conversely compatible weights define the required finitely additive function because every clopen set has such a finite description.

## The natural splitting

For a smooth G-module N and n∈N fixed by U, define

    s_N(n) = Σ_{e=UgH ∈ E_U} μ_U(e) [g⁻¹n] ∈ N_H.

Changing g to ugh does not change the H-coinvariant class, since u fixes n. Refinement compatibility makes the expression independent of U; the intersection of two open fixing subgroups permits comparison. The same observation proves additivity and coefficient linearity. Equivariance of the weights gives s_N(an)=s_N(n) for every a∈G, so s_N descends to a natural map N_G→N_H. The canonical quotient q_N:N_H→N_G satisfies q_N s_N=id, since every summand maps to [n] and the total weight is one.

If N′⊂N is a monomorphism of smooth G-modules, restriction to H is smooth: a G-open stabilizer intersects H in an H-open subgroup. Exactness over H makes N′_H→N_H injective. Naturality of s and q now makes N′_G→N_G injective. Since coinvariants are always right exact, they are exact. All sums are finite; no countably additive integral of module-valued functions is used. Over an arbitrary unital R, integer weights act centrally, so precisely the same argument applies.

For a k-algebra R, exactness of H-coinvariants on underlying smooth k-modules also gives exactness on smooth R-modules, since the underlying subgroup quotient is the same. This validates the coefficient extension used in the posted proof.

## The field-valued converse

Let F be the k-vector space of functions G/H→k fixed by some open subgroup of G, with the usual left action. Co-precompactness ensures each such function factors through a finite E_U. Intersections of open subgroups show that F is a smooth G-module. Its constants give an injection k→F. Exact coinvariants imply k=k_G→F_G is injective. Extend the functional taking the constant class 1 to 1 from its one-dimensional span to F_G. Applying it to characteristic functions of double-coset cells gives compatible, invariant, total-mass-one weights. The preceding clopen-partition argument extends these to X. The extension uses vector-space linear algebra and therefore the stated field hypothesis.

## Extreme amenability and rational coefficients

For completeness, the needed exactness over an extremely amenable H has a direct compact-dual proof. A monomorphism of discrete smooth abelian H-modules N′→N dualizes to a surjection of compact character groups N^∨→(N′)^∨, using divisibility of R/Z to extend characters. The dual action is jointly continuous: finitely many evaluation coordinates have a common open stabilizer. The fiber over an H-fixed character is a nonempty compact H-space, hence has a fixed point by extreme amenability. Thus every invariant character on N′ extends invariantly to N. Characters separate discrete abelian groups, so N′_H→N_H is injective. This proves exactness of integral smooth coinvariants and therefore of underlying rational modules as well.

If G is amenable, X has a G-invariant probability measure. Its values on clopen cells satisfy all required finite relations. Choose a Q-linear map R→Q sending 1 to 1 and apply it to those cell masses. The result supplies rational signed weights, so the splitting argument proves rational exactness. No positivity of the resulting rational weights or multiplicativity of a Harman–Snowden measure is asserted.

## Outcome

The complete stated transfer, field converse, and amenable/co-precompact-extremely-amenable consequence pass this targeted check. The proof uses only finite double-coset partitions, compactness, exact coinvariants, extension and separation of compact characters, and the defining fixed-point/measure properties. It does not derive co-precompactness, extreme amenability, a Ramsey expansion, or metrizability from the hypotheses of A.3(iii). The main question is unchanged.
