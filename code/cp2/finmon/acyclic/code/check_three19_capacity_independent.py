#!/usr/bin/env python3
"""No-import literal-arrow/chain reconstruction of the pending19 k=3 split."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
PEER=ROOT/'converse/scope19'
def ref(p):p=Path(p);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def verify(x):p=Path(x['path']);assert ref(p)==x;return p
def read(p):return json.loads(Path(p).read_text())
def chain_counts(h):
 arrows=[]
 for source in range(3):
  for target in range(3):
   arrows.extend((source,target,local)for local in range(h[3*source+target]-(source==target)))
 assert len(arrows)==16
 next_arrows=[[j for j,b in enumerate(arrows)if a[1]==b[0]]for a in arrows]
 result=[0,0,0,0]
 def walk(last,degree):
  result[degree-1]+=1
  if degree<4:
   for nxt in next_arrows[last]:walk(nxt,degree+1)
 for first in range(16):walk(first,1)
 return result
def main():
 path=PEER/'three_object19_capacity_partition.json';x=read(path);verify(x['program'])
 assert x['status']=='PASS_EXACT_PENDING_SCOPE_AND_ENGINE_CAPACITY_PARTITION'and x['arrows']==19 and x['objects']==3
 reports=[]
 for part in x['parts']:
  kind=part['support'];assert kind in ['linear','star'];prior=read(verify(part['previous_scope']));ledger=verify(part['previous_ledger']);assert prior['new_ledger']==ref(ledger)
  rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()]
  original_path=PEER/f'{kind}19_residual_profiles.tsv';original=[list(map(int,line.split()))for line in original_path.read_text().splitlines()]
  mapping=prior['remaining_original_indices'];assert len(mapping)==len(rows)==len(set(mapping))
  assert all(rows[i]==original[j]for i,j in enumerate(mapping))
  rebuilt=[];groups={'corners_through7':[],'large_corners':[],'engine_profiles':[],'capacity_frontier':[]}
  for current,(original_index,h)in enumerate(zip(mapping,rows)):
   assert len(h)==9 and sum(h)==19 and all(h[j]==0 for j in [3,6,7])and all(h[j]>0 for j in [0,4,8])
   if kind=='linear':assert min(h[1],h[2],h[5])>0
   else:assert h[1]>0 and h[2]>0 and h[5]==0
   chains=chain_counts(h);corner=max(h[0],h[4],h[8]);stalk=max(h[1],h[2],h[5]);reasons=[]
   if corner>7:reasons.append('corner_catalog_exceeds7')
   if stalk>7:reasons.append('explicit_transformation_set_exceeds7')
   if chains[1]>128:reasons.append('normalized_pairs_exceed128')
   if chains[2]>2048:reasons.append('normalized_triples_exceed2048')
   row={'original_index':original_index,'previous_ledger_index':current,'hom_matrix':h,'max_corner':corner,'max_stalk':stalk,'normalized_chains_degrees1_to4':chains,'pending_capacity_reasons':reasons}
   rebuilt.append(row)
   if corner<=7:
    groups['corners_through7'].append(row);groups['capacity_frontier'if reasons else'engine_profiles'].append(row)
   else:groups['large_corners'].append(row)
  assert rebuilt==part['all_pending_rows']
  for name,g in groups.items():
   p=verify(part['ledgers'][name]);data=''.join(' '.join(map(str,z['hom_matrix']))+'\n'for z in g).encode();assert p.read_bytes()==data
  for key,name in [('engine_original_indices','engine_profiles'),('capacity_original_indices','capacity_frontier'),('large_original_indices','large_corners')]:assert part[key]==[z['original_index']for z in groups[name]]
  assert part['pending_profiles']==len(rows)and part['corners_through7']==len(groups['corners_through7'])and part['large_corner_profiles']==len(groups['large_corners'])and part['engine_profiles']==len(groups['engine_profiles'])and part['small_corner_capacity_frontier']==len(groups['capacity_frontier'])
  bound=[max(z['normalized_chains_degrees1_to4'][d]for z in groups['engine_profiles'])for d in range(4)]
  assert bound==part['engine_maximum_normalized_chains_degrees1_to4']and max(z['max_stalk']for z in groups['engine_profiles'])==part['engine_max_stalk']
  assert bound[1]<=128 and bound[2]<=2048
  reports.append({'support':kind,'initial_ledger':ref(original_path),'previous_scope':part['previous_scope'],'previous_ledger':ref(ledger),'pending_profiles':len(rows),'engine_profiles':len(groups['engine_profiles']),'large_corners':len(groups['large_corners']),'capacity_frontier':len(groups['capacity_frontier']),'engine_chain_maxima':bound,'engine_indices':part['engine_original_indices'],'large_indices':part['large_original_indices'],'capacity_indices':part['capacity_original_indices'],'ledgers':part['ledgers']})
 assert [(z['pending_profiles'],z['engine_profiles'],z['capacity_frontier'],z['large_corners'])for z in reports]==[(633,617,2,14),(77,71,0,6)]
 result={'status':'PASS_INDEPENDENT_LITERAL_THREE_OBJECT_NINETEEN_CAPACITY_PARTITION','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'partition':ref(path),'parts':reports,'method':'Every nonidentity arrow is reconstructed individually; all composable strings through degree four are explicitly traversed. No matrix-power counter or scope/producer code is imported. Every old index and all eight ledger byte strings are rebuilt.','scope':'Capacity and exact predecessor-ledger partition only. The preceding proof supplements remain separately reviewed mathematical dependencies. All listed profiles remain pending until proof or complete finite checking.'}
 out=BASE/'outputs/three_object19_capacity_independent.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');logical=ROOT/'acyclic/outputs'/out.name;assert not logical.exists();logical.symlink_to(out)
 print(json.dumps({'status':result['status'],'receipt':ref(out),'counts':[(z['pending_profiles'],z['engine_profiles'],z['capacity_frontier'],z['large_corners'])for z in reports]}),flush=True)
if __name__=='__main__':main()
