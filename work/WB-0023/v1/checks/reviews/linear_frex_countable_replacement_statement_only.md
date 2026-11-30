# Statement-only reconstruction: a countable direct replacement

Date: 27 November 2026, 11:40 UTC. Model: GPT-6 Astra Pro, agent /root/linear_theorem; effort not exposed. No human check. The parent supplied only the countable replacement assertion and the definitions of totality and R-exactness. The worker did not open the FREX replacement notes, another worker's reconstruction, or any candidate proof before writing the construction below. The allowed standard inputs are exactness of filtered colimits of modules, the pointwise left Kan adjunction, contractibility of the nerve of a nonempty filtered category, and Quillen's Theorem A. The proof below reconstructs the actual replacement and the Kan functor explicitly. It does not claim to reconstruct those standard external inputs.

## 1. Claim and conventions

Let D be a nonempty category with at most countably many morphisms. There is a functor p:B→D such that:

- B has a degree in N strictly increasing on every nonidentity morphism;
- each bounded degree range has only finitely many objects, and every incoming slice B/b is a finite category;
- p induces a bijection of connected components;
- B is total if and only if D is total, where total means that every connected component of the category of elements of every covariant set diagram is contractible;
- for every commutative ring R, the colimit functor on covariant R-module diagrams is exact for B if and only if it is exact for D.

The same B and p work for all R. The construction below proves the slightly stronger assertion that for every covariant set diagram F on B, its category of elements has the same weak homotopy type as the category of elements of its left Kan extension to D.

For a covariant functor F:C→Set, the category El_C(F) has objects (c,x), x∈F(c), and morphisms h:(c,x)→(c',x') given by h:c→c' with F(h)(x)=x'. An incoming comma category q/e has arrows q(c)→e.

## 2. The finite-stage category

Choose increasing finite object sets O_n⊂Ob(D) and finite morphism sets A_n⊂Mor(D) with the following properties: every source and target of an arrow in A_n lies in O_n; every identity of O_n belongs to A_n; and their unions are all objects and all arrows. These sets exist by enumeration, enlarging a finite stage to contain the sources, targets and identities of the arrows already selected. Take O_0 nonempty. There is no requirement that A_n be closed under composition.

The objects of B are pairs (d,n) with d∈O_n. From stage n to stage n+1 allow an edge labelled a:d→e for each a∈A_n. For n<m, let

    Hom_B((d,n),(e,m))

be the set of D-morphisms d→e that occur as the composite of a path of these allowed successive-stage edges. Thus two paths give the same B-morphism precisely when they have the same endpoints and the same composite in D. At equal levels the only morphisms are identities. There are no arrows decreasing degree.

Concatenation of paths defines composition; equality of composites is a congruence, so the category axioms follow from those of D. Let p(d,n)=d and let p send a B-morphism to its D label. On each Hom set p is injective. It need not be full.

Every nonidentity B-morphism strictly raises degree. There are finitely many objects below any fixed degree. For a fixed target (e,m), a possible source has degree at most m, and the number of successive-stage paths from any such source is finite: there are only finitely many allowed edges at each of the finitely many stages. Thus there are finitely many arrows into (e,m). The slice B/(e,m) has finitely many objects, and each of its Hom sets is contained in a finite Hom set of B. Therefore this entire incoming slice is finite.

## 3. Vertical arrows and eventual lifting

For d∈O_n the identity of d defines a vertical arrow

    v_{d,n,m}:(d,n)→(d,m),  m≥n.

These compose as expected. If f:d→e is any arrow of D and (d,n) is an object of B, then for all sufficiently large m there is an arrow (d,n)→(e,m) labelled f. Indeed, choose N≥n with f∈A_N. Go vertically from stage n to N, use the edge f to stage N+1, and continue vertically. This is the eventual lifting property.

Two arrows with the same endpoints and the same D label are equal in B. In particular, any square obtained by extending two lifts to a common later level commutes whenever its D labels commute. This will supply both the well-defined Kan functor and the cancellation in the filtered comma categories.

## 4. Explicit left Kan extension

For a diagram F:B→Set, or F:B→R-Mod, define

    (LF)(d)=colim_{n: d∈O_n} F(d,n),

where transition maps are the vertical arrows. The indexing category is a nonempty tail of N. An arrow f:d→e acts by choosing a sufficiently late lift (d,n)→(e,m) for a representative at stage n and taking its image in the displayed colimit at e.

