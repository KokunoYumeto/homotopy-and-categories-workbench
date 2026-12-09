# Independent proof of the five-object acyclic minimum

Worker identity: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

## Theorem and precise scope

Every finite acyclic category with exactly five objects and classifying space homotopy equivalent to \(\mathbb{CP}^2\) has at least \(32\) morphisms, counting identities. The anonymous literal category supplied to this worker attains \(32\), as established independently in the immutable attainment freeze.

The lower-bound argument below is newly developed from the ordinary nerve and category representations. Its only finite verification enumerates small, explicitly bounded composition functions and cardinality profiles. It does not use the exploratory constraint solver, its timeouts, or any submitted proof/census/checker.

## 1. Ordering the objects and counting simplices

An acyclic category on five objects has no nondegenerate simplices above dimension \(4\). Nonzero fourth homology therefore requires a \(4\)-simplex, whose five objects are distinct. Thus reachability totally orders the objects, which we label \(0<1<2<3<4\). Every forward hom-set is nonempty.

Write

\[
(a,b,c,d,e,f,g,h,i,j)
=(m_{01},m_{12},m_{23},m_{34},m_{02},m_{13},m_{24},m_{03},m_{14},m_{04}).
\]

If \(S\) is the sum of these ten numbers, direct chain counting gives

\[
\begin{aligned}
\chi(BC)={}&5-S+ab+af+ai+ec+eg+hd+bc+bg+fd+cd\\
&-abc-abg-afd-ecd-bcd+abcd.
\end{aligned}
\tag{1}
\]

For the required homotopy type this equals \(3\).

## 2. The degree-two class restricts to every triple

Let \(\alpha\in H^2(BC;\mathbb Q)\) have \(\alpha^2\ne0\). An acyclic nerve is a regular simplicial cell complex: a nondegenerate simplex has distinct vertices, and each vertex subset specifies one of its faces. One may therefore use any global ordering of the vertices to form an Alexander–Whitney diagonal. The resulting diagonal approximations are chain homotopic. Indeed, their difference can be filled inductively on each simplex inside the product of that closed simplex with itself, which is contractible; the induction agrees on all faces.

Fix any three-object set \(T\), and order those three vertices first. If \(\alpha|_{BC|_T}=0\), subtract the coboundary of a degree-one cochain extended from this subcategory to the full complex. The new representative vanishes on every triangle on \(T\). Its square then vanishes on every \(4\)-simplex, because the front triangle is on \(T\). This contradicts \(\alpha^2\ne0\).

Thus every three-object subcategory has nonzero second rational cohomology. For a three-object category with adjacent hom-sets \(U,V\), the endpoint components of the second boundary force its cycles into \(I(U)\otimes I(V)\), where \(I\) is the augmentation kernel. A singleton adjacent hom-set therefore forces zero second homology. It follows that

\[
a,b,c,d,e,f,g,h,i\ge2,\qquad j\ge1.
\tag{2}
\]

## 3. Two naturality facts

For four objects \(r<s<t<u\) and an arrow \(x:r\to s\), precomposition defines a functor from the subcategory on \(\{s,t,u\}\) to the one on \(\{r,t,u\}\). Its composite with inclusion is naturally transformed to the ordinary inclusion, with component \(x\) at the first object and identities elsewhere. Hence it preserves the restriction of the global class.

If precomposition \(\operatorname{Hom}(s,t)\to\operatorname{Hom}(r,t)\) were constant, the functor would factor through its image category, whose first adjacent hom-set is a singleton. This would make the nonzero second-cohomology restriction vanish. Thus this map is nonconstant for every \(x\). Dually, postcomposition \(\operatorname{Hom}(s,t)\to\operatorname{Hom}(s,u)\) with each arrow \(t\to u\) is nonconstant.

We also use a direct two-by-two observation. If both adjacent hom-sets of a three-object category have size \(2\), nonzero second rational homology requires its composition table \(p\) to satisfy

\[
[p_{00}]+[p_{11}]=[p_{01}]+[p_{10}]
\tag{3}
\]

in the free group on the outer hom-set. Equality of these multisets says that composition depends on only one input. If its rows are required to be nonconstant, it must depend only on the second input, injectively.

## 4. Factoring the square through an exterior square

