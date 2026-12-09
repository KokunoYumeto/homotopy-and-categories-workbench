#!/usr/bin/env python3
"""Separate immutable cardinality supplement; no live input is changed."""
from pathlib import Path
import datetime,hashlib,itertools,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OUT=WORK/'scope19/pendant_arbitrary_stalk_001';OUT.mkdir(exist_ok=False)
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def bind(r):assert ref(r['path'])==r
proof=WORK/'notes/pendant_fixed_arrow_arbitrary_stalk.tex'
assert ref(proof)['sha256']=='ccab8f06558c2adeae324c3b58489a6839ef8c58caa6a77e8aef181140a60170'
graph=WORK/'scope19/graph_supplement_v2/graph_scope_supplement.json';g=json.loads(graph.read_text())
four=next(x for x in g['object_scopes']if x['objects']==4)
linear=ROOT/'converse/scope19/linear19_five_middle_supplement.json'
star=ROOT/'converse/scope19/star19_first_supplement.json'
jobs=[('four',4,graph,four['new_ledger'],four['remaining_indices']),
      ('linear',3,linear,None,None),('star',3,star,None,None)]
results=[]
for kind,k,previous,ledger,original in jobs:
 old=json.loads(previous.read_text())
 if ledger is None:ledger=old['new_ledger'];original=old['remaining_original_indices']
 bind(ledger);raw=Path(ledger['path']).read_bytes().splitlines(keepends=True)
 assert len(raw)==len(original)=={'four':3672,'linear':631,'star':77}[kind]
 bits=[];proved=[];kept=[];remaining=[];remaining_original=[]
 for i,(line,oid)in enumerate(zip(raw,original)):
  flat=list(map(int,line.split()));assert len(flat)==k*k and sum(flat)==19
  h=[flat[k*j:k*(j+1)]for j in range(k)];witnesses=[]
  for p in range(k):
   for q in range(k):
    if p==q:continue
    for r in range(k):
     if r in (p,q):continue
     for source in (True,False):
      neighbors=[j for j in range(k)if j!=p and h[p][j]+h[j][p]>0]
      stalk=h[p][q]if source else h[q][p]
      wrong=h[q][p]if source else h[p][q]
      fixed=h[r][q]if source else h[q][r]
      hit=(h[p][p]<=4 and neighbors==[q] and stalk>0 and wrong==0 and fixed==1)
      bits.append(int(hit))
      if hit:
       retained=[j for j in range(k)if j!=p]
       smaller=[h[a][b]for a in retained for b in retained]
       arrow_count=sum(smaller);assert arrow_count==19-h[p][p]-stalk<=17
       om=[retained.index(r)if j==p else retained.index(j)for j in range(k)]
       witnesses.append({'pendant':p,'neighbor':q,'retained_arrow_endpoint':r,'direction':'source'if source else'sink','corner_order':h[p][p],'pendant_stalk':stalk,'retained_singleton_stalk':fixed,'deleted_arrows':19-arrow_count,'smaller_arrows':arrow_count,'retained_objects':retained,'object_retraction':om,'smaller_hom_matrix':smaller,'proof':'CP2:A-nineteen-pendant-arbitrary-stalk-fold'})
  if witnesses:proved.append({'previous_index':i,'original_index':oid,'hom_matrix':flat,'witnesses':witnesses})
  else:kept.append(line);remaining.append(i);remaining_original.append(oid)
 newledger=OUT/(kind+'_remaining_profiles.tsv');newledger.write_bytes(b''.join(kept))
 results.append({'support':kind,'objects':k,'previous_scope':ref(previous),'original_ledger':ledger,
  'original_profiles':len(raw),'predicate_order':'profile index, pendant p, neighbor q!=p, retained r!=p,q, source then sink; all indices ascending',
  'predicate_count':len(bits),'predicate_bits':''.join(map(str,bits)),
  'proved_profiles':len(proved),'proved_rows':proved,'remaining_profiles':len(kept),'remaining_previous_indices':remaining,
  'remaining_original_indices':remaining_original,'new_ledger':ref(newledger)})
out=OUT/'scope_supplement.json'
result={'status':'PASS_EXACT_ARBITRARY_STALK_PENDANT_NINETEEN_PREDICATE_SUPPLEMENT',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'proof':ref(proof),
 'dependencies':[ref(ROOT/'sections/singleton_pendant_retracts.tex'),ref(ROOT/'sections/base_reductions.tex'),ref(ROOT/'converse/scope18/global_eighteen_complete.tex')],
 'supports':results,'scope':'Separate exact predicate/witness/complement data. No existing source, numerical ledger, finite receipt, runner or finalizer is changed. Adoption requires independent full proof and scope review.'}
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':ref(out),'counts':[{k:v for k,v in x.items()if k in ('support','original_profiles','proved_profiles','remaining_profiles','predicate_count')}for x in results]}),flush=True)
