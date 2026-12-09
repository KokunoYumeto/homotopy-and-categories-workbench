#!/usr/bin/env python3
"""Find and literally certify source tables satisfying the new relative-sign lemma.

This writes only source witnesses. It does not prune or certify any biset stream.
"""
from pathlib import Path
import argparse,collections,gzip,hashlib,json,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work')
p=argparse.ArgumentParser();p.add_argument('--out-dir',type=Path,default=BASE/'monoid_two18_oriented/permutation_row_gate');args=p.parse_args()
args.out_dir.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
invpath=BASE/'monoid_two18_inputs/oriented18_cost_inventory.json';inv=json.loads(invpath.read_text())
summaries=[];started=time.monotonic()
for m in range(5,11):
 source=Path(inv['source_catalogs'][str(m)]['path']);assert sha(source)==inv['source_catalogs'][str(m)]['sha256']
 counts=collections.Counter();eligible=[];checks=0
 output=args.out_dir/f'sources_{m}.witnesses.jsonl.gz'
 assert not output.exists(),('preserve closed witness stream',str(output))
 with source.open() as f,gzip.open(output,'wt',compresslevel=6) as out:
  for line in f:
   z=line.rstrip('\n').split('\t');assert len(z)==8
   sid,size,r,c=map(int,z[:4]);assert size==m and sid==counts['all_sources'];counts['all_sources']+=1
   if (r,c)!=(2,2):counts['other_band_shape']+=1;continue
   word=list(map(int,z[4]));assert len(word)==m*m;mul=lambda a,b:word[a*m+b]
   K=list(map(int,z[5]));assert len(K)==4
   outside=[a for a in range(m) if a not in K];chi={};good=True
   for a in outside:
    rows=[]
    for i in range(2):
     labels=[mul(a,K[2*i+j]) for j in range(2)]
     possibilities=[k for k in range(2) if labels==K[2*k:2*k+2]]
     assert len(possibilities)==1;rows.append(possibilities[0]);checks+=2
    if rows not in ([0,1],[1,0]):good=False;break
    chi[a]=1 if rows==[0,1] else -1
   if not good:counts['nonpermutation_row_actor']+=1;continue
   for a in outside:
    for b in outside:
     assert mul(a,b) in outside and chi[mul(a,b)]==chi[a]*chi[b];checks+=2
   witness=None
   for e in outside:
    if mul(e,e)!=e:continue
    G=sorted({mul(mul(e,a),e) for a in outside})
    if {mul(a,e) for a in outside}!=set(G):continue
    if not all(mul(e,g)==mul(g,e)==g for g in G):continue
    if not all(any(mul(g,h)==mul(h,g)==e for h in G) for g in G):continue
    if not all(mul(g,h) in G for g in G for h in G):continue
    assert chi[e]==1
    numerator=[0]*m
    for g in G:numerator[g]=chi[g]
    for a in outside:
     prod=[0]*m
     for g in G:prod[mul(a,g)]+=chi[g]
     assert prod==[chi[a]*v for v in numerator];checks+=m
    square=[0]*m
    for g in G:
     for h in G:square[mul(g,h)]+=chi[g]*chi[h]
    assert square==[len(G)*v for v in numerator];checks+=m
    assert sum(numerator[a]*chi[a] for a in outside)==len(G)
    witness={'source_index':sid,'order':m,'minimal_band':K,'outside':outside,
             'row_character':[chi[a] for a in outside],'idempotent':e,
             'group_corner':G,'signed_idempotent_numerator':numerator,'denominator':len(G)}
    break
   if witness is None:counts['no_projective_character_witness']+=1;continue
   eligible.append(sid);counts['eligible_sources']+=1
   out.write(json.dumps(witness,separators=(',',':'))+'\n')
 counts['literal_actor_group_eigenvector_equations']=checks
 assert counts['all_sources']==sum(counts[k] for k in ['other_band_shape','nonpermutation_row_actor','no_projective_character_witness','eligible_sources'])
 summaries.append({'order':m,'counts':dict(counts),'source':info(source),'witness_stream':info(output),
  'eligible_source_indices':eligible if m<=7 else None})
 print(json.dumps(summaries[-1]),flush=True)
result={'status':'PASS_LITERAL_SOURCE_QUALIFICATION_ONLY_NO_BISET_SCOPE_CLOSURE',
 'program':info(Path(__file__)),'inventory':info(invpath),
 'proof':info(ROOT/'monoid/sections_row_independent_permutation_sources.tex'),
 'source_orders':summaries,'seconds':time.monotonic()-started,
 'scope':'Exact classification of the stated sufficient literal source witness among checked positive band-source catalogs. No right-action or biset stream is discarded or adopted by this program.'}
(args.out_dir/'source_witnesses_verified.json').write_text(json.dumps(result,indent=2)+'\n')
