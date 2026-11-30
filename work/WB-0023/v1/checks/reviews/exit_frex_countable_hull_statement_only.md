# Statement-only reconstruction of the countable total exact hull

**Date:** 27 November 2026 (UTC).  
**Checker:** GPT-6 Astra Pro; same-model statement-only reconstruction; reasoning-effort setting not exposed.  
**Human checking:** None.  
**Scope:** The countable-hull statement supplied by the parent, including its full-subcategory clause and retention of a finite exactness obstruction. This is verification of a proposed reduction, not a proof that the category sought in the final existence equivalence exists.

## 1. Exposure boundary and outcome

For this task I received the theorem statement reproduced below and, subsequently, the precise finite affine-quiver criterion in Section 3. I did not open any new FREX reduction proof, author record, or other worker's proof or review of this statement. I did not ask for a proof hint or delegate the reconstruction. Before this assignment I had worked on different FREX statements concerning dyadic polynomials and their categorical bridge; that prior work is not used here. My immediately preceding audit concerned the unrelated finite-prime divided-power comparison theorem.

The finite affine-quiver criterion was permitted as an input. I give a direct proof of it below, so the reconstruction does not leave its sufficiency or necessity as an unexamined grant. The characterization of totality is exactly the one in the task; no alternative theorem about total categories is invoked. The elementary finite-support facts about nerves and CW complexes used below are also explained.

**Outcome:** the proposed statement is proved. The essential point is that a finite diagram of elements of an arbitrary set-valued functor has a universal presentation with finitely many generators and relations. A nullhomotopy for that universal diagram in the ambient total category uses finitely many morphisms and finitely many relation witnesses. Those witnesses can be included in a countable hull. It is not necessary to enumerate all set-valued functors, to extend an arbitrary functor from a subcategory, or to assume that a left Kan extension is faithful on its values.

This full reconstruction was saved before any author proof was opened. No novelty claim is made.

## 2. Precise statement and conventions

For a covariant functor `F:C -> Set`, its category of elements has objects `(c,x)` with `x in F(c)`. A morphism `(c,x) -> (d,y)` is a morphism `f:c -> d` in `C` with `F(f)(x)=y`. Write `El_C(F)` for this category and `N(C)` for a category's nerve.

Call `C` **total** here if every connected component of the geometric realization of `N(El_C(F))` is weakly contractible, for every covariant set-valued functor `F`. Equivalently, the formulation in the task says that every component of the category of elements is weakly contractible. Connected components of a category are taken with respect to the unoriented graph of its morphisms.

For a commutative unital ring `R`, say that `C` is `R`-exact if the colimit functor from covariant `R`-module diagrams on `C` to `R`-modules is exact.

**Theorem under review.** Let `A` be a nonempty connected small total category, and let `(R_i)` be a countable collection of commutative unital rings such that `A` is `R_i`-exact for every `i`. Every subcategory `B_0` of `A` having countably many morphisms is contained in a subcategory `B` of `A` having countably many morphisms, with `B` nonempty, connected, total, and `R_i`-exact for every `i`. If all hom-sets of `A` are countable, `B` may be chosen full. A specified finite-quiver obstruction to exactness over another ring may be retained. Consequently, a total category exact over every finite prime field but not over the rationals exists if and only if one with countably many morphisms exists.

“Countable” includes finite. The constructions use ordinary choice to select a witness for each member of a countable family of existing finite-data witnesses. All categories involved are small in the fixed universe. The argument does not assume the coefficient rings themselves are countable.

## 3. The finite affine-quiver criterion, with proof

Here is the exact criterion supplied as a permitted statement. For every finite quiver with vertices `v`, objects `a_v` of `C`, and arrows

\[
 f_e:a_{s(e)}\longrightarrow a_{t(e)},
\]

there must exist finitely many target objects `r_j` and finite sums

\[
 t_{vj}\in R[C(a_v,r_j)]
\]

such that

\[
 t_{t(e),j}\circ f_e=t_{s(e),j}\quad\text{for every }e,j,
 \qquad
 \sum_j\varepsilon(t_{vj})=1_R\quad\text{for every }v.
 \tag{3.1}
\]

The augmentation `epsilon` sums coefficients. There is no single-target requirement and no requirement that each separate augmentation be one. The criterion says that `C` is `R`-exact if and only if these witnesses exist for every finite quiver.

