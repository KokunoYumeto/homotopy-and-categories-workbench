#!/usr/bin/env python3
"""Exact, independently reviewable guard-only nineteen-arrow engine derivative.

The original eighteen sources remain immutable. No action, composition,
mathematical pruning, certificate, or cache algorithm is changed.
"""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
PHYSICAL=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
CODE=PHYSICAL/'code';OUT=PHYSICAL/'scope19'/'engine_v1'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def new(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(data)
def logical(kind,path):
 p=ROOT/'acyclic'/kind/path.name
 if p.is_symlink():assert p.resolve()==path
 else:assert not p.exists();p.symlink_to(path)
 return p

def derive(parent,name,replacements):
 old=parent.read_text();text=old
 for before,after in replacements:
  assert text.count(before)==1,(name,before,text.count(before));text=text.replace(before,after,1)
 target=CODE/name;new(target,text.encode());logical('code',target)
 inverse=text
 for before,after in reversed(replacements):
  assert inverse.count(after)==1,(name,after);inverse=inverse.replace(after,before,1)
 assert inverse==old
 return {'parent':ref(parent),'target':ref(target),'edits':[{'before':a,'after':b}for a,b in replacements],'inverse_reconstruction':True}

records=[]
records.append(derive(ROOT/'converse/scope18/cup18_producer.hpp','cup19_multiobject_producer.hpp',[
 ('// Through18-arrow specialization; sole algorithmic change is input-size guard.','// Through19-arrow specialization; sole algorithmic change is input-size guard.'),
 ('assert(n<=18&&k>=2&&k<=n)','assert(n<=19&&k>=2&&k<=n)')]))
records.append(derive(ROOT/'code/multiobject18_bisets.cpp','multiobject19_bisets.cpp',[
 ('// Fresh four/five-object18 direct-profile census; exact profile ledgers and proofs are bound by the runner.','// Fresh four/five-object19 direct-profile census; exact profile ledgers and proofs are bound by the runner.'),
 ('#include "linear17_elementary_prunes.hpp"','#include "'+str(ROOT/'code/linear17_elementary_prunes.hpp')+'"'),
 ('#include "../converse/scope18/cup18_producer.hpp"','#include "cup19_multiobject_producer.hpp"'),
 ('if(!((n==17&&k==4)||(n==18&&(k==4||k==5))))throw runtime_error("Only four17 validation or four/five18 scope");',
  'if(!((n==17&&k==4)||((n==18||n==19)&&(k==4||k==5))))throw runtime_error("Only four17 or four/five18 validation, or four/five19 scope");')]))
for word in ('four','five'):
 records.append(derive(ROOT/f'code/check_{word}18.cpp',f'check_{word}19.cpp',[
  (f'usage: check_{word}18 CERTIFICATES.tsv.gz',f'usage: check_{word}19 CERTIFICATES.tsv.gz'),
  ('check(n==18&&f[1].size()','check((n==18||n==19)&&f[1].size()')]))

summaries=[]
for k in (4,5):
 ledger=PHYSICAL/'scope19/graph_supplement_v2'/f'objects{k}_residual_profiles.tsv'
 rows=[list(map(int,line.split()))for line in ledger.read_text().splitlines()]
 assert len(rows)=={4:3672,5:944}[k]and len({tuple(x)for x in rows})==len(rows)
 maxima={key:{'value':-1,'first_index':None}for key in ('corner','stalk','pairs','triples','strict_height')}
 for index,h in enumerate(rows):
  assert len(h)==k*k and sum(h)==19
  assert all(h[k*i+j]>=0 and(i<=j or h[k*i+j]==0)for i in range(k)for j in range(k))
  assert all(1<=h[(k+1)*i]<=7 for i in range(k))
  assert all(not(h[k*i+j]and h[k*j+q])or h[k*i+q]for i in range(k)for j in range(k)for q in range(k))
  reach={0}
  while True:
   more=reach|{j for i in reach for j in range(k)if h[k*i+j]or h[k*j+i]}
   if more==reach:break
   reach=more
  assert len(reach)==k
  g=[[h[k*i+j]-(i==j)for j in range(k)]for i in range(k)]
  pairs=sum(g[a][b]*g[b][c]for a in range(k)for b in range(k)for c in range(k))
  triples=sum(g[a][b]*g[b][c]*g[c][d]for a in range(k)for b in range(k)for c in range(k)for d in range(k))
  depth=[0]*k
  for j in range(k):depth[j]=max([0]+[depth[i]+1 for i in range(j)if h[k*i+j]])
  vals={'corner':max(h[::k+1]),'stalk':max(h[k*i+j]for i in range(k)for j in range(i+1,k)),'pairs':pairs,'triples':triples,'strict_height':max(depth)}
  assert vals['stalk']<=7 and pairs<=128 and triples<=2048
  for key,value in vals.items():
   if value>maxima[key]['value']:maxima[key]={'value':value,'first_index':index,'profile':h}
 summaries.append({'objects':k,'arrows':19,'profiles':len(rows),'ledger':ref(ledger),'maxima':maxima})
receipt={'status':'PASS_EXACT_MULTI19_GUARD_DERIVATION_AND_ALL_PROFILE_CAPACITIES','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'derivatives':records,'unchanged_support':ref(ROOT/'code/linear17_elementary_prunes.hpp'),'profiles':summaries,'fixed_limits':{'table_entries':512,'needed_table_entries':361,'normalized_pair_bits':128,'normalized_triple_bits':2048,'maximum_stalk_size':7,'maximum_corner_order':7},'scope':'A source/capacity preparation only. No nineteenth-arrow category has been enumerated; the initial canonical profile replay and all numerical completion joins remain separate obligations.'}
path=OUT/'engine_derivation_and_capacity.json';new(path,(json.dumps(receipt,indent=2)+'\n').encode());logical('outputs',path)
print(json.dumps({'status':receipt['status'],'receipt':ref(path),'profiles':summaries},indent=2))
