# Protected global monoid reduction: working draft

Worker identity: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

This draft records an independently developed reduction and ongoing finite computation. It does not yet assert the requested minimum or exhaustion of equality cases. Neither earlier freeze is modified.

## Reduction to a finite field

Suppose a finite monoid \(M\) has classifying space homotopy equivalent to \(\mathbb{CP}^2\), and suppose \(|M|\le23\). The previously proved rational cup-length lemma forces the row and column cardinalities \(p,q\) of its minimal Rees ideal to satisfy \(p,q\ge3\). Its maximal subgroup \(G\) therefore has order at most \(2\): the minimal ideal has \(pq|G|\) elements, and the identity lies outside it unless the whole monoid is a group. A finite group has no positive rational cohomology, so that exception cannot occur here.

Consequently averaging over \(G\) also works over \(k=\mathbb F_3\). Exactly the same projective/injective dimension shifts as in the rational faithful-action reduction give

\[
H^2(M;k)\cong\operatorname{Hom}_M(A,B),\qquad
A=I_k(X),\quad B=k^Y/k.
\]

Here \(X,Y\) are the minimal-ideal row and column index sets. The faithful transformation-pair image \(N\) has rectangular minimal ideal \(X\times Y\), and quotient pullback is an isomorphism in degree two over \(k\). In particular the generator \(\alpha\in H^2(M;k)\), whose square is nonzero, comes from a class on \(N\) with nonzero square.

Write the corresponding module map as \(\phi:A\to B\). Its rank is at least \(2\). Indeed, write \(\eta:k\to A[1]\) and \(\delta:B\to k[1]\) for the two augmentation extension classes. Then \(\alpha=\delta\phi\eta\), with the appropriate shifts. Tensoring the factorization with itself and using the symmetry of the derived tensor product shows that the square factors through

\[
\Lambda^2\phi:\Lambda^2A\longrightarrow\Lambda^2B.
\]

The alternating projectors exist because \(2\) is invertible in \(k\). Thus rank at most one would force the square to vanish. This argument only uses the twofold tensor product; it does not apply a factorial divisible by \(3\).

## Removing repeated point vectors

Choose distinguished points \(x_0\in X\) and \(y_0\in Y\). The map \(\phi\) is equivalent to a bilinear pairing between the augmentation spaces of \(X\) and \(Y\). Factor its matrix through a vector space \(V\) of rank \(r\). This gives point vectors

\[
x\longmapsto u_x\in V,\qquad y\longmapsto v_y\in V^*,
\]

with \(u_{x_0}=v_{y_0}=0\), both point sets spanning their ambient spaces, and pairing entries \(\langle u_x,v_y\rangle\).

The module-map equation for an action pair \((L,R)\) is

\[
\langle u_{Lx}-u_{Lx_0},v_y\rangle
=
\langle u_x,v_{Ry}-v_{Ry_0}\rangle.
\tag{1}
\]

Equal point vectors in either set therefore remain equal after every action. Collapse equal vectors and take the image of \(N\) on the two resulting sets. Denote this quotient monoid by \(N'\). Its minimal ideal still consists of all constant pairs, and its order cannot increase. The reduced pairing determines a degree-two class on \(N'\) pulling back to the class already chosen on \(N\). One direct check uses the ordinary normalized two-cocycle

\[
c(m,n)=\langle u_{L_nx_0},v_{R_my_0}\rangle.
\tag{2}
\]

The same expression before and after collapsing is identical under pullback. Hence the reduced class still has nonzero square.

Moreover pullback \(H^2(N';k)\to H^2(N;k)\) is injective. Under the Hom description it sends \(\psi:A'\to B'\) to the composite of the surjection \(A\to A'\), the map \(\psi\), and the injection \(B'\to B\). Thus \(H^2(N';k)\) has dimension exactly one.

## Affine ambient monoids

After the collapse, the point sets \(X\subseteq V\) and \(Y\subseteq V^*\) are sets of distinct vectors, each affinely spanning the space. Equation (1) implies that every action pair has the form

\[
L(x)=T x+a,\qquad R(y)=T^{\mathsf T}y+b,
\tag{3}
\]

where \(T\) is a linear map, and the two affine maps preserve \(X\) and \(Y\). To prove this, use the spanning property of \(Y\) to show that each affine relation between points of \(X\) is respected by \(L\); the resulting affine linear part is \(T\). Then (1) and the spanning property of \(X\) give the asserted transpose formula for \(R\). Conversely (3) directly satisfies (1).

All such pairs form a finite ambient monoid \(S_{X,Y}\). Its constant pairs form the rectangular minimal ideal, and \(N'\) is a submonoid containing that ideal and the identity. Up to opposition, the possible reduced cardinalities satisfy

\[
(p,q)\in\{(3,3),(3,4),(3,5),(3,6),(3,7),(4,4),(4,5)\},
\]

and the pairing rank ranges from \(2\) to \(\min(p,q)-1\).

A change of affine coordinates on \(X\), the inverse transpose change on \(Y\), arbitrary translations of both point sets, and multiplication of the pairing by a nonzero scalar preserve the relevant isomorphism and nonvanishing questions. The exploratory ambient program enumerates these possibilities over \(\mathbb F_3\), obtaining \(141\) representatives. The construction will require a separate explicit coverage verification and adverse controls before it can serve as a proof certificate.

## A small linear test for the square

The degree-four dimension shift gives

\[
H^4(N';k)\cong\operatorname{Ext}^2_{kN'}(A,B).
\]

Under this isomorphism, the square of the degree-two class corresponding to \(\phi\) is represented, up to an irrelevant global sign, by the two-cochain

\[
\sigma(m,n)=f(m)g(n),
\quad
f(m)=\phi([L_mx_0]-[x_0]),
\quad
 g(n)(z)=\phi(z)(R_ny_0).
\tag{4}
\]

Indeed, the square is the composite \(\delta\phi\eta\delta\phi\eta\); removing the outer dimension-shifting extensions leaves \(\phi\eta\delta\phi\). The bar realization of the latter is (4). Directly, the identities

\[
f(mn)=B_mf(n)+f(m),\qquad
 g(mn)=g(n)+g(m)A_n
\]

show that \(\sigma\) is a two-cocycle. Here \(A_n\) and \(B_m\) denote the action matrices on the two modules.

The square vanishes exactly when matrices \(h(m):A\to B\) solve

\[
B_mh(n)-h(mn)+h(m)A_n=f(m)g(n)
\tag{5}
\]

for every pair of monoid elements, with \(h(1)=0\). On the rectangular ideal, both module actions vanish, and (5) forces

\[
h(x,y)=-\phi([x]-[x_0])\,\bigl(z\mapsto\phi(z)(y)\bigr).
\tag{6}
\]

Every equation with at least one factor in the minimal ideal then follows from the module-map identities. Therefore only values of \(h\) outside the minimal ideal and identity remain unknown. This gives a small exact linear system over \(\mathbb F_3\), even when the ordinary nerve has many simplices. The new solver constructs this system directly. Its exactness outputs are explicit primitives, rather than numerical rank estimates.

## Current computational scope

The independent closure enumeration visits \(465294\) labeled closed submonoids of order at most \(23\) across the \(141\) ambient representatives. Its degree-two dimension filter leaves \(314449\). The square is exact already on \(101\) whole ambients, excluding all their submonoids by restriction. The remaining \(267304\) filtered submonoids are being checked individually. These counts have not yet received their final independent coverage/adverse-control verification. No global minimum or equality count is asserted at this stage.