### 3.1. Exactness implies the witnesses

For an object `a`, let `P_a(c)=R[C(a,c)]`. Its colimit is canonically `R`, by augmentation: each generator `[h:a -> c]` represents the same colimit class as `[id_a]`, and augmentation proves that the resulting copy of `R` has no further relation.

For the finite quiver define a natural map

\[
 \Psi:\bigoplus_v P_{a_v}\longrightarrow
              \bigoplus_e P_{a_{s(e)}},
 \qquad
 \Psi_e((t_v)_v)=t_{t(e)}\circ f_e-t_{s(e)}.
\]

Let `K=ker(Psi)`. Exactness of colimits and finiteness of the displayed direct sums identify `colim K` with the kernel of the map

\[
 R^{\{v\}}\longrightarrow R^{\{e\}},
 \qquad (\lambda_v)_v\longmapsto
       (\lambda_{t(e)}-\lambda_{s(e)})_e.
\]

The vector having value one at every vertex belongs to this kernel. An element of a module colimit is represented by a finite sum of elements of its component modules. Choose such a representative of this vector, say elements `k_j in K(r_j)` at finitely many objects `r_j`. Write their components as `t_vj`. Membership in `K(r_j)` gives the first equations in (3.1); their image under the augmentations gives the second equations. This proves necessity.

### 3.2. The witnesses imply exactness

Module colimits are additive and right exact. It is enough to prove that they preserve every objectwise inclusion `U -> V` of module diagrams. Identify `U(c)` with its submodule in `V(c)`.

Let an element `x` of `colim U` map to zero in `colim V`. The direct-sum presentation of a module colimit gives a finite set of objects and arrows, and elements `u_v in U(a_v)` and `z_e in V(a_s(e))`, such that `x` is represented by `sum_v [u_v]` and, at each vertex,

\[
 u_v=
 \sum_{t(e)=v} V(f_e)z_e-
 \sum_{s(e)=v} z_e
 \quad\text{in }V(a_v).
 \tag{3.2}
\]

To obtain this form, use the standard relations `[V(f)z]-[z]` in the direct sum defining `colim V`, take the finitely many relations needed for the given zero equality, and combine all terms at an identical object. Add zero `u_v` at any extra endpoint. Ring coefficients can be absorbed into the `z_e`. Thus this is genuinely a finite quiver of the required kind.

Choose an affine witness (3.1). A formal sum of arrows acts on a module diagram by the same linear combination of its structure maps. For each target `r_j`, equation (3.2) gives

\[
 \begin{aligned}
 \sum_v V(t_{vj})u_v
 &=\sum_e\bigl(
 V(t_{t(e),j}\circ f_e)z_e-V(t_{s(e),j})z_e
 \bigr)\\
 &=0.
 \end{aligned}
\]

This sum is the image of `sum_v U(t_vj)u_v` in `V(r_j)`. The inclusion `U(r_j) -> V(r_j)` is injective, so the latter sum is zero already in `U(r_j)`. In `colim U`, every arrow acts as the identity on the corresponding represented class, and hence

\[
 \begin{aligned}
 x
 &=\sum_v\left(\sum_j\varepsilon(t_{vj})\right)[u_v]\\
 &=\sum_j\left[\sum_v U(t_{vj})u_v\right]
 =0.
 \end{aligned}
\]

This proves injectivity and therefore exactness.

### 3.3. Obstructions and finite data

Failure of exactness supplies a finite quiver with no witness of the form (3.1). Such failure persists in every subcategory containing that quiver: a witness using the smaller arrow sets would also be a witness in the original category, with the same equations and augmentations.

Each positive witness involves finitely many objects, finitely many arrows, and finitely many coefficients. Even for an uncountable ring, one may choose one finite witness for each member of a countable family of quivers. Only the finite arrow supports need to be placed in the hull.

## 4. Two elementary facts about finite support and nullhomotopies

The geometric realization of a simplicial set has a CW structure with one open cell for each nondegenerate simplex. Closure of each cell meets only finitely many cells. The following two facts explain the finite topological data used later.

