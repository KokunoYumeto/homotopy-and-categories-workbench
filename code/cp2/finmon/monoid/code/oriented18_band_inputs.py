#!/usr/bin/env python3
"""Fresh complete no-fixed-state rectangular-band right-act normal forms.
Core orbit types are labelled partitions of the column set. Transients are
multisets of row-tuples of core orbits. A separate Burnside calculation checks
cardinality in every stratum; literal actions supply independent signatures.
"""
from pathlib import Path
from itertools import product,permutations,combinations_with_replacement
from collections import Counter
import hashlib,json,gzip,math,time
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs');OUT.mkdir(exist_ok=True)
start=time.monotonic()
def partitions(n):
 ans=[]
 def rec(a):
  if len(a)==n:ans.append(tuple(a));return
  for x in range(max(a,default=-1)+2):rec(a+[x])
 rec([]);return ans

def form_data(r,c,S):
 parts=[p for p in partitions(c) if max(p)>0];sizes=[max(p)+1 for p in parts];records=[];strata=[];seen_signatures=set();equations=0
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

families=sorted({(2,2,s) for s in range(4,10)} |
               {(r,c,s) for r,c in [(2,3),(3,2)] for s in range(4,9)} |
               {(r,c,s) for r,c in [(2,4),(4,2)] for s in range(4,7)} |
               {(3,3,s) for s in [4,5]})
receipts=[form_data(r,c,s) for r,c,s in families]
controls=[]
old_roots=[Path('/tmp/FINMON_CP2_triangular_inputs'),
           Path('/tmp/FINMON_CP2_triangular17_inputs'),
           Path('/tmp/FINMON_CP2_positive_nine')]
for r,c,s in families:
 stem=f'band_r{r}_c{c}_s{s}'
 fresh={tuple(map(int,line.split()[3:])) for line in (OUT/(stem+'.tsv')).read_text().splitlines()}
 for folder in old_roots:
  p=folder/(stem+'.tsv')
  if not p.exists():continue
  previous={tuple(map(int,line.split()[3:])) for line in p.read_text().splitlines() if int(line.split()[2])==0}
  assert fresh==previous,(stem,str(p))
  controls.append({'shape':[r,c,s],'previous_input':str(p),
     'previous_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
     'literal_no_fixed_subset_count':len(fresh),'status':'PASS_EXACT_LITERAL_MAP_SET'})
result={'status':'PASS_COMPLETE_NO_FIXED_BAND_NORMAL_FORMS',
 'families':receipts,'exact_previous_subset_controls':controls,
 'scope_theorem':'CP2:A-two-object-positive-orientation',
 'scope_note':'All and only no-global-fixed-state right acts of each stated band; no finite biset exclusion claimed.',
 'seconds':time.monotonic()-start}
(OUT/'normal_forms_complete_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'families':len(receipts),'previous_controls':len(controls),'seconds':result['seconds']}))
