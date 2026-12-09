#!/usr/bin/env python3
"""Write the final theorem only after the complete twenty-one-row join PASS."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
a=json.loads((ROOT/'certificates/two_object17_manifest.json').read_text())
assert a['status']=='PASS_COMPLETE_TWO_OBJECT_SEVENTEEN_SCOPE'
assert a['completed_residual_positive_source_rows']==21 and not a['unfinished_pieces']
assert a['complete_unique_new_finite_pieces']==21
general=sorted((p for p in a['complete_pieces'] if 'biset_state_orbits' in p['producer']),key=lambda p:p['profile'])
assert len(general)==13
rows=[]
for p in general:
 x=p['producer'];m,n,s=x['profile']
 rows.append(f"({m},{n},{s})&{x['biset_state_orbits']}&{x['retained']}&{x['square_zero']}&{x['positive_H3']}\\\\")
g=a['aggregate_completed_pieces']
text=r'''\subsection{The complete two-object lower bound through seventeen arrows}

\begin{theorem}[Proved: the complete two-object seventeen-arrow exclusion]
\label{CP2:A-two-object-seventeen}
Every finite category with at most two objects and classifying
space of homotopy type $\CP^2$ has at least eighteen arrows.
\end{theorem}
\begin{proof}
Proposition~\ref{CP2:A-two-object-seventeen-scope} reduces the
new seventeen-arrow case to seventeen explicitly listed
positive-source collage profiles, with all smaller budgets,
one-object cases, wholly strong support, and other integer
profiles already excluded. The four new $P_5$-source profiles
are completed by Proposition~\ref{CP2:A-P5-source-seventeen}.
We now give the complete finite check of the thirteen
remaining profiles. The two nontrivial-minimal-group parts
at source order nine are separately completed by
Proposition~\ref{CP2:A-C2-Rees-nine-bisets} and are joined to
their rectangular-band parts below.

Use precisely the complete source catalogs, opposite-corner
catalogs, and right-act normal forms specified in the scope
proposition. Every outside-source actor is assigned subject
to all minimal-band product equations; every remaining
commuting opposite action is then assigned. Orbit reduction
uses the exact state automorphism group of the right action.
The independent scope checker constructs the transformation
sets by scanning all state maps and assigns source and
opposite actors in fixed order, without the producer's
product-propagation search. It verifies the full action
equations, orbit/stabilizer weights, and every declared
analytic omission, and requires simultaneous exhaustion of
the action records.

Four of the scopes also use the actual biset
retractions of Lemma~\ref{CP2:A-seventeen-central-actor-retract}.
The independent checker verifies the displayed map is a
proper idempotent and commutes with both actions. In a
whole-centralizer omission it independently constructs the
entire right-endomorphism monoid and checks commutation
with every member. These witnesses give a smaller actual
$\CP^2$ collage if the original were $\CP^2$, contradicting
the already proved two-object bound through sixteen arrows.
Thus these omissions have no dependence on an unfinished
seventeen-arrow case.

The complete rectangular-band-source results are:
\[
\begin{array}{c|r|r|r|r}
(m,n,s)&\text{biset orbits}&\text{retained}&
\text{square zero}&H_3\ne0\\\hline
'''+ '\n'.join(rows)+r'''
\end{array}
\]
The two order-nine rows in this table are the full $8044$
rectangular-band-source portions; each is joined to both
$C_2$-Rees source portions. Opposite $P_5$ cases omitted
from a direct row are joined to the already completed
opposite $P_5$-source row. Thus the table is used with the
explicit dependencies of the scope proposition, rather
than as an assertion about a smaller source catalog.

For every action orbit not removed by a proved gate or
an explicit proper retraction, the separate checker
recomputes the first and second mod-two homology filters.
Every retained table has first and second Betti numbers
$0,1$. The literal checker independently reconstructs its
typed composition table, tests all identity and associativity
equations, recomputes those two ranks, and verifies a
nonzero second cocycle. It then checks every equation
of the supplied square primitive or recomputes a positive
third Betti number. Each outcome excludes $\CP^2$.

A further exact linker reconstructs every retained
composition word from the full left/right-action streams
and matches it and its exclusion reason to the literal
certificate, with simultaneous end of file. This prevents
an unrelated valid certificate stream from substituting
for the categories actually enumerated.

The complete manifest
\path{monoid/certificates/two_object17_manifest.json}
joins all $21$ residual positive-source rows of the exact
integer scope, including all $21$ distinct new finite
pieces and the separately proved analytic and prior finite
rows. It checks every count equality and every finished
stream hash. Across the new finite pieces there are
'''+str(g['biset_state_orbits'])+r''' biset state orbits and
'''+str(g['retained'])+r''' retained literal tables;
'''+str(g['square_zero'])+r''' have zero square and
'''+str(g['positive_H3'])+r''' have positive third homology.
No unexcluded table remains. Immutable independent
receipts are in \path{monoid/certificates/seventeen_receipts/}.
The distinct stopped guard and superseded numerical
prefixes are explicitly marked unused and contribute no
scope assertion. All seventeen required profiles are now
excluded, completing the proof.
\end{proof}
'''
(ROOT/'sections_two_object_seventeen.tex').write_text(text)
print('WROTE_COMPLETE_TWO_OBJECT_SEVENTEEN_THEOREM')
