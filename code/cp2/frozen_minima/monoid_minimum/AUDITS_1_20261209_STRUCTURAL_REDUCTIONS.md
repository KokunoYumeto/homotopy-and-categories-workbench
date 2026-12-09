# Further independent structural reductions

Worker identity: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

These arguments are developed after the immutable attainment freeze. They do not establish either target minimum unless a later section explicitly says so.

## Acyclic categories: naturality constraints

Keep the chain labeling and the notation \((a,b,c,d,e,f,g,h,i,j)\) for the hom-set cardinalities used in the attempts log. Suppose \(\alpha\in H^2(BC;\mathbb Q)\) has nonzero square. The earlier reordering argument proves that its restriction to every three-object subcategory is nonzero.

Fix four objects \(r<s<t<u\). For each arrow \(x:r\to s\), precomposition defines a functor

\[
C|_{\{s,t,u\}}\longrightarrow C|_{\{r,t,u\}},
\]

sending the first object to \(r\) and precomposing its outgoing arrows with \(x\). The functor followed by inclusion into \(C\) has a natural transformation to the ordinary inclusion, with component \(x\) at the first object and identities at the others. Therefore it pulls back the restricted class to \(\alpha|_{\{s,t,u\}}\).

If the map \(\operatorname{Hom}(s,t)\to\operatorname{Hom}(r,t)\) induced by \(x\) were constant, this functor would factor through its image category, whose first adjacent hom-set is a singleton. That image category has zero second rational homology, and hence zero second rational cohomology. This contradicts the nonzero restriction. Thus every such precomposition map is nonconstant. Dually, for every arrow \(y:t\to u\), the map \(\operatorname{Hom}(s,t)\to\operatorname{Hom}(s,u)\) given by postcomposition with \(y\) is nonconstant.

## Acyclic categories: two-by-two composition tables

For a three-object category whose two adjacent hom-sets both have size \(2\), its second cycles must lie in the rank-one augmentation tensor. Consequently nonzero rational second homology requires

\[
[p_{00}]+[p_{11}]=[p_{01}]+[p_{10}]
\]

in the free abelian group on the outer hom-set, where \(p\) is the composition table. Equality of these two multisets forces either both rows to be constant or both columns to be constant. Thus composition depends on only one of its two inputs.

The naturality constraints now prove three useful obstructions:

\[
(b,c)\ne(2,2),
\]

\[
(a,e,f,c)\ne(2,2,2,2),
\]

\[
(b,f,g,d)\ne(2,2,2,2).
\]

For the first, the composition \(\operatorname{Hom}(1,2)\times\operatorname{Hom}(2,3)\to\operatorname{Hom}(1,3)\) would have to depend on one input only, but the four-object naturality constraints require every row and every column to be nonconstant.

For the second, write the two compositions into \(\operatorname{Hom}(0,3)\) as

\[
u:\operatorname{Hom}(0,1)\times\operatorname{Hom}(1,3)\to\operatorname{Hom}(0,3),
\]

\[
t:\operatorname{Hom}(0,2)\times\operatorname{Hom}(2,3)\to\operatorname{Hom}(0,3).
\]

Each is a two-by-two table. Naturality using the later object \(4\) requires each row to be nonconstant, so each table depends only on its second input, injectively. Associativity says

\[
u\bigl(x,q(y,z)\bigr)=t\bigl(p(x,y),z\bigr).
\]

The right side depends only on \(z\), and injectivity of the second-input map in \(u\) forces \(q(y,z)\) to be independent of \(y\). This contradicts the required nonconstancy of each column of \(q\). The third obstruction is the opposite-category version.

These obstructions improve the elementary total lower bound to \(27\): at total \(24\), the only minimal cardinality profile has Euler characteristic \(2\). At total \(25\), the Euler equation permits exactly one extra arrow, lying in one of the six hom-sets counted by \(a,b,c,d,h,i\). If it lies outside \(b,c\), the first obstruction applies; if it lies in \(b\), the second applies; if in \(c\), the third applies. Direct substitution in the same equation shows that no total-\(26\) profile with the necessary hom-set lower bounds has Euler characteristic \(3\). This last finite arithmetic statement is also covered by the independently enumerated weak-composition profiles. The target lower bound \(32\) remains open.

## Monoid cup length: a derived-category argument

The following independently derived lemma supplies a more substantial restriction than the thin-minimal-ideal condition.

Let \(k\) be a field of characteristic zero, and suppose the trivial left \(kM\)-module admits an exact sequence

\[
0\longrightarrow A\longrightarrow P\longrightarrow k\longrightarrow0
\]

with \(P\) projective and \(\dim_k A=r\). Then every product of \(r+1\) positive-degree classes in \(H^*(M;k)\) vanishes.

To prove this, let \(\eta:k\to A[1]\) be the extension class in the derived category of \(kM\)-modules. Because \(P\) is projective, the long exact Ext sequence shows that every class \(x\in\operatorname{Ext}^{n}_{kM}(k,k)\), for \(n>0\), factors as a morphism \(A[1]\to k[n]\) after \(\eta\).

The diagonal action makes the derived category symmetric monoidal under tensor product over \(k\). This tensor product preserves quasi-isomorphisms because \(k\) is a field; no assumption that tensor products preserve projective modules is needed. A product of \(r+1\) positive-degree classes therefore factors through \(\eta^{\otimes(r+1)}\).