**Finite support.** A compact subset of a CW complex is contained in a finite subcomplex. Indeed, if it met infinitely many open cells, choose one point in each of a countably infinite set of those cells. The resulting set, and every subset of it, meets every closed cell in a finite set, because a closed cell is contained in finitely many open cells. The weak topology of the CW complex therefore makes all these subsets closed. The selected points form an infinite closed discrete subset of the compact set, which is impossible. Thus only finitely many open cells are met; taking their closures gives a finite subcomplex. For a nerve realization, adjoining all faces of the finitely many corresponding nondegenerate simplices gives a finite simplicial subset containing the compact set.

**Finite complexes map trivially into a weakly contractible component.** If `X` is a weakly contractible path component and `L` is a finite CW complex, every map `L -> X` is nullhomotopic. Prescribe that map at one end of the cylinder and a constant map at the other. Extend over the cylinder one cell at a time. For a zero-cell the extension is a path; for a cell of dimension `r` the remaining boundary is an `r`-sphere, whose map extends because the relevant homotopy group of `X` vanishes. The finitely many extensions give the required homotopy. This argument uses precisely path connectedness and vanishing homotopy groups, without replacing weak contractibility by an unproved stronger property.

In particular, a nullhomotopy from a finite simplicial set into a nerve has compact image and hence is supported on a finite simplicial subset of that nerve.

## 5. Universal finite diagrams of elements

Let `D` be a subcategory of `A`, let `K` be a nonempty finite connected simplicial set, and let

\[
 u:K\longrightarrow N(D)
\]

be a simplicial map. For a vertex `v` of `K`, write `b_v` for its object under `u`. For a nondegenerate edge `e:v -> w`, write `a_e:b_v -> b_w` for its arrow. Degenerate edges impose no additional relation.

For every category `C` containing these objects and arrows, define a covariant set-valued functor `G_C=G_C(u)` by

\[
 G_C(c)=
 \left(\coprod_{v\in K_0} C(b_v,c)\right)\big/\sim,
 \tag{5.1}
\]

where the equivalence relation is generated, for every edge `e:v -> w` and every `h:b_w -> c`, by

\[
 (v,h\circ a_e)\sim(w,h).
 \tag{5.2}
\]

Postcomposition defines the functor on arrows. It respects (5.2), so the definition is well-defined. Denote the class of `(v,h)` by `[v,h]`.

There is a canonical simplicial map

\[
 \widetilde u_C:K\longrightarrow N(\operatorname{El}_C(G_C)).
 \tag{5.3}
\]

It sends `v` to `(b_v,[v,id_bv])`, and an edge to its underlying arrow `a_e`. Relation (5.2) makes that arrow a morphism of elements. The composition identities for higher simplices hold because they already hold for `u` in the nerve of `C`; a simplex of a nerve is determined by its composable sequence of arrows.

This construction is universal for diagrams of elements over the given map `u`. More explicitly, if `F:C -> Set` and

\[
 \sigma:K\longrightarrow N(\operatorname{El}_C(F))
\]

has underlying map `u`, write `x_v in F(b_v)` for its vertex label. The relations `F(a_e)x_v=x_w` define a natural map

\[
 G_C\longrightarrow F,
 \qquad [v,h]\longmapsto F(h)x_v.
 \tag{5.4}
\]

The induced map of categories of elements sends `tilde u_C` exactly to `sigma`.

For connected nonempty `K`, the category `El_C(G_C)` is connected. Its generator objects are joined by the edges of `K`. Every other element `[v,h]` receives the morphism `h` from the generator object indexed by `v`. In particular, when `C=A`, totality of `A` makes this entire category of elements weakly contractible.

The construction does **not** assert that `G_D -> G_A|D` is injective. Ambient arrows may create new identifications. The next section explicitly carries finite witnesses for those identifications back into the hull.

## 6. Finite enlargement lemma for a universal nullhomotopy

**Lemma.** Given `D`, `K`, and `u` as in Section 5, there is a finite set of morphisms of `A` such that, for every subcategory `D'` of `A` containing `D` and those morphisms, the universal map `tilde u_D'` is nullhomotopic.

**Proof.** Totality of `A` and connectedness just proved imply that `tilde u_A` is nullhomotopic. By Section 4, choose a finite simplicial subset

\[
 Y\subseteq N(\operatorname{El}_A(G_A))
\]

which contains its image and supports a chosen nullhomotopy. The map `tilde u_A` factors as a simplicial map `q:K -> Y` followed by the inclusion.

We now specify finitely many ambient arrows sufficient to transfer both `Y` and its boundary map to `D'`.

