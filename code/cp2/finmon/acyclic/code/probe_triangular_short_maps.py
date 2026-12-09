#!/usr/bin/env python3
"""Exact small-map counts and sampled restriction-fill diagnostics, not an exclusion."""
from collections import Counter,deque
from datetime import datetime,timezone
import hashlib,itertools,json,random,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
def normal(word):
 names={};return tuple(names.setdefault(v,len(names))for v in word)
def maps(length,bound,prefix=()):
 if len(prefix)==length:yield prefix;return
 for x in range(min(bound,1+max(prefix,default=-1)+1)):
  yield from maps(length,bound,prefix+(x,))
def components(n,edges):
 graph=[[]for _ in range(n)]
 for a,b in edges:graph[a].append(b);graph[b].append(a)
 seen=set();count=0
 for s in range(n):
  if s in seen:continue
  seen.add(s);count+=1;q=deque([s])
  while q:
   for v in graph[q.popleft()]:
    if v not in seen:seen.add(v);q.append(v)
 return count
def forest(P):
 edges={tuple(sorted((P[b],P[4+b])))for b in range(4)if P[b]!=P[4+b]}
 return len(edges)==3-components(3,edges)
def kernel(columns):
 basis={};cycles=[]
 for j,value in enumerate(columns):
  combo=1<<j
  while value:
   p=value.bit_length()-1
   if p not in basis:basis[p]=(value,combo);break
   v,c=basis[p];value^=v;combo^=c
  if not value:cycles.append(combo)
 return cycles
def reduce(value,basis):
 while value:
  p=value.bit_length()-1
  if p not in basis:return value
  value^=basis[p]
 return 0
def fill_position(P,Q):
 A,B,C,U,V=2,4,4,3,4
 cycles=kernel([(1<<a)^(1<<(A+b))^(1<<(A+B+P[a*B+b]))for a in range(A)for b in range(B)])
 if not cycles:return 0
 basis={}
 for pos,q in enumerate(Q):
  b,c=divmod(pos,C)
  for a in range(A):
   value=(1<<(a*B+b))^(1<<(A*B+a*V+q))^(1<<(A*B+A*V+P[a*B+b]*C+c))^(1<<(A*B+A*V+U*C+b*C+c))
   value=reduce(value,basis)
   if value:basis[value.bit_length()-1]=value
  if all(reduce(cycle,basis)==0 for cycle in cycles):return pos+1
 return None
def old_q_cut(P,Q):
 if any(len({Q[b*4+c]for b in range(4)})==1 for c in range(4)):return True
 if any(len(set(Q[4*b:4*b+4]))==1 for b in range(4)):return True
 edges=[(a*4+Q[b*4+c],8+P[a*4+b]*4+c)for a in range(2)for b in range(4)for c in range(4)]
 return components(20,edges)==1

start=time.monotonic();all_maps=list(maps(8,3));assert len(all_maps)==1094
per2=list(itertools.permutations(range(2)));per4=list(itertools.permutations(range(4)))
canonical=[]
for P in all_maps:
 orbit={normal(P[a*4+b]for a in pa for b in pb)for pa in per2 for pb in per4}
 if P==min(orbit):
  projected=[]
  for pb in per4:
   if any(normal(P[a*4+b]for a in pa for b in pb)==P for pa in per2):projected.append(pb)
  canonical.append({'P':P,'forest':forest(P),'first_use_orbit_size':len(orbit),'projected_B_stabilizer_size':len(projected)})
survivors=[r for r in canonical if not r['forest']]
assert sum(r['first_use_orbit_size']for r in canonical)==len(all_maps)
rng=random.Random(0);samples=[]
for row in survivors:
 P=row['P'];first=Counter();old_kept=filled_kept=0
 for t in range(2000):
  Q=normal(rng.randrange(4)for _ in range(16))
  k=fill_position(P,Q);first[str(k)]+=1
  if not old_q_cut(P,Q):
   old_kept+=1;filled_kept+=k is not None
 samples.append({'P':P,'sample_count':2000,'first_filling_cell_histogram':dict(first),'survives_old_Q_only_cuts':old_kept,'new_filling_among_old_survivors':filled_kept})
result={'status':'COMPLETE_EXACT_P_R_MAP_COUNTS_AND_SAMPLED_Q_DIAGNOSTIC_ONLY',
 'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'profile':[2,3,2,1,4,4,2,4,3,2],'all_first_use_P_maps':len(all_maps),
 'all_first_use_R_maps_by_transpose':len(all_maps),'canonical_P_maps':len(canonical),
 'canonical_R_maps_by_transpose':len(canonical),'canonical_triangular_survivors':len(survivors),
 'first_use_triangular_survivors':sum(not forest(P)for P in all_maps),
 'canonical_maps':canonical,'triangular_maps':survivors,'Q_samples':samples,
 'elapsed_seconds':time.monotonic()-start,
 'scope':'Only the P/R map counts are exhaustive. Random Q samples do not prove any category exclusion. The potential cocycle-restriction gate is investigated separately; the live32v18 producer is unchanged.'}
p=WORK/'triangular_short_map_probe.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','all_first_use_P_maps','canonical_P_maps','canonical_triangular_survivors','first_use_triangular_survivors','Q_samples','elapsed_seconds']}),flush=True)
