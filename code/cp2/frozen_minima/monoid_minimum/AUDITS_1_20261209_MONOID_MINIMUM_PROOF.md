# Independent proof of the monoid minimum and equality classification

Worker: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

This proof was developed under the protected statement-only protocol. The proof, independently generated finite certificates, failed approaches, and exposure inventory are frozen before any submitted-proof exposure. Root review of this independent proof is a separate acceptance step.

## Statement and attained monoid

**Theorem.** Let \(M\) be a finite monoid, with classifying space the geometric realization of its ordinary nerve. If \(BM\simeq\mathbb{CP}^2\), then \(|M|\ge23\). At order \(23\), there are exactly two ordinary monoid-isomorphism classes. They are exchanged by opposition, so there is exactly one class up to opposition.

Here is an explicit presentation by transformations of the attained monoid \(M_*\). Put \(X=\{0,1,2\}\) and \(Y=\{0,1,2,3,4\}\). A pair \((L,R)\), with \(L:X\to X\) and \(R:Y\to Y\), is multiplied by

\[
(L,R)(L',R')=(L\circ L',R'\circ R).
\tag{1}
\]

Take all \(15\) pairs of constant transformations, the identity pair, and the following seven pairs. Tuples list the images in the natural order of their domains.

| Label | \(L\) | \(R\) |
|---|---|---|
| \(16\) | \((0,0,2)\) | \((0,2,2,0,0)\) |
| \(17\) | \((0,0,2)\) | \((4,1,1,4,4)\) |
| \(18\) | \((0,1,0)\) | \((0,4,0,3,4)\) |
| \(19\) | \((2,0,2)\) | \((0,3,3,0,0)\) |
| \(20\) | \((2,0,2)\) | \((1,2,2,1,1)\) |
| \(21\) | \((2,0,2)\) | \((4,0,0,4,4)\) |
| \(22\) | \((2,1,2)\) | \((0,0,3,3,4)\) |

The literal candidate table was independently checked to be this monoid. Its integral projective resolution, primitive square, and trivial group completion were proved in the earlier immutable attainment freeze. In particular, its normalized integral homology is \(\mathbb Z\) in degrees \(0,2,4\), zero elsewhere, and an integral degree-two generator has square evaluating to \(-1\) on a fourth-homology generator. The standard relative-Hurewicz, Hopf-invariant, and homology-Whitehead argument identifies its classifying space with \(\mathbb{CP}^2\). Thus attainment is already established independently; the work below proves minimality and exhaustion.

The minimal ideal of \(M_*\) is the rectangular band \(X\times Y\). Consequently it has \(3\) minimal right ideals and \(5\) minimal left ideals. Its opposite reverses these counts, so the two attained monoids are not ordinarily isomorphic. Reversal of the ordinary nerve gives the same homotopy type for the opposite monoid.

## Cohomology as module extensions

For a commutative coefficient ring \(k\), the ordinary monoid bar resolution identifies

\[
H^n(BM;k)=\operatorname{Ext}_{kM}^n(k,k),
\]

where the coefficient module is trivial. On the bar resolution, composition of extension classes agrees with the usual Alexander–Whitney cup product. This identification is also checked explicitly in the independently frozen attainment proof.

Over a field, modules carry the diagonal tensor product, with unit the trivial module. Tensoring over the field preserves quasi-isomorphisms, so the derived category is symmetric monoidal. The sign from interchanging two degree-one shifts will be used twice below. Nothing here requires tensor products of projective monoid modules to be projective.

### The minimal ideal has at least three rows and three columns

Write the minimal ideal of a finite monoid in Rees form

\[
K=X\times G\times Y,
\qquad p=|X|,\quad q=|Y|.
\]

The finite completely simple minimal-ideal structure is standard human semigroup theory; a precise modern statement is Sweeney (2025, Theorem \(5.4\)). Choose an idempotent in \(K\), and average its maximal subgroup over \(\mathbb Q\). The resulting idempotent

\[
u=|G|^{-1}\sum_{g\in G}g\in\mathbb QM
\]

gives a projective left module \(P=\mathbb QM u\cong\mathbb Q[X]\), of dimension \(p\). The left action only records the row transformation. Its augmentation sequence is

