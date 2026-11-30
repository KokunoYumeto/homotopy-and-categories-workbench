# Independent statement-only reconstruction: rectangular-band compression and the 22-arrow application

**Date:** 27 November 2026 (UTC).  
**Checker:** GPT-6 Astra Pro, the same model as the authoring process; reasoning-effort setting not exposed.  
**Human checking:** None.  
**Ledger status supplied by the parent:** Existing entries `E:FINMON_CP2:A:band-action-compression` and `E:FINMON_CP2:A:category-upper22`; this record makes no novelty claim.

## 1. Scope, exposure boundary, and conclusion

This is an independent reconstruction from the two statements supplied in the task message. Before completing this reconstruction I did **not** read an existing CP2 proof, certificate, paper, source-ledger proof, or another worker's reconstruction. I did not inspect any pre-existing mathematical file in this project. The only project material used was the task statement itself. The finite verification program below was written independently from the supplied transformation words.

The following input is **granted, not checked here**:

> **D2 input, supplied as Hexagon2611.01042v1, Proposition 5.3.** For the specified 23-element transformation-pair monoid \(L\), \(BL\simeq\mathbb{CP}^{2}\).

I did not read the proof of that input, independently reconstruct its homotopy computation, or authenticate its bibliographic/publication status. Consequently this record is not a second independent proof of the 23-element monoid result. It establishes the stated compression theorem and verifies every algebraic identification needed to transfer that granted input to the 22-arrow category.

**Outcome:** The general compression theorem is proved below. The concrete category has exactly 22 arrows, including identities, and its classifying space is homotopy equivalent to \(\mathbb{CP}^{2}\), conditional only on the explicitly granted D2 homotopy input. No unresolved mathematical gap was found in the compression or application. The proof uses an explicitly justified homological form of Quillen's Theorem A, followed by simple connectivity and homological Whitehead; it does not assume that acyclic comma categories are contractible.

## 2. Conventions and theorem

For a category \(\mathcal A\), \(B\mathcal A=|N\mathcal A|\). A monoid is regarded as a one-object category. Products use the categorical convention

\[
xy=x\circ y.
\]

Thus, for an arrow \(s:a\to b\) and \(m\in\operatorname{End}(a)\), the stated right action means

\[
s\circ m=s\cdot m,
\qquad
(s\cdot m)\cdot n=s\cdot(mn).
\]

Let \(M\) be a finite monoid with proper minimal ideal

