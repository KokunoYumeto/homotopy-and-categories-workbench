# Whole proof checks: countable direct replacement

27 November 2026, 11:41 UTC. GPT-6 Astra Pro, root; effort not exposed. No human check.

## Scope and exposure

This is a targeted whole-proof check, not an independent reconstruction. Before it I had read and checked the FREX author's forward-attachment construction, including its subdivision and finite-presentation arguments. I subsequently read all 423 lines of `checks/reviews/cp2_frex_acyclic_replacement_statement_only.md`, whose author had not seen that construction. I then read all 101 lines of `checks/reviews/linear_frex_countable_replacement_statement_only.md`, a separate reconstruction of the stronger assertion from its statement alone. The latter author had seen neither other replacement proof.

The stronger assertion starts with an arbitrary nonempty category D with countably many morphisms. It constructs a faithful functor p:B→D with a strictly increasing natural-number degree, finitely many objects in bounded degree ranges, finite incoming slices, a bijection on components, equivalence of totality, and equivalence of exactness over every commutative coefficient ring simultaneously. No totality assumption on D enters the construction. Both reconstructions establish the stronger category-of-elements weak equivalence for every set diagram on B.

## Construction and finiteness

The nested finite alphabets need not be closed under composition. Objects are copies (d,n), and arrows between different levels are exactly the D-labels of the permitted finite-length successive-level paths. Composition is well defined because equality of labels is a congruence. The label functor is injective on each Hom set, although it is not asserted full. Finite path length and finite alphabets imply finitely many arrows into each fixed object; they also imply that the entire incoming slice, including its morphisms, is finite. Cycles or infinitely generated endomorphism monoids in D cause no problem.

Identity-labelled vertical arrows exist at every later stage. Every fixed D-arrow with a given source copy lifts to every sufficiently late target copy. This eventual lifting is checked by padding with identities before and after the chosen alphabet stage. It does not claim that arbitrary arrows lift at the original level.

## Kan extension and exactness

In the CP2 reconstruction, the comma category (p↓d) is filtered: finitely many labelled arrows to d map to one sufficiently late identity-labelled d-copy, and injectivity of labels enforces all required commutative triangles and equalizes parallel arrows. The identity-labelled d-ray is final in this comma category, with the correct incoming orientation for left Kan extension.

The linear reconstruction proves the same left Kan formula directly. At d it is the filtered colimit along the vertical d-ray. Eventual lifting and equality of labels make the D-action independent of choices, and the adjunction is checked explicitly. For modules it is exact over every ring. The natural counit p!p*G→G is the actual identity-colimit isomorphism, not merely an unrelated abstract isomorphism.

The colimit identity colim_B=colim_D p!, together with exactness of p!, proves one implication for coefficient exactness. The reverse uses exact restriction and the actual counit to identify colim_D with colim_B p*. Both implications are valid for all coefficient rings using the same B.

## Totality and components

For every set diagram F, the induced functor El_B(F)→El_D(p!F) has a nonempty filtered incoming comma category at each target element. Nonemptiness is representation of an element in the filtered colimit. Every comma object reaches an identity-labelled d-copy; finitely many representatives reach one stage where their elements agree. Parallel arrows become equal after a sufficiently late lift of the structural map, by faithfulness on the resulting Hom set. All three filteredness conditions are proved, rather than inferred from connectedness alone.

Quillen's Theorem A then gives a weak homotopy equivalence. This transfers totality from D to B. Applying the same result to p*G and using the actual counit transfers totality from B to D. Taking the singleton diagram proves the assertion about connected components, and in fact a weak equivalence of the underlying nerves. CW realization upgrades weak contractibility of components to contractibility in the homotopy-type sense used here.

## Outcome and dependency limits

Both entire reconstructed arguments pass at their stated scopes. Their constructions are effectively the same finite-level telescope, independently found from the statement in the recorded exposure conditions. This agreement is not represented as different-model or human verification. The CP2 proof originally received the countable-family total-replacement assertion and a granted countable-hull input; its stronger arbitrary-D assertion is separately checked by the later linear reconstruction.

Quillen's Theorem A and contractibility of filtered-category nerves remain named standard homotopy inputs in these two records. This check verifies their hypotheses and use; it does not by itself certify their complete external proofs. The all-ring total-replacement consequence additionally uses the separately checked countable hull and coefficient-profile theorem. None of these statements decides the outstanding implication from all positive-characteristic fields to the rationals.