For each vertex `y=(c_y,xi_y)` of `Y`, choose a representative

\[
 \xi_y=[v_y,\alpha_y],\qquad
 \alpha_y:b_{v_y}\longrightarrow c_y.
\]

For each nondegenerate edge `b:y -> z` of `Y`, let `f_b:c_y -> c_z` be its underlying arrow. Its being an arrow in the category of elements means

\[
 [v_y,f_b\alpha_y]=[v_z,\alpha_z]
 \quad\text{in }G_A(c_z).
 \tag{6.1}
\]

By the explicit quotient (5.1)–(5.2), this equality has a finite zigzag of generating relations. Choose one such zigzag and record all the postcomposing arrows `h` occurring in it. Include all the `alpha_y`, all the `f_b`, and those finitely many `h` among the selected arrows. All composites needed in the relations then belong to any subcategory containing the selected arrows and the presentation arrows `a_e`.

There is one additional boundary issue. Distinct generator labels on `K` may become the same vertex of `Y` only after passing to `A`. For each vertex `v` of `K`, with `q(v)=y`, there is an equality

\[
 [v,\operatorname{id}_{b_v}]=[v_y,\alpha_y]
 \quad\text{in }G_A(b_v).
 \tag{6.2}
\]

Choose a finite generating-relation zigzag for each such equality and add its postcomposing arrows as well. This step is necessary; it avoids assuming that the passage from `D` to `A` preserves distinct element labels. The total selected set is finite because `K` and `Y` are finite and every chosen relation zigzag is finite. Add any required identity arrows to record the finitely many objects.

If `D'` contains this data, equations (6.1) and (6.2) hold already in `G_D'`, using the identical finite zigzags. Send a vertex `y` of `Y` to `(c_y,[v_y,alpha_y])` in `El_D'(G_D')` and each edge to its original arrow `f_b`. Equation (6.1) makes these arrows well-defined. Higher simplices are compatible because their underlying arrows satisfy the same composition identities in the subcategory `D'` as in `A`. This defines a simplicial map

\[
 Y\longrightarrow N(\operatorname{El}_{D'}(G_{D'})).
\]

By (6.2), its composite with `q` agrees with `tilde u_D'` on vertices. It agrees on edges by construction, including any edge whose image became degenerate; nerves then give agreement in every dimension. Composing the chosen nullhomotopy in `|Y|` with this map nullhomotopes `tilde u_D'`. This proves the lemma. The construction works for every larger subcategory containing the finite data, not just one particular enlargement. ∎

## 7. Finite tests suffice for totality

**Lemma.** Suppose a small category `C` has the following property: for every nonempty finite connected simplicial set `K` and every `u:K -> N(C)`, the universal map `tilde u_C` of Section 5 is nullhomotopic. Then `C` is total.

**Proof.** Let `F:C -> Set` be arbitrary. Every simplicial map from a finite connected `K` into `N(El_C(F))` is the image of its universal map under (5.4), so is nullhomotopic.

Fix a component of `|N(El_C(F))|` and a continuous map of a sphere into that component. Compactness places its image in a finite simplicial subset. If that subset is not connected, enlarge it to a finite connected simplicial subset in the same component by adjoining finitely many finite edge paths between its finitely many vertices. Such paths exist because components of a nerve realization are the graph components of the category. Call the enlarged subset `K`. Its inclusion in the nerve is a simplicial map from a finite connected simplicial set, so that inclusion is nullhomotopic by the first paragraph. The sphere map factors through `|K|` and is therefore nullhomotopic.

This works in every positive dimension. The chosen component is path connected by definition and by the graph description, so it is weakly contractible. The argument holds for every `F`, proving totality. Empty categories of elements impose no requirement. ∎

## 8. Countable construction of the hull

Choose a base object `b_*` of `A`. Begin with `B_0` and, if necessary, add `b_*`. There are countably many objects because every object has an identity morphism. For each of these objects choose a finite unoriented arrow path in `A` joining it to `b_*`. Such paths exist because `A` is connected. Let `D_0` be the subcategory generated by `B_0`, the selected paths, and their identities. A countable set of arrows has only countably many finite composable words, so `D_0` has countably many morphisms and is connected and nonempty.

Suppose `D_n` has been constructed with these properties. Perform two countable collections of witness selections.

