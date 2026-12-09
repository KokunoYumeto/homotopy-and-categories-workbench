#!/usr/bin/env python3
"""Record the full independent proof review and exact four-corner algebra."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
PROOF=ROOT/'monoid/sections_nilpotent_four_small_states.tex'
OUT=ROOT/'acyclic/outputs/nilpotent_four_small_states_independent_review.json'

def rec(p):
 p=Path(p);b=p.read_bytes()
 return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}

# Label0=1,1=e0,2=e1,3=a; construct from the displayed multiplication.
T=[[0,1,2,3],[1,1,2,1],[2,1,2,1],[3,1,2,1]]
assert all(T[T[i][j]][k]==T[i][T[j][k]]for i in range(4)for j in range(4)for k in range(4))
def mul(v,w):
 z=[0]*4
 for i in range(4):
  for j in range(4):z[T[i][j]]+=v[i]*w[j]
 return z
e=[0,1,0,0];f=[1,-1,0,0];z=[0,-1,0,1];u=[0,-1,1,0]
zero=[0]*4
assert mul(e,e)==e and mul(f,f)==f
assert mul(z,z)==zero and mul(z,f)==z and mul(u,f)==u
assert mul(u,z)==zero and mul(u,[0,0,0,1])==zero
assert mul(z,e)==zero and mul(u,e)==zero
result={'status':'PASS_FULL_HOSTILE_NILPOTENT_FOUR_CORNER_AT_MOST_FOUR_STATES_PROOF',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(PROOF),'review_source':rec(__file__),
 'dependencies':[rec(ROOT/'sections/small_act_cones.tex'),rec(ROOT/'sections/cut_retracts.tex'),rec(ROOT/'sections/base_reductions.tex')],
 'literal_algebra':{'identity':0,'e0':1,'e1':2,'a':3,'table':T,'associativity_equations':64,
  'e':e,'f':f,'z':z,'e1_minus_e0':u,'projective_resolution_identities':'PASS'},
 'full_read_findings':[
  'The left actions have a common nonempty image T fixed pointwise by N; it is stable under M. A singleton T gives an actual common fixed state and a bridge section, forcing degree-two products to vanish.',
  'The right-projective resolution has eB basis e0,e1 and fB basis f,z. Every displayed map is well-defined and its kernel and image are the claimed one-dimensional spans in all degrees.',
  'The reduced augmented complex C0=ker(QT→Q), Cj=(1-P0)QS, d1=P1-P0, dj=F-P0 is natural as a right-M complex and models the actual bridge cofiber after derived tensor and a single shift.',
  'For H=0 the decomposition into the two-term complex plus every D[j], j≥2, is an actual direct sum of right-M complexes. Boundedness forces every derived coinvariant group of D to vanish. The inclusion of the actual T subcollage is consequently a rational homology, hence ring, equivalence.',
  'If H is nonzero, |T|≥2 and |S|≤4 force dimD=2, rankH=1 and |T|=2. The quotient two-term complex is a genuine quasi-isomorphism because kerH=imH; both terms are one-dimensional.',
  'A nonzero quotient differential is an isomorphism of right-M modules. If it vanishes then P1=P0 on D and on T, hence on every state. P0 commutes with N and M and gives a proper actual biset retraction.',
  'The rational projective-plane type survives this retraction: zero second cohomology in the image would force the original class to lift from a suspension and have square zero; otherwise the split injection and nonzero square force the full rational target ring and vanishing of all other positive groups.',
  'On T the N action is trivial. Its collapse to the ordinary M-act cone is an actual rational ring equivalence. The cited ten-element/six-state theorem explicitly excludes the required rational target, and applies to both the at-most-four-state and two-state branches.'
 ],
 'scope':'Full mathematical proof review. This validates the stated |S|≤4, |M|≤10 theorem; no unrestricted-state extension or new finite census is inferred.'}
with OUT.open('x')as fp:fp.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(rec(OUT)))