\[
K=I\times J,
\qquad
(i,j)(i',j')=(i,j').
\]

The sets \(I,J\) are nonempty. Let \(S\) be a finite nonempty right \(M\)-set, and assume every \(k\in K\) acts on \(S\) as a constant function. Let \(\mathcal C=\mathcal C(M,S)\) have objects \(a,b\), hom-sets

\[
\mathcal C(a,a)=M,\quad
\mathcal C(b,b)=\{1_b\},\quad
\mathcal C(a,b)=S,\quad
\mathcal C(b,a)=\varnothing,
\]

and composition induced by multiplication and the right action.

The theorem asserts that the disjoint union

\[
M'=(M\setminus K)\amalg(I\times S)
\]

with the stated multiplication is a monoid and that

\[
B\mathcal C\simeq BM'.
\]

In particular,

\[
|M'|=|M|-|I||J|+|I||S|.
\]

The proof below actually only uses that \(K\) is a nonempty proper two-sided rectangular-band ideal. Finiteness is needed for the finite-size conclusion. This observation is part of checking the hypotheses, not a novelty claim.

## 3. Structural identities and the multiplication of \(M'\)

### 3.1. The left and right actions on the rectangular band

For each \(m\in M\), there are maps \(\lambda_m:I\to I\) and \(\rho_m:J\to J\) such that

\[
m(i,j)=(\lambda_m(i),j),
\qquad
(i,j)m=(i,\rho_m(j)).
\tag{3.1}
\]

Here is a direct verification. Since \(K\) is a two-sided ideal, all the products in (3.1) lie in \(K\). For any \(i',j'\),

\[
m(i,j')=m\big((i,j)(i',j')\big)
=\big(m(i,j)\big)(i',j').
\]

The right side has the first coordinate of \(m(i,j)\) and second coordinate \(j'\). Thus the first coordinate is independent of \(j\), and the second is the original column coordinate. This defines \(\lambda_m\). On the other side, write \((i,j)m=(u,v)\). For arbitrary \(i'\in I\) and \(j'\in J\), associativity gives

\[
(i',j)m=\big((i',j')(i,j)\big)m
=(i',j')\big((i,j)m\big)=(i',v).
\]

Taking \(i'=i\) shows \(u=i\), and varying \(i'\) shows that \(v\) depends only on \(j\). This defines \(\rho_m(j)=v\). Applying (3.1) successively to \(m(n(i,j))\) and to \(((i,j)m)n\) now gives

\[
\lambda_{mn}=\lambda_m\circ\lambda_n,
\qquad
\rho_{mn}=\rho_n\circ\rho_m,
\qquad
\lambda_1=\mathrm{id}_I,
\qquad
\rho_1=\mathrm{id}_J.
\tag{3.2}
\]

For \(k=(i,j)\in K\), \(\lambda_k\) is the constant map with value \(i\), and \(\rho_k\) is the constant map with value \(j\).

### 3.2. The constant-value map \(\tau\)

The value of the constant action of \((i,j)\) depends only on \(j\). To prove this, choose \(i,i'\in I\), \(j,j_0\in J\), and any \(s\in S\). Since

\[
(i,j_0)(i',j)=(i,j),
\]

the action law gives

\[
s\cdot(i,j)
=\big(s\cdot(i,j_0)\big)\cdot(i',j).
\]

The rightmost action is constant, so its value is the constant value of \((i',j)\), regardless of \(i\). Write the common value as \(\tau(j)\in S\). Thus

\[
s\cdot(i,j)=\tau(j)
\quad(s\in S).
\tag{3.3}
\]

Applying the action law to \((i,j)m=(i,\rho_m(j))\) yields the compatibility relation

\[
\tau(\rho_m(j))=\tau(j)\cdot m.
\tag{3.4}
\]

No injectivity or surjectivity of \(\tau:J\to S\) is assumed or needed.

### 3.3. Definition of the multiplication

Define a set map

\[
q:M\longrightarrow M'
\]

by retaining every \(m\notin K\) and setting

\[
q(i,j)=(i,\tau(j))
\quad((i,j)\in K).
\tag{3.5}
\]

The multiplication on \(M'\) is

\[
m*n=q(mn) \qquad (m,n\in M\setminus K),
\tag{3.6}
\]

\[
m*(i,s)=(\lambda_m(i),s),
\qquad
(i,s)*m=(i,s\cdot m),
\tag{3.7}
\]

and

\[
(i,s)*(i',s')=(i,s').
\tag{3.8}
\]

The use of a disjoint union makes these rules unambiguous.

Before proving associativity, one can directly verify the following equalities for the binary operation just defined:

\[
q(m)*q(n)=q(mn)\qquad(m,n\in M),
\tag{3.9}
\]

\[
q(m)*(i,s)=(\lambda_m(i),s),
\qquad
(i,s)*q(m)=(i,s\cdot m)
\qquad(m\in M).
\tag{3.10}
\]

For completeness, the cases in (3.9) involving \(K\) are as follows. If \(n=(i,j)\in K\) and \(m\notin K\), both sides equal \((\lambda_m(i),\tau(j))\). If \(m=(i,j)\in K\) and \(n\notin K\), the left side is \((i,\tau(j)\cdot n)\), and the right side is \((i,\tau(\rho_n(j)))\); these are equal by (3.4). If both factors are in \(K\), both sides equal \((i,\tau(j'))\). For (3.10) with \(m\in K\), the first equality uses that \(\lambda_m\) is constant at the row of \(m\); the second uses (3.3).

### 3.4. Complete associativity check

Every element of \(M'\) is either of the form \(q(m)\) or belongs to \(I\times S\). Consequently it is enough to check the eight possible patterns of these two kinds of factors; overlapping descriptions cause no problem because (3.9)–(3.10) hold for every \(m\in M\).

For three factors of the first kind, (3.9) and associativity in \(M\) give

\[
(q(m)*q(n))*q(p)
=q((mn)p)
=q(m(np))
=q(m)*(q(n)*q(p)).
\]

Put \(r=(i,s)\) and \(r'=(i',s')\). The three cases with exactly one factor in \(I\times S\) are

\[
(q(m)*q(n))*r
=(\lambda_{mn}(i),s)
=(\lambda_m(\lambda_n(i)),s)
=q(m)*(q(n)*r),
\]

\[
(q(m)*r)*q(n)
=(\lambda_m(i),s\cdot n)
=q(m)*(r*q(n)),
\]

and

\[
(r*q(m))*q(n)
=(i,(s\cdot m)\cdot n)
=(i,s\cdot(mn))
=r*(q(m)*q(n)).
\]

The three cases with exactly two factors in \(I\times S\) are

\[
(q(m)*r)*r'=(\lambda_m(i),s')=q(m)*(r*r'),
\]

\[
(r*q(m))*r'=(i,s')=r*(q(m)*r'),
\]

and

\[
(r*r')*q(m)=(i,s'\cdot m)=r*(r'*q(m)).
\]

Finally, three factors in \(I\times S\) associate by the rectangular-band rule (3.8). This proves associativity.

Because \(K\) is proper, \(1\notin K\). The old identity \(1\) acts as the identity on old elements by (3.9), and on \(I\times S\) by \(\lambda_1=\mathrm{id}\) and \(s\cdot1=s\). Thus \(M'\) is a monoid, and (3.9) says that \(q\) is a monoid homomorphism. Its subset \(I\times S\) is a nonempty rectangular-band two-sided ideal.

## 4. The category that compares \(\mathcal C\) and \(M'\)

Choose \(i_0\in I\), \(s_0\in S\), and let \(e'=(i_0,s_0)\in M'\). This is an idempotent. Consider the two-object full subcategory \(\mathcal E\) of the idempotent-splitting category of \(M'\), with objects \(1\) and \(e'\). Label these objects \(a\) and \(b\), respectively.

Explicitly, for idempotents \(p,q\), the hom-set from \(p\) to \(q\) is \(qM'p\), with composition given by multiplication in \(M'\) and identity \(p\) at \(p\). Therefore

\[
\mathcal E(a,a)=M',
\]

\[
\mathcal E(a,b)=e'M'
=\{(i_0,s):s\in S\}\cong S,
\]

\[
\mathcal E(b,a)=M'e'
=\{(i,s_0):i\in I\}\cong I,
\]

and

\[
\mathcal E(b,b)=e'M'e'=\{e'\}.
\tag{4.1}
\]

Under these identifications, the composite of \(s:a\to b\) followed by \(i:b\to a\) is the element \((i,s)\in M'\); the reverse composite is \(1_b\).

There is a functor

\[
F:\mathcal C\longrightarrow\mathcal E
\tag{4.2}
\]

which is the identity on the two named objects, sends \(m\in M\) to \(q(m)\), and sends \(s\in S\) to \((i_0,s)\in e'M'\). The functor law for a mixed composite follows from

\[
(i_0,s)*q(m)=(i_0,s\cdot m),
\]

and the other functor laws follow from (3.9) and identities.

### 4.1. Splitting the idempotent preserves the classifying space

The inclusion \(j:M'\to\mathcal E\) of the one-object subcategory at \(a\) induces a homotopy equivalence

\[
Bj:BM'\xrightarrow{\simeq}B\mathcal E.
\tag{4.3}
\]

Here is a direct application of Quillen's Theorem A, with its comma categories checked.

The version of Theorem A used is: if \(G:\mathcal A\to\mathcal B\) is a functor and \(B(G\downarrow b)\) is contractible for every \(b\in\mathcal B\), where an object of \(G\downarrow b\) is an arrow \(G(a)\to b\), then \(BG\) is a homotopy equivalence (Quillen, 1973).

For \(b=a\), the category \(j\downarrow a\) has objects \(x\in M'\); a morphism \(x\to y\) is an element \(r\in M'\) with \(x=yr\). The object \(1\) is terminal, since the unique morphism \(x\to1\) is labelled \(x\).

For the object \(b\) of \(\mathcal E\), the category \(j\downarrow b\) has the same description with object set \(e'M'\). There are functors

\[
j\downarrow b
\xrightarrow{\;\iota\;}
j\downarrow a
\xrightarrow{\;R\;}
j\downarrow b,
\]

where \(\iota\) includes \(e'M'\subset M'\), and \(R(x)=e'x\); both retain the morphism label \(r\). The relation \(x=yr\) implies \(e'x=(e'y)r\), so \(R\) is a functor. Since \(e'r=r\) for \(r\in e'M'\), \(R\iota=\mathrm{id}\). Thus \(B(j\downarrow b)\) is a retract of the contractible space \(B(j\downarrow a)\), hence is contractible: compose any contraction of the latter with the inclusion and retraction. Theorem A proves (4.3).

## 5. A homological form of Theorem A, with proof

The comparison functor \(F\) will be shown to induce an integral homology equivalence. It is essential here to distinguish integral acyclicity from contractibility.

**Lemma 5.1 (homological Theorem A).** Let \(G:\mathcal A\to\mathcal B\) be a functor between small categories. Suppose for every \(b\in\mathcal B\),

\[
H_0(B(G\downarrow b);\mathbb Z)\cong\mathbb Z,
\qquad
H_n(B(G\downarrow b);\mathbb Z)=0\quad(n>0),
\tag{5.1}
\]

with the \(H_0\) isomorphism given by augmentation. Then \(BG\) induces an isomorphism on integral homology in every degree.

**Proof.** Define a bisimplicial set \(X\) whose \((p,q)\)-simplices consist of a string

\[
a_0\longrightarrow\cdots\longrightarrow a_p
\quad\text{in }\mathcal A,
\]

an arrow \(u:G(a_p)\to b_0\), and a string

\[
b_0\longrightarrow\cdots\longrightarrow b_q
\quad\text{in }\mathcal B.
\]

The last face in the \(p\) direction composes \(u\) with the image under \(G\) of the last \(\mathcal A\)-arrow; the first face in the \(q\) direction composes the first \(\mathcal B\)-arrow with \(u\). All other faces and degeneracies are those of the indicated strings. Associativity verifies the bisimplicial identities.

There are augmentation maps

\[
\pi_{\mathcal A}:\|X\|\longrightarrow B\mathcal A,
\qquad
\pi_{\mathcal B}:\|X\|\longrightarrow B\mathcal B,
\]

obtained by forgetting the other string and the connecting arrow. For each fixed \(p\)-simplex \(a_0\to\cdots\to a_p\), its simplicial fiber in the \(q\) direction is exactly the nerve of \(G(a_p)\downarrow\mathcal B\). That category has the initial object \(\mathrm{id}_{G(a_p)}\), so it has homology \(\mathbb Z\) in degree zero and zero in positive degrees.

For each fixed \(q\)-simplex \(b_0\to\cdots\to b_q\), its simplicial fiber in the \(p\) direction is exactly the nerve of \(G\downarrow b_0\), which has the same homology by the hypothesis.

To make the homological conclusion precise, take the normalized free-abelian double complex of \(X\). Its total complex computes the integral homology of \(\|X\|\), by the bisimplicial Eilenberg–Zilber theorem, equivalently by the standard skeletal filtration of the twofold realization. Filtering first in the \(q\) direction gives a first-quadrant spectral sequence whose positive fiber-homology rows vanish; its degree-zero row is the normalized chain complex of \(N\mathcal A\). The identification is induced by augmentation and is compatible with every \(p\)-face because any functor between nonempty connected categories sends the distinguished generator of \(H_0\) to that generator. Therefore \(\pi_{\mathcal A}\) induces an isomorphism on homology. The other filtration, using (5.1), identifies the surviving degree-zero column with the normalized chain complex of \(N\mathcal B\), and shows that \(\pi_{\mathcal B}\) also induces an isomorphism on homology. Both spectral sequences converge: they are first-quadrant, and only finitely many bidegrees contribute to each fixed total degree.

Finally,

\[
BG\circ\pi_{\mathcal A}\simeq\pi_{\mathcal B}.
\tag{5.2}
\]

An explicit homotopy is available on each \(\Delta^p\times\Delta^q\) cell. The two strings and \(u\) determine the \((p+q+1)\)-simplex of \(N\mathcal B\)

\[
G(a_0)\to\cdots\to G(a_p)
\xrightarrow{u}b_0\to\cdots\to b_q.
\]

For barycentric coordinates \(t=(t_0,\ldots,t_p)\), \(v=(v_0,\ldots,v_q)\), and homotopy parameter \(r\in[0,1]\), use the barycentric coordinates

\[
((1-r)t_0,\ldots,(1-r)t_p,rv_0,\ldots,rv_q)
\]

in that simplex. The construction respects faces and degeneracies, including the two faces that compose with \(u\); hence it descends to the twofold realization. Its endpoints are the two maps in (5.2). Consequently

\[
(BG)_*\,(\pi_{\mathcal A})_*=(\pi_{\mathcal B})_*,
\]

and \((BG)_*\) is an isomorphism. \(\square\)

## 6. Complete homology calculation of the comma categories

### 6.1. The coefficient bar construction

For a presheaf of abelian groups \(P:\mathcal C^{\mathrm{op}}\to\mathbf{Ab}\), define the unnormalized coefficient bar chain group by

\[
\mathrm{Bar}_n(\mathcal C;P)
=\bigoplus_{c_0\xrightarrow{f_1}\cdots\xrightarrow{f_n}c_n}P(c_n).
\tag{6.1}
\]

The face \(d_0\) drops \(c_0\), an internal face composes adjacent arrows, and the last face drops \(c_n\) and applies \(P(f_n)\) to the coefficient. The differential is \(\sum_{r=0}^n(-1)^r d_r\). Identity arrows give the standard degeneracies. The usual degeneracy subcomplex is contractible, so normalized and unnormalized versions compute the same homology.

If \(T:\mathcal C^{\mathrm{op}}\to\mathbf{Set}\) is a set-valued presheaf and \(P=\mathbb Z[T]\), then (6.1) is exactly the simplicial chain complex of the category of elements of \(T\). Its objects are \((c,t)\), with \(t\in T(c)\), and its morphisms \((c,t)\to(c',t')\) are arrows \(f:c\to c'\) with \(T(f)(t')=t\). Indeed, a chain in that category is specified uniquely by its underlying chain in \(\mathcal C\) and its final element \(t_n\). This also verifies all face formulas in (6.1).

In particular, define the free abelian representable presheaf

\[
R_c=\mathbb Z[\mathcal C(-,c)].
\]

Its category of elements is \(\mathcal C\downarrow c\), with terminal object \(\mathrm{id}_c\). Hence

\[
H_n\mathrm{Bar}(\mathcal C;R_c)=0\quad(n>0),
\qquad
H_0\mathrm{Bar}(\mathcal C;R_c)=\mathbb Z.
\tag{6.2}
\]

Every basis arrow represents the positive generator of that \(H_0\).

Objectwise exact sequences of presheaves give degreewise exact sequences of the complexes (6.1), since the chain groups are direct sums of evaluations. We will use their long exact homology sequence. This provides the needed calculation without assuming a derived-colimit theorem.

### 6.2. The comma category over \(b\)

The set-valued presheaf \(\mathcal E(F(-),b)\) is exactly \(\mathcal C(-,b)\): its values at \(a,b\) are \(S\) and a singleton, with the given right action. Its category of elements is \(F\downarrow b\), which is therefore \(\mathcal C\downarrow b\). It has terminal object \((b,1_b)\) and is contractible.

### 6.3. The comma category over \(a\)

Let

\[
P=\mathbb Z[\mathcal E(F(-),a)].
\]

Then

\[
P(a)=\mathbb Z[M'],
\qquad
P(b)=\mathbb Z[I],
\]

and the category of elements before taking free abelian groups is \(F\downarrow a\).

Define a presheaf \(T\) by

\[
T(a)=\mathbb Z[K],
\qquad
T(b)=0,
\]

with the right \(M\)-action on \(K\) induced by multiplication. There is an objectwise exact sequence of presheaves

\[
0\longrightarrow T
\xrightarrow{\;\iota\;}
R_a\oplus\bigoplus_{i\in I}R_b
\xrightarrow{\;\psi\;}P
\longrightarrow0.
\tag{6.3}
\]

The maps are as follows. The \(R_a\) component of \(\psi\) is induced by \(F\). The \(i\)-th \(R_b\) component is induced by postcomposition with the arrow \(i:b\to a\) in \(\mathcal E\). Consequently, at \(a\),

\[
\psi_a([m],0)=[q(m)],
\qquad
\psi_a(0,[s]_i)=[(i,s)].
\tag{6.4}
\]

At \(b\), \(\psi_b:\bigoplus_i\mathbb Z\to\mathbb Z[I]\) takes the generator in the \(i\)-th copy to \([i]\), and is an isomorphism. The first map is zero at \(b\); at \(a\), it is

\[
\iota_a([(i,j)])=
([(i,j)],-[\tau(j)]_i).
\tag{6.5}
\]

The first component makes \(\iota_a\) injective. Its naturality under the right \(M\)-action is exactly (3.4); its naturality for arrows \(a\to b\) is automatic because \(T(b)=0\). The map \(\psi\) is natural by its definition through composition.

To check exactness at \(a\) explicitly, the old basis elements indexed by \(M\setminus K\) map to distinct basis elements in the corresponding disjoint summand of \(M'\). Each basis element \((i,s)\) of the other summand has a preimage in the \(i\)-th \(R_b\) summand. The only additional basis elements of the source are the \(k=(i,j)\in K\) in \(R_a(a)\), and their images agree with the \([\tau(j)]_i\) just described. Subtracting the independent vectors (6.5) eliminates these basis elements and leaves a free basis mapping bijectively to \(M'\). Thus those vectors are exactly the kernel, even when different \(j\) have equal \(\tau(j)\). Exactness at \(b\) was already checked.

### 6.4. Homology of \(T\)

The right multiplication action of \(M\) preserves every row \(K_i=\{i\}\times J\), so

\[
T=\bigoplus_{i\in I}T_i,
\quad
T_i(a)=\mathbb Z[K_i],
\quad T_i(b)=0.
\]

Fix \(j_0\in J\) and put \(e_i=(i,j_0)\). Left multiplication by \(e_i\) is an idempotent endomorphism of \(R_a\): at \(a\) it sends \([m]\) to \([e_i m]\), and it is compatible with right multiplication because \(e_i(mn)=(e_i m)n\). Its image is exactly \(T_i\). Indeed \(e_iM=K_i\), since all products lie in row \(i\) and \(e_i(i',j)=(i,j)\) realizes every column. Its restriction to \(T_i\) is the identity, because \(e_i(i,j)=(i,j)\).

It follows that \(\mathrm{Bar}(\mathcal C;T_i)\) is a chain-complex retract of \(\mathrm{Bar}(\mathcal C;R_a)\). By (6.2), its homology vanishes in positive degrees. The induced endomorphism on \(H_0\mathrm{Bar}(\mathcal C;R_a)=\mathbb Z\) is the identity, because it sends every basis arrow to another basis arrow. Hence

\[
H_n\mathrm{Bar}(\mathcal C;T)=0\quad(n>0),
\qquad
H_0\mathrm{Bar}(\mathcal C;T)\cong\mathbb Z[I].
\tag{6.6}
\]

Equivalently, each row presheaf is an idempotent summand of a representable; (6.3) is a length-one projective resolution. The explicit retract argument above is all that is needed.

### 6.5. Homology of \(F\downarrow a\)

Apply the bar construction to (6.3), and use (6.2) and (6.6). The long exact sequence shows that the homology of \(\mathrm{Bar}(\mathcal C;P)\) vanishes in degrees \(n\ge2\), and its remaining part is

\[
0\longrightarrow H_1\mathrm{Bar}(\mathcal C;P)
\longrightarrow\mathbb Z[I]
\xrightarrow{\;\alpha\;}
\mathbb Z\oplus\mathbb Z[I]
\longrightarrow H_0\mathrm{Bar}(\mathcal C;P)
\longrightarrow0.
\]

By (6.5),

\[
\alpha(e_i)=(1,-e_i).
\tag{6.7}
\]

This map is injective. Its cokernel is \(\mathbb Z\), explicitly through

\[
\beta:\mathbb Z\oplus\mathbb Z[I]\longrightarrow\mathbb Z,
\qquad
\beta(z,(z_i))=z+\sum_i z_i.
\]

The kernel of \(\beta\) consists exactly of the vectors \(\alpha(\sum_i t_i e_i)\): if \(z+\sum_i z_i=0\), take \(t_i=-z_i\). Thus

\[
H_n(B(F\downarrow a);\mathbb Z)=0\quad(n>0),
\qquad
H_0(B(F\downarrow a);\mathbb Z)=\mathbb Z.
\tag{6.8}
\]

The isomorphism on \(H_0\) is the augmentation, since every object basis element maps to \(1\) under \(\beta\). This proves the exact hypothesis of Lemma 5.1 for both objects of \(\mathcal E\). Therefore

\[
BF:B\mathcal C\longrightarrow B\mathcal E
\quad\text{is an integral homology equivalence.}
\tag{6.9}
\]

## 7. Simple connectivity and completion of the homotopy proof

The fundamental groupoid of a category's classifying space is obtained by formally inverting every arrow and imposing the category's composition relations. This follows directly from the nerve's 2-skeleton: its vertices are objects, edges are nonidentity arrows, and its triangular 2-cells express the relation for each composable pair. Higher-dimensional cells do not change the fundamental groupoid.

In the fundamental groupoid of \(B\mathcal C\), every \(k\in K\) represents the identity loop at \(a\), because \(k^2=k\) and the represented loop is invertible. For arbitrary \(m\in M\), choose any \(k\in K\). Since \(mk\in K\),

\[
[m][k]=[mk]=1,
\]

and \([k]=1\), so \([m]=1\). Thus every endomorphism loop at \(a\) is trivial.

For \(s\in S\) and any fixed \(k=(i,j)\in K\), the composition relation and (3.3) give

\[
[s][k]=[\tau(j)].
\]

Hence \([s]=[\tau(j)]\), independently of \(s\). All arrows from \(a\) to \(b\) therefore become the same invertible arrow in the fundamental groupoid. Since \(S\ne\varnothing\), the realization is connected, and after one such arrow is chosen as a tree edge all loops are trivial. Thus

\[
\pi_1(B\mathcal C)=0.
\tag{7.1}
\]

Likewise, \(BM'\) is simply connected. Its nonempty ideal \(I\times S\) consists of idempotents. For every \(m'\in M'\), choose \(e'\in I\times S\); both \(e'\) and \(m'e'\) are idempotent elements of that ideal. In the universal group of \(M'\),

\[
[m'][e']=[m'e']=1,
\qquad [e']=1,
\]

so \([m']=1\). By (4.3), \(B\mathcal E\) is also simply connected.

Classifying spaces are CW complexes. The homological Whitehead theorem says that an integral homology equivalence between connected simply connected CW complexes is a homotopy equivalence (Hatcher, 2002). To recall why the simple-connectivity hypothesis is decisive, replace the map by its mapping-cylinder inclusion. Its relative homology vanishes; the relative Hurewicz theorem, successively in every degree, forces its relative homotopy groups to vanish, and Whitehead's theorem then gives a homotopy equivalence. Without simple connectivity this implication would not follow from acyclicity alone.

Applying that theorem to (6.9) and then using (4.3) proves the desired zigzag of homotopy equivalences

\[
B\mathcal C(M,S)
\xrightarrow[\simeq]{BF}B\mathcal E
\xleftarrow[\simeq]{Bj}BM'.
\tag{7.2}
\]

This completes the general theorem.

## 8. The concrete transformation monoid

To avoid confusing the original transformation sets with the rectangular-band coordinates used in the theorem, write

\[
A=\{0,1,2\},\qquad B=\{0,1,2,3,4\}.
\]

The supplied monoid \(L\) has identity, all constant pairs

\[
x_{ij}=(\text{constant }i\text{ on }A,
\text{constant }j\text{ on }B),
\quad i\in A,\ j\in B,
\]

and the seven pairs

| Element | \(\sigma\) on \(A\) | \(\theta\) on \(B\) |
|---|---|---|
| \(a\) | 002 | 02200 |
| \(b\) | 002 | 41144 |
| \(c\) | 010 | 04034 |
| \(d\) | 202 | 03300 |
| \(e\) | 202 | 12211 |
| \(f\) | 202 | 40044 |
| \(g\) | 212 | 00334 |

The letter \(\theta\) here denotes the second transformation coordinate, to distinguish it from the constant-value map \(\tau\) of the general theorem. Multiplication in \(L\) is

\[
(\sigma,\theta)(\sigma',\theta')
=(\sigma\circ\sigma',\theta'\circ\theta).
\tag{8.1}
\]

For transformation pairs, (8.1) is associative by associativity of function composition, with identity \((\mathrm{id}_A,\mathrm{id}_B)\). The 23 listed pairs are distinct. Products involving constants satisfy

\[
m x_{ij}=x_{\sigma_m(i),j},
\qquad
x_{ij}m=x_{i,\theta_m(j)},
\tag{8.2}
\]

and in particular \(x_{ij}x_{i'j'}=x_{i,j'}\). Closure of the remaining 49 products is established by the following complete table; row times column uses multiplication in \(L\).

| \(\cdot_L\) | \(a\) | \(b\) | \(c\) | \(d\) | \(e\) | \(f\) | \(g\) |
|---|---|---|---|---|---|---|---|
| \(a\) | \(a\) | \(b\) | \(x_{00}\) | \(d\) | \(e\) | \(f\) | \(d\) |
| \(b\) | \(a\) | \(b\) | \(x_{04}\) | \(d\) | \(e\) | \(f\) | \(f\) |
| \(c\) | \(x_{00}\) | \(x_{04}\) | \(c\) | \(x_{00}\) | \(x_{01}\) | \(x_{04}\) | \(c\) |
| \(d\) | \(x_{20}\) | \(x_{24}\) | \(d\) | \(x_{20}\) | \(x_{21}\) | \(x_{24}\) | \(d\) |
| \(e\) | \(x_{22}\) | \(x_{21}\) | \(f\) | \(x_{23}\) | \(x_{22}\) | \(x_{20}\) | \(d\) |
| \(f\) | \(x_{20}\) | \(x_{24}\) | \(f\) | \(x_{20}\) | \(x_{21}\) | \(x_{24}\) | \(f\) |
| \(g\) | \(x_{20}\) | \(x_{24}\) | \(g\) | \(x_{20}\) | \(x_{21}\) | \(x_{24}\) | \(g\) |

Each entry is obtained by the specified compositions of the two words; the independent program verifies every table entry as well as all other products.

## 9. The 18-element monoid and its rectangular-band ideal

Let \(M\) be the supplied subset of \(L^{\mathrm{op}}\):

\[
M=\{1,a,b,c,d,e,f,g\}
\amalg\{x_{ij}:i\in\{0,2\},\ j\in B\}.
\tag{9.1}
\]

It has \(8+2\cdot5=18\) elements. Denote multiplication in \(L^{\mathrm{op}}\) by \(\star\). Thus \(m\star n=n\cdot_Lm\), and (8.2) becomes

\[
m\star x_{ij}=x_{i,\theta_m(j)},
\qquad
x_{ij}\star m=x_{\sigma_m(i),j}.
\tag{9.2}
\]

Each of the eight nonconstant elements in (9.1) preserves \(\{0,2\}\) under its \(\sigma\) transformation: for \(a,b\) the restriction fixes both values; for \(c\) it is constant at \(0\); for \(d,e,f,g\) it is constant at \(2\); the identity preserves the set. The constant elements of \(M\) also preserve it. Consequently (9.2) shows closure whenever one factor is constant. The displayed 49-entry table shows that old-old products stay in the listed seven elements or are constants whose first coordinate is \(0\) or \(2\). Its transpose gives those products in \(L^{\mathrm{op}}\). This proves that \(M\) is a submonoid.

Set

\[
K=\{x_{ij}:i\in\{0,2\},\ j\in B\}.
\]

Equation (9.2) proves that \(K\) is a two-sided ideal. Under the coordinate change

\[
I_{\mathrm{rect}}=B,
\qquad
J_{\mathrm{rect}}=\{0,2\},
\qquad
y_{j,i}=x_{ij},
\tag{9.3}
\]

its multiplication is

\[
y_{j,i}\star y_{j',i'}
=x_{ij}\star x_{i'j'}
=x_{i',j}
=y_{j,i'}.
\tag{9.4}
\]

Thus \(K\) is a \(5\times2\) rectangular band in \(M\). Reversing these coordinates is necessary: in the opposite monoid the five-element set indexes rows, and the two-element set indexes columns.

It is the minimal ideal. In fact, any nonempty two-sided ideal \(H\) of \(M\) intersects \(K\), because for \(h\in H\) and \(k\in K\), \(h\star k\in H\cap K\). Once \(y_{j,i}\in H\cap K\), for every desired \(y_{u,v}\in K\) and arbitrary suitable auxiliary coordinates,

\[
y_{u,i_0}\star y_{j,i}\star y_{j_0,v}=y_{u,v}.
\]

Hence \(K\subseteq H\). Since \(1\notin K\), it is proper. It has ten elements.

## 10. The right action and exact identification of the compression

Use \(S=A=\{0,1,2\}\), with

\[
s\cdot m=\sigma_m(s).
\tag{10.1}
\]

In the opposite monoid,

\[
\sigma_{m\star n}=\sigma_n\circ\sigma_m.
\]

Therefore

\[
(s\cdot m)\cdot n
=\sigma_n(\sigma_m(s))
=s\cdot(m\star n),
\]

and the identity acts identically. This verifies that (10.1) is a right action. Every \(x_{ij}\in K\) acts constantly at \(i\).

Relative to (9.3), the structure maps in the compression theorem are exactly

\[
\lambda_m=\theta_m:B\to B,
\qquad
\rho_m=\sigma_m|_{\{0,2\}},
\qquad
\tau:\{0,2\}\hookrightarrow\{0,1,2\},\quad\tau(i)=i.
\tag{10.2}
\]

The first two statements follow directly from (9.2); the last follows from the constant action. In particular, \(\tau\) is not surjective in this application. The general proof above explicitly allows this.

The compressed monoid has underlying set

\[
M'=\{1,a,b,c,d,e,f,g\}
\amalg(B\times A).
\tag{10.3}
\]

Define

\[
\Phi:M'\longrightarrow L^{\mathrm{op}},
\qquad
\Phi(m)=m\quad(m\in\{1,a,\ldots,g\}),
\qquad
\Phi(j,s)=x_{s,j}.
\tag{10.4}
\]

This is a bijection: its new summand supplies all fifteen distinct constant pairs of \(L^{\mathrm{op}}\), including the five constants with first coordinate \(1\) omitted from \(M\).

Here is the complete product verification of the isomorphism. For two old elements, if their product in \(M\) is old, the product is retained. If their product is \(x_{ij}=y_{j,i}\in K\), compression replaces it by \((j,\tau(i))=(j,i)\), which \(\Phi\) sends back to \(x_{ij}\). Thus \(\Phi\) preserves old-old products. For an old \(m\) and a new \((j,s)\), the compression rules and (10.2) give

\[
\Phi\big(m*(j,s)\big)
=\Phi(\theta_m(j),s)
=x_{s,\theta_m(j)}
=m\star x_{s,j},
\]

and

\[
\Phi\big((j,s)*m\big)
=\Phi(j,\sigma_m(s))
=x_{\sigma_m(s),j}
=x_{s,j}\star m.
\]

Finally,

\[
\Phi\big((j,s)*(j',s')\big)
=\Phi(j,s')
=x_{s',j}
=x_{s,j}\star x_{s',j'}.
\]

The identity is retained. Therefore

\[
M'\cong L^{\mathrm{op}}.
\tag{10.5}
\]

The numerical compression formula agrees:

\[
|M'|=18-(5)(2)+(5)(3)=23.
\]

## 11. The 22-arrow conclusion and the exact external dependency

The category \(\mathcal C(M,A)\) has

\[
|\operatorname{Mor}\mathcal C(M,A)|
=|M|+|A|+|\{1_b\}|
=18+3+1=22.
\tag{11.1}
\]

Both identity arrows are included in this count; \(1_a\) is already among the 18 elements of \(M\). There are no arrows \(b\to a\).

The proved compression theorem and (10.5) give

\[
B\mathcal C(M,A)\simeq BM'\cong B(L^{\mathrm{op}}).
\]

For any category, its classifying space and that of its opposite are canonically homeomorphic by reversing each string and reversing the barycentric coordinates of its simplex. This is well defined because the \(r\)-th face of a reversed string corresponds to the \((n-r)\)-th original face, and the same reversal respects the degeneracy identifications. Applying this to \(L\), and only then using the granted D2 assertion, gives

\[
B\mathcal C(M,A)
\simeq B(L^{\mathrm{op}})
\cong BL
\underset{\text{granted D2 input}}{\simeq}\mathbb{CP}^{2}.
\tag{11.2}
\]

Thus all algebraic identifications and the transfer from the stated 23-element monoid to the stated 22-arrow category have been independently reconstructed. The last homotopy equivalence in (11.2), and only that input-specific homotopy calculation, is outside this check's scope.

## 12. Reproducible independent finite verification

The independently written program is:

`checks/research/cp2_blind/verify_cp2_compression.py`

It uses only Python's standard library. Run it from the project root with:

```sh
python checks/research/cp2_blind/verify_cp2_compression.py
```

It writes its result to:

`checks/research/cp2_blind/finite_algebra_result.json`

The run performed during this reconstruction completed successfully. Its checks include:

| Check | Result |
|---|---:|
| Distinct listed elements of \(L\) | 23 |
| Closure products in \(L\) | all 529 passed |
| Associativity triples in \(L\) | all 12,167 passed |
| Elements of the submonoid \(M\) | 18 |
| Two-sided minimal-ideal elements | 10 |
| Right-action values | 3 |
| Arrow count, including identities | 22 |
| Elements in the compressed monoid | 23 |
| Product comparisons under \(\Phi:M'\to L^{\mathrm{op}}\) | all 529 passed |
| Associativity triples in the compressed monoid | all 12,167 passed |

The program also checks closure of \(M\), both ideal inclusions, every rectangular-band product, generation of \(K\) as a two-sided ideal by each of its elements, every right-action equation, every constant-action equation, preservation of \(\{0,2\}\), and every \(\lambda\)/\(\rho\) identity in the application. The general homotopy proof does not rely on numerical homology computations or an inferred pattern from these finite tests.

## 13. Exposure and verification record

1. **Input read:** The parent task containing the general theorem, the transformation words, the two supplied existing-ledger identifiers, and the granted D2 statement.
2. **Existing project mathematics read:** None before or during this reconstruction.
3. **Other worker reconstructions read:** None. The parent received progress summaries from me; the parent supplied no mathematical proof content in return.
4. **External proof/source retrieval:** None. Standard facts about nerves, simplicial chain complexes, Quillen's Theorem A, Eilenberg–Zilber, relative Hurewicz, and Whitehead were used from model knowledge; the less-standard homological comparison lemma was stated and proved in Section 5.
5. **Own computations read:** Only the output of the independently written finite-algebra script recorded above.
6. **D2 scope boundary:** The asserted \(BL\simeq\mathbb{CP}^{2}\) was accepted as given and was not independently proved, source-authenticated, or literature-checked here.
7. **Human review:** None.
8. **Novelty:** None claimed; the parent supplied that the two results already occur in the ledger.
9. **Remaining mathematical gap in the scoped reconstruction:** None identified. The stated D2 homotopy assertion remains an explicit external assumption.

This file records the completed standalone attempt before any consultation of the author's proof or certificate. No such consultation was needed for the result recorded here.

## References

Eilenberg, S., & Zilber, J. A. (1953). On products of complexes. *American Journal of Mathematics, 75*(1), 200–204.

Hatcher, A. (2002). *Algebraic topology*. Cambridge University Press.

Quillen, D. (1973). Higher algebraic K-theory: I. In H. Bass (Ed.), *Algebraic K-theory I: Higher K-theories* (Lecture Notes in Mathematics, Vol. 341, pp. 85–147). Springer.

**Granted application input, metadata as supplied and not authenticated in this check:** D2, Hexagon2611.01042v1, Proposition 5.3, asserting \(BL\simeq\mathbb{CP}^{2}\) for the specified transformation-pair monoid.