By symmetry and the degree-one shifts, this morphism is alternating in the \(r+1\) copies of \(A\). In characteristic zero, its alternating projector factors through \(\bigwedge^{r+1}A\), which is zero. Hence \(\eta^{\otimes(r+1)}=0\), proving the lemma. The tensor product on \(\operatorname{Ext}^*_{kM}(k,k)\) is the ordinary cup product, as can be checked on the ordinary bar resolution.

For a finite monoid, write the minimal ideal in Rees form \(I\times G\times J\), with \(p=|I|\) and \(q=|J|\). The Rees structure theorem is standard human background, stated in Sweeney (2025, Theorem 5.4). For an idempotent \(e\) in that ideal, let

\[
u=\frac{1}{|G|}\sum_{g\in G}g\in\mathbb QM.
\]

Then \(u^2=u\), so \(\mathbb QM u\) is projective. In the normalized Rees coordinates, \(Me\) is \(I\times G\times\{j_0\}\), and right averaging over \(G\) leaves one independent vector for each element of \(I\). Thus \(\dim_{\mathbb Q}\mathbb QM u=p\). The augmentation onto \(\mathbb Q\) has kernel of dimension \(p-1\). The lemma gives rational cup length at most \(p-1\), and the opposite argument gives at most \(q-1\).

In particular, a monoid model of \(\mathbb{CP}^2\) must have

\[
p\ge3,\qquad q\ge3.
\]

Consequently its minimal ideal has at least \(9\) elements, and the monoid itself has at least \(10\): if the identity belonged to the minimal ideal, the whole monoid would be a group, which cannot have the required rational cohomology.

For orders at most \(22\), the remaining possibilities up to opposition are restricted to

\[
(p,q,|G|)\in\{(3,3,1),(3,4,1),(3,5,1),(3,6,1),(3,7,1),(4,4,1),(4,5,1),(3,3,2)\}.
\]

This is a valid reduction of the monoid lower-bound problem, not its completion. No classification of the extensions of these minimal ideals has yet been proved.

## Monoid reduction to faithful actions for degree-two products

The failed shortcut in Attempt M1 concerned preservation of the entire homotopy type under quotienting by equal actions on the minimal ideal. A narrower statement about degree-two rational cohomology can nevertheless be proved, and is sufficient for a possible cup-square lower bound.

Let the minimal Rees ideal of \(M\) have row set \(X\), column set \(Y\), and maximal subgroup \(G\). Let \(N\) be the image of \(M\) in the product of the transformation monoid of \(X\) and the opposite transformation monoid of \(Y\). Its minimal ideal consists of all constant pairs, so it is the rectangular band \(X\times Y\).

Over \(\mathbb Q\), averaging the maximal subgroup gives a projective left module \(P\cong\mathbb Q[X]\) and a projective right module \(\mathbb Q[Y]\). The latter's vector-space dual \(J=\mathbb Q^Y\) is injective as a left module: the Hom adjunction identifies \(\operatorname{Hom}_M(-,J)\) with the exact functor obtained by tensoring with the projective right module and then dualizing over \(\mathbb Q\).

Write

\[
0\to A\to P\to\mathbb Q\to0,
\qquad
0\to\mathbb Q\to J\to B\to0,
\]

where \(A=I(X)\) and \(B=\mathbb Q^Y/\mathbb Q\). The minimal ideal acts by zero on \(A\) and \(B\). On \(J\), the common annihilator of all minimal-ideal elements is zero: the constant actions evaluate every coordinate of a function on \(Y\). Therefore \(\operatorname{Hom}_M(A,J)=0\).

Dimension shifting in the two displayed exact sequences now gives natural isomorphisms

\[
H^2(M;\mathbb Q)
\cong\operatorname{Ext}^1_M(A,\mathbb Q)
\cong\operatorname{Hom}_M(A,B).
\tag{16}
\]

The first uses projectivity of \(P\); the second uses injectivity of \(J\) and the vanishing Hom group just proved. The corresponding degree-two class is represented by the composite of the first extension, the module map \(A\to B\), and the second extension.

All four modules and both extensions are pulled back from \(N\), and \(\operatorname{Hom}_M(A,B)=\operatorname{Hom}_N(A,B)\) because both actions factor through \(N\). The same projective/injective argument applies to \(N\). Thus quotient pullback is an isomorphism

\[
H^2(N;\mathbb Q)\xrightarrow{\cong}H^2(M;\mathbb Q).
\tag{17}
\]

Cup products are natural. Hence if a class of \(H^2(M;\mathbb Q)\) has nonzero square, the corresponding class on \(N\) has nonzero square. This does not assert that the square pulls back injectively on all fourth cohomology, or that the two classifying spaces have the same homotopy type. It gives a valid reduction to faithful transformation-pair monoids when seeking a universal lower bound for nonzero rational degree-two squares.

In particular, a proof that every faithful transformation-pair monoid with a nonzero rational degree-two square has order at least \(23\) would prove the requested monoid lower bound, including monoids with nontrivial maximal subgroups and nonfaithful translations. That remaining faithful classification has not yet been completed.

## Reference

Sweeney, D. (2025). *Homotopy types of small semigroups* (arXiv:2502.05276v1). https://arxiv.org/abs/2502.05276v1
