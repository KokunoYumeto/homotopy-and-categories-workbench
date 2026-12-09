#!/usr/bin/env python3
"""Exhaust all literal proper idempotents in positive source catalogs5..10.

This producer imports no category census or prior gate implementation.  It
records every positive-catalog row, both orientations, and the exact overlap
with the immutable whole-source graph flags.  No live search is modified.
"""
from pathlib import Path
from datetime import datetime,timezone
import collections,gzip,hashlib,io,json,time

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work')
INV=BASE/'monoid_two18_inputs/oriented18_cost_inventory.json'
FLAGS=BASE/'monoid_two18_oriented/graph_source_r3'
PROOF=ROOT/'acyclic/notes/extreme_semicentral_idempotent.tex'
DETAIL=ROOT/'acyclic/outputs/extreme_idempotent_sources5_to10.jsonl.gz'
OUT=ROOT/'acyclic/outputs/extreme_idempotent_sources5_to10_scope.json'

def rec(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'sha256':h.hexdigest(),'bytes':p.stat().st_size}

inventory=json.loads(INV.read_text())
derivation_path=FLAGS/'inputs_and_engine_derivations.json'
derivation=json.loads(derivation_path.read_text())
assert rec(PROOF)['sha256']=='f4a96908b8d28f8699f82cc243e469d5ca7dc9c754e142cd74952df928bb9c07'
assert not DETAIL.exists() and not OUT.exists()
orders=[];uncompressed=hashlib.sha256();total_records=0;equations=0;start=time.monotonic()
with DETAIL.open('xb')as raw:
 with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='')as compressed:
  for n in range(5,11):
   inv=next(v for v in inventory['profiles']if v['profile'][0]==n)
   source=Path(inv['source_catalog']['path']);assert rec(source)==inv['source_catalog']
   fpath=FLAGS/f'order{n}_flags.tsv'
   lines=fpath.read_text().splitlines();assert lines[0]=='source_index\tomit'
   flags={}
   for line in lines[1:]:
    i,bit=map(int,line.split());assert i not in flags and bit in(0,1);flags[i]=bit
   deriv=next(v for v in derivation['orders']if v['order']==n)
   assert rec(source)==deriv['source'] and rec(fpath)==deriv['flags']
   source_ids=[];sink_ids=[];central_ids=[];new_source=[];new_sink=[];retained=[]
   count=0;witnesses=collections.Counter()
   with source.open()as inp:
    for line in inp:
     fields=line.rstrip('\n').split('\t');i,m,r,c=map(int,fields[:4])
     assert m==n and i==count and r>=2 and c>=2
     literal=[int(x,36)for x in fields[4]]
     assert len(literal)==n*n and all(0<=x<n for x in literal)
     T=[literal[j*n:(j+1)*n]for j in range(n)]
     assert T[0]==list(range(n))and all(T[j][0]==j for j in range(n))
     idem=[e for e in range(1,n)if T[e][e]==e]
     sw=[];tw=[];central=[]
     for e in idem:
      left={T[x][e]for x in range(n)}
      right={T[e][x]for x in range(n)}
      corner={T[e][T[x][e]]for x in range(n)}
      assert corner<=left and corner<=right
      assert 0 not in corner
      if all(T[e][x]==T[x][e]for x in range(n)):central.append(e)
      if left==corner or right==corner:
       pi=[T[e][T[x][e]]for x in range(n)]
       assert pi[0]==e
       assert all(pi[T[x][y]]==T[pi[x]][pi[y]]for x in range(n)for y in range(n))
       equations+=n*n
       assert all(pi[x]==x for x in corner)
       if left==corner:sw.append({'e':e,'Me':sorted(left),'eMe':sorted(corner),'quotient_map':pi})
       if right==corner:tw.append({'e':e,'eM':sorted(right),'eMe':sorted(corner),'quotient_map':pi})
     assert set(central)<={w['e']for w in sw}&{w['e']for w in tw}
     if sw:source_ids.append(i)
     if tw:sink_ids.append(i)
     if central:central_ids.append(i)
     if not flags[i]:
      retained.append(i)
      if sw:new_source.append(i)
      if tw:new_sink.append(i)
     witnesses.update(source=len(sw),sink=len(tw),central=len(central),proper_idempotents=len(idem))
     entry={'order':n,'source_index':i,'minimal_rows':r,'minimal_columns':c,
            'graph_omit':flags[i],'proper_idempotents':idem,
            'source_witnesses':sw,'sink_witnesses':tw,'central_idempotents':central}
     data=(json.dumps(entry,separators=(',',':'))+'\n').encode()
     compressed.write(data);uncompressed.update(data);count+=1;total_records+=1
   assert count==len(flags)==inv['band_sources']==deriv['source_rows']
   assert len(retained)==deriv['retained_source_classes']
   row={'order':n,'source':rec(source),'graph_flags':rec(fpath),'source_rows':count,
        'proper_idempotents_tested':witnesses['proper_idempotents'],
        'source_reducible':len(source_ids),'source_reducible_indices':source_ids,
        'sink_reducible':len(sink_ids),'sink_reducible_indices':sink_ids,
        'central_reducible':len(central_ids),'central_reducible_indices':central_ids,
        'source_witnesses':witnesses['source'],'sink_witnesses':witnesses['sink'],
        'r3_retained_before':len(retained),'r3_retained_before_indices':retained,
        'r3_new_source_reductions':len(new_source),'r3_new_source_indices':new_source,
        'r3_retained_after_source_reduction':len(retained)-len(new_source),
        'r3_new_sink_reductions':len(new_sink),'r3_new_sink_indices':new_sink}
   orders.append(row)
   print(json.dumps({k:row[k]for k in ['order','source_rows','source_reducible','sink_reducible','central_reducible','r3_retained_before','r3_new_source_reductions','r3_retained_after_source_reduction']}),flush=True)
result={'status':'EXACT_ALL_POSITIVE_SOURCE5_TO10_IDEMPOTENT_SCOPE_PENDING_INDEPENDENT_REVIEW',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(__file__),'proof':rec(PROOF),
 'catalog_inventory':rec(INV),'graph_flag_derivation':rec(derivation_path),
 'records':total_records,'details':rec(DETAIL),'uncompressed_details_sha256':uncompressed.hexdigest(),
 'corner_quotient_multiplication_equations':equations,'orders':orders,'wall_seconds':time.monotonic()-start,
 'scope':'Every proper idempotent of every supplied positive source table is tested in both orientations. R3 intersections use unchanged checked graph flags. This does not amend a live search, certify an unfinished finite scope, or claim a new source catalog.'}
with OUT.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':rec(OUT),'records':total_records,'wall_seconds':result['wall_seconds']}),flush=True)
