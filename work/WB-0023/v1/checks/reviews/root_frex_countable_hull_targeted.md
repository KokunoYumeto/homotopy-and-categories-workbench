# Whole-proof targeted check: countable total and exact subcategories

Date: 27 November 2026, UTC. Checker: GPT-6 Astra Pro; inherited reasoning effort is not separately exposed. No human check is claimed.

This is a targeted check, not a statement-only reconstruction. The checker received a method lead before reading the complete author proof and then read all eight sections of `checks/research/frex_countable_hull_reduction.md`. The separate worker assigned a statement-only reconstruction has not received that proof.

## Statement and verdict

For a nonempty connected small total category A and a countable family of coefficient rings over which A has exact colimits, every countable subcategory is contained in a countable total subcategory with the same specified exact coefficients. Countably many specified failures of coefficient exactness can also be preserved. Fullness of the resulting subcategory is asserted only if A has countable hom-sets.

The complete proof passes this targeted check. In particular, a counterexample to the total all-prime-field-to-rational-exactness implication exists if and only if one exists with countably many morphisms. This is a size reduction; it neither constructs such a counterexample nor proves the implication. Independent reconstruction remains a separate checking event.

## 1. Exactness is detected by finite quivers

The multi-target form of the affine criterion is essential and correct. For a finite quiver, the difference map from the finite sum of covariant representables to the finite sum indexed by its arrows has colimit the incidence map. The all-ones vector is in its kernel. Exact colimits lift this vector to a finite sum of pointwise kernel elements, producing the stated finitely many targets. Connectedness does not produce, and the proof does not assume, one common target.

Conversely, an element of the kernel of a colimit map induced by a pointwise inclusion is killed by a finite sum of the defining colimit relations. A finite quiver contains all these relations and the original element's finite support. Applying each affine component kills the relations pointwise. Injectivity then moves the resulting zero back to the smaller diagram. Summing the augmentation identities recovers the original class. This proves preservation of monomorphisms; right exactness supplies exactness.

Failure therefore has a finite quiver witness. A cocone for that quiver in a subcategory is a cocone in A, since the hom-set inclusions induce injections of their free coefficient modules and preserve composition. This proves precisely the persistence of nonexactness needed by the construction.

## 2. Finite presentations and finite equality witnesses

A finitely presented covariant set functor is a finite coequalizer of finite sums of covariant representables. Extending the same generators and relations to any larger category is left Kan extension: this follows either from the representable universal property and preservation of colimits, or directly from the given quotient construction. The inclusion need not be full.

Two terms become equal in the larger functor precisely when a finite chain of generating relation pairs, postcomposed with specified arrows, connects them. No faithfulness or injectivity of the natural map from the original presentation is needed. The proof explicitly includes equality witnesses when distinct original labels become equal after extension.

For a finite collection of nerve simplices and specified face identifications, adjoining representatives and the finitely many arrows in these equality witnesses makes the same data valid in an intermediate subcategory. Closure under actual composition in A preserves all compositional equalities. The enlargement has finitely many generators over the initial category, not necessarily finitely many arrows; countability is the property subsequently used.

## 3. Filling witnesses remain finite

Every integral homology class of a simplicial set has a finite chain representative. When its image bounds, the bounding chain is finite. All cancellations in its boundary involve finitely many simplices and face identifications, so the preceding lemma transfers the equation. Using unnormalized chains avoids an implicit assumption that a simplex remains nondegenerate on extension.

Every fundamental-group element of a nerve realization is represented by a finite edge word. A null word has a finite proof using edge cancellation and triangle relations. The same finite lifting argument therefore transfers nullhomotopies. This requires neither a global simplicial approximation theorem with infinitely many cells nor an assertion that a finite subcategory already has contractible realization.

## 4. Countability of the closure construction

A countable category has countably many finite quivers and finite set-functor presentations. Every value of such a presentation, and hence its category of elements, is countable. There are countably many finite integral cycles and finite edge words. Choosing one witness for every such task, and one affine witness for each quiver and each ring in the given countable family, adds only countably many objects and arrows.

This argument does not enumerate all elements of an uncountable coefficient ring. One finite witness is selected for each pair consisting of a quiver and a specified ring. Its finitely many scalar coefficients do not alter the count of category arrows adjoined. Closing a countable arrow set under finite composition preserves countability.

