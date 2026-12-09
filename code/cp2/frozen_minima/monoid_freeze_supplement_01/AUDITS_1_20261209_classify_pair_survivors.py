#!/usr/bin/env python3
"""Explicit isomorphisms and final obstruction witnesses for all survivors."""
import copy,itertools,json,importlib.util,math
from collections import Counter
from fractions import Fraction
from functools import reduce
from pathlib import Path
import numpy as np,sympy as sp
ROOT=Path(__file__).parent

def own(name,file):
 s=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
analysis=own('own_survivors_verify','AUDITS_1_20261209_pair_survivor_analysis.py')
even=own('own_even_verify','AUDITS_1_20261209_even_square_certificate.py')
definition=own('own_attained_definition','AUDITS_1_20261209_attained_monoid_definition.py')


def isomorphism(source,target):
 p,q=source['p'],source['q'];targetpairs={(tuple(z['L']),tuple(z['R'])):i for i,z in enumerate(target['actions'])}
 for px in itertools.permutations(range(p)):
  left=[analysis.conjugate(z['L'],px)for z in source['actions']]
  for py in itertools.permutations(range(q)):
   pairs=[(L,analysis.conjugate(z['R'],py))for L,z in zip(left,source['actions'])]
   if all(v in targetpairs for v in pairs):
    iso=[targetpairs[v]for v in pairs];verify_iso(source['table'],target['table'],iso);return iso
 raise AssertionError('no transformation-conjugacy isomorphism')


def verify_iso(s,t,f):
 assert f[0]==0 and sorted(f)==list(range(len(t))),'invalid identity/bijection'
 assert all(f[s[a][b]]==t[f[a]][f[b]]for a in range(len(s))for b in range(len(s))),'false multiplication isomorphism'


def integer_phi(z):
 phi=sp.Matrix(z['rational_phi']);phi*=sp.ilcm(*[v.q for v in phi]);phi/=reduce(math.gcd,[int(v)for v in phi]);assert any(phi)
 for a in z['actions']:
  F=sp.Matrix(analysis.augmented(a['L'],z['p']).tolist());G=sp.Matrix(analysis.augmented(a['R'],z['q']).tolist()).T
  assert phi*F==G*phi,'false integral module map'
 return phi


def verify_group(z,cert):
 phi=integer_phi(z);p,q=z['p'],z['q'];X=sp.zeros(p-1,1).row_join(sp.eye(p-1));Y=sp.zeros(q-1,1).row_join(sp.eye(q-1));t=z['table'];acts=z['actions'];n=len(t)
 c=[[int((Y[:,acts[m]['R'][0]].T*phi*X[:,acts[k]['L'][0]])[0])for k in range(n)]for m in range(n)]
 assert all(c[b][d]-c[t[a][b]][d]+c[a][t[b][d]]-c[a][b]==0 for a in range(n)for b in range(n)for d in range(n)),'false global cocycle'
 e=cert['idempotent'];G=cert['group_elements'];assert e in G and len(G)>1
 assert all(t[e][g]==g==t[g][e]for g in G),'false subgroup identity'
 assert all(t[g][h]in G for g in G for h in G),'subgroup not closed'
 assert all(any(t[g][h]==e==t[h][g]for h in G)for g in G),'missing subgroup inverse'
 cc=[[c[g][h]-c[e][e]for h in G]for g in G]
 assert cc==cert['normalized_cocycle'],'altered subgroup cocycle'
 avg={g:Fraction(sum(row),len(G))for g,row in zip(G,cc)}
 assert all(avg[g]+avg[h]-avg[t[g][h]]==cc[i][j]for i,g in enumerate(G)for j,h in enumerate(G)),'false rational primitive'
 char=[str(avg[g]%1)for g in G];assert char==cert['character']and any(avg[g]%1 for g in G),'false/nonzero subgroup character'
 return {'phi':[[int(v)for v in phi.row(i)]for i in range(q-1)],'subgroup':cert}


def equations(z):
 p,q=z['p'],z['q'];rows=[]
 for a in z['actions']:
  F=analysis.augmented(a['L'],p);G=analysis.augmented(a['R'],q)
  rows.extend(np.kron(F.T,np.eye(q-1,dtype=int))-np.kron(np.eye(p-1,dtype=int),G.T))
 return sp.Matrix(rows)


def rank_minor(z):
 A=equations(z);indices=list(A.T.rref()[1]);assert len(indices)==A.cols
 det=int(A[indices,:].det());assert det
 return {'row_indices':indices,'determinant':det,'matrix':[[int(v)for v in row]for row in A[indices,:].tolist()]}


