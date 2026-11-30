# Independent statement-only reconstruction of the five-object, 32-arrow model of CP²

## 1. Status, exact scope, and exposure

**Result: the literal theorem passes this independent reconstruction.** The supplied multiplication is associative; the category has five objects and 32 arrows; its classifying space is homotopy equivalent to CP². Five is the minimum possible object count for an acyclic category with this homotopy type. No minimum-arrow assertion is made.

This is a same-model independent check by GPT-6 Astra Pro, with no human proof check and no additional agent. The only task-specific mathematical input read before completion was the literal statement in *checks/reviews/cp2_acyclic32_statement_only_request.md*. Its SHA-256 is

    285463e9f5bf626f6021bdaf4e178a4adb0552312141c0a155e7de83023c3111

No author paper, author proof, archived homology certificate, archived cocycle or cycle, contraction, source-ledger proof, or other worker's reconstruction of this category was opened. Earlier independent tasks concerning a different 22-arrow category and general categorical constructions do not supply any computation for the present model. The present implementation was written from the literal hom-sets and seven product matrices, reproduced below.

The normalized-chain computation, integral contraction, cocycle, cycle, and cup-square calculation were independently generated. The full proof includes a separate topological recognition argument, rather than treating the cohomology ring alone as a classification theorem.

Only standard algebraic-topology inputs are granted: the normalized nerve computes the homology and cup product of its realization; the CW fundamental-group presentation; absolute and relative Hurewicz; the homological Whitehead theorem for simply connected CW complexes; and the Hopf fibration and Hopf-invariant description of the attaching map of CP². Their precise uses appear below. For source checking I consulted the author's public copy of Hatcher's textbook, specifically the displayed statements of Theorem 4.32, Corollary 4.33, Example 4.45, and §4.B/Proposition 4B.1, together with surrounding search/open excerpts. This was a scoped reference check, not a whole-book reading. No original PDF byte stream was saved or hashed. No research-paper source for this literal category was consulted.

The work was completed on 27 November 2026. The completed report and its independent computation files are sealed together in *checks/research/cp2_acyclic32_blind/seal.sha256*. The seal is external to this report to avoid a self-referential checksum.

## 2. Literal category and associativity

The objects are 0, 1, 2, 3, 4, with identity arrows labelled by the corresponding objects. All other arrows go from a smaller object to a larger one. The hom-sets are:

| Hom-set | Arrow labels |
|---|---|
| 0→1 | 5, 6 |
| 0→2 | 7, 8, 9 |
| 0→3 | 10, 11 |
| 0→4 | 12 |
| 1→2 | 13, 14, 15, 16 |
| 1→3 | 17, 18, 19, 20 |
| 1→4 | 21, 22 |
| 2→3 | 23, 24, 25, 26 |
| 2→4 | 27, 28, 29 |
| 3→4 | 30, 31 |

For arrows a:i→j and b:j→k, matrices have a indexing rows, b indexing columns, and entry b∘a. All composites with endpoints 0 and 4 are 12. The other matrices are

\[
\begin{aligned}
P_{012}&=\begin{pmatrix}7&7&8&8\\8&9&7&9\end{pmatrix},
&
P_{013}&=\begin{pmatrix}10&10&11&10\\10&11&10&10\end{pmatrix},\\
P_{023}&=\begin{pmatrix}10&10&10&11\\10&10&11&10\\10&11&10&10\end{pmatrix},
&
P_{123}&=\begin{pmatrix}
17&17&18&19\\17&18&20&19\\20&20&19&18\\17&18&19&17
\end{pmatrix},\\
P_{124}&=\begin{pmatrix}21&21&22\\21&22&22\\22&22&21\\21&22&21\end{pmatrix},
&
P_{134}&=\begin{pmatrix}21&21\\21&22\\22&21\\22&22\end{pmatrix},\\
P_{234}&=\begin{pmatrix}27&27\\27&28\\28&29\\29&27\end{pmatrix}. &&
\end{aligned}
\]

Associativity with an identity follows from the identity rule. A triple of nonidentity arrows has one of the object patterns 0123, 0124, 0134, 0234, 1234. For the middle three patterns, both parenthesizations are necessarily the unique arrow 12. The remaining two checks are explicit as follows.

For pattern 0123, fix its first arrow a∈{5,6}. In the following matrices rows correspond to b=13,14,15,16 and columns to c=23,24,25,26. Evaluating either c∘(b∘a) or (c∘b)∘a from the displayed product matrices gives respectively

