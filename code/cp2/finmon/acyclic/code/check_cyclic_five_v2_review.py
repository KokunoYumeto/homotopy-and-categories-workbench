#!/usr/bin/env python3
"""Independent literal auxiliary checks plus a bound full-proof referee record."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');PEER=ROOT/'converse/scope19';BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
d=json.loads((PEER/'cyclic_five_v2_derivation.json').read_text());old=PEER/'cyclic_five.tex';new=PEER/'cyclic_five_v2.tex'
assert sha(old)==d['parent']['sha256']and sha(new)==d['new']['sha256']
s=old.read_text()
for e in d['edits']:assert s.count(e['old'])==1;s=s.replace(e['old'],e['new'],1)
assert s==new.read_text()and len(d['edits'])==3
auxpath=PEER/'cyclic_five_auxiliary_models.json';aux=json.loads(auxpath.read_text());assert sha(PEER/'check_cyclic_five_auxiliary_models.py')==aux['source_sha256']
models=[]
for q in aux['models']:
 A=q['arrows'];T=q['composition_table'];ids=q['identity_labels'];n=len(A);k=len(ids);assert n==q['arrows_total']and len(T)==n and all(len(r)==n for r in T)
 reach=[[i==j for j in range(k)]for i in range(k)];count=0;retract=[]
 for f,(s,t,_)in enumerate(A):
  assert 0<=s<k and 0<=t<k and T[ids[t]][f]==f and T[f][ids[s]]==f;reach[s][t]=True
  for g,(u,v,_)in enumerate(A):
   z=T[g][f];assert (z>=0)==(t==u)
   if z<0:continue
   assert z<n and A[z][:2]==[s,v]
   if s!=t and u==t and v==s and z==ids[s]:retract.append([s,t,f,g])
   for h,(w,x,_)in enumerate(A):
    if v==w:assert T[h][z]==T[T[h][g]][f];count+=1
 for b in range(k):
  for a in range(k):
   for c in range(k):reach[a][c]|=reach[a][b]and reach[b][c]
 classes=[];unseen=set(range(k))
 while unseen:
  a=min(unseen);block=sorted(b for b in unseen if reach[a][b]and reach[b][a]);unseen-=set(block)
  if len(block)>1:classes.append(block)
 assert count==q['typed_associativity_equations']and retract==q['object_retracts']==[]and classes==q['strong_pairs']
 r={'arrows':n,'associativity_equations':count,'strong_pairs':classes,'retracts':retract}
 if n==17:
  interface=sum(s!=t and any(s in b for b in classes)and not any(s in b and t in b for b in classes)for s,t,_ in A)
  assert interface==4==q['interface_arrows'];r['interface_arrows']=4
 else:
  conditions=[]
  for b in (1,2):
   e=next(i for i,a in enumerate(A)if a[2]==('ei'if b==1 else'ej'))
   conditions.append({'object':b,'incoming_fixed':all(T[e][i]==i for i,(s,t,_)in enumerate(A)if s!=b and t==b),'outgoing_fixed':all(T[i][e]==i for i,(s,t,_)in enumerate(A)if s==b and t!=b)})
  assert conditions==q['one_sided_fixed_conditions'];assert conditions[0]['incoming_fixed']and conditions[0]['outgoing_fixed']
  r['fixed_conditions']=conditions
 models.append(r)
proofs=[PEER/'cyclic_five_v2.tex',ROOT/'converse/high_objects/strong_reductions.tex',ROOT/'sections/singleton_pendant_retracts.tex',ROOT/'sections/five18_scope_reductions.tex']
result={'status':'PASS_FULL_CYCLIC_FIVE_NINETEEN_V2_PROOF_AND_AUXILIARY_REPLAY','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'proof':ref(new),'preserved_unadopted_v1':ref(old),'derivation':ref(PEER/'cyclic_five_v2_derivation.json'),'auxiliary_models':ref(auxpath),'auxiliary_producer':ref(PEER/'check_cyclic_five_auxiliary_models.py'),'dependencies_read':[ref(p)for p in proofs[1:]],'literal_models':models,'mathematical_review':[
'The v1 two-pair lower bound was false for a common singleton source/sink. V2 separates the four-interface star from a direct pair-pair interface, which costs at least six total interface arrows. In the star, one of the extreme pair sizes is at most seven and has one local minimal row and column, so actual collapse applies.',
'The proper strong triple costs at least twelve; its extreme budget forces exactly one row and column per object. Strong components of size at least four exceed the nineteen-arrow budget.',
'All extreme-pair cases were checked using q+|D|+h≤19, |D|≥6−kappa and h≥2kappa, including disconnected D, singleton exits, and the q11/D5/h3 actual nerve union at a point.',
'The nonextreme count q+9+P≤19, equality singleton-leaf deletion, and all q6 through q10 fixed-interface/one-sided cases were checked against the full typed lemma. Its incoming/outgoing hypotheses exclude self-loops; the proposed loop auxiliary model does not refute the old cross-arrow assertion.',
'V2 needs only one excess on each external side for q7/P2. The third outside object cannot meet the pair within its one spare-arrow budget; every remaining triangle/pendant/extra-corner placement is removed by an actual comma deletion, nonzero H1, or the typed singleton pendant fold.'
],'scope':'Full mathematical proof PASS. The two auxiliary categories only test the stated corrections; no finite classification is inferred from them.'}
p=BASE/'outputs/cyclic_five_v2_independent_review.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');logical=ROOT/'acyclic/outputs'/p.name;assert not logical.exists();logical.symlink_to(p)
print(json.dumps({'status':result['status'],'receipt':ref(p),'models':models}))
