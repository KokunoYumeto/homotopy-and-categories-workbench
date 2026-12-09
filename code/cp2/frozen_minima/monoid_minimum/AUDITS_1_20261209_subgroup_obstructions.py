#!/usr/bin/env python3
import json,math
from fractions import Fraction
from functools import reduce
from pathlib import Path
import sympy as sp
ROOT=Path(__file__).parent


def groups(t):
 out=[]
 for e in range(len(t)):
  if t[e][e]!=e:continue
  local={t[t[e][x]][e]for x in range(len(t))}
  group=sorted(x for x in local if any(t[x][y]==e and t[y][x]==e for y in local))
  assert all(t[x][y]in group for x in group for y in group)
  if len(group)>1:out.append((e,group))
 return out


def inspect(z):
 if not z['rational_H2_dimension']:return []
 phi=sp.Matrix(z['rational_phi']);phi*=sp.ilcm(*[v.q for v in phi]);phi/=reduce(math.gcd,[int(v)for v in phi])
 p,q=z['p'],z['q'];eX=sp.zeros(p-1,1).row_join(sp.eye(p-1));eY=sp.zeros(q-1,1).row_join(sp.eye(q-1));acts=z['actions'];t=z['table']
 def c(m,n):return int((eY[:,acts[m]['R'][0]].T*phi*eX[:,acts[n]['L'][0]])[0])
 out=[]
 for e,G in groups(t):
  cc=[[c(g,h)-c(e,e)for h in G]for g in G];char=[Fraction(sum(row),len(G))%1 for row in cc]
  # The rational row average is a primitive of the normalized group cocycle.
  av={g:Fraction(sum(row),len(G))for g,row in zip(G,cc)}
  assert av[e]==0
  for i,g in enumerate(G):
   for j,h in enumerate(G):assert av[g]+av[h]-av[t[g][h]]==cc[i][j]
  if any(char):out.append({'idempotent':e,'group_elements':G,'group_table':[[G.index(t[g][h])for h in G]for g in G],
                           'normalized_cocycle':cc,'character':[str(v)for v in char]})
 return out


def main():
 records=json.loads((ROOT/'AUDITS_1_20261209_pair_survivor_analysis_result.json').read_text())['records'];out=[];seen=set()
 for z in records:
  cid=z['isomorphism_class']
  if cid in seen:continue
  seen.add(cid);r={'class':cid,'candidate_index':z['candidate_index'],'size':z['size'],'obstructions':inspect(z)};out.append(r)
  print(json.dumps(r),flush=True)
 (ROOT/'AUDITS_1_20261209_subgroup_obstructions_result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