Work in the abelian category of covariant functors from \(C\) to rational vector spaces. Let \(\mathbf k\) be the constant functor, and let

\[
P(y)=\mathbb Q[\operatorname{Hom}(0,y)].
\]

This representable functor is projective. Its augmentation is pointwise surjective, giving

\[
0\longrightarrow A\longrightarrow P\longrightarrow\mathbf k\longrightarrow0,
\qquad A(y)=I(\operatorname{Hom}(0,y)).
\tag{4}
\]

Let \(\eta:\mathbf k\to A[1]\) denote this extension. The long exact Ext sequence and projectivity of \(P\) show that every degree-two class factors as

\[
\mathbf k\xrightarrow{\eta} A[1]\xrightarrow{\beta[1]}\mathbf k[2].
\tag{5}
\]

Pointwise tensor product over \(\mathbb Q\) preserves quasi-isomorphisms, so the derived category is symmetric monoidal. The symmetry on two degree-one shifts has a minus sign. Consequently \(\eta\otimes\eta\), viewed as a degree-two morphism into \(A\otimes A\), is alternating and factors through \(\Lambda^2A\). More explicitly, if \(q:A\otimes A\to\Lambda^2A\) is the quotient and \(s\) sends \(v\wedge w\) to \((v\otimes w-w\otimes v)/2\), then the alternating projector is \(sq\), and it fixes this morphism.

Tensoring (5) with itself therefore expresses the square, up to an irrelevant overall sign, as a Yoneda product

\[
\alpha^2=\zeta\xi,
\qquad
\xi\in\operatorname{Ext}^2(\mathbf k,\Lambda^2A),
\quad
\zeta\in\operatorname{Ext}^2(\Lambda^2A,\mathbf k).
\tag{6}
\]

Here \(\xi\) is the exterior-square image of the canonical extension product.

### The cochain meaning of this factorization

For representations \(F,G\), the usual category bar resolution has degree-\(n\) summands

\[
\bigoplus_{x_0\to\cdots\to x_n} P_{x_n}\otimes F(x_0).
\]

It is projective, and is exact objectwise by the usual extra-terminal-object contraction of the augmented bar complex. Applying \(\operatorname{Hom}(-,G)\) gives degree-\(n\) cochains assigning maps \(F(x_0)\to G(x_n)\) to chains. The Yoneda product is represented by composing the values on the front and back chains. This follows directly by lifting a cocycle into the bar resolution using the front part of a chain; the cocycle equation verifies the chain-map identity. For constant coefficients it is the ordinary nerve cup product.

Thus, on a \(4\)-simplex with objects \(0,1,2,3,4\), the product in (6) applies the back cochain to the value of the front cochain in \(\Lambda^2A(2)\). If \(\xi\) becomes a coboundary on the subcategory \(C_{012}\), extend that primitive to all degree-one cochains of \(C\). Subtracting its coboundary makes the front cochain zero on every \(012\) triangle, and the product is zero on every \(4\)-simplex. Hence

\[
\xi|_{C_{012}}\ne0.
\tag{7}
\]

In particular \(\Lambda^2A(2)\ne0\), giving \(e\ge3\). Applying the same argument to the opposite category gives \(g\ge3\).

## 5. Explicit local matrices and the finite prefix certificate

For a three-object prefix, let the adjacent hom-set sizes be \(a,b\), the outer size be \(e\), and let \(p_{xy}\) be its arbitrary composition function. Choose reference elements \(0\) in the first and outer hom-sets. Put \(v_0=0\) and let \(v_1,\ldots,v_{e-1}\) be the standard basis of \(I(\{0,\ldots,e-1\})\).

The ordinary second-homology kernel is the kernel of the matrix whose columns, indexed by \(x>0,y>0\), are

\[
v_{p_{xy}}-v_{p_{x0}}-v_{p_{0y}}+v_{p_{00}}.
\tag{8}
\]

For the coefficient system \(\Lambda^2A\), the map along the second arrow \(y\) is the exterior square of the matrix with columns

\[
v_{p_{xy}}-v_{p_{0y}},\qquad x>0.
\]

If a degree-one cochain has values \(u_x\) on the first arrows, \(w_y\) on the second arrows, and \(z_t\) on the outer arrows, its coboundary on \((x,y)\) is

