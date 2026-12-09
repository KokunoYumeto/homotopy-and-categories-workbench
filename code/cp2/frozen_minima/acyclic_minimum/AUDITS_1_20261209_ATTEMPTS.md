# Independent attempts and reductions

Worker identity: GPT-6 Astra (OpenAI), ChatGPT Pro mode, run AUDITS_1_20261209, worker w18_protected_minima.

## Attempt A1: cardinalities, Euler characteristic, and the top cup product

Started independently from the category definition on 2026-12-09. An acyclic category with exactly five objects has no nondegenerate simplices above dimension \(4\). If its fourth integral homology is nonzero, a nondegenerate \(4\)-simplex exists. Its five objects are distinct and linearly ordered by reachability. Therefore the objects can be labeled \(0,1,2,3,4\), and every forward hom-set is nonempty.

Write \(a=m_{01}, b=m_{12}, c=m_{23}, d=m_{34}, e=m_{02}, f=m_{13}, g=m_{24}, h=m_{03}, i=m_{14}, j=m_{04}\), where \(m_{uv}=|\operatorname{Hom}(u,v)|\). Let \(S=a+b+c+d+e+f+g+h+i+j\). Counting chains gives

\[
\chi=5-S+ab+af+ai+ec+eg+hd+bc+bg+fd+cd-abc-abg-afd-ecd-bcd+abcd.
\]

Thus \(\chi=3\) imposes an exact necessary equation depending only on the ten hom-set cardinalities. The top cup square of a degree-two cocycle on a simplex \((u_{01},u_{12},u_{23},u_{34})\) is the product of its values on the front and back triangles. The goal is to combine this with the boundary equations and small cardinalities. No lower bound has yet been proved by this attempt.

## Attempt A2: restriction of the cup-square class

The realization of an acyclic-category nerve is a regular ordered simplicial cell complex: the vertices of each nondegenerate simplex are distinct, and the face on a given subset of its vertices is unique. One may reorder the global vertices and use the Alexander–Whitney diagonal in the new order. The resulting diagonals induce the same cohomology product. This follows by the usual simplexwise chain homotopy between diagonal approximations, compatible on faces.

Let \(\alpha\in H^2(BC;\mathbb Q)\) have \(\alpha^2\ne0\). For any three-object subset \(T\), place those three vertices first in the new order. If \(\alpha\) restricted to \(BC|_T\) were zero, subtract an extended coboundary to make a representative vanish on all triangles on \(T\). Its square would then vanish on every \(4\)-simplex. Therefore \(\alpha|_{BC|_T}\ne0\) for all ten triples.

For three ordered objects, with adjacent hom-sets \(A,B\), the second boundary has endpoint components given by the two augmentations. Thus its kernel lies in \(I(A)\otimes I(B)\), where \(I\) denotes the augmentation kernel. If either hom-set has size \(1\), its second homology is zero. Applying this observation to all triples proves \(m_{uv}\ge2\) for all forward pairs except possibly \((u,v)=(0,4)\). Consequently the total number of morphisms is at least \(24\). This is a genuine but weaker independent lower bound; it does not prove the target \(32\).

## Attempt A3: exact attainment calculation

Anonymous literal candidate data were read from the parent-provided JSON file, without any resolution, cocycle, checker, or proof. An independently written ordinary-nerve program checked the entire category law, generated the integer chain complex, and cancelled only entries equal to \(\pm1\), preserving integral basis transformations. The original boundary matrices were used to check the resulting cycle and cocycle representatives.

The candidate has nondegenerate simplex counts \((5,27,89,128,64)\). After \(155\) elementary contractible-pair cancellations, the remaining chain groups have ranks \((1,0,1,0,1)\), with zero differential. The integral degree-two generator has square evaluating to \(1\) on the integral fourth-homology generator. A separate Tietze elimination of the nerve's edge–triangle group presentation removes every generator. Thus the realization is simply connected and has the integral homology and primitive cup square of \(\mathbb{CP}^2\).