\[
a=5:\quad
\begin{pmatrix}
10&10&10&11\\
10&10&10&11\\
10&10&11&10\\
10&10&11&10
\end{pmatrix},
\qquad
a=6:\quad
\begin{pmatrix}
10&10&11&10\\
10&11&10&10\\
10&10&10&11\\
10&11&10&10
\end{pmatrix}.
\]

For pattern 1234, rows below correspond to a=13,14,15,16 and columns to b=23,24,25,26. Each displayed pair gives the two values for c=30,31. Either parenthesization gives

\[
\begin{pmatrix}
(21,21)&(21,21)&(21,22)&(22,21)\\
(21,21)&(21,22)&(22,22)&(22,21)\\
(22,22)&(22,22)&(22,21)&(21,22)\\
(21,21)&(21,22)&(22,21)&(21,21)
\end{pmatrix}.
\]

This checks all nonidentity triple types. The independent program also exhaustively checks all 148 composable pairs for the correct source and target, and all 481 composable triples including identities for associativity; 128 triples contain no identities. Thus the data define a category.

There are 27 nonidentity arrows and five identities, hence 32 arrows. The object ordering makes the category acyclic.

## 3. The integral nerve complex

Write [a₁,…,aₙ] for the simplex consisting of a composable string of n nonidentity arrows, in source-to-target order. For n=0 the basis elements are the objects. Since every nonidentity arrow strictly increases the object, a nondegenerate simplex uses distinct increasing objects, so there are no nondegenerate simplices above dimension four.

For every increasing tuple i₀<⋯<iₙ, enumerate all strings in

\[
\mathcal C(i_0,i_1)\times\cdots\times\mathcal C(i_{n-1},i_n).
\]

Object tuples and then arrow tuples are enumerated lexicographically. This gives the normalized chain groups

\[
(C_0,C_1,C_2,C_3,C_4)
=(\mathbb Z^5,\mathbb Z^{27},\mathbb Z^{89},
  \mathbb Z^{128},\mathbb Z^{64}).
\]

The boundary of a one-simplex a:i→j is [j]−[i]. For n≥2,

\[
\begin{split}
\partial[a_1,\ldots,a_n]
={}&[a_2,\ldots,a_n]\\
&+\sum_{r=1}^{n-1}(-1)^r
[a_1,\ldots,a_{r-1},a_{r+1}\circ a_r,a_{r+2},\ldots,a_n]\\
&+(-1)^n[a_1,\ldots,a_{n-1}].
\end{split}
\]

This formula, the literal matrices, and the enumeration convention specify every entry of every integral boundary matrix. The complete matrices are saved in *certificate.json*, together with every basis simplex. The program verifies ∂²=0 by exact integer multiplication.

### 3.1. Integral cancellation lemma

Here is the full algebraic justification of the reduction. Let C be any based chain complex of free abelian groups, and suppose the matrix of dₙ has a unit entry a=±1 in row y, column x. Denote the corresponding upper basis vector by uₓ and lower basis vector by vᵧ. Write dᵧb for the entry in row y, column b and d_zx for the entry in row z, column x.

In degree n replace each basis vector u_b, b≠x, by

\[
u'_b=u_b-a^{-1}d_{yb}u_x.
\]

In degree n−1 replace vᵧ by

\[
v'_y=a^{-1}d(u_x)
=v_y+\sum_{z\ne y}a^{-1}d_{zx}v_z,
\]

leaving the other lower basis vectors unchanged. These are invertible integral changes of basis. The differential sends uₓ to a v'ᵧ, and its coefficients between either of these two vectors and any other surviving vector are zero. The other possible adjacent coefficients vanish by d²=0. Hence the two vectors form a direct summand

\[
0\longrightarrow\mathbb Z
\xrightarrow{\ a\ }\mathbb Z\longrightarrow0,
\]

which is contractible and may be deleted.

The surviving degree-n differential is the integral Schur complement

\[
d'_{zb}=d_{zb}-a^{-1}d_{zx}d_{yb}
\qquad(z\ne y,\ b\ne x).
\]

At adjacent degrees delete the corresponding row of dₙ₊₁ and column of dₙ₋₁ after the described changes of basis. Explicit inclusion i and projection p are, in the two affected degrees,

