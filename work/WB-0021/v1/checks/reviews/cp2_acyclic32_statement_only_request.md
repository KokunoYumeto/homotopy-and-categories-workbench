# Statement-only request: the literal acyclic model

27 November 2026, 13:34 UTC. This is the complete theorem and object definition only. No author homology, cochain, cycle, contraction, or simple-connectivity argument is given. The worker must remain unexposed to the paper, certificates and author proof until sealing its reconstruction. Standard algebraic topology may be used with precise cited scope; prove the recognition step or identify its granted standard inputs. No search-minimality assertion is requested.

## Theorem to reconstruct

The category defined below is associative and has classifying space homotopy equivalent to the complex projective plane. It has five objects and32 arrows. Five is the least possible number of objects among acyclic models of that homotopy type. There is no claim that32 is the least arrow count.

## Literal definition

The five objects are $0,1,2,3,4$ and their identity arrows have the same labels.
There are no other endomorphisms and no arrows from a larger object to a smaller one.
The nonidentity hom-sets are
\[
\begin{array}{c|ccccc}
(i,j)&01&02&03&04&12\\\hline
\C(i,j)&5,6&7,8,9&10,11&12&13,14,15,16\\[2pt]\hline
(i,j)&13&14&23&24&34\\\hline
\C(i,j)&17,18,19,20&21,22&23,24,25,26&27,28,29&30,31
\end{array}
\]
To avoid confusing the order of arrows with the order of multiplication in a monoid, the matrices below give $b\circ a$ with $a$ indexing rows and $b$ indexing columns, both in increasing order in their indicated hom-set.
Write $P_{ijk}$ for this matrix on $\C(i,j)\times\C(j,k)$.
Every composition with endpoints $0,4$ is the sole arrow $12$.
The remaining matrices are
\begin{align*}
P_{012}&=\begin{pmatrix}7&7&8&8\\8&9&7&9\end{pmatrix},&
P_{013}&=\begin{pmatrix}10&10&11&10\\10&11&10&10\end{pmatrix},\\
P_{023}&=\begin{pmatrix}10&10&10&11\\10&10&11&10\\10&11&10&10\end{pmatrix},&
P_{123}&=\begin{pmatrix}17&17&18&19\\17&18&20&19\\20&20&19&18\\17&18&19&17\end{pmatrix},\\
P_{124}&=\begin{pmatrix}21&21&22\\21&22&22\\22&22&21\\21&22&21\end{pmatrix},&
P_{134}&=\begin{pmatrix}21&21\\21&22\\22&21\\22&22\end{pmatrix},\\
P_{234}&=\begin{pmatrix}27&27\\27&28\\28&29\\29&27\end{pmatrix}.&&
\end{align*}

The identities compose as identities. Reconstruct the theorem independently from these data, with a full proof and a separately inspectable finite computation if used.
