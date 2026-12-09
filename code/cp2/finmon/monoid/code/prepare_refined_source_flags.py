#!/usr/bin/env python3
"""Bind stable-syzygy and six triangular-family flags to complete literal catalogs."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=BASE/'refined_small_corners';OUT.mkdir(exist_ok=False)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def read(p):return json.loads(p.read_text())
def check(ref):assert info(Path(ref['path']))==ref
stable_path=ROOT/'outputs/stable_syzygy_sources_root_review.json';stable=read(stable_path)
assert stable['status']=='PASS_ROOT_INDEPENDENT_ALL_POSITIVE_STABLE_SYZYGY_WITNESSES_AND_COMPLETE_SOURCE_MAP'
family_path=ROOT/'outputs/seven_triangular_family_root_review.json';family=read(family_path)
assert family['status']=='PASS_ROOT_FULL_SIX_TRIANGULAR_SOURCE_PROOF_AND_LITERAL_ALGEBRA'
check(family['literal_binding']);literal=read(Path(family['literal_binding']['path']))
check(literal['proof']);check(stable['proof_review']);check(stable['scope']);check(stable['source_map']);check(stable['witness_stream'])
graph_path=BASE/'graph_source_r3/inputs_and_engine_derivations.json';graph=read(graph_path)
extreme_path=ROOT/'acyclic/outputs/extreme_idempotent_sources5_to10_scope.json';extreme=read(extreme_path)
pair_path=ROOT/'acyclic/outputs/idempotent_pair_sources5_to10_v2_scope.json';pairs=read(pair_path)
orders=[];count=0
for grow in graph['orders']:
 m=grow['order'];source=Path(grow['source']['path']);old_flags=Path(grow['flags']['path']);check(grow['source']);check(grow['flags'])
 srow=next(x for x in stable['orders'] if x['order']==m);erow=next(x for x in extreme['orders'] if x['order']==m);prow=next(x for x in pairs['orders'] if x['order']==m)
 assert srow['source']==erow['source']==prow['source']==grow['source']
 rows=source.read_text().splitlines();assert len(rows)==grow['source_rows']
 bits=[]
 with old_flags.open() as f:
  assert next(f)=='source_index\tomit\n'
  for i,line in enumerate(f):
   sid,b=map(int,line.split());assert sid==i and b in [0,1];bits.append(b)
 assert len(bits)==len(rows)
 stable_ids=set(srow['positive_source_indices']);assert len(stable_ids)==srow['positive_sources']
 family_ids=set(literal['source_indices']) if m==7 else set()
 if m==7:
  assert literal['source_catalog']==grow['source']
  assert family_ids=={3,15,19,28,34,39}
  for item in literal['family']:
   word=list(map(int,rows[item['source_index']].split('\t')[4]));assert word==sum(item['table'],[])
 graph_ids={i for i,b in enumerate(bits) if b}
 prior=set(range(len(rows)))-graph_ids-set(erow['source_reducible_indices'])-set(prow['pair_reducible_indices'])
 assert sorted(prior)==prow['r3_remaining_indices']
 assert stable_ids<=prior and sorted(prior-stable_ids)==srow['remaining_indices']
 assert family_ids<=prior-stable_ids
 target=OUT/f'order{m}_proof_flags.tsv';assert not target.exists()
 with target.open('w') as f:
  f.write('source_index\tproof_mask\n')
  for i,line in enumerate(rows):
   z=line.split('\t');assert int(z[0])==i and int(z[1])==m
   mask=bits[i]+2*(i in stable_ids)+4*(i in family_ids)
   if mask:assert z[2:4]==['2','2']
   f.write(f'{i}\t{mask}\n');count+=1
 orders.append({'order':m,'source':info(source),'old_graph_flags':info(old_flags),'proof_flags':info(target),
  'source_rows':len(rows),'graph_flag_rows':len(graph_ids),'stable_flag_rows':len(stable_ids),'triangular_family_flag_rows':len(family_ids),
  'after_three_cuts':len(prior),'after_stable_and_family':len(prior-stable_ids-family_ids),
  'remaining_indices_before_other_theorems':sorted(prior-stable_ids-family_ids)})
assert count==165734
result={'status':'PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS','orders':orders,'flag_rows':count,
 'bit_meanings':{'1':'previous graph witness','2':'independently certified stable first syzygy','4':'literal seven-element triangular quotient family'},
 'dependencies':[info(p) for p in [stable_path,family_path,Path(family['literal_binding']['path']),graph_path,extreme_path,pair_path]],
 'program':info(Path(__file__)),
 'scope':'Stable and triangular flags are separate exact sufficient proofs. Source/target applicability is still enforced by the engine. In particular this manifest does not assert a stable graph gate at N4/S8 or finish any numerical profile.'}
(OUT/'proof_flags_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'rows':count,'orders':[{k:r[k] for k in ['order','source_rows','stable_flag_rows','triangular_family_flag_rows','after_stable_and_family']} for r in orders]}))
