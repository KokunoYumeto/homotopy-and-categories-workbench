# Independent monoid attainment proof

Worker identity: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

## Scope and exposure

This derivation uses the anonymous literal multiplication table supplied by the parent, together with ordinary definitions and general homological algebra. No submitted proof, resolution, cocycle, lower-bound certificate, prior census, or checker was read. The earlier exposure inventory remains applicable. The present result proves attainment at order \(23\), and proves that the two supplied tables give different ordinary monoid-isomorphism classes exchanged by opposition. It does not prove the order lower bound or exhaustiveness of the two classes.

## Integral projective resolution

Use the numeric labels of the literal table and write \(R=\mathbb ZM\). For an idempotent \(e\), the left module \(P(e)=\mathbb Z[Me]\) is projective: right multiplication by \(e\) is an idempotent left-module endomorphism of the free module \(R\), with image \(P(e)\).

The independently generated resolution is

\[
0\longrightarrow P(1)^{\oplus4}
\longrightarrow P(16)^{\oplus2}\oplus P(18)
\longrightarrow P(1)\oplus P(0)
\longrightarrow P(18)
\longrightarrow P(1)
\longrightarrow\mathbb Z\longrightarrow0.
\]

Here the table label \(0\) is the monoid identity. The ranks of the displayed projective modules, starting in degree \(0\), are \((3,13,26,27,12)\). The successive kernel ranks are \((2,11,15,12,0)\).

All differential matrices are given in `AUDITS_1_20261209_monoid_resolution_result.json`, with each projective summand based by its left ideal in increasing numeric order. The generating program constructs each map by selecting vectors fixed by the summand's idempotent and extending by left multiplication. Consequently its module-linearity condition is explicit and checked against every element of \(M\).

Exactness is certified integrally. At a given stage, let \(Q\) be the cover map in the previously constructed kernel coordinates. The certificate supplies an integral section \(S\), a kernel basis matrix \(K\), and a kernel-coordinate projection \(T\), satisfying

\[
QS=I,\qquad QK=0,\qquad TK=I,\qquad SQ+KT=I.
\]

Thus \(Q\) is surjective over \(\mathbb Z\), and \(\ker Q\) is exactly the image of \(K\), including its full integral lattice. The next differential factors through that kernel basis. The terminal kernel has rank \(0\). This proves exactness in all degrees; it is not a truncation justified by agreement in a few homology degrees. A second certificate-verification routine checks the saved matrices directly, without rerunning the greedy cover construction.

## Homology

Tensoring the resolution on the left with the trivial right module \(\mathbb Z\) replaces every projective summand by one copy of \(\mathbb Z\). For a map into a direct sum, its component after tensoring is the sum of coefficients in that summand. The resulting complex has ranks \((1,1,2,3,4)\), with differentials

\[
d_1=(0),\qquad
d_2=\begin{pmatrix}1&-1\end{pmatrix},\qquad
d_3=0,
\]

\[
d_4=\begin{pmatrix}
0&-1&-1&0\\
0&-1&0&1\\
1&1&1&0
\end{pmatrix}.
\]

Integral unit cancellations give homology \(\mathbb Z\) in degrees \(0,2,4\) and zero in every other degree. In particular,

\[
z_4=(0,1,-1,1)^T
\]

generates the fourth homology, and the cochain

\[
\alpha_2=(0,1)
\]

generates the second cohomology.

## Cup square and the Ext interpretation

The program lifts the module cochain \(\alpha:P_2\to\mathbb Z\) to maps

\[
F_n:P_{n+2}\longrightarrow P_n\qquad(n=0,1,2),
\]

satisfying

\[
\varepsilon F_0=\alpha,\qquad d_nF_n=F_{n-1}d_{n+2}.
\]

Each lift is obtained by applying the saved integral section to a cycle, then applying the source idempotent to enforce its fixed-point condition. This produces an integral module map. The certificate checks every chain-map identity and every module-linearity identity directly.

