#!/usr/bin/env python3
"""Exact inputs and conservative implementation costs for the22 oriented budgets."""
from pathlib import Path
import collections,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}

P=[[0]*5 for _ in range(5)]
for a in range(5):P[0][a]=P[a][0]=a
for i in range(2):
 for j in range(2):
  for k in range(2):
   for l in range(2):P[1+2*i+j][1+2*k+l]=1+2*i+l
assert all(P[P[a][b]][c]==P[a][P[b][c]] for a in range(5) for b in range(5) for c in range(5))
row=''.join(str((P[a][1+2*i]-1)//2) for a in range(5) for i in range(2))
col=''.join(str((P[1+j][a]-1)%2) for a in range(5) for j in range(2))
p5line='\t'.join(['0','5','2','2',''.join(str(x) for r in P for x in r),'1234',row,col])+'\n'
p5=OUT/'sources_5.tsv'
if p5.exists():assert p5.read_text()==p5line
else:p5.write_text(p5line)
source_paths={5:p5,**{m:Path(f'/tmp/FINMON_CP2_triangular_inputs/sources_{m}.tsv') for m in [6,7,8]},
 9:Path('/tmp/FINMON_CP2_positive_nine/sources_9.tsv'),
 10:Path('/workspace/library-files/FINMON_CP2_work/monoid_source10/band_sources_10.tsv')}
shapes={};source_info={}
for m,p in source_paths.items():
 c=collections.Counter()
 with p.open() as f:
  for i,line in enumerate(f):
   z=line.rstrip('\n').split('\t');assert len(z)==8 and int(z[0])==i and int(z[1])==m
   c[int(z[2]),int(z[3])]+=1
 assert sum(c.values())=={5:1,6:5,7:43,8:510,9:8044,10:157131}[m]
 shapes[m]=c;source_info[m]=info(p)

targets={}
for n in range(3,8):
 p=ROOT/f'outputs/monoid_census/monoids_{n}_ordinary.tsv';hist=collections.Counter();eligible=[]
 with p.open() as f:
  next(f)
  for index,line in enumerate(f):
   word=line.split('\t')[0];T=[[ord(x)-48 for x in word[i*n:(i+1)*n]] for i in range(n)]
   K=set(range(n))
   for x in range(n):K.intersection_update(T[T[a][x]][b] for a in range(n) for b in range(n))
   r=len({tuple(sorted(set(T[x]))) for x in K})
   c=len({tuple(sorted({T[y][x] for y in range(n)})) for x in K})
   g=len(K)//(r*c);assert r*c*g==len(K);hist[r,c,g]+=1
   if c>1:eligible.append(index)
 assert sum(hist.values())=={3:7,4:35,5:228,6:2237,7:31559}[n]
 targets[n]={'catalog':info(p),'all':sum(hist.values()),'nonprojective_right':len(eligible),
  'required_target_indices':eligible,'minimal_shape_counts':[{ 'shape':list(k),'count':v} for k,v in sorted(hist.items())]}

profiles=[(m,n,18-m-n) for m in range(5,11) for n in range(3,8) if 4<=18-m-n]
profiles=[x for x in profiles if x not in [(5,3,10),(6,3,9),(5,8,5),(5,9,4),(6,8,4)]]
assert len(profiles)==22
rows=[]
for m,n,s in profiles:
 family=[];weighted=0
 for (r,c),count in sorted(shapes[m].items()):
  p=OUT/f'band_r{r}_c{c}_s{s}.tsv'
  forms=sum(1 for _ in p.open());weighted+=count*forms
  family.append({'shape':[r,c],'source_tables':count,'band_normal_forms':forms,'normal_form_input':info(p)})
 rows.append({'profile':[m,n,s],'band_sources':sum(shapes[m].values()),
  'separate_C2_sources':2 if m==9 else 14 if m==10 else 0,
  'required_opposite_monoids':targets[n]['nonprojective_right'],
  'source_band_restriction_pairs':weighted,
  'transformation_universe':s**s,'permutation_universe':__import__('math').factorial(s),
  'engine':'separate_P5_nine_state_required' if s==9 else 'oriented_band_S_at_most8',
  'source_catalog':source_info[m],'band_families':family})
result={'status':'PASS_EXACT_22_PROFILE_INPUT_AND_COST_INVENTORY_ONLY',
 'profiles':rows,'targets':targets,'source_catalogs':source_info,
 'notes':['All four reverse P5 target pieces are retained.',
 'One-column opposite minimal ideals are removed by projective-right exact orbit comparison plus the bounded-eleven ordinary-act theorem.',
 'Source-band restriction pairs are inputs before outside source actors, not a bound on right-action or biset counts.',
 'No individual profile completion follows from this inventory. The S9 P5 profile and C2 source pieces require separate engines.'],
 'program':info(Path(__file__))}
(OUT/'oriented18_cost_inventory.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'profiles':len(rows),'target_counts':{n:x['nonprojective_right'] for n,x in targets.items()}}))