\[
0\longrightarrow A\longrightarrow P\longrightarrow\mathbb Q\longrightarrow0,
\qquad \dim A=p-1.
\tag{2}
\]

Let \(\eta:\mathbb Q\to A[1]\) be its extension class. Projectivity of \(P\) makes every positive-degree cohomology class factor through \(\eta\). In particular, a square of a degree-two class factors through \(\eta\otimes\eta\). Under the identification \(A[1]\otimes A[1]\cong(A\otimes A)[2]\), symmetry makes this morphism alternating. Since \(2\) is invertible, it factors through \(\Lambda^2A\). If \(p\le2\), this exterior square is zero. The nonzero rational square on \(\mathbb{CP}^2\) therefore forces \(p\ge3\). Applying the same argument to the opposite monoid gives \(q\ge3\).

For the rest of the proof, suppose \(|M|\le23\). The identity is outside its minimal ideal: otherwise \(M\) is a group, whose positive rational cohomology vanishes by averaging. Thus

\[
pq|G|+1\le23,
\qquad p,q\ge3,
\]

and hence \(|G|\le2\). Averaging over \(G\) is therefore valid over \(k=\mathbb F_3\) as well as over \(\mathbb Q\).

### Degree two and the faithful transformation quotient

The left and right actions on the minimal-ideal indices define a surjective monoid homomorphism

\[
M\longrightarrow N\subseteq T_X\times T_Y^{\mathrm{op}}.
\]

The image of the minimal ideal is the rectangular band of all constant pairs. It is the minimal ideal of \(N\).

Over either field just described, let

\[
P=k[X],\quad A=\ker(P\to k),\quad J=k^Y,\quad B=J/k.
\]

Averaging gives \(P\) projective. The right permutation module \(k[Y]\) is projective, so its vector-space dual \(J\) is injective as a left module. The two exact sequences are

\[
0\to A\to P\to k\to0,
\qquad
0\to k\to J\to B\to0.
\tag{3}
\]

Every element of the minimal ideal acts as zero on \(A\) and \(B\). The common annihilator of the minimal ideal on \(J\) is zero: its actions evaluate every coordinate of a function. Therefore \(\operatorname{Hom}_M(A,J)=0\). Dimension shifting gives the natural isomorphism

\[
H^2(M;k)\cong\operatorname{Hom}_M(A,B).
\tag{4}
\]

The class corresponding to \(\phi:A\to B\) is the composite \(\delta\phi\eta\), where \(\eta\) and \(\delta\) are the extensions in (3).

All four modules and both extensions are pulled back from \(N\). The Hom spaces are identical because their actions factor through \(N\). Thus

\[
H^2(N;k)\xrightarrow{\cong}H^2(M;k).
\tag{5}
\]

In particular, the mod-three generator of the projective-plane cohomology ring comes from a unique line in \(H^2(N;\mathbb F_3)\), and the corresponding square on \(N\) is nonzero. This only uses naturality of the square. It does not assert that \(BN\to BM\), in either direction, is a homotopy equivalence, or that inflation is an isomorphism in other degrees.

## Reduction to finite affine configurations

Fix the nonzero map \(\phi:A\to B\) over \(\mathbb F_3\) corresponding to that generator. The factorization \(\delta\phi\eta\), tensored with itself, shows that its square factors through

\[
\Lambda^2\phi:\Lambda^2A\longrightarrow\Lambda^2B.
\]

The alternating projectors only use the inverse of \(2\), which exists in \(\mathbb F_3\). Consequently \(r=\operatorname{rank}\phi\ge2\).

Choose distinguished points \(x_0\in X\), \(y_0\in Y\). Factor the matrix of \(\phi\) through a vector space \(V\cong\mathbb F_3^r\). This expresses the pairing by vectors

\[
u_x\in V,\qquad v_y\in V^*,\qquad u_{x_0}=v_{y_0}=0,
\]

whose two sets span their ambient vector spaces. For an action pair \((L_m,R_m)\), the module-map identity becomes

\[
\langle u_{L_mx}-u_{L_mx_0},v_y\rangle
=
\langle u_x,v_{R_my}-v_{R_my_0}\rangle.
\tag{6}
\]

