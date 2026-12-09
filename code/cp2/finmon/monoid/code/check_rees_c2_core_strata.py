#!/usr/bin/env python3
"""Independently extract each actual C2-Rees core from the literal maps.
Compare the complete observed histogram to every separate Burnside stratum.
"""
from pathlib import Path
from collections import Counter
import hashlib,json
P=Path('/tmp/FINMON_CP2_positive_nine');all_receipts=[]
for b in [0,1]:
 for S in [4,5]:
  stem=f'c2_rees_{b}_s{S}';literal=P/(stem+'.json');data=json.loads(literal.read_text());burnside=json.loads((P/(stem+'.verified.json')).read_text());types=['F','C']+(['G','T'] if b==0 else [])+['D'];counts=Counter()
  for record in data['normal_forms']:
   R=record['maps'];E,H,B=R[1],R[3],R[2];U=set(E);done=set();nc=Counter();core=set()
   for u in sorted(U):
    if u in done:continue
    orbit={u,H[u]};done|=orbit;points=orbit|{B[x] for x in orbit};assert not core&points;core|=points
    if len(orbit)==1:typ='F' if len(points)==1 else 'C';assert len(points) in [1,2]
    else:typ={2:'G',3:'T',4:'D'}[len(points)];assert b==0 or typ=='D'
    nc[typ]+=1
   assert core==set(x for f in R[1:] for x in f)
   key=(tuple(nc[t] for t in types),S-len(core));counts[key]+=1
  expected={(tuple(x['core_multiplicities']),x['transient_states']):x['orbits'] for x in burnside['Burnside_strata']};assert dict(counts)=={k:v for k,v in expected.items() if v}
  result={'status':'PASS','sandwich_bit':b,'states':S,'actual_normal_forms':sum(counts.values()),'strata_matched':len(expected),'literal_sha256':hashlib.sha256(literal.read_bytes()).hexdigest(),'method':'literal E/H/B orbit extraction and complete Burnside-stratum histogram equality'}
  (P/(stem+'.core_strata_verified.json')).write_text(json.dumps(result,indent=2)+'\n');all_receipts.append(result)
(P/'c2_rees_core_strata_complete.json').write_text(json.dumps({'status':'PASS','families':all_receipts},indent=2)+'\n');print(json.dumps(all_receipts))