\[
(\Lambda^2p_y)u_x+w_y-z_{p_{xy}}.
\tag{9}
\]

The canonical extension cocycle comes from the differences between the chosen reference arrows and their transported images. Taking its exterior square gives the degree-two cochain

\[
\xi(x,y)=v_{p_{xy}}\wedge v_{p_{0y}}.
\tag{10}
\]

Equations (8)–(10) specify every matrix used by the finite verifier.

The following six regimes have been exhaustively checked. Every composition function has either zero ordinary second rational homology or an explicit rational solution of (9) equal to (10):

| Regime \((a,b,e)\) | Literal functions | Orbits under relabeling |
|---|---:|---:|
| \((2,2,3)\) | \(81\) | \(8\) |
| \((2,2,4)\) | \(256\) | \(9\) |
| \((2,3,3)\) | \(729\) | \(22\) |
| \((3,2,3)\) | \(729\) | \(22\) |
| \((3,2,4)\) | \(4096\) | \(33\) |
| \((4,2,3)\) | \(6561\) | \(58\) |

The complete certificate contains a record for each orbit. A zero-homology record supplies a nonzero full-column-rank minor of (8). An exact-square record supplies the rational coefficients of a primitive in (9), verified by direct matrix multiplication. Thus the checks require only bounded exact arithmetic.

### Coverage and adverse controls

For each regime, the code enumerates all \(e^{ab}\) functions, without pruning. It canonicalizes only by explicit permutations of the two input sets and relabeling the output set. Output relabeling is implemented by replacing encountered labels by their order of first appearance; equality of these normalized words is equivalent to a bijection of the used labels, which extends to a permutation of the entire output set. All input permutations are enumerated. The canonical property is invariant because both the augmentation extension and ordinary homology are intrinsic, independent of the reference elements chosen to write their matrices.

A separate verifier regenerates the full orbit inventory and checks every saved minor or primitive. Omitting an orbit and altering a primitive are both explicit rejected controls. The actual front composition of the \(32\)-morphism example, with regime \((2,4,3)\), survives both obstructions, giving a positive control just outside these excluded regimes.

The first four regimes cover every possibility with \(a,b\ge2\), \(e\ge3\), and \(a+b+e\le8\). Combining (7) with the nonzero ordinary restriction therefore proves

\[
a+b+e\ge9.
\tag{11}
\]

Opposition gives

\[
c+d+g\ge9.
\tag{12}
\]

The last two regimes will remove specific remaining cardinality profiles.

## 6. Two graph observations

When \(a=2\), regard each second arrow \(y\) as a directed edge from \(p_{0y}\) to \(p_{1y}\) in a graph on the outer hom-set. Loops and repeated edges are allowed. Ordinary second cycles are exactly the edge combinations that have zero graph boundary and whose total coefficient is zero. This is the augmentation-tensor description from Section 2.

In this case \(\Lambda^2A(1)=0\). Equations (9)–(10) say that exactness of the exterior-square class is equivalent to the existence of vertex potentials whose differences along the directed edges equal

\[
v_{p_{1y}}\wedge v_{p_{0y}}.
\tag{13}
\]

This edge function sums to zero on loops and on two-edge cycles, including repeated or oppositely oriented edges. Therefore, if the graph has at most three edges and (13) is not a gradient, it must contain a triangle with three distinct vertices, and those are its only edges. Its cycle group is then generated by a vector with three coefficients in \(\{1,-1\}\). Their sum is odd and nonzero, so no nonzero graph cycle has total coefficient zero. Ordinary second homology would vanish. Consequently the simultaneous necessary conditions exclude

\[
a=2,\quad b\le3,
\tag{14}
\]

regardless of \(e\). The opposite statement excludes \(d=2,c\le3\).

Next suppose \(a=2,e=3,f=2\). If the graph on the three outer vertices is disconnected, every component has at most two vertices, so (13) is a gradient on each component. Equation (7) therefore forces this graph to be connected.

Consider the composition

\[
u:\operatorname{Hom}(0,1)\times\operatorname{Hom}(1,3)\to\operatorname{Hom}(0,3).
\]

Its two input sets have size \(2\). The nonzero restriction on \(013\), together with the nonconstant-row requirement from the fourth object \(4\), forces \(u\) to depend only on its second input, injectively, by (3).

Fix an arrow \(z:2\to3\). Associativity gives