### Repeated point vectors may be collapsed

If two \(u\)-vectors are equal, equation (6), together with spanning by the \(v\)-vectors, says that their images under every \(L_m\) are equal. The dual assertion holds for equal \(v\)-vectors. Collapse these equivalence classes and take the image of \(N\) on the two reduced sets. Call it \(N'\). Its order cannot increase, and its minimal ideal is the rectangular band on the reduced sets.

The reduced pairing gives a class on \(N'\) pulling back to the selected class on \(N\). For a direct ordinary-bar check, the degree-two class has cocycle

\[
c(m,n)=\langle u_{L_nx_0},v_{R_my_0}\rangle.
\tag{7}
\]

This expression is unchanged by the collapse. Its cocycle equation follows immediately from the affine action identity, or from the two extensions in (3). Hence the reduced class still has nonzero square.

Pullback in degree two from \(N'\) to \(N\) is injective. In (4), it is the map obtained by composing a Hom map \(A'\to B'\) with the surjection \(A\to A'\) and the injection \(B'\to B\). Thus

\[
\dim_{\mathbb F_3}H^2(N';\mathbb F_3)=1.
\tag{8}
\]

After this reduction, the two point sets consist of distinct vectors, both affinely spanning an \(r\)-dimensional space.

### Every action is an affine pair

Any affine relation among the \(u_x\) is respected by \(L_m\): pairing its image with every \(v_y\) and using (6) proves this. Therefore \(L_m\) extends to a unique affine map on \(V\). Equation (6) then gives the transpose affine map on the dual space. After identifying the point sets with their vectors, every action has the form

\[
L(x)=Tx+a,\qquad R(y)=T^{\mathsf T}y+b.
\tag{9}
\]

Conversely every such pair preserving the two finite point sets satisfies (6).

Let \(S_{X,Y}\) contain all pairs (9) that preserve \(X\) and \(Y\). It is a finite monoid under (1), and \(N'\) is a submonoid containing its identity and all constant pairs. Up to opposition, the only reduced cardinalities possible at order at most \(23\) are

\[
(p,q)\in\{(3,3),(3,4),(3,5),(3,6),(3,7),(4,4),(4,5)\},
\quad 2\le r\le\min(p,q)-1.
\tag{10}
\]

The reduction is global. It includes nonfaithful original monoids, nontrivial maximal subgroups in their minimal ideals, and coincidences of point vectors modulo three. These cases are not discarded by assumption.

## Complete enumeration of the affine ambients

The following coordinate changes preserve the isomorphism and nonvanishing questions: an affine change on \(X\), the inverse transpose linear change on \(Y\), arbitrary translations of both point sets, and multiplication of the pairing by a nonzero scalar.

When \(p=r+1\), the set \(X\) is an affine basis and can be normalized to \(\{0,e_1,\ldots,e_r\}\). The remaining case is \((p,r)=(4,2)\). Direct enumeration of all four-point subsets of \(\mathbb F_3^2\), under all affine invertible maps, gives exactly two types:

\[
\{(0,0),(0,1),(0,2),(1,0)\},
\quad
\{(0,0),(0,1),(1,0),(1,1)\}.
\]

For each fixed \(X\), enumerate every \(q\)-point subset \(Y\subseteq\mathbb F_3^r\) containing zero and affinely spanning the space. Its equivalence group consists of translations, inverse transposes of linear parts of affine automorphisms of \(X\), and the two nonzero scalar multiplications. The numbers of resulting ambient representatives are as follows.

| \(p\) | \(q\) | \(r\) | Types of \(X\) | Ambient representatives |
|---|---|---|---|---|
| \(3\) | \(3\) | \(2\) | \(1\) | \(2\) |
| \(3\) | \(4\) | \(2\) | \(1\) | \(4\) |
| \(3\) | \(5\) | \(2\) | \(1\) | \(4\) |
| \(3\) | \(6\) | \(2\) | \(1\) | \(4\) |
| \(3\) | \(7\) | \(2\) | \(1\) | \(2\) |
| \(4\) | \(4\) | \(2\) | \(2\) | \(9\) |
| \(4\) | \(4\) | \(3\) | \(1\) | \(18\) |
| \(4\) | \(5\) | \(2\) | \(2\) | \(9\) |
| \(4\) | \(5\) | \(3\) | \(1\) | \(89\) |
| Total |  |  |  | \(141\) |

The generator constructs each affine map by choosing images of an affine basis. The separate verifier instead enumerates every matrix over the field, then tests all possible translations. It verifies the complete orbit coverage and all recorded actions and products: \(7227\) action pairs and \(453071\) products. The groups of invertible matrices have orders \(48\) and \(11232\), respectively, and are enumerated directly rather than assumed from an external catalogue.

No table of small monoids, existing census, or submitted checker is used.

## Complete bounded submonoid enumeration

For each ambient, force the identity and all \(pq\) constant pairs. At most \(23-pq-1\) further elements may be included. The generator applies a bounded closure traversal. If a closed set \(S\) is enlarged by an element \(g\), close it under multiplication. Reject the branch if it exceeds the size bound or introduces a new element smaller than \(g\) in the fixed order. Otherwise recurse.

Coverage follows by induction for every target closed set \(T\): from a current \(S\subseteq T\), choose the least element of \(T\setminus S\). Its generated closure remains inside \(T\), cannot exceed the bound, and cannot introduce a smaller omitted element. Repeating reaches \(T\).

An independent verifier uses a different traversal: breadth-first adjoining of every possible element, repeated scans of all products until closure, and an unordered set to remove duplicates. It has no ordered-branch pruning. Both traversals enumerate exactly \(465294\) closed submonoids across the ambients, and agree separately for every ambient and every order.

For each closed submonoid, the Hom equations in (4) are solved over \(\mathbb F_3\). Explicitly, if \(F\) is its augmentation action on \(X\), and \(G\) the augmentation action of its right transformation on \(Y\), the matrix equation is

\[
\phi F=G^{\mathsf T}\phi.
\]

The two traversals agree on all \(314449\) submonoids with one-dimensional degree-two cohomology. Every other submonoid violates (8).

## Exact test of the degree-two square

For a rectangular minimal ideal, dimension shifting gives

\[
H^4(N';k)\cong\operatorname{Ext}_{kN'}^2(A,B).
\]

Under this identification, the square of the class corresponding to \(\phi\) is represented, up to a global sign, by

\[
\sigma(m,n)=f(m)g(n),
\tag{11}
\]

where

\[
f(m)=\phi([L_mx_0]-[x_0]),
\qquad
 g(n)(z)=\phi(z)(R_ny_0).
\]

To see the identification, the square is \(\delta\phi\eta\delta\phi\eta\). Removing the outer dimension-shifting extensions leaves \(\phi\eta\delta\phi\). The ordinary module bar resolution gives exactly (11). Its cocycle equation can also be checked directly from

\[
f(mn)=B_mf(n)+f(m),
\qquad
 g(mn)=g(n)+g(m)A_n,
\]

where \(A_n,B_m\) are the module action matrices.

The square is zero precisely when matrices \(h(m):A\to B\) satisfy

\[
B_mh(n)-h(mn)+h(m)A_n=f(m)g(n),\qquad h(1)=0.
\tag{12}
\]

On a constant pair \((x,y)\), both module actions vanish. Equations between constant pairs force

\[
h(x,y)=-\phi([x]-[x_0])\,\bigl(z\mapsto\phi(z)(y)\bigr).
\tag{13}
\]

Every equation with at least one constant factor then follows from the displayed cocycle identities. Hence only values outside the minimal ideal and identity are unknown. This is a finite linear system over \(\mathbb F_3\), with at most \((|N'|-pq-1)(p-1)(q-1)\) unknown scalar entries.

The square is exact already on \(101\) entire ambients; their saved primitives exclude \(47145\) filtered submonoids by restriction. The other \(267304\) filtered submonoids are checked individually. Explicit primitives exclude \(267235\) of them. A separate program substitutes all \(267336\) saved primitives, consisting of the ambient and individual certificates, into (12). It does not use Gaussian elimination to verify them.

Exactly \(69\) labeled cases remain. Explicit multiplication-preserving bijections reduce these to \(23\) ordinary isomorphism classes. The isomorphism search uses only permutations of the row and column index sets. This is complete: an isomorphism of faithful transformation-pair monoids restricts to an isomorphism of their rectangular minimal ideals, which is a pair of permutations, and faithfulness then determines its action on every element.

## A quotient obstruction from finite subgroups

The following lemma handles all smaller cases whose cohomology is misleading in low degrees.

**Lemma.** Suppose \(M\) is finite and \(BM\) has the homotopy type of a connected finite dimensional CW complex. If \(M\twoheadrightarrow Q\) is a monoid quotient, no integral degree-two class on \(BQ\) can restrict nontrivially to a finite subgroup of \(Q\), including a subgroup whose identity is a nonidentity idempotent of \(Q\).

**Proof.** First justify subgroup maps into classifying spaces. Let \(\operatorname{Kar}(M)\) have idempotents as objects and morphisms \(e\to f\) given by \(fMe\). The inclusion of the object \(1\) induces a homotopy equivalence

\[
BM\longrightarrow B\operatorname{Kar}(M).
\]

Indeed, the comma category from \(e\) to this inclusion is the left action category of \(M\) on \(Me\). It is a retract of the action category on \(M\), using \(x\mapsto xe\) and inclusion. The latter has initial object \(1\), so its classifying space is contractible; the retract is also contractible. Quillen's Theorem A applies (Quillen, 1973, Section \(1\)). A subgroup with identity \(e\) is now an ordinary one-object subcategory at \(e\).

Let \(G\) be a subgroup of \(Q\), and let \(S\) be its full preimage in \(M\). This is a finite semigroup mapping onto \(G\). The image of the minimal ideal \(J\) of \(S\) is a nonempty ideal of \(G\), hence all of \(G\). Choose an idempotent \(e\in J\). Its image is the identity of \(G\). The set \(H=eJe\) is a finite group, and it maps onto \(G\): for any \(g\), choose \(x\in J\) mapping to \(g\), and then \(exe\in H\) maps to \(g\). Thus the required group map upstairs is surjective.

For a finite group, rational averaging and the coefficient sequence \(0\to\mathbb Z\to\mathbb Q\to\mathbb Q/\mathbb Z\to0\) identify

\[
H^2(BG;\mathbb Z)\cong\operatorname{Hom}(G,\mathbb Q/\mathbb Z).
\]

Pullback along a surjective group homomorphism is injective on this group of characters. Consequently a nonzero restriction downstairs stays nonzero on \(BH\) upstairs.

Miller's Sullivan theorem says that for a locally finite group \(H\) and a connected finite dimensional CW complex \(Z\), the pointed mapping space \(\operatorname{map}_*(BH,Z)\) is weakly contractible (Miller, 1984, Theorem A; corrected proof in Miller, 1985). In particular every such map is null-homotopic. Apply this to a finite dimensional model of \(BM\). It forces every positive-degree cohomology restriction from \(BM\) to \(BH\) to vanish, a contradiction. The maps commute through the idempotent completions, so nonunital subgroup identities cause no gap. \(\square\)

The correction to Miller's paper repairs two steps in its proof and does not weaken Theorem A. This theorem is a primary human background input; it is not claimed to have been independently reproved here.

### Explicit subgroup character certificates

For each remaining case, an integral module map gives the ordinary cocycle (7) with integer values. Its cocycle equation is checked on every triple. If a subgroup has identity \(e\), its normalized restriction is

\[
c_G(g,h)=c(g,h)-c(e,e).
\]

This is the correct restriction through the idempotent completion. One explicit way to see it is to form the central monoid extension \(\mathbb Z\times_c Q\). The unique idempotent over \(e\) is \((-c(e,e),e)\); choosing the corresponding normalized section over the subgroup gives exactly the displayed cocycle.

For a finite subgroup \(G\), the rational cochain

\[
b(g)=\frac1{|G|}\sum_{h\in G}c_G(g,h)
\]

satisfies \(\delta b=c_G\). Its reduction modulo integers is the character representing the cohomology class. Each saved obstruction exhibits a nonzero value \(1/2\), or \(1/3\) or \(2/3\). The subgroup law, inverses, global cocycle, normalization, rational primitive, and nonzero character are all checked directly.

## The integral obstruction in the remaining small quotient

An integral refinement of (4) is needed in precisely one case.

**Lemma.** If a finite monoid has rectangular minimal ideal, then

\[
H^2(M;\mathbb Z)\cong
\operatorname{Hom}_{\mathbb ZM}\bigl(I_{\mathbb Z}(X),\mathbb Z^Y/\mathbb Z\bigr).
\tag{14}
\]

If a quotient is bijective on this minimal ideal, pullback in degree two is an integral isomorphism.

**Proof.** The left module \(P=\mathbb Z[X]\) is \(\mathbb ZMe\), hence projective. Write \(A\) for its augmentation kernel, and \(J=\operatorname{Hom}_{\mathbb Z}(e\mathbb ZM,\mathbb Z)\cong\mathbb Z^Y\). The functor \(e(-)\) is exact, and \(eA=0\). Applying \(e\mathbb ZM\otimes_{\mathbb ZM}-\) to a free resolution of \(A\) therefore produces an acyclic complex of free abelian groups. It is split exact as an abelian complex. Dualizing over \(\mathbb Z\) and using the tensor–Hom adjunction proves

\[
\operatorname{Ext}_{\mathbb ZM}^j(A,J)=0
\quad\text{for every }j\ge0.
\]

The two augmentation sequences now give (14), exactly as over a field. A quotient bijective on the rectangular ideal has identical row and column modules and identical extension sequences. Its Hom spaces and the resulting degree-two classes therefore coincide integrally. \(\square\)

### The quotient of order \(21\)

One remaining class, denoted \(Q_{21}\), has minimal ideal \(3\times4\), so it has \(12\) minimal-ideal elements and \(9\) elements outside that ideal. The finite exact resolution prefix in `AUDITS_1_20261209_even_square_certificate_result.json` proves that an integral degree-two generator \(\alpha\) satisfies

\[
\alpha^2=2\beta\quad\text{in }H^4(BQ_{21};\mathbb Z)
\tag{15}
\]

for an integral class \(\beta\). No assertion of resolution termination is used.

For concreteness, the prefix is a sum of modules \(\mathbb Z[Q_{21}e]\), with idempotent lists in degrees \(0\) through \(5\)

\[
[1],\ [14],\ [1,0],\ [13,13,14],\
[1,1,1,1,14],\ [1,14].
\]

After tensoring with the trivial right module, its relevant differentials are

\[
d_2=\begin{pmatrix}1&1\end{pmatrix},\qquad d_3=0,
\]

\[
d_4=
\begin{pmatrix}
1&1&0&0&0\\
0&1&-1&0&0\\
0&0&1&1&2
\end{pmatrix},
\qquad
d_5=
\begin{pmatrix}
0&0\\0&0\\0&0\\-2&0\\1&0
\end{pmatrix}.
\]

The cocycle \(\alpha=(0,1)\) evaluates to \(1\) on the cycle \((-1,1)^{\mathsf T}\). Since the second cohomology has rank one and the group completion is trivial, it is a primitive generator. Explicit module chain lifts give the square cochain

\[
s=(0,-1,-1,0,0).
\]

The integral cocycle \(\beta=(0,0,0,1,2)\) satisfies \(\beta d_5=0\), and the saved identity is

\[
s-2\beta=(0,-1,-2)d_4.
\tag{16}
\]

All maps in the prefix have checked integral sections and kernel splittings, and all square lifts are checked for module linearity and the chain-map equations. Thus (16) is an integral cohomology identity, not a rational or truncated-homology inference.

Now suppose an original monoid \(M\), of order at most \(23\), has reduced quotient \(Q_{21}\). Its minimal ideal maps onto the \(12\)-element minimal ideal of \(Q_{21}\). The \(9\) outside elements of \(Q_{21}\) require at least \(9\) additional elements upstairs. If the upstairs minimal ideal were any larger, its size would be at least \(15\): its row and column counts are at least \(3,4\), and its group order is a positive integer. This would force \(|M|\ge24\). Therefore the two minimal ideals both have \(12\) elements and the quotient is bijective on them.

By (14), an integral degree-two generator upstairs is the pullback of a generator downstairs. Equation (15) makes its square divisible by \(2\), contradicting the primitive square of \(\mathbb{CP}^2\). This excludes all possible nonfaithful extensions of \(Q_{21}\) within the order bound, without enumerating them.

A second remaining class has order \(23\) and the same even-square obstruction. The analogous exact prefix and identity are also saved. A quotient of a monoid of order at most \(23\) onto it must be an isomorphism, so it is excluded directly.

## Final case table and conclusion

The \(69\) labeled survivors yield the following complete classification of \(23\) ordinary isomorphism classes. The numerical identifiers refer only to the independently generated certificate.

| Certificate classes | Orders | Number of ordinary classes | Exclusion or identification |
|---|---|---|---|
| \(0,1,2,4\) | \(18,20,18,23\) | \(4\) | Nonzero integral restriction to \(C_2\) |
| \(9\) through \(22\) | \(23\) | \(14\) | Nonzero integral restriction to \(C_3\) |
| \(3,5\) | \(23\) | \(2\) | Zero rational second cohomology |
| \(6\) | \(21\) | \(1\) | Integral square divisible by \(2\), including every possible lift within the bound |
| \(7\) | \(23\) | \(1\) | Integral square divisible by \(2\) |
| \(8\) | \(23\) | \(1\) | Explicitly isomorphic to \(M_*\) |

For the two zero-rational-cohomology cases, nonzero exact determinants of full-rank minors are saved and checked. Their order is already \(23\), so an original monoid mapping onto either is isomorphic to it. The finite-subgroup obstruction applies to every original monoid mapping onto any of its listed cases, regardless of faithfulness or point-vector coincidences. The even-square argument handles the only other smaller quotient.

Thus every finite monoid of order at most \(23\) whose classifying space is \(\mathbb{CP}^2\) maps onto \(M_*\), or onto its opposite after restoring the possible opposition in (10). Since \(M_*\) already has \(23\) elements, this map must be an isomorphism. There are no smaller monoids, and the only equality cases are \(M_*\) and \(M_*^{\mathrm{op}}\). Their attainment and their ordinary nonisomorphism were established above. This proves the theorem.

## Certificate scope and adverse controls

The calculation is a complete search of a proved finite reduction. It is not a claim that all small multiplication tables were enumerated. Its coverage consists of the reductions to affine configurations, the complete orbit coverage, and the two agreeing bounded-closure traversals.

The independently checked certificates include every affine action and product; exact degree-two equations; all explicit square primitives; every surviving isomorphism; subgroup characters; rank minors; and the two integral even-square prefixes. The attained monoid is a positive control and is identified by an explicit element bijection with the literal candidate.

The following deliberately false certificates are rejected: an omitted affine orbit; an omitted degree-two candidate; a forged square primitive; a zeroed subgroup character; a changed subgroup cocycle; a forged even-square coboundary; a claimed singular full-rank minor; and an identity-violating isomorphism. These controls are recorded in `AUDITS_1_20261209_global_monoid_verification_result.json`.

The exploratory local extension family, the failed mod-two category searches, rational-only experiments, and the partial resolution investigations are retained in the attempts log. None is substituted for the global coverage argument. The earlier attainment and acyclic-minimum freezes remain immutable.

## Human background references

Hatcher, A. (2002). *Algebraic topology*. Cambridge University Press. https://pi.math.cornell.edu/~hatcher/AT/AT.pdf

Miller, H. (1984). The Sullivan conjecture on maps from classifying spaces. *Annals of Mathematics, 120*(1), \(39\)–\(87\). https://doi.org/10.2307/2007071

Miller, H. (1985). Correction to “The Sullivan conjecture on maps from classifying spaces.” *Annals of Mathematics, 121*(3), \(605\)–\(609\). https://doi.org/10.2307/1971212

Quillen, D. (1973). Higher algebraic K-theory: I. In H. Bass (Ed.), *Algebraic K-theory I: Higher K-theories* (Lecture Notes in Mathematics, Vol. \(341\), pp. \(85\)–\(147\)). Springer. https://doi.org/10.1007/BFb0067053

Sweeney, D. (2025). *Homotopy types of small semigroups* (arXiv:2502.05276v1). https://arxiv.org/abs/2502.05276v1
