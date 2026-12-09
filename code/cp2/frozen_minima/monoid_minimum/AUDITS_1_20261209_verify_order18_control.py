#!/usr/bin/env python3
"""Retain the failed square-only lower-bound approach as an exact control."""
import importlib.util,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent
s=importlib.util.spec_from_file_location('own_even_failure_control',ROOT/'AUDITS_1_20261209_even_square_certificate.py');ev=importlib.util.module_from_spec(s);s.loader.exec_module(ev)

def main():
 z=next(z for z in json.loads((ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').read_text())['records']if z['isomorphism_class']==0)
 c=ev.make(z,1);ev.verify(z,c,1);M=ev.alg.Monoid(z);Ps=[M.projective(es)for es in c['projectives']]
 Ds=[np.array(a,dtype=object).reshape(1 if i==0 else Ps[i-1]['dimension'],Ps[i]['dimension'])for i,a in enumerate(c['differentials'])]
 T=ev.alg.tor_complex(M,[{'P':p,'D':d}for p,d in zip(Ps,Ds)]);inc,_,_=ev.ch.unit_contract(T);cycle=inc[4][:,0]
 assert not np.any(T[4]@cycle);assert int(np.array(c['cocycle4'],dtype=object)@cycle)==1
 assert abs(int(np.array(c['square_values'],dtype=object)@cycle))==1
 c['cycle4']=[int(v)for v in cycle];c['scope']='adverse control: order eighteen with a primitive integral degree-two square; not a projective-plane model'
 (ROOT/'AUDITS_1_20261209_order18_square_failure_control.json').write_text(json.dumps(c,indent=2)+'\n')
 print('verified primitive square on an integral fourth cycle',flush=True)

if __name__=='__main__':main()