The composite \(\alpha F_2:P_4\to\mathbb Z\) represents the square in \(\operatorname{Ext}_R^*(\mathbb Z,\mathbb Z)\). For completeness, this is the ordinary nerve cup product. On the usual left bar resolution, an ordinary degree-two cocycle \(u\) has a lift given by

\[
[m_1|\cdots|m_{n+2}]
\longmapsto
u(m_{n+1},m_{n+2})[m_1|\cdots|m_n].
\]

The cocycle equation makes this a degree-two chain map, and composing with \(u\) gives

\[
u(m_1,m_2)u(m_3,m_4),
\]

the Alexander–Whitney cup-square formula. Comparison maps between projective resolutions preserve the Ext class; two lifts of the same cocycle are chain homotopic by projectivity and exactness. Hence the independently constructed lift on the smaller resolution computes the same square.

The saved lift gives the degree-four cochain values

\[
(0,1,0,-2).
\]

Evaluation on \(z_4\) gives \(-1\). Thus the square is primitive, with the sign depending on the chosen fourth-homology orientation.

## Simple connectivity

The fundamental group of the ordinary monoid nerve is its universal group: its edges give generators for monoid elements and its triangles give the multiplication relations. Every idempotent therefore becomes the identity in this group. The table has \(20\) idempotents, including its identity, and the remaining labels are \(19,20,21\).

The program then repeatedly uses a relation \(ab=c\) in which two of the three group images are already the identity, proving that the third is the identity too. Its complete elimination record is included in the certificate and eliminates the remaining three labels. This proves \(\pi_1(BM)=1\).

## Identification of the homotopy type

The following argument applies to both independently verified attainment examples. Let \(X\) be a simply connected CW complex with integral homology \(\mathbb Z\) in degrees \(0,2,4\) only, and let the square of a second-cohomology generator generate \(H^4(X;\mathbb Z)\).

Choose a map \(S^2\to X\) inducing an isomorphism on second homology, and replace it by a cofibration using its mapping cylinder. The pair has vanishing relative homotopy through degree \(2\), by Hurewicz and the homotopy exact sequence. Relative Hurewicz and the vanishing relative third homology give vanishing relative third homotopy. Relative Hurewicz in degree \(4\) then identifies relative fourth homotopy with relative fourth homology, which is \(\mathbb Z\).

A generator supplies a relative fourth cell and a map

\[
S^2\cup_f e^4\longrightarrow X
\]

inducing an integral homology isomorphism. Both spaces are simply connected, so the homology form of Whitehead's theorem makes it a homotopy equivalence. The square calculation says that the Hopf invariant of \(f\in\pi_3(S^2)\cong\mathbb Z\) is \(\pm1\). Accordingly \(f\) is a signed Hopf map, and the source is homotopy equivalent to \(\mathbb{CP}^2\). The same argument works although an ordinary monoid nerve initially has infinitely many nondegenerate simplices.

The general topological ingredients are standard in Hatcher (2002), Chapters 3 and 4, especially the cup product, Hurewicz and Whitehead theorems, and the Hopf invariant.

## Opposition and distinctness of the literal candidates

The second table is checked entry by entry to be the transpose of the first. Reversing simplex coordinates gives a homeomorphism between the realizations of a category nerve and its opposite, so both literal tables attain the same homotopy type.

The first table has a minimal ideal of size \(15\), with \(5\) distinct minimal left ideals and \(3\) distinct minimal right ideals. The transpose exchanges these counts. An ordinary monoid isomorphism preserves each count separately, so the two monoids are not isomorphic. This proves existence of two opposite ordinary isomorphism classes at order \(23\), not uniqueness among all monoids of that order.

## Adverse controls

The independent verifier rejects a changed multiplication entry, a changed differential entry, a changed integral section, a changed cup lift, a premature cutoff of the resolution, and a nontrivial cyclic group supplied to the trivial-group-completion routine. The exact rejection messages are saved with the certificate. These controls test associativity, exactness, integral surjectivity, cup compatibility, termination, and the connectivity obstruction separately.

## Reference

Hatcher, A. (2002). *Algebraic topology*. Cambridge University Press. https://pi.math.cornell.edu/~hatcher/AT/AT.pdf