Connectivity is imposed by countably many finite zigzags. If A has countable hom-sets, fullification on a countable object set still has countably many arrows. The increasing union of these full subcategories is full. Without that hypothesis the proof makes no full-subcategory claim.

## 5. Arbitrary set-valued diagrams are covered

The final verification does not restrict the values of F:B→Set to be countable. A finite cycle or edge loop involves finitely many element-vertices and arrows. Introduce one generator for each distinct element-vertex and one relation for every arrow in this finite data, including its required faces. This gives a finite presentation with a natural map to F.

The given chain lifts to an actual cycle before passing to A: equal cancelling faces have the same base arrow strings and initial element-vertex, and hence the same generator; the finitely imposed arrow relations identify the other faces. The corresponding edge word is likewise already a loop. Equalities used here are explicitly presented, not inferred from a potentially noninjective map to F.

The stage construction fills this presentation's cycle or loop at the next stage. Extension to B and the map to F then fill the original witness. Thus every component of the category of elements of every F is simply connected and has zero integral homology in positive degrees.

The realization of each nerve component is a CW complex. If a higher homotopy group were nonzero, take its least positive degree above one; the Hurewicz theorem would identify it with the homology group in that degree. That group is zero. Hence every component is weakly contractible, establishing totality at exactly the stated action-component characterization.

## 6. Scope and dependencies

The known characterization of totality by components of categories of elements is the explicitly stated input from Proposition 2.3 of *Exact, total and filtered small categories*. The author's finite affine criterion and all closure arguments have been checked here in full. Standard simplicial homology, the edge-and-triangle presentation of the fundamental groupoid, and Hurewicz are used at their usual scope.

No Fraïssé structure, rigidity, amalgamation, finite hom-sets, or group amenability is preserved by this argument. It supplies no new reduction for the already countable amenability problem. The coefficient family F_p and the retained nonexact coefficient Q give the claimed countable counterexample reduction. The general theorem and this consequence have passed a full author proof and this whole targeted check; the separately commissioned statement-only proof is still pending at the time of this record.

## 7. Whole targeted check of the separate statement-only proof

The entire 320-line record `checks/reviews/exit_frex_countable_hull_statement_only.md` was read after the preceding author-proof check. Its original SHA256 is `e7c2debf31c03115928c74df5c43b33092e44c6e0493bec546405b8015291f11`. This is another targeted reading by the root, not another independent re-proof. The independent event belongs to the separate reconstruction author.

The proof passes in full. It independently proves the affine criterion, then uses the universal finite set-functor presentation of a map from a finite connected simplicial set. The chosen nullhomotopy has compact image in a CW realization and therefore finite nerve support. Finite congruence chains transfer all its edges and the boundary labels, including labels identified only after extension to the ambient category. Nerve composition preserves every higher simplex. Countably many tests suffice, and their universal property covers every final set-valued functor, regardless of its value cardinalities.

The finite-support lemma is justified using closure finiteness and the CW weak topology; the weakly contractible target nullhomotopes finite complexes by the ordinary cell extension argument. Section11 correctly reduces a possibly disconnected counterexample to a rationally nonexact connected component, preserving all prime-field exactness and totality. The source theorem and independent argument therefore establish the claimed countable counterexample reduction.

At the first reading, the independent theorem explicitly preserved one nonexact coefficient ring; the author paper permits countably many. The independent worker was asked to append that countable initial-union extension before the whole strengthened statement is marked independently reconstructed. This is a scope bookkeeping distinction, not a gap in the one-obstruction proof or the C.4 consequence.

## 8. Countably many nonexact coefficients: independent addendum checked

The independent worker appended the requested stronger statement before opening any author proof. The entire addendum, beginning at line322 of `checks/reviews/exit_frex_countable_hull_statement_only.md`, has now been read. Its countable union of finite obstruction quivers is a countable initial arrow set; closure under finite composition remains countable, and every obstruction persists under all subsequent subcategory enlargements. The full-subcategory clause is unchanged. This proves the complete paper quantifier independently and closes the preceding scope qualification. The expanded independent record has SHA256 `6e57055388f49b66005733f94f7e09c90b0330ebdfa939f3838383eb6254b8d9`.
