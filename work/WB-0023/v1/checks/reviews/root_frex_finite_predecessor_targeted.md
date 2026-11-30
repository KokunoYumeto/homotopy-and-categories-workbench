# Whole targeted check: finite-predecessor replacement candidate

Date: 27 November 2026, 11:25 UTC. Checker: GPT-6 Astra Pro, root; effort not exposed. No human check. This is a targeted reading of the complete author argument, not a statement-only reconstruction. The author had described the forward-attachment method before transmitting the proof.

## 1. Exact material read

The original complete 218-line `checks/research/frex_finite_hom_replacement_candidate.md` was read, then the two-line-expanded 220-line revision including the delayed-task Kan transport and exact subdivision convention. The latter has SHA-256 72a5138606b3f98f75c0500b81a6ae803ad961d1308bb161133079154cdba799. Every section was read, not only the two delicate lemmas. Its finite affine criterion is the previously independently reconstructed and whole-checked theorem; that dependency is explicit.

Primary Kerodon pages were opened for Construction 3.3.6.1 and the full displayed proofs of Proposition 3.3.4.8, Theorem 3.3.5.1, Propositions 3.3.5.7, 3.3.5.8, 3.3.6.7, 3.3.6.9, 3.3.7.6, and 3.5.2.1. Exact URLs include https://kerodon.net/tag/00YR, /00Z2, /00Z7, /00Z8, /00ZA, /00ZH, /00ZK, /00ZP, and /04HC. Their local proofs were checked. General simplicial homotopy and subdivision facts cited within those proofs remain standard cited inputs; this is not a claim of auditing every earlier chapter of Kerodon. No original-byte digest is fabricated for web-rendered HTML.

## 2. Coefficient witnesses and protected failures

Duplicating each vertex of an obstruction quiver into an old and a new layer gives a finite direct category. The identity-labelled cross-layer edges identify the two coefficient vectors after mapping to A. An affine witness in any later category over A would therefore give a witness for the original obstruction. Combining terms whose target images coincide is legitimate in the finite target sum. This protects failure for every selected ring without requiring the functor to A to be full, faithful, or final.

The positive coefficient extension uses only finitely many arrow supports. Equating precisely the finitely many equal A-labelled paths makes the chosen coefficient identities hold as identities in the free module on the new category's arrows. No coefficient enumeration is needed, even for an uncountable ring. The finite affine criterion is applied to all finite quivers, so the resulting conclusion is all-module colimit exactness.

## 3. Forward presentations and label collisions

Each finite stage keeps the previous category full and adds only arrows whose targets are new, with a strict acyclic ordering on the new generators. Its free path category is finite. Every imposed relation has new target, and postcomposition cannot return to an old target. Consequently the generated congruence cannot collapse an old arrow or create a new arrow between two old objects. No cancellativity or monicity is silently used.

For the relative label lemma, the boundary poset is a lower ideal. Its prescribed functor may identify objects or arrows; the free presentation still adds no arrow from a new vertex to an old one. Each new Kan-extension label has one finite representative. Equality of two such labels in the pointwise set colimit is precisely a finite zigzag of generating identifications. Adjoining its representative arrows and imposing the displayed path relations at the new target realizes each zigzag. The equalities involving G(h) already hold in G, so these arrow relations give the needed equality of elements after left Kan extension. All equations are valid in A and all have new target. This closes both existence of the lifted diagram and preservation of the old full subcategory.

## 4. Subdivision and totality

Every iterated subdivision of a simplex is the nerve of the finite poset of iterated nonempty face chains. The corresponding subdivided boundary is a lower ideal. The finite boundary map passes by adjunction to a finite Ex stage. In the ambient action category its image lies in one component because n≥2; totality makes that component weakly contractible. Its Ex-infinity component is Kan and contractible, so the boundary has a filler. Finite presentation of the boundary and simplex puts the filler and its boundary agreement at one finite stage.

The exact transition convention was checked in Kerodon Construction 3.3.6.1: it is rho_(Ex^r X), not Ex^r(rho_X). The adjoint subdivision map is therefore Sd^r of the last-vertex map of the domain, exactly as the revised proof states. The two other-looking last-vertex maps are merely homotopic in general and are not equated. The relative lifting lemma applies to the actual resulting boundary functor. Thus the eventual filler is for the original map in Ex-infinity, not an uncontrolled modification of its homotopy class.

## 5. Scheduling and passage to arbitrary actions

The delayed-task paragraph is necessary and is now explicit. A task born on C_m but processed over C_l uses G_l=Lan_(C_m→C_l)G. Kan extension sends each representable to the corresponding representable and preserves colimits, so it transports the finite presentation. The identity Lan_(u_l)G_l≅Lan_(u_m)G preserves the ambient label problem. This permits the entire extension to occur over the current stage and leaves every previous arrow intact.

There are countably many finite presentations on each finite stage and finite values for every such presentation. Hence the diagonal scheduling really processes all finite boundary tasks. For an arbitrary final B→Set action, a given finite boundary uses finitely many objects, arrows, and elements and is represented by one of these finite presentations. Its natural map to the actual action transports the eventual filler by the Kan-extension adjunction. Boundary fillers in all dimensions n≥2 kill every positive homotopy group of each Kan component; connectivity is asserted componentwise. Nerves realize to CW complexes, so weak contractibility has the required contractible homotopy-type meaning.

Every final incoming slice is finite because no later stage creates an arrow to an earlier object. The topological ordering of successive finite blocks gives the claimed natural-number degree with finitely many objects below every bound. Root connections use fresh copies of finite zigzags and preserve this ordering. They ensure connectedness without adding a strict cocone for an arbitrary diagram. Nothing in the construction forces filteredness.

## 6. Outcome and remaining verification state

The complete revised author proof passes this targeted check. It proves the proposed acyclic replacement with finite incoming slices, preserving each prescribed countable family of exact and nonexact coefficient rings, conditional only on its explicitly cited standard subdivision/Ex facts and the separately verified finite affine criterion. This is a potential strict refinement of the countable total-C.4 gate, not a solution of C.4. At checkpoint08 it remained labelled a candidate while its separate statement-only reconstruction and paper integration were pending; the review did not count it as movement. Those pending requirements must be completed before the final theorem record is treated as finished.