\[
\begin{aligned}
i_n(u'_b)&=u_b-a^{-1}d_{yb}u_x,
& p_n(u_b)&=u'_b\quad(b\ne x),
& p_n(u_x)&=0,\\
i_{n-1}(v'_z)&=v_z,
& p_{n-1}(v_z)&=v'_z\quad(z\ne y),
& p_{n-1}(v_y)&=-\sum_{z\ne y}a^{-1}d_{zx}v'_z.
\end{aligned}
\]

At all unaffected degrees they are identities. Direct substitution, using d²=0, proves that they are chain maps and pi=1. The degree-raising map h with h(vᵧ)=a⁻¹uₓ and h zero on all other basis vectors satisfies

\[
1-ip=dh+hd.
\]

Thus every cancellation is an integral chain homotopy equivalence; no passage to rational ranks is involved. If an existing contraction of the original complex onto the current one has maps I,P,H, composing this cancellation replaces H by H+IhP. This proves the update rule used in the program.

### 3.2. The complete finite certificate

The program repeatedly selects the first unit entry in degree, row, and column order and applies the preceding lemma. It performs:

| Differential degree | Unit cancellations |
|---|---:|
| 1 | 4 |
| 2 | 23 |
| 3 | 65 |
| 4 | 63 |
| **Total** | **155** |

It ends at the complex R with ranks (1,0,1,0,1) and all differentials zero. Every pivot, including its current indices, original surviving basis labels, and sign, is saved in the certificate.

In addition to the pivot trace, the certificate contains complete integral matrices Iₙ:Rₙ→Cₙ, Pₙ:Cₙ→Rₙ, and Hₙ:Cₙ→Cₙ₊₁. The program verifies, entry by entry over arbitrary-precision integers,

\[
\partial I=0,\qquad P\partial=0,\qquad PI=1,\qquad
1-IP=\partial H+H\partial.
\]

The arrays use NumPy with object dtype, so coefficients are Python integers rather than fixed-width integers. No floating-point rank calculation, numerical tolerance, or modular inference occurs.

Consequently the full integral result is

\[
H_r(B\mathcal C;\mathbb Z)=
\begin{cases}
\mathbb Z,&r=0,2,4,\\
0,&\text{otherwise}.
\end{cases}
\]

In particular there is no hidden torsion. The complete files needed to inspect or reproduce the calculation are:

- *checks/research/cp2_acyclic32_blind/verify.py*: literal input and complete deterministic computation.
- *checks/research/cp2_acyclic32_blind/certificate.json*: simplices, boundaries, 155 pivots, all inclusion/projection/homotopy matrices, cycles and cochains.
- *checks/research/cp2_acyclic32_blind/summary.json*: short numerical and sparse-chain results.

From the project root, reproduction is:

    python checks/research/cp2_acyclic32_blind/verify.py

All assertions pass. Reproduction overwrites only this check's generated certificate and summary with the same deterministic contents.

## 4. A primitive integral cup square

The row P₂ of the integral projection gives an integral cocycle c. Explicitly, c takes the value 1 on the following 17 two-simplices and 0 on every other two-simplex:

\[
\begin{gathered}
[6,15],\ [6,19],\ [6,20],\ [6,22],\\
[8,26],\ [9,25],\ [9,26],\\
[8,29],\ [9,28],\ [9,29],\\
[11,31],\\
[15,26],\ [16,26],\ [15,29],\ [16,29],\\
[19,31],\ [26,31].
\end{gathered}
\]

Its cocycle equation c∂₃=0 is among the exact matrix identities already verified. Equivalently, every composable triple satisfies

\[
c[b,d]-c[b\circ a,d]+c[a,d\circ b]-c[a,b]=0
\]

for composable arrows a,b,d.

For an explicit dual cycle, the generated inclusion I₂ gives

\[
\begin{aligned}
z_2={}&[5,13]-[5,14]+[5,16]
-[6,13]+[6,14]-[6,16]\\
&-[5,18]+[6,18]-[7,26]+[7,27]
-[10,31]+[26,31].
\end{aligned}
\]

The boundary of its first eight terms is [10]−[11], and the boundary of its last four terms is [11]−[10], so ∂z₂=0 directly. Of its displayed terms, only [26,31] belongs to the support of c, and its coefficient is 1. Hence c(z₂)=1. Together with the integral homology calculation, this proves that z₂ and [c] are mutually dual generators.

There is a particularly short expression for the oriented four-cycle z₄. Use multilinear notation: a bracket of formal linear combinations means their expanded sum of composable arrow strings. Then

\[
z_4=
[\,5-6,\quad
13-2\cdot14-15+2\cdot16,\quad
3\cdot23-24-25-26,\quad
30-31\,].
\]

This is an integral chain with 64 terms. The program independently generates its coefficients from I₄, orients it by the cup pairing, and verifies that they agree with this factorized expression.

Here is also a direct check that it is a cycle. The first and last face operators give zero because the coefficient sums of 5−6 and 30−31 are zero. The three internal face operators give zero because the following composite linear combinations are zero in their indicated free hom-groups:

\[
(13-2\cdot14-15+2\cdot16)\circ(5-6)=0,
\]

\[
(3\cdot23-24-25-26)\circ
(13-2\cdot14-15+2\cdot16)=0,
\]

\[
(30-31)\circ(3\cdot23-24-25-26)=0.
\]

For the first equation the coefficients at arrows 7,8,9 are respectively
−1+1, 1−1, 2−2. For the second equation the coefficients at 17,18,19,20 are respectively
2−6+4, −1+2+1−2, −1+2+1−2, 2−2.
For the third equation the coefficients at 27,28,29 cancel as
−1+1, 1−1, 1−1. These evaluations use only P₀₁₂, P₁₂₃, P₂₃₄. Thus every face contribution vanishes separately and ∂z₄=0.

The normalized Alexander–Whitney product is

\[
(c\smile c)[a,b,d,e]=c[a,b]\,c[d,e].
\]

Every four-simplex has object pattern 01234. The only front two-simplex in the support of c is [6,15], and the only back two-simplex in its support is [26,31]. Consequently c∪c is 1 on [6,15,26,31] and 0 on all other four-simplices.

The coefficient of [6,15,26,31] in z₄ is

\[
(-1)(-1)(-1)(-1)=1.
\]

Therefore

\[
\langle[c]^2,[z_4]\rangle=1.
\]

This also proves directly that [z₄] is a primitive generator of H₄. The cohomology ring is therefore Z[u]/(u³), with |u|=2. The remaining argument establishes the homotopy type, rather than inferring it solely from this ring.

## 5. Simple connectivity

Let X=B𝒞. Its one-skeleton is connected. Take the spanning tree consisting of the four arrows

\[
t_1=5,\qquad t_2=7,\qquad t_3=10,\qquad t_4=12
\]

from object 0 to objects 1,2,3,4 respectively. In the standard fundamental-group presentation obtained by collapsing this tree, its edges are trivial, and every composable pair gives the relation that its two-edge path equals the composite edge.

For each j=1,2,3, choose one arrow bⱼ:j→4. The triangle on tⱼ,bⱼ has composite 12, so bⱼ is trivial in this presentation. If a is any arrow 0→j, its composite with bⱼ is again 12; therefore a is trivial. Next, if b is any arrow j→4, its composite with tⱼ is 12, so b is trivial.

Finally let f:i→j with 1≤i<j≤3. The triangle on tᵢ,f identifies f with the edge f∘tᵢ after the tree edge is collapsed. This composite is an arrow 0→j and has already been shown trivial. Hence f is trivial.

This exhausts every nonidentity arrow. All generators of the fundamental group are trivial, so π₁(X)=0. This argument uses the literal nonempty hom-sets and unique 0→4 arrow; it uses no homology-to-fundamental-group inference.

## 6. Full recognition argument

For clarity, the standard inputs used here have the following scope. Hurewicz identifies the first possible nonzero homotopy group of a connected, suitably connected CW space or pair with its integral homology group; in the relative form used below, the subspace is simply connected. An integral homology isomorphism between simply connected CW complexes is a homotopy equivalence. The Hopf map η:S³→S² generates π₃(S²)≅Z, has Hopf invariant 1, and attaches the four-cell of CP²; the Hopf invariant is additive and equals the cup-square coefficient in the two-cell mapping cone. These are the textbook inputs (Hatcher, 2002, Theorem 4.32, Corollary 4.33, Example 4.45, §4.B, Proposition 4B.1).

Here is the complete application, including the step that produces a two-cell model.

By simple connectivity and absolute Hurewicz, π₂(X)→H₂(X;Z) is an isomorphism. Choose a based map f:S²→X carrying the positive generator to [z₂]. Replace f by a cellular map and then its mapping-cylinder inclusion, so there is a CW pair (X′,S²) with X′ homotopy equivalent to X.

The homotopy exact sequence of this pair shows π₁(X′,S²)=0 and π₂(X′,S²)=0: both spaces are simply connected and f induces an isomorphism on π₂. Thus the pair is 2-connected. The integral homology exact sequence gives

\[
H_3(X',S^2)=0,
\]

because H₃(X′)=0 and H₂(S²)→H₂(X′) is an isomorphism. Applying relative Hurewicz at dimension three gives π₃(X′,S²)=0. The pair is therefore 3-connected. Applying relative Hurewicz at dimension four gives

\[
\pi_4(X',S^2)\ \cong\ H_4(X',S^2)\ \cong\ H_4(X')\ \cong\mathbb Z.
\]

The middle isomorphism is the homology exact sequence, since H₄(S²)=H₃(S²)=0.

Choose a relative homotopy class whose relative Hurewicz image is the image of the oriented generator [z₄]. Represent it by a map of pairs

\[
(D^4,S^3)\longrightarrow(X',S^2),
\]

and denote the boundary map by g:S³→S². The pair map extends the inclusion S²→X′ to a map

\[
F:Y_g=S^2\cup_g D^4\longrightarrow X'.
\]

On H₂, this map is the previously chosen isomorphism. On relative H₄ it sends the characteristic-cell generator to the relative class of [z₄]. Since the absolute-to-relative H₄ maps are isomorphisms for both spaces, F sends the absolute four-dimensional generator to [z₄]. It is therefore an isomorphism on H₄ as well.

The CW complex Y_g has cells only in dimensions 0,2,4, so its other reduced integral homology groups are zero, and it is simply connected. Thus F is an integral homology isomorphism in every degree between simply connected CW complexes. The homological Whitehead theorem yields Y_g≃X′≃X.

Let x=F*[c]. It generates H²(Y_g;Z) and restricts to the positive generator on S². With the four-cell orientation just chosen, cup naturality gives

\[
\langle x^2,[Y_g]_4\rangle
=\langle[c]^2,F_*[Y_g]_4\rangle
=\langle[c]^2,[z_4]\rangle
=1.
\]

By the definition of the Hopf invariant, H(g)=1. The Hopf fibration S¹→S³→S² identifies π₃(S³)≅Z with π₃(S²); its projection η is a generator. Since H is a homomorphism and H(η)=1, writing [g]=n[η] gives n=1. Thus g is homotopic to η, and homotopic attaching maps have homotopy-equivalent mapping cones. Finally

\[
X\simeq Y_g\simeq S^2\cup_\eta D^4\simeq\mathbb{CP}^2.
\]

No uniqueness assertion about arbitrary spaces with the CP² cohomology ring was used.

## 7. Minimum number of objects

Let 𝒜 be an acyclic category on r objects. A composable string of nonidentity arrows cannot revisit an object: a revisit would give a directed cycle, contrary to acyclicity. Hence every nondegenerate simplex of N𝒜 has dimension at most r−1. Its realization has a CW structure of dimension at most r−1.

If r≤4, then H₄(B𝒜;Z)=0. Since H₄(CP²;Z)≅Z, no such category can model CP². The literal category proved above has five objects, so the minimum object count is exactly five.

This argument makes no claim that 32 is the minimum arrow count, and no search certificate or variant enumeration is used.

## 8. Conclusion and audit boundary

All parts of the stated literal theorem are established: category axioms, object/arrow counts, integral homology including torsion exclusion, primitive cup square, simple connectivity, CP² recognition, and the minimum object count among acyclic models. No gap remains in this reconstruction relative to the standard algebraic-topology inputs stated in §6 and the explicit finite integer computation.

The finite verification is computational, not a claim of a handwritten Smith normal form. Its complete evidence is the exact contraction certificate and deterministic source, with every required identity checked; the easily displayed cocycle and factored four-cycle additionally permit direct checking of the decisive cup product. The matrix reduction proves more than a rank calculation and is sufficient over Z.

This report was sealed while the author proof and author certificates remained unread. A later comparison with those materials, if requested, must be recorded as a separate exposure stage. This scoped independent check is not a whole-paper expert or newcomer reading.

## Reference

Hatcher, A. (2002). *Algebraic topology*. Cambridge University Press. Author-hosted electronic edition (with the 2015 reprinting note), https://pi.math.cornell.edu/~hatcher/AT/AT.pdf. Scoped uses: normalized simplicial chains and cup products (§§2.1, 3.2); CW fundamental-group presentations (§1.2); Theorem 4.32, Corollary 4.33, Example 4.45; §4.B and Proposition 4B.1. Only the theorem/Hopf passages described in §1 were opened during this check; the remaining standard chain/presentation conventions were used from prior mathematical knowledge.