This is independent of the chosen lift and later stage: extend any two choices vertically to a common stage; their arrows then have the same D label and are equal in B. It is also independent of the representative at d by the same equality after a common vertical extension. Composition and identity follow from equality of D labels. Hence LF is a functor on D. Its unit F→p*LF is the evident map into each vertical colimit.

For every diagram G on D, giving a map LF→G is the same as giving compatible maps F(d,n)→G(d). Compatibility with all B arrows is equivalent to naturality for all D arrows, because every D arrow eventually lifts. The universal property of the vertical colimits therefore gives L⊣p*. Thus L is p!, the left Kan extension.

There is a canonical isomorphism Lp*G≅G: every vertical transition in p*G is the identity of G(d), so its colimit at d is G(d), compatibly with all D arrows. In particular L sends the constant singleton diagram to the constant singleton diagram. For module diagrams L is exact, because it is computed pointwise by filtered colimits of R-modules. The construction is independent of R.

## 5. Categories of elements and filtered comma categories

For F:B→Set the Kan unit induces

    q_F:El_B(F)→El_D(LF),  (b,x)↦(p(b),[x]).

Fix a target element (d,z) in El_D(LF). An object of the incoming comma category q_F/(d,z) is a triple (b,x,f), where x∈F(b), f:p(b)→d, and (LF)(f)([x])=z. A morphism to (b',x',f') is an arrow h:b→b' with F(h)(x)=x' and f' p(h)=f.

This comma category is nonempty: represent z by x∈F(d,n) and use ((d,n),x,id_d).

Every comma object (b,x,f) maps to an object with underlying B-object (d,m) and structural label id_d. Choose a sufficiently late lift h:b→(d,m) of f; then F(h)(x) represents z, and h is the desired comma morphism.

Any finite list of these vertical representatives maps to a common one. Their elements all represent the same z in the filtered colimit over the vertical d-chain, so at a sufficiently late common stage their images are equal. Therefore every pair of comma objects admits a common target.

Finally let u,v:(b,x,f)⇒(b',x',f') be parallel comma arrows. Choose a late lift t:b'→(d,m) of f'. The two B composites t u and t v have the same source, the same target, and the same D label, because f' p(u)=f=f' p(v). Injectivity of p on this Hom set implies t u=t v. The arrow t, with target element F(t)(x'), is a comma morphism and equalizes u,v.

The comma category is therefore nonempty and filtered. Its nerve is contractible. Quillen's Theorem A, in its incoming-comma formulation, shows that q_F induces a weak homotopy equivalence of nerves. These nerves realize to CW complexes, so it preserves the assertion that each connected component is contractible; it also induces a bijection on components.

## 6. Components and totality in both directions

Take F to be the constant singleton diagram on B. By Section4, LF is the constant singleton diagram on D, and q_F is p. Thus p induces a weak homotopy equivalence B→D, in particular a bijection of connected components.

If D is total, then for every F on B the components of El_D(LF) are contractible. Section5 transfers this conclusion to El_B(F), proving that B is total.

Conversely, let B be total and G:D→Set arbitrary. Apply Section5 to F=p*G. The isomorphism Lp*G≅G gives a weak homotopy equivalence El_B(p*G)→El_D(G). Thus all components of the latter are contractible, proving that D is total.

## 7. Exactness over every coefficient ring

For module diagrams the adjunctions give a canonical identification

    colim_B F ≅ colim_D LF.

It can also be read directly from the universal property of a cocone. If colim_D is exact, then the right side is a composite of exact functors, because L is exact by Section4. Thus D being R-exact implies B being R-exact.

Conversely, restriction p* is pointwise exact and Lp*≅id. Hence for every G:D→R-Mod,

    colim_D G ≅ colim_B p*G.

If colim_B is exact, this is a composite of exact functors, proving R-exactness of D. These arguments apply to each commutative ring without modifying B or p.

## 8. Checks and exposure limits

The construction and proof were written from the statement alone. In particular no claim that the finite alphabets are finite subcategories is made; cycles in D can generate infinitely many composites, and the bounded path length is what makes incoming slices finite. The quotient by equality of D composites is essential for the parallel-arrow argument; a free path category without that quotient would not provide the stated proof.

All assertions were checked directly above. The nerve result uses the allowed standard Quillen TheoremA and filtered-nerve fact as named inputs. A literature lookup located the primary Quillen paper, *Higher algebraic K-theory I* (1973), Section1, but no claim of having newly read and certified its entire external proof is made. The worker also searched the original ledger entries for countable replacement/direct replacement/incoming finite slices and did not find a matching entry in that narrow search; parent retains responsibility for exact identity reconciliation against its current FREX inventory. No priority claim is made.
