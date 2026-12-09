#!/usr/bin/env python3
"""Fresh complete rectangular-band right-act normal forms and source coordinates.
Core orbit types are labelled partitions of the column set. Transients are
multisets of row-tuples of core orbits. A separate Burnside calculation checks
cardinality in every stratum; literal actions supply independent signatures.
"""
from pathlib import Path
from itertools import product,permutations,combinations_with_replacement
from collections import Counter
import hashlib,json,gzip,math,time
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent
OUT=Path('/tmp/FINMON_CP2_triangular_inputs');OUT.mkdir(exist_ok=True)
start=time.monotonic()
def partitions(n):
 ans=[]
 def rec(a):
  if len(a)==n:ans.append(tuple(a));return
  for x in range(max(a,default=-1)+2):rec(a+[x])
 rec([]);return ans

def form_data(r,c,S):
 parts=partitions(c);sizes=[max(p)+1 for p in parts];records=[];strata=[];seen_signatures=set();equations=0
 def count_vectors(k,left,current):
  if k==len(parts):
   yield tuple(current);return
  for n in range(left//sizes[k]+1):yield from count_vectors(k+1,left-n*sizes[k],current+[n])
 for counts in count_vectors(0,S,[]):
  h=sum(counts);core_size=sum(a*b for a,b in zip(counts,sizes));t=S-core_size
  if not h:continue
  types=[p for p,n in zip(parts,counts) for _ in range(n)];blocks=[];off=0
  for n in counts:blocks.append(tuple(range(off,off+n)));off+=n
  group=[tuple(x for block in blocktuple for x in block) for blocktuple in product(*(list(permutations(block)) for block in blocks))]
  tuples=list(product(range(h),repeat=r));lookup={x:i for i,x in enumerate(tuples)}
  visited=set();number=0
  for raw in combinations_with_replacement(range(h**r),t):
   if raw in visited:continue
   orbit={tuple(sorted(lookup[tuple(p[x] for x in tuples[j])] for j in raw)) for p in group};visited.update(orbit);key=min(orbit);number+=1
   core=[];state_orbit=[];offset=0
   for j,part in enumerate(types):core.append(tuple(offset+x for x in part));state_orbit.extend([j]*(max(part)+1));offset+=max(part)+1
   maps=[]
   for i,j in product(range(r),range(c)):
    f=[core[o][j] for o in state_orbit]
    f.extend(core[tuples[x][i]][j] for x in key);maps.append(f)
   for i,j,k,l,x in product(range(r),range(c),range(r),range(c),range(S)):
    assert maps[k*c+l][maps[i*c+j][x]]==maps[i*c+l][x];equations+=1
   # Extract a canonical graph signature independently from the literal maps.
   actual_core=set(sum(maps,[]));orbits=[]
   for x in sorted(actual_core):
    o=tuple(maps[j][x] for j in range(c))
    if o not in orbits:orbits.append(o)
   orbit_parts=[]
   for o in orbits:
    values={};orbit_parts.append(tuple(values.setdefault(x,len(values)) for x in o))
   order=sorted(range(len(orbits)),key=lambda j:orbit_parts[j]);orbits=[orbits[j] for j in order];orbit_parts=[orbit_parts[j] for j in order]
   vertex={x:j for j,o in enumerate(orbits) for x in o};tail=sorted(set(range(S))-actual_core)
   edges=[tuple(vertex[maps[i*c][x]] for i in range(r)) for x in tail]
   bks=[tuple(i for i,p in enumerate(orbit_parts) if p==part) for part in parts]
   signature=(tuple(orbit_parts),min(tuple(sorted(tuple(p[x] for x in e) for e in edges)) for pp in product(*(list(permutations(b)) for b in bks)) for p in [tuple(x for b in pp for x in b)]))
   assert signature not in seen_signatures;seen_signatures.add(signature)
   fixed=sum(max(p)==0 for p in types)
   records.append({'index':len(records),'core_orbits':types,'core_size':core_size,'fixed_states':fixed,'transients':t,'row_tuples':[tuples[j] for j in key],'maps':maps})
  # Burnside count of invariant multisets under the typed core permutation group.
  fixed_sum=0
  for p in group:
   action=[lookup[tuple(p[x] for x in v)] for v in tuples];done=set();lengths=[]
   for x in range(len(action)):
    if x in done:continue
    y=x;l=0
    while y not in done:done.add(y);l+=1;y=action[y]
    lengths.append(l)
   coeff=[1]+[0]*t
   for l in lengths:
    for j in range(l,t+1):coeff[j]+=coeff[j-l]
   fixed_sum+=coeff[t]
  assert fixed_sum%len(group)==0 and fixed_sum//len(group)==number
  strata.append({'counts':counts,'transients':t,'normal_forms':number,'Burnside_count':fixed_sum//len(group),'group_order':len(group)})
 stem=f'band_r{r}_c{c}_s{S}';tsv=OUT/(stem+'.tsv');tsv.write_text(''.join(' '.join(map(str,[q['index'],q['core_size'],q['fixed_states']]+sum(q['maps'],[])))+'\n' for q in records))
 payload={'rows':r,'columns':c,'states':S,'forms':records}
 with gzip.open(OUT/(stem+'.json.gz'),'wt') as f:json.dump(payload,f,separators=(',',':'));f.write('\n')
 receipt={'status':'PASS','rows':r,'columns':c,'states':S,'normal_forms':len(records),'literal_action_equations':equations,'strata':strata,'tsv_sha256':hashlib.sha256(tsv.read_bytes()).hexdigest()}
 (OUT/(stem+'.verified.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(stem,len(records),flush=True)
 return {k:v for k,v in receipt.items() if k!='strata'}

normal_receipts=[]
for r,c,S in sorted({(r,c,S) for S in [4,5,6,7] for r,c in ([(2,2)] if S==7 else [(2,2),(2,3),(3,2)])}):
 normal_receipts.append(form_data(r,c,S))
source_receipts=[]
for m in [6,7,8]:
 tables=[];inputs=[]
 for r,c in [(2,2),(2,3),(3,2)]:
  p=BASE/f'outputs/positive_corners/r{r}_c{c}_n{m}.positive.tsv'
  if not p.exists():continue
  inputs.append({'path':str(p.relative_to(BASE)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
  for line in p.read_text().splitlines():
   fields=line.split('\t');word=fields[-1];T=[[int(x) for x in word[m*a:m*(a+1)]] for a in range(m)];assert len(word)==m*m
   assert all(T[T[a][b]][d]==T[a][T[b][d]] for a,b,d in product(range(m),repeat=3))
   K=set(range(m))
   for x in range(m):K&={T[T[a][x]][b] for a,b in product(range(m),repeat=2)}
   e=min(K);assert T[e][e]==e
   A=sorted({T[a][e] for a in range(m)},key=lambda x:(x!=e,x));B=sorted({T[e][b] for b in range(m)},key=lambda x:(x!=e,x));assert len(A)==r and len(B)==c
   band=[T[a][b] for a in A for b in B];assert set(band)==K and len(band)==r*c
   assert all(T[band[i*c+j]][band[k*c+l]]==band[i*c+l] for i,j,k,l in product(range(r),range(c),range(r),range(c)))
   sigma=[[A.index(T[x][a]) for a in A] for x in range(m)];tau=[[B.index(T[b][x]) for b in B] for x in range(m)]
   tables.append({'index':len(tables),'order':m,'rows':r,'columns':c,'table_word':word,'band_labels':band,'row_actions':sigma,'column_actions':tau})
 assert len(tables)=={6:5,7:43,8:510}[m]
 p=OUT/f'sources_{m}.tsv';p.write_text(''.join('\t'.join([str(z['index']),str(m),str(z['rows']),str(z['columns']),z['table_word'],''.join(map(str,z['band_labels'])),''.join(str(x) for row in z['row_actions'] for x in row),''.join(str(x) for row in z['column_actions'] for x in row)])+'\n' for z in tables))
 q=OUT/f'sources_{m}.json';q.write_text(json.dumps(tables,separators=(',',':'))+'\n');source_receipts.append({'order':m,'count':len(tables),'inputs':inputs,'derived_tsv_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
result={'status':'PASS_COMPLETE_NORMAL_FORMS_AND_SOURCE_COORDINATES','normal_forms':normal_receipts,'sources':source_receipts,'seconds':time.monotonic()-start}
(OUT/'input_manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'seconds':result['seconds']}))