\[
z\,p_{xy}=u\bigl(x,q(y,z)\bigr).
\]

The right side is independent of \(x\), so postcomposition by \(z\) gives the same value at the two endpoints of every graph edge. Connectivity makes it constant on all three outer vertices. Injectivity of the second-input map in \(u\) then forces \(q(y,z)\) to be constant in \(y\). This contradicts the postcomposition nonconstancy in Section 3. We have proved the obstruction

\[
(a,e,f)\ne(2,3,2).
\tag{15}
\]

The opposite obstruction is \((d,g,f)\ne(2,3,2)\).

## 7. Complete cardinality coverage through \(31\)

Assume the total morphism count is at most \(31\). Equations (2), (7), (11), and (12) give the base profile

\[
(2,2,2,2,3,2,3,2,2,1),
\]

with nonidentity sum \(21\). Every possible cardinality profile is obtained by adding a weak composition of an excess from \(0\) through \(5\) into ten entries. The independent arithmetic verifier enumerates all \(3003\) such possibilities. Imposing the Euler equation (1) and the two inequalities (11)–(12) leaves exactly the following \(16\) profiles; all have total \(31\):

| Profile \((a,b,c,d,e,f,g,h,i,j)\) | Obstruction |
|---|---|
| \((2,2,3,2,5,2,5,2,2,1)\) | (14), front |
| \((2,3,2,2,5,2,5,2,2,1)\) | (14), front |
| \((2,4,2,3,3,2,4,2,3,1)\) | Certified regime \((d,c,g)=(3,2,4)\) |
| \((2,4,2,4,4,2,3,2,2,1)\) | Certified regime \((d,c,g)=(4,2,3)\) |
| \((2,4,4,2,3,2,4,2,2,1)\) | (15), front |
| \((2,4,4,2,4,2,3,2,2,1)\) | (15), opposite |
| \((2,5,2,3,3,2,4,2,2,1)\) | Certified regime \((d,c,g)=(3,2,4)\) |
| \((3,2,3,3,4,2,3,2,3,1)\) | Certified regime \((a,b,e)=(3,2,4)\) |
| \((3,2,3,3,4,2,3,3,2,1)\) | Certified regime \((a,b,e)=(3,2,4)\) |
| \((3,2,4,2,4,2,3,3,2,1)\) | Certified regime \((a,b,e)=(3,2,4)\) |
| \((3,2,4,3,4,2,3,2,2,1)\) | Certified regime \((a,b,e)=(3,2,4)\) |
| \((3,2,5,2,4,2,3,2,2,1)\) | Certified regime \((a,b,e)=(3,2,4)\) |
| \((3,3,2,3,3,2,4,2,3,1)\) | Certified regime \((d,c,g)=(3,2,4)\) |
| \((3,3,2,3,3,2,4,3,2,1)\) | Certified regime \((d,c,g)=(3,2,4)\) |
| \((3,4,2,3,3,2,4,2,2,1)\) | Certified regime \((d,c,g)=(3,2,4)\) |
| \((4,2,4,2,3,2,4,2,2,1)\) | Certified regime \((a,b,e)=(4,2,3)\) |

Every retained profile is excluded by a proved obstruction. The arithmetic verifier rejects an omitted profile and a forged elimination reason. As a positive control, the literal attainment profile \((2,4,4,2,3,4,3,2,2,1)\) has Euler characteristic \(3\), total \(32\), and survives these eliminations.

This proves the lower bound \(32\). The independently verified attainment example proves that the bound is sharp.

## Reproducibility and exposure

The finite proof uses `AUDITS_1_20261209_prefix_obstruction.py` and its exact certificate, and `AUDITS_1_20261209_category_profile_certificate.py` and its profile certificate. It does not rely on the experimental constraint solver. That earlier approach produced useful torsion controls but also timeouts and one resource termination; none of those inconclusive runs is treated as an exclusion.

The attainment proof and its ordinary-nerve certificate remain in the separate immutable attainment freeze. The precise exposure inventory is preserved with this proof. No submitted W18 lower-bound source, prior census, or existing checker was read.

## Reference for general topological background

Hatcher, A. (2002). *Algebraic topology*. Cambridge University Press. https://pi.math.cornell.edu/~hatcher/AT/AT.pdf
