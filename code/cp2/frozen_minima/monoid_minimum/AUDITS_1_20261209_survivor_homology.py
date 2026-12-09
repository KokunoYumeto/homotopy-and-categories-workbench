#!/usr/bin/env python3
import json,importlib.util
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent

def own(name,file):
 s=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
alg=own('alg','AUDITS_1_20261209_monoid_resolution.py');eh=own('eh','AUDITS_1_20261209_extension_homology.py')


def inspect(z):
 M=alg.Monoid(z);actions=[np.ones((1,1),dtype=object)for _ in range(M.n)];K=np.ones((1,1),dtype=object);levels=[]
 for degree in range(8):
  if actions[0].shape[0]>300:return {'status':'unresolved_kernel','degree':degree,'rank':actions[0].shape[0]}
  try:P,Q,S,ker,proj,acts=M.cover(actions)
  except AssertionError as exc:return {'status':'unresolved_integer_elimination','degree':degree,'reason':str(exc)}
  levels.append({'P':P,'Q':Q,'section':S,'kernel':ker,'projection':proj,'D':K@Q})
  D,betti,torsion=eh.invariants(levels,M);known=len(levels)if not ker.shape[1]else len(levels)-1
  if known>3 and (betti[3]or torsion.get(2)):
   return {'status':'nonzero_H3_over_Q_or_F3','known_through':known-1,'betti':betti,'torsion':torsion,'terminates':not ker.shape[1]}
  if any(betti[n]!={0:1,1:0,2:1,3:0,4:1}.get(n,0)for n in range(known))or any(torsion.values()):
   return {'status':'wrong_integral_homology','known_through':known-1,'betti':betti,'torsion':torsion,'terminates':not ker.shape[1]}
  if not ker.shape[1]:
   if len(levels)<5:return {'status':'missing_H4','betti':betti}
   inc,pr,_=eh.chains.unit_contract(D);sq,_,_=alg.cup_square(M,levels,pr[2][0,:],inc[4][:,0]);return {'status':'CP2'if abs(sq)==1 else 'nonprimitive_square','betti':betti,'square':sq}
  K=ker;actions=acts
 return {'status':'unresolved_length','betti':betti,'torsion':torsion}


def main():
 records=json.loads((ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').read_text())['records'];seen=set();out=[]
 for z in records:
  cid=z['isomorphism_class']
  if cid in seen:continue
  seen.add(cid);result={'class':cid,'candidate_index':z['candidate_index'],'size':z['size'],**inspect(z)};out.append(result);print(json.dumps(result),flush=True)
  (ROOT/'AUDITS_1_20261209_survivor_homology_result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
