#!/usr/bin/env python3
"""Publish the typed closure and exactly one immutable32-budget update.

Requires the completed whole-budget join. No prior snapshot is rewritten.
"""
from pathlib import Path
from collections import Counter
import copy,datetime,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
def info(p):
    p=Path(p);b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):return json.loads(Path(p).read_text())
previous_path=ROOT/'monoid/certificates/two_object19_1_complete_snapshot.json'
previous_ref=info(previous_path);previous=read(previous_path)
assert previous['status']=='PASS_EXACT_PARTIAL_NINETEEN_BUDGET_JOIN'
assert previous['complete_budget_count']==1 and previous['pending_profile_count']==31
assert previous['complete_profiles']==[[9,3,7]]
initial_path=ROOT/'monoid/certificates/two_object19_initial_inventory.json'
assert previous['initial_inventory']==info(initial_path)
initial=read(initial_path);assert initial['pending_profile_count']==32
whole_path=ROOT/'monoid/certificates/ten_three_six_complete.json'
whole=read(whole_path)
assert whole['status']=='PASS_COMPLETE_NINETEEN_TEN_THREE_SIX_SOURCE_AND_FINITE_JOIN'
assert whole['profile']==[10,3,6]and whole['positive_source_classes']==157145
assert whole['finite_source_classes']==55 and whole['remaining_source_indices']==[]
a=whole['producer']
assert (a['right_action_state_orbits'],a['left_action_scopes'],a['biset_state_orbits'])==(107834,87630,479263)
assert (a['proper_biset_retracts'],a['wrong_H1'],a['wrong_H2'],a['square_zero'],a['positive_H3'])==(316785,2934,118644,40892,8)
assert a['retained']==40900 and a['unexcluded']==0
source_scope=ROOT/'monoid/sections_nineteen_ten_three_six_source_scope_v2.tex'
source_derivation=ROOT/'monoid/certificates/ten_three_six_source_scope_v2_derivation.json'
assert read(source_derivation)['successor']==info(source_scope)
text=r"""\subsection{The complete nineteen-arrow $(10,3,6)$ budget}

\begin{theorem}[Proved: the complete $(10,3,6)$ budget]
\label{CP2:A-oriented-nineteen-ten-three-six}
There is no projective-plane category in the jointly oriented
$(|M|,|N|,|S|)=(10,3,6)$ scope of
Proposition~\ref{CP2:A-two-object-nineteen-initial-scope}.
\end{theorem}
\begin{proof}
Proposition~\ref{CP2:A-nineteen-ten-three-six-source-reduction}
reduces the complete positive source catalog to exactly
fifty-five band-source tables opposite $R_3$.
This retains all forty-four earlier finite sources and all
eleven sources whose previous obstruction required at most
five states.  The remaining $157076$ band-source classes
have the stated all-state or original-bounded obstructions.
All fourteen nontrivial-group classes are handled by the
actual averaged-column comparison, independently of the
number of connecting states.

The fresh six-state calculation gives
\[
\begin{aligned}
 \text{right-act orbits}&=107834,\\
 \text{left-action scopes}&=87630,\\
 \text{biset orbits}&=479263\\
   &=316785+2934+118644+40892+8.
\end{aligned}
\]
The five summands are proper equivariant biset retracts,
wrong first Betti number over $\mathbb F_2$,
wrong second Betti number over $\mathbb F_2$,
verified zero-square cases, and positive third homology
over $\mathbb F_2$, respectively.  Proper retracts use the
already proved exclusion through eighteen arrows.
Every source-right and right-target scope is independently
enumerated, with all orbit weights joined.  There are no
unexcluded records and no proof-omitted left records.

All $40900$ retained literal categories are reconstructed
from their two actions and checked separately.
The checks include $76114900$ associativity equations,
$55419500$ cocycle equations and $498350804$ square-primitive
equations.  The $40892$ zero-square certificates explicitly
give primitives over $\mathbb F_2$; the other eight records
certify nonzero third homology over that field.
Both conclusions contradict the cohomology of a projective
plane.  The producer, independent scope checker, literal
checker and action-to-table join each have observed exit
code zero, and all closed input and output streams are bound
by their complete hashes.

The whole source, proof and finite-scope join is
\path{monoid/certificates/ten_three_six_complete.json}.
It binds all $157145$ positive source classes, all seven
ordinary opposite monoids, the fresh six-state calculation
and the fourteen all-state group comparisons.
No five-state finite stream is used as a six-state exclusion.
\end{proof}

\begin{corollary}[Proved: two of the initial thirty-two budgets]
\label{CP2:A-two-object-nineteen-second-closed-budget}
The jointly oriented nineteen-arrow budgets $(9,3,7)$ and
$(10,3,6)$ are excluded.  Exactly thirty of the initial
thirty-two budgets remain open in the present snapshot.
\end{corollary}
\begin{proof}
The immutable manifest
\path{monoid/certificates/two_object19_2_complete_snapshot.json}
adds only the preceding theorem to the first completed-budget
snapshot.  All other ninety raw-profile rows and the initial
inventory are unchanged.  The earlier $(9,3,7)$ proof and
complete receipt remain bound.  This is a partial two-object
decision and does not exclude nineteen arrows globally.
\end{proof}
"""
tex=ROOT/'monoid/sections_oriented19_ten_three_six.tex'
out=BASE/'two_object19_2_complete_snapshot.json'
link=ROOT/'monoid/certificates/two_object19_2_complete_snapshot.json'
assert not tex.exists()and not out.exists()and not link.exists()
rows=copy.deepcopy(previous['profiles']);changed=[]
for i,row in enumerate(rows):
    if row['profile']==[10,3,6]:
        assert row['profile']in previous['pending_profiles']
        row.update(status='PROVED_COMPLETE_SOURCE_AND_FINITE_JOIN',
                   proof='CP2:A-oriented-nineteen-ten-three-six',
                   finite_completion_receipt=info(whole_path))
        changed.append(i)
assert len(changed)==1 and len(rows)==91
for i,row in enumerate(rows):
    if i not in changed:assert row==previous['profiles'][i]
pending=[p for p in previous['pending_profiles']if p!=[10,3,6]]
assert len(pending)==30
tex.write_text(text)
result={'status':'PASS_EXACT_PARTIAL_NINETEEN_BUDGET_JOIN',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'program':info(Path(__file__)),'initial_inventory':info(initial_path),
    'previous_snapshot':previous_ref,'initial_residual_budget_count':32,
    'complete_budget_count':2,'pending_profile_count':30,
    'complete_profiles':previous['complete_profiles']+[[10,3,6]],
    'pending_profiles':pending,'profiles':rows,
    'status_counts':dict(Counter(x['status']for x in rows)),
    'complete_receipts':previous['complete_receipts']+[info(whole_path)],
    'changed_previous_row_indices':changed,
    'closure_proofs':[previous['closure_proof'],info(tex)],
    'new_source_scope_proof':info(source_scope),'source_scope_reference_correction':info(source_derivation),
    'unrestricted_proved_lower_bound':19,
    'scope':'Exactly two of the32 initial nineteen-arrow two-object budgets close. The other30 remain pending. This is not a global nineteen-arrow exclusion.'}
assert info(previous_path)==previous_ref and info(initial_path)==previous['initial_inventory']
out.write_text(json.dumps(result,indent=2)+'\n');link.symlink_to(out)
print(json.dumps({'snapshot':info(link),'proof':info(tex),'complete':2,'pending':30}),flush=True)
