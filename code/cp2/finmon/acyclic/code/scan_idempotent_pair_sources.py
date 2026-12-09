#!/usr/bin/env python3
"""Separate full source-catalog scan for the integral idempotent-pair gate."""
from pathlib import Path
from datetime import datetime,timezone
import gzip,hashlib,json,time

ROOT=Path(__file__).resolve().parents[2]
PRIOR=ROOT/'acyclic/outputs/extreme_idempotent_sources5_to10_scope.json'
PROOF=ROOT/'acyclic/notes/idempotent_pair_integral_reduction.tex'
DETAIL=ROOT/'acyclic/outputs/idempotent_pair_sources5_to10.jsonl.gz'
OUT=ROOT/'acyclic/outputs/idempotent_pair_sources5_to10_scope.json'

def rec(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'sha256':h.hexdigest(),'bytes':p.stat().st_size}

assert rec(PROOF)['sha256']=='4528c8782fdf3b212e0027e71cfb377a0c45dfe173788c0dbc5913edc7a97839'
assert rec(PRIOR)['sha256']=='eaa8c2d6dabb59e86110d9137920b160109c1deaf1fbf91aa77bfb0a1ae7fb56'
prior=json.loads(PRIOR.read_text())
assert not DETAIL.exists() and not OUT.exists()
start=time.monotonic();digest=hashlib.sha256();orders=[];records=0;all_pairs=0;all_eq=0
with DETAIL.open('xb')as raw:
 with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='')as out:
  for old in prior['orders']:
   n=old['order'];source=Path(old['source']['path']);flags_path=Path(old['graph_flags']['path'])
   assert rec(source)==old['source'] and rec(flags_path)==old['graph_flags']
   flags={int(i):int(bit)for i,bit in(map(str.split,line)for line in flags_path.read_text().splitlines()[1:])}
   semi=set(old['source_reducible_indices']);pairs=[];fresh=[];fresh_r3=[];remaining=[]
   count=0;num_pairs=0;comparable_count=0;witness_count=0
   for line in source.open():
    f=line.rstrip('\n').split('\t');index,m,r,c=map(int,f[:4]);assert index==count and m==n
    flat=[int(x,36)for x in f[4]];assert len(flat)==n*n
    T=[flat[i*n:(i+1)*n]for i in range(n)]
    assert T[0]==list(range(n)) and all(T[i][0]==i for i in range(n))
    idem=[x for x in range(n)if T[x][x]==x]
    tests=[];wins=[]
    for a in idem:
     for e in idem:
      if a==e:continue
      num_pairs+=1
      if T[a][e]!=e or T[e][a]!=e:continue
      assert e!=0
      comparable_count+=1
      q=[e if x==a else x for x in range(n)]
      congruence=all(q[T[a][m]]==q[T[e][m]]and q[T[m][a]]==q[T[m][e]]for m in range(n))
      def central_at(m):
       u,v,w,z=T[a][m],T[e][m],T[m][a],T[m][e]
       return w==z if u==v else u==w and v==z
      central=all(central_at(m)for m in range(n))
      tests.append([a,e,int(congruence),int(central)])
      if congruence and central:
       assert all(q[T[x][y]]==q[T[q[x]][q[y]]]for x in range(n)for y in range(n))
       all_eq+=n*n
       assert sum(int(x==a)-int(x==e)for x in range(n))==0
       wins.append({'a':a,'e':e,'quotient_map':q,'quotient_identity':q[0]})
    if wins:
     pairs.append(index);witness_count+=len(wins)
     if index not in semi:
      fresh.append(index)
      if not flags[index]:fresh_r3.append(index)
    if not flags[index] and index not in semi and not wins:remaining.append(index)
    entry={'order':n,'source_index':index,'minimal_rows':r,'minimal_columns':c,
      'graph_omit':flags[index],'prior_source_reducible':index in semi,
      'idempotents_including_identity':idem,'ordered_distinct_idempotent_pairs':len(idem)*(len(idem)-1),
      'absorbing_pair_tests':tests,'witnesses':wins}
    data=(json.dumps(entry,separators=(',',':'))+'\n').encode();out.write(data);digest.update(data)
    count+=1;records+=1
   assert count==old['source_rows']==len(flags)
   assert len(remaining)+len(fresh_r3)==old['r3_retained_after_source_reduction']
   row={'order':n,'source':rec(source),'graph_flags':rec(flags_path),'source_rows':count,
    'ordered_distinct_idempotent_pairs_tested':num_pairs,'absorbing_pairs_tested':comparable_count,
    'pair_reducible':len(pairs),'pair_reducible_indices':pairs,'pair_witnesses':witness_count,
    'new_beyond_semicentral':len(fresh),'new_beyond_semicentral_indices':fresh,
    'r3_remaining_before_pair_gate':old['r3_retained_after_source_reduction'],
    'r3_new_pair_reductions':len(fresh_r3),'r3_new_pair_indices':fresh_r3,
    'r3_remaining_after_both_gates':len(remaining),'r3_remaining_indices':remaining}
   orders.append(row);all_pairs+=num_pairs
   print(json.dumps({k:row[k]for k in ['order','source_rows','pair_reducible','new_beyond_semicentral','r3_remaining_before_pair_gate','r3_new_pair_reductions','r3_remaining_after_both_gates']}),flush=True)
result={'status':'EXACT_IDEMPOTENT_PAIR_SOURCE_SCOPE_PENDING_INDEPENDENT_PROOF_AND_DATA_REVIEW',
 'utc':datetime.now(timezone.utc).isoformat(),'source':rec(__file__),'proof':rec(PROOF),
 'previous_semicentral_scope':rec(PRIOR),'records':records,
 'ordered_distinct_idempotent_pairs_tested':all_pairs,'quotient_product_equations':all_eq,
 'details':rec(DETAIL),'uncompressed_details_sha256':digest.hexdigest(),'orders':orders,
 'wall_seconds':time.monotonic()-start,
 'scope':'Exact arithmetic scan only. Every old catalog and flag is unchanged. The new pair theorem, every literal witness, and combined omission scope require independent review before adopting a successor engine.'}
with OUT.open('x')as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':rec(OUT),'records':records,'wall_seconds':result['wall_seconds']}),flush=True)