To identify the homotopy type, choose \(S^2\to BC\) representing an integral second-homology generator. The pair is \(3\)-connected by relative Hurewicz, so a generator of relative fourth homology is represented by a relative fourth cell. This gives a map \(S^2\cup_f e^4\to BC\) inducing an integral homology isomorphism, hence a homotopy equivalence. The attaching map \(f\in\pi_3(S^2)\cong\mathbb Z\) has Hopf invariant \(\pm1\), by the computed square, so the source is homotopy equivalent to \(\mathbb{CP}^2\). This establishes attainment at \(32\) morphisms, independently of any lower-bound assertion.

The program rejects three must-fail controls: changing one genuine composite, deleting a composition-domain entry, and supplying a residual differential equal to multiplication by \(2\). No finite search over categories has been performed or claimed by this calculation.

## Attempt M1: minimal-ideal analysis of literal candidates

Direct computation from the first multiplication table gives a \(15\)-element minimal ideal, a rectangular band with \(3\) right classes and \(5\) left classes. Outside it and the identity there are two regular two-element principal-ideal classes and three singleton nonregular classes. The opposite table exchanges the two directions. A faithful action on the minimal ideal cannot be assumed for arbitrary monoids: Sweeney's human Example \(8.5\) supplies a nonfaithful extension whose homology continues indefinitely. This rules out the unproved shortcut of quotienting every monoid by equality of its two actions on the minimal ideal.

No monoid lower bound beyond the familiar thin-minimal-ideal obstruction has yet been established in this attempt.

## Attempt A4: cardinality-profile enumeration and unfinished structural ideas

An independent enumeration considered all ten hom-set cardinalities with the necessary lower bounds proved in Attempt A2 and with at most \(31\) total morphisms. Thus the base profile is \((2,2,2,2,2,2,2,2,2,1)\), in the order of Attempt A1, and its total excess ranges from \(0\) through \(7\). Every weak composition of each excess into ten entries was enumerated. The Euler-characteristic equation leaves \(1460\) profiles: \(6\) with total \(25\), \(48\) with total \(27\), \(34\) with total \(28\), \(237\) with total \(29\), \(198\) with total \(30\), and \(937\) with total \(31\). This enumerates cardinalities only; it is not an exhaustive category search and proves neither the target bound nor its failure.

The following approaches remain unfinished and are not asserted as theorems:

- Trying to strengthen the restriction lemma into lower bounds of \(3\) for \(m_{02}\) and \(m_{24}\), and \(4\) for the central hom-set. A possible determinant expression in a centered cup-product formula was considered, but no such formula has been derived. The literal candidate's cocycle on the central triple has a reduced matrix of rank \(2\); this observation cannot be generalized without proof.
- Trying to use natural transformations arising from pre- and post-composition to control restrictions of the degree-two class. Replacing an initial object by an earlier object along a fixed arrow yields a functor homotopic to the inclusion into the full category. The dual terminal-object replacement also does so. This gives compatibility constraints, but no complete size argument has been obtained.
- Considering a constraint-solver enumeration of composition tables, cocycles, and top cycles. The solver dependency was installed in the temporary area, but no model encoding or solver run has yet been created. A search using only a nonzero mod-two square would require additional care because it could accept homotopy types with torsion; it would not by itself establish the projective-plane minimum.

## Priority checkpoint

At the parent's request, work is paused after preserving the current protected state, pending completion of a higher-priority item. This is not a successful independent re-proof of either target lower bound, a final failure verdict, or consent to read submitted proof material. No time-based stopping rule has been imposed.

## Resumption and Attempt M2: complete independent monoid attainment

The parent authorized resumption after the higher-priority item became ready. No intervening mathematical source or proof exposure occurred.

Starting from the literal monoid table, a new program constructed projective covers by sums of modules \(\mathbb Z[Me]\), for idempotents \(e\). Every cover is checked as a full integral lattice surjection, with explicit kernel basis, section, and projection. The process terminates in degree \(4\), giving projective ranks \((3,13,26,27,12)\) and kernel ranks \((2,11,15,12,0)\). Tensoring gives homology \(\mathbb Z\) in degrees \(0,2,4\) only.