**Exactness witnesses.** For every index `i` and every finite quiver in `D_n`, regard the quiver as one in `A` and choose a witness (3.1), which exists by `R_i`-exactness of `A`. Record its finitely many target objects and its finite arrow supports.

**Totality witnesses.** For every nonempty finite connected simplicial set `K`, up to isomorphism, and every map `u:K -> N(D_n)`, choose the finite enlargement data supplied by Section 6.

There are only countably many choices to make. Finite quiver shapes and finite simplicial-set shapes have countably many finite encodings. Since `D_n` has countably many morphisms, each shape has only countably many labelings or simplicial maps. The ring index set is countable. Nothing here enumerates the elements of a ring or the set of all functors to `Set`.

The union of all newly selected arrow sets is countable. For every newly selected object, again choose a finite path in `A` joining it to `b_*`. Define `D_(n+1)` to be the subcategory generated by `D_n`, all selected witnesses, and these paths. It remains countable, connected, and nonempty. Finally put

\[
 B=\bigcup_{n\ge0}D_n.
 \tag{8.1}
\]

An increasing union of subcategories is a subcategory. It has countably many morphisms, contains the original `B_0`, and is connected and nonempty.

### 8.1. Exactness of the union

A finite quiver in `B` uses finitely many arrows and objects, hence occurs in some `D_n`. Its selected witness over `R_i` is contained in `D_(n+1)` and hence in `B`. The equations and augmentations remain unchanged in the larger subcategory. The criterion proved in Section 3 gives `R_i`-exactness of `B` for every `i`.

### 8.2. Totality of the union

Let `K` be a finite connected simplicial set and `u:K -> N(B)` a simplicial map. Its finite nondegenerate simplex data uses only finitely many arrows of `B`, so it factors through `N(D_n)` for some `n`. At the next stage we included the finite data from Section 6. That lemma applies directly with `D'=B`, so the universal map `tilde u_B` is nullhomotopic. Section 7 now proves that `B` is total for **every** covariant set-valued functor on `B`.

Thus the construction proves the main assertion. The proof never tries to extend an arbitrary functor on `B` to `A`; all ambient functors used for selecting witnesses are the explicit finitely presented functors (5.1).

## 9. The full-subcategory clause

Suppose every hom-set of `A` is countable. Modify the construction by taking the **full** subcategory on the selected countable object set at each stage. First select the objects of `B_0`, the base object, and the objects on connecting paths; their full subcategory has countably many morphisms, since it is a countable union of countable hom-sets.

At each subsequent stage, add the objects appearing in the selected exactness and totality witnesses and in their connecting paths, then take the full subcategory. The object set is still countable; its full subcategory is still countable and contains every chosen arrow. All arguments of Section 8 apply unchanged, because they only require inclusion of the finite witness data.

The increasing union is full in `A`: any two objects of the union belong together to some finite stage, and that stage already contains every ambient arrow between them. Therefore the resulting `B` has the required full-subcategory property.

Without countable hom-sets, the non-full construction is the one proved. No countability claim about a full subcategory is made in that case.

## 10. Retaining a failure of exactness

Suppose a specified finite quiver in `A` has no affine witness over a ring `R`. Before the construction, adjoin its finitely many objects and arrows to the initial subcategory and close under composition. This keeps the initial data countable. The resulting `B` contains the obstruction quiver.

If `B` were `R`-exact, Section 3 would provide a finite affine witness in `B`; the same data would be a witness in `A`, a contradiction. Thus `B` retains the failure of `R`-exactness while becoming exact over every prescribed `R_i`.

No assertion of failure is deduced from the absence of a computational search result. Here the obstruction is the mathematical nonexistence of any finite affine witness for a specified finite quiver, guaranteed by the exactness criterion when exactness fails.

## 11. The prime-field/rational existence equivalence

If a nonempty connected total category `A` is exact over every `F_p` and not exact over `Q`, choose a finite quiver obstructing `Q`-exactness by Section 3. Apply the theorem with the countable family of all prime fields and retain that obstruction. The resulting countable-morphism category is total, exact over every `F_p`, and not exact over `Q`.

If the existence statement allows a disconnected total category, first pass to a component on which rational exactness fails. This passage is justified directly. A category is the disjoint union of its graph components, and colimits of module diagrams decompose as a direct sum of the component colimits. Direct sums of module sequences preserve exactness. Conversely a diagram on one component extends by zero to the entire category, so exactness of the total colimit implies exactness on each component. Hence rational failure occurs on some nonempty connected component, and finite-field exactness holds there for every prime. A set-valued functor on that component extends by the empty set on the other components, showing that totality also passes to it.