def verify_minor(z,w):
 A=equations(z);B=A[w['row_indices'],:];assert B.tolist()==w['matrix'],'changed rank minor';assert int(B.det())==w['determinant']!=0,'singular rank minor'


def main():
 records=json.loads((ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').read_text())['records']
 survivors=json.loads((ROOT/'AUDITS_1_20261209_pair_square_survivors.json').read_text())
 assert {z['candidate_index']for z in records}=={z['candidate_index']for z in survivors}and len(records)==len(survivors)==69
 amb=json.loads((ROOT/'AUDITS_1_20261209_mod3_ambient_pairs_result.json').read_text())['ambients'];maps=json.loads((ROOT/'AUDITS_1_20261209_pair_census_maps.json').read_text())
 candidates=[json.loads(z)for z in (ROOT/'AUDITS_1_20261209_pair_census_candidates.jsonl').read_text().splitlines()]
 reps={};isos=[]
 for z in records:
  c=candidates[z['candidate_index']];a=amb[z['ambient_index']];labels=[0]+a['minimal_ideal']+[maps[z['ambient_index']]['extra_labels'][i]for i in c['nonideal_indices']];pos={v:i for i,v in enumerate(labels)}
  assert z['table']==[[pos[a['table'][u][v]]for v in labels]for u in labels]
  assert z['actions']==[a['actions'][i]for i in labels]
  cid=z['isomorphism_class'];rep=reps.setdefault(cid,z)
  isos.append({'candidate_index':z['candidate_index'],'representative_candidate_index':rep['candidate_index'],'class':cid,'element_map':isomorphism(z,rep)})
 assert set(reps)==set(range(23))
 group={z['class']:z for z in json.loads((ROOT/'AUDITS_1_20261209_subgroup_obstructions_result.json').read_text())}
 ec={z['class']:z for z in json.loads((ROOT/'AUDITS_1_20261209_even_square_certificate_result.json').read_text())}
 cases=[]
 for cid,z in sorted(reps.items()):
  base={'class':cid,'candidate_index':z['candidate_index'],'size':z['size'],'p':z['p'],'q':z['q'],'labelled_occurrences':sum(r['isomorphism_class']==cid for r in records)}
  if group[cid]['obstructions']:
   w=verify_group(z,group[cid]['obstructions'][0]);base.update({'reason':'finite_subgroup_character','witness':w})
  elif cid in [3,5]:
   w=rank_minor(z);verify_minor(z,w);base.update({'reason':'zero_rational_H2','witness':w})
  elif cid in [6,7]:
   integer_phi(z);even.verify(z,ec[cid]);base.update({'reason':'integral_square_divisible_by_two','certificate_class':cid})
  else:
   assert cid==8
   target=definition.attained_definition()
   literal_path=Path('/workspace/scratch/5deb5e3cdb4f/tmp/w18_protected_minima/candidate_data/monoid_tables.json')
   if literal_path.exists():assert target['table']==json.loads(literal_path.read_text())['candidates'][0]['table']
   iso=isomorphism(z,target)
   base.update({'reason':'literal_attained_class','element_map_to_literal_M1':iso})
  cases.append(base)
 controls=[]
 def reject(name,fn):
  try:fn()
  except (AssertionError,ValueError)as exc:controls.append({'name':name,'rejected':True,'reason':str(exc)})
  else:raise AssertionError('must-fail control accepted: '+name)
 bad=copy.deepcopy(group[0]['obstructions'][0]);bad['character']=['0']*len(bad['group_elements']);reject('zeroed_subgroup_character',lambda:verify_group(reps[0],bad))
 bad=copy.deepcopy(group[0]['obstructions'][0]);bad['normalized_cocycle'][-1][-1]+=1;reject('forged_subgroup_cocycle',lambda:verify_group(reps[0],bad))
 bad=copy.deepcopy(ec[6]);bad['coboundary3'][0]+=1;reject('forged_even_square_coboundary',lambda:even.verify(reps[6],bad))
 bad=rank_minor(reps[3]);bad['determinant']=0;reject('singular_rank_claim',lambda:verify_minor(reps[3],bad))
 bad=list(range(reps[8]['size']));bad[0],bad[1]=bad[1],bad[0];reject('false_identity_isomorphism',lambda:verify_iso(reps[8]['table'],reps[8]['table'],bad))
 result={'surviving_labelled_cases':69,'ordinary_isomorphism_classes':23,'cases':cases,'isomorphisms':isos,'must_fail_controls':controls}
 (ROOT/'AUDITS_1_20261209_pair_classification_certificate.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'classes':len(cases),'reasons':dict(Counter(z['reason']for z in cases)),'controls':controls}),flush=True)

if __name__=='__main__':main()
