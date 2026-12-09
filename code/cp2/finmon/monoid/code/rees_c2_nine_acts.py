#!/usr/bin/env python3
"""Complete small right acts of the two order-nine C2 Rees monoids.
Producer: every labelled idempotent E, involution on im E, section B of E,
and retraction A with AB=E or H. Independent count: Burnside on core-orbit
quotients and transient row tuples, with typed wreath-product automorphisms.
"""
from pathlib import Path
from itertools import product,permutations
from collections import Counter
from math import factorial
import hashlib,json,time
OUT=Path('/tmp/FINMON_CP2_positive_nine');OUT.mkdir(exist_ok=True)
def compose(f,g):return tuple(f[x] for x in g)
def counts_Burnside(b,S):
 types=[('F',1,1,1),('C',2,1,1)]+([('G',2,2,2),('T',3,2,1)] if b==0 else [])+[('D',4,2,2)]
 strata=[]
 for ns in product(*(range(S//size+1) for _,size,_,_ in types)):
  core=sum(k*t[1] for k,t in zip(ns,types));trans=S-core
  if core>S or not core:continue
  blocks=[];vertices=[];offset=0
  for count,typ in zip(ns,types):
   block=[]
   for _ in range(count):
    block.append(len(vertices));vertices.append((offset,typ[2],typ[3]));offset+=typ[2]
   blocks.append(block)
  labels=list(product(range(offset),repeat=2));ix={v:i for i,v in enumerate(labels)}
  fixedsum=0;group=0
  for coreperm in product(*(permutations(x) for x in blocks)):
   cp=[i for block in coreperm for i in block]
   for shifts in product(*(range(v[2]) for v in vertices)):
    perm=list(range(offset))
    for k,(start,w,aut) in enumerate(vertices):
     dest=vertices[cp[k]][0]
     for j in range(w):perm[start+j]=dest+(j+shifts[k])%w
    amap=[ix[(perm[i],perm[j])] for i,j in labels];done=set();lengths=[]
    for x in range(len(amap)):
     if x in done:continue
     l=0;y=x
     while y not in done:done.add(y);l+=1;y=amap[y]
     lengths.append(l)
    coeff=[1]+[0]*trans
    for l in lengths:
     for j in range(l,trans+1):coeff[j]+=coeff[j-l]
    fixedsum+=coeff[trans];group+=1
  assert fixedsum%group==0
  strata.append({'core_multiplicities':ns,'transient_states':trans,'orbits':fixedsum//group,'core_automorphism_order':group})
 return sum(x['orbits'] for x in strata),strata
started=time.monotonic();receipts=[]
for b in [0,1]:
 def idx(i,g,j):return 1+4*i+2*g+j
 coords=[None]+list(product(range(2),repeat=3));T=[[0]*9 for _ in range(9)]
 for a in range(9):T[0][a]=T[a][0]=a
 for a in range(1,9):
  for c in range(1,9):
   i,g,j=coords[a];k,h,l=coords[c];T[a][c]=idx(i,(g+h+b*j*k)%2,l)
 assert all(T[T[a][c]][d]==T[a][T[c][d]] for a,c,d in product(range(9),repeat=3))
 table=''.join(str(x) for row in T for x in row);(OUT/f'c2_rees_{b}.table.tsv').write_text(table+'\n')
 for S in [4,5]:
  I=tuple(range(S));perms=list(permutations(range(S)));weights=Counter();canonmaps={};raw=0
  def enc(f):return sum(x*S**j for j,x in enumerate(f))
  def canonical(R):
   best=None;bestmaps=None
   for p in perms:
    maps=[]
    for f in R:
     g=[0]*S
     for x in range(S):g[p[x]]=p[f[x]]
     maps.append(tuple(g))
    key=tuple(enc(f) for f in maps)
    if best is None or key<best:best=key;bestmaps=tuple(maps)
   return best,bestmaps
  for E in product(range(S),repeat=S):
   if compose(E,E)!=E:continue
   U=sorted(set(E));fibers=[[x for x in range(S) if E[x]==u] for u in U]
   for sigmavalues in permutations(U):
    sig=dict(zip(U,sigmavalues))
    if any(sig[sig[u]]!=u for u in U):continue
    H=tuple(sig[E[x]] for x in range(S))
    for section in product(*fibers):
     sec=dict(zip(U,section));B=tuple(sec[E[x]] for x in range(S));forced={u:u for u in U};valid=True
     for u in U:
      wanted=sig[u] if b else u
      if sec[u] in forced and forced[sec[u]]!=wanted:valid=False;break
      forced[sec[u]]=wanted
     if not valid:continue
     free=[x for x in range(S) if x not in forced]
     for tail in product(U,repeat=len(free)):
      av=dict(forced);av.update(zip(free,tail));A=tuple(av[x] for x in range(S))
      assert compose(A,B)==(H if b else E)
      R=[]
      for i,g,j in coords[1:]:R.append(compose(B if j else E,compose(H if g else E,A if i else E)))
      key,maps=canonical(R);weights[key]+=1;canonmaps[key]=maps;raw+=1
  normal=[];equations=0
  for key in sorted(canonmaps):
   R=[I]+list(canonmaps[key]);aut=0
   for p in perms:
    if all(compose(f,p)==compose(p,f) for f in R):aut+=1
   assert aut*weights[key]==factorial(S)
   for a,c,x in product(range(9),range(9),range(S)):
    assert R[c][R[a][x]]==R[T[a][c]][x];equations+=1
   normal.append({'index':len(normal),'maps':R,'automorphisms':aut,'labelled_orbit_size':weights[key]})
  count,strata=counts_Burnside(b,S);assert len(normal)==count
  stem=f'c2_rees_{b}_s{S}';p=OUT/(stem+'.rights.tsv');p.write_text(''.join(' '.join(str(x) for f in z['maps'][1:] for x in f)+'\n' for z in normal))
  payload={'sandwich_bit':b,'states':S,'table':T,'normal_forms':normal};(OUT/(stem+'.json')).write_text(json.dumps(payload,separators=(',',':'))+'\n')
  receipt={'status':'PASS','sandwich_bit':b,'states':S,'normal_forms':len(normal),'labelled_right_actions':raw,'literal_action_equations':equations,'independent_Burnside_total':count,'Burnside_strata':strata,'right_input_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
  (OUT/(stem+'.verified.json')).write_text(json.dumps(receipt,indent=2)+'\n');receipts.append(receipt);print(stem,len(normal),raw,flush=True)
(OUT/'c2_rees_acts_manifest.json').write_text(json.dumps({'status':'PASS_COMPLETE','families':receipts,'seconds':time.monotonic()-started},indent=2)+'\n')