The reverse implication of the existence equivalence is immediate, since a category with countably many morphisms is a small category. The equivalence proves a reduction in size; it neither constructs such a category nor proves that none exists.

## 12. Adversarial checks and exact scope

- **Arbitrary functors:** They are not enumerated. A finite diagram of their elements factors through the explicit universal functor (5.1), and the finite tests cover it.
- **Ambient identifications:** The map from the subcategory's universal functor to the ambient one need not be injective. Equations (6.2) and their finite relation chains explicitly repair that issue when transferring the boundary of a nullhomotopy.
- **Higher homotopy:** The finite tests include all finite connected simplicial sets, and every sphere map has finite nerve support. The proof establishes weak contractibility in every degree, not just simple connectedness or homological vanishing.
- **Strict composition:** All selected objects and arrows lie in actual subcategories of `A`; closure under composition retains the ambient equalities. The transferred finite nerve diagram respects every higher simplex.
- **Uncountable rings:** Only one finite witness per finite quiver per prescribed ring is chosen. No enumeration of ring elements is required.
- **Several targets:** The exactness proof and the hull keep the criterion's finite family of targets. They do not replace it with an unjustified single common target or require separate augmentations equal to one.
- **Countability:** Finite shape data, countable arrow labelings, countably many rings, and a countable iteration suffice. The generated subcategories need not be finite at individual stages, but remain countable.
- **Connectedness and fullness:** Connecting paths are added explicitly. Fullness is asserted only under the stated countable-hom-set hypothesis.
- **Obstruction persistence:** A witness in a subcategory would remain a witness in the ambient category, so including the finite obstructing quiver preserves failure without further closure conditions.
- **Evidence boundary:** This is a statement-only same-model reconstruction with no human check and no author-proof exposure. The finite affine criterion was supplied as a statement and then proved in full above. No literature-priority or novelty claim is made.

**Disposition:** full statement reconstructed successfully, including the supplied exactness criterion, the totality transfer, the full-subcategory clause, and the retained-obstruction consequence.

## Addendum — 27 November 2026, 10:35 UTC: countably many retained failures

This addendum was requested after the preceding proof had been saved and checked. It extends the displayed statement without changing its original proof or exposure history. At the time of writing this addendum I still had not opened any author proof or another worker's proof of the countable-hull reduction. I received only the stronger statement that the paper permits a countable family of rings over which exactness fails.

**Extended assertion.** In the theorem of Section 2, suppose also that `(S_j)` is a countable collection of commutative unital rings and that `A` is not `S_j`-exact for any `j`. The hull `B` may simultaneously be required not to be `S_j`-exact for every `j`. More generally, it may retain any specified countable family of finite-quiver obstructions, with one associated coefficient ring for each obstruction. The full-subcategory conclusion remains available when the hom-sets of `A` are countable.

**Proof.** For each `j`, the criterion proved in Section 3 supplies a finite quiver `Q_j` in `A` having no affine witness over `S_j`. Choose one such quiver for each `j`, unless the obstructing quivers were already specified. Adjoin all their objects and arrows to the original `B_0`. This is a countable union of finite sets together with countably many existing morphisms. The subcategory generated by this union therefore has countably many morphisms: all its arrows are values of finite composable words in a countable set of generators. Use that subcategory as the initial data in Section 8. The subsequent positive exactness and totality construction is unchanged and produces a countable, connected, nonempty, total hull exact over all the prescribed `R_i`.

For every `j`, the final hull contains `Q_j`. If it were `S_j`-exact, the criterion would yield a finite affine witness for `Q_j` inside the hull. Its objects, arrow sums, composition equations, and augmentations would be the same witness in `A`, contradicting the choice of `Q_j`. Thus every prescribed failure persists simultaneously. In the countable-hom-set case, taking full subcategories on the selected countable object sets, as in Section 9, preserves both the countability and the obstruction argument. No uniform bound on the sizes of the `Q_j` is required; countability of their index set suffices. ∎

**Scope:** this is an independent extension of the sealed statement-only argument to the stronger countable-family quantifier. It uses no author proof, and makes no claim about uncountably many retained failures.