An independently constructed lift of the degree-two cocycle computes the Yoneda square as \(-1\) on the fourth-homology generator. The ordinary bar formula identifies this with the usual cup product. A direct group-completion elimination proves simple connectivity. The full topological argument, exact matrices, and six rejected adverse controls are saved. This completes an independent attainment proof for the \(23\)-element monoid.

The second literal table is exactly the transpose of the first. The first has \(5\) minimal left ideals and \(3\) minimal right ideals, whereas the second reverses those counts. Hence these are two distinct ordinary isomorphism classes, exchanged by opposition. No exhaustion of equality cases or order lower bound has been proved.

## Attempt A5: experimental necessary-condition constraint search

A fresh solver encoding was derived from the category associativity equations, ordinary cocycle equations, top-cycle equations, and the Alexander–Whitney square. It also imposes vanishing first homology over \(\mathbb F_2\), using exact binary elimination of the triangle-relation matrix after contraction of a spanning tree. The literal \(32\)-morphism candidate is a positive control and satisfies the encoding.

The encoding produced three exploratory \(25\)-morphism categories. Each has an odd mod-two square and vanishing first mod-two homology. Independent ordinary-nerve verification confirms the cocycle and cycle equations. Exact Smith normal forms show \(H_3\) contains a summand \(\mathbb Z/2\) in all three. For two examples, the rational Betti numbers are \((1,0,1,0,1)\); the third has rational Betti numbers \((1,0,2,0,0)\). Thus rational homology plus a mod-two square does not suffice to identify a projective-plane model. These examples are retained as adverse controls, not as refutations of the requested lower bound.

The search remains exploratory. No complete profile census, solver-unsatisfiability certificate, or claimed proof of the \(32\) lower bound exists at this checkpoint. The next intended refinement is to enforce the required fourth homology dimension over \(\mathbb F_2\), thereby detecting the observed integral obstruction through universal coefficients.

## Attempt A6: completed exterior-square lower bound

The stronger proof has now been completed independently. The augmentation extension of the initial representable functor factors the square of any degree-two class through \(\Lambda^2A\). The ordinary category bar resolution shows that its front factor must remain nonzero on the first three-object subcategory. This forces \(m_{02}\ge3\), and opposition forces \(m_{24}\ge3\).

Explicit local matrices were derived for this canonical exterior-square class. A complete exact enumeration of six small regimes checks \(12452\) composition functions, grouped into \(152\) relabeling orbits. Each orbit is excluded by either a nonzero full-rank minor proving ordinary second homology zero, or a saved rational primitive proving the canonical exterior square exact. The first four regimes imply \(a+b+e\ge9\) and \(c+d+g\ge9\).

Complete weak-composition arithmetic through total \(31\) checks \(3003\) cardinality profiles and leaves exactly \(16\). The two further certified regimes and elementary graph/naturality arguments exclude all sixteen. The final two profiles are excluded because a connected three-vertex composition graph and a two-element central hom-set force a composition column to be constant, contradicting naturality of the nonzero restriction.

The full argument is in `AUDITS_1_20261209_ACYCLIC_MINIMUM_PROOF.md`. Both finite verifiers have explicit rejected omission/forgery controls and positive controls at the attained size. This proves the requested lower bound \(32\), and the earlier independently verified example proves attainment. The proof does not depend on the exploratory constraint solver, whose remaining timeouts and resource termination were inconclusive.

## Attempt M3: ongoing lower-bound gate

The newly derived rational cup-length argument forces at least \(3\) minimal right ideals and \(3\) minimal left ideals. At order at most \(22\), it reduces the minimal Rees ideal to eight parameter triples up to opposition, listed in the structural-reductions file. It does not classify their possible extensions.

As a separate local experiment, all single-element deletions of the literal \(23\)-element example that remain submonoids were checked. The removable original labels are \(16,17,18,20,22\); each resulting \(22\)-element monoid has a terminating integral resolution and only one nonzero reduced integral homology group, in degree \(2\). This is a check on submonoids of the one supplied example, not a universal lower bound. A fresh partial resolution of Sweeney's small nonfaithful example also gave square zero in degree \(4\), illustrating rather than proving the cup-length restriction.

The monoid minimum and exhaustive equality classification remain open in this worker's independent attempt.
