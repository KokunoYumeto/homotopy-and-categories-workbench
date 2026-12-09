#!/usr/bin/env python3
"""Fresh165-hull inputs and complete small no-fixed rectangular-band acts.

The act constructor uses core-orbit partitions and transient row choices.
It imports neither an earlier act generator nor a finite search engine.
"""
from pathlib import Path
from datetime import datetime,timezone
from itertools import product,permutations,combinations_with_replacement
import collections,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT=BASE/'remaining_faithful_hull_square11';OUT.mkdir(exist_ok=False);(OUT/'band_inputs').mkdir()
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
scope_path=BASE/'remaining_faithful_hulls11/scope_verified.json';scope=json.loads(scope_path.read_text())
assert ref(scope_path)['sha256']=='7838007c453886e0a20650c5e23f705ed59c59ecc23f079061111c2786435c31'
data_path=Path(scope['data']['path']);assert ref(data_path)==scope['data'];data=json.loads(data_path.read_text())['records']
peer=ROOT/'converse/scope19/remaining_faithful_hulls11_independent_review.json'
assert ref(peer)['sha256']=='98e9f5a4366a1062679298878302c9dc35c9212581e2a5cf516db970df44ab2c'
assert len(data)==165
families=[];associativity=0
for m,expected in [(9,1),(10,13),(11,151)]:
 selected=[x for x in data if x['order']==m];assert len(selected)==expected
 lines=[];mapping=[]
 for local,row in enumerate(selected):
  r,c=row['shape'];T=row['table'];K=row['minimal_band'];actors=row['actors']
  assert K==list(range(1,1+r*c)) and len(T)==len(actors)==m and row['rational_H2_rank']>0
  for a in range(m):
   assert T[a][0]==T[0][a]==a
   for b in range(m):
    for d in range(m):assert T[T[a][b]][d]==T[a][T[b][d]];associativity+=1
   assert actors[a]['row']==[(T[a][1+c*i]-1)//c for i in range(r)]
   assert actors[a]['column']==[(T[1+j][a]-1)%c for j in range(c)]
  assert len({tuple(a['row']+a['column']) for a in actors})==m
  fields=[local,m,r,c,''.join(chr(48+x) for rowT in T for x in rowT),''.join(chr(48+x) for x in K),
          ''.join(chr(48+x) for a in actors for x in a['row']),''.join(chr(48+x) for a in actors for x in a['column'])]
  line='\t'.join(map(str,fields))+'\n';lines.append(line)
  mapping.append({'local_index':local,'hull_index':row['global_index'],'shape':row['shape'],
                  'line_sha256':hashlib.sha256(line.encode()).hexdigest()})
 p=OUT/f'sources_{m}.tsv';p.write_text(''.join(lines));flags=OUT/f'proof_flags_{m}.tsv'
 flags.write_text('source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(expected)))
 families.append({'order':m,'source_classes':expected,'shape_counts':dict(collections.Counter(f"{x['shape'][0]}x{x['shape'][1]}" for x in selected)),
                  'sources':ref(p),'zero_flags':ref(flags),'local_to_hull':mapping})
assert associativity==214710

def partitions(c):
 out=[]
 def grow(v):
  if len(v)==c:
   if max(v)>=1:out.append(tuple(v))
   return
  for k in range(max(v)+2):grow(v+[k])
 grow([0]);return out
def canonical(maps,s):
 best=None
 for perm in permutations(range(s)):
  candidate=[0]*(len(maps)*s)
  for a,f in enumerate(maps):
   for x in range(s):candidate[a*s+perm[x]]=perm[f[x]]
  candidate=tuple(candidate)
  if best is None or candidate<best:best=candidate
 return best
bands=[];action_equations=0
expected_counts={(4,2):[1,1,2,9],(3,3):[3,4,10,43]}
oldroot=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
for r,c in [(4,2),(3,3)]:
 types=partitions(c)
 for s,expected in zip(range(2,6),expected_counts[r,c]):
  representatives={};raw=0
  for k in range(1,s//2+1):
   for core_types in combinations_with_replacement(types,k):
    offsets=[];core=0
    for partition in core_types:offsets.append(core);core+=1+max(partition)
    if core>s:continue
    transient=s-core
    for choices in product(range(k),repeat=r*transient):
     maps=[]
     for i in range(r):
      for j in range(c):
       f=[]
       for a,partition in enumerate(core_types):f.extend([offsets[a]+partition[j]]*(max(partition)+1))
       for x in range(transient):a=choices[x*r+i];f.append(offsets[a]+core_types[a][j])
       assert len(f)==s;maps.append(tuple(f))
     raw+=1;key=canonical(maps,s)
     assert key not in representatives or representatives[key]==core
     representatives[key]=core
  assert len(representatives)==expected,(r,c,s,len(representatives),expected)
  lines=[]
  for index,(key,core) in enumerate(sorted(representatives.items())):
   maps=[key[s*a:s*(a+1)] for a in range(r*c)]
   assert len(set(y for f in maps for y in f))==core
   assert not any(all(f[x]==x for f in maps) for x in range(s))
   for i in range(r):
    for j in range(c):
     for k in range(r):
      for l in range(c):
       for x in range(s):
        assert maps[c*k+l][maps[c*i+j][x]]==maps[c*i+l][x];action_equations+=1
   lines.append(' '.join(map(str,[index,core,0]+list(key)))+'\n')
  p=OUT/'band_inputs'/f'band_r{r}_c{c}_s{s}.tsv';p.write_text(''.join(lines))
  old=oldroot/p.name;control=None
  if old.exists():
   keys=[]
   for line in old.read_text().splitlines():
    v=list(map(int,line.split()));assert len(v)==3+r*c*s and v[2]==0
    maps=[v[3+s*a:3+s*(a+1)] for a in range(r*c)]
    keys.append(canonical(maps,s))
   assert len(keys)==expected and set(keys)==set(representatives)
   control={'old_input':ref(old),'exact_canonical_orbit_sets_equal':True}
  if s>=4:assert control is not None
  bands.append({'shape':[r,c],'states':s,'core_partition_types':[list(x) for x in types],
                'raw_core_transient_assignments':raw,'normal_forms':expected,'input':ref(p),'old_control':control})
result={'status':'PASS_COMPLETE165_HULL_AND_SMALL_BAND_ACT_INPUTS','utc':datetime.now(timezone.utc).isoformat(),'program':ref(Path(__file__)),
 'faithful_hull_scope':ref(scope_path),'faithful_hull_data':ref(data_path),'independent_hull_review':ref(peer),
 'source_classes':165,'source_families':families,'source_associativity_equations':associativity,
 'band_families':bands,'band_action_equations':action_equations,
 'one_state_scope':'All one-state acts are fixed; the unconditional fixed-state section argument applies.',
 'proper_image':{'source_classes':14,'profiles':[[m,3,s] for m in (9,10) for s in range(2,6)],'higher_homology_exclusions_allowed':False},
 'equal_order':{'source_classes':151,'profile':[11,3,5],'higher_homology_exclusions_allowed_only_after_actual_isomorphism':True},
 'proofs':[ref(ROOT/'monoid/sections_remaining_faithful_hulls11_v2.tex'),ref(ROOT/'monoid/sections_remaining_hull_band_acts.tex'),ref(ROOT/'monoid/sections_faithful_hull_fixed_states.tex')],
 'scope':'Literal input preparation only. No new finite action census or square exclusion has been executed.'}
p=OUT/'inputs_verified.json';p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)),flush=True)
