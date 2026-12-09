#!/usr/bin/env python3
"""Separate two-edit successors for the proved triangular order-seven source."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_seven_quotient')
OUT.mkdir(exist_ok=False)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
T=[[0]*7 for _ in range(7)]
for x in range(7):T[0][x]=T[x][0]=x
for i in range(2):
 for j in range(2):
  for k in range(2):
   for l in range(2):T[1+2*i+j][1+2*k+l]=1+2*i+l
for x in [5,6]:
 for k in range(1,5):T[x][k]=T[1][k];T[k][x]=T[k][1]
T[5][5]=T[5][6]=1;T[6][5]=5;T[6][6]=6
proof=ROOT/'converse/scope18/seven_source_three_graph_reduction.tex'
literal_path=ROOT/'converse/scope18/seven_source_three_literal_binding.json'
literal=json.loads(literal_path.read_text());assert info(proof)==literal['proof']
catalog=Path(literal['source_catalog']['path']);assert info(catalog)==literal['source_catalog']
source3=catalog.read_text().splitlines()[3].split('\t');assert list(map(int,source3[4]))==sum(T,[])
producer_helper=r'''
bool seven_triangular_source(const Source&A){
 if(M!=7||N!=3||A.r!=2||A.c!=2)return false;
 vector<int>outside;for(int x=1;x<M;++x)if(find(A.K.begin(),A.K.end(),x)==A.K.end())outside.push_back(x);
 if(outside.size()!=2)return false;
 for(int a:outside)for(int b:outside)if(a!=b)for(int e:A.K){
  bool ok=A.T[a][a]==e&&A.T[a][b]==e&&A.T[b][a]==a&&A.T[b][b]==b;
  for(int k:A.K)if(A.T[a][k]!=A.T[e][k]||A.T[b][k]!=A.T[e][k]||A.T[k][a]!=A.T[k][e]||A.T[k][b]!=A.T[k][e])ok=false;
  if(ok)return true;
 }
 return false;
}
'''
checker_helper='''
bool seven_triangular_source(const Source&A){
 if(M!=7||N!=3)return false;
 const array<int,49>model={'''+','.join(map(str,sum(T,[])))+'''};
 array<int,7>p={0,1,2,3,4,5,6};
 do{bool ok=true;for(int a=0;a<7&&ok;++a)for(int b=0;b<7;++b)if(A.T[p[a]][p[b]]!=p[model[7*a+b]]){ok=false;break;}if(ok)return true;}
 while(next_permutation(p.begin()+1,p.end()));
 return false;
}
'''
records=[]
for name,helper in [('bisets',producer_helper),('scope_check',checker_helper)]:
 parent=ROOT/f'monoid/code/triangular18_combined_{name}.cpp';child=ROOT/f'monoid/code/triangular18_seven_quotient_{name}.cpp';assert not child.exists()
 source=parent.read_text();changes=[
  {'old':'string source_gate(const Source&A,int graph){','new':helper+'string source_gate(const Source&A,int graph){'},
  {'old':' if(idempotent_pair(A).first>=0)return "integral_idempotent_pair_whole_source_classes";','new':' if(idempotent_pair(A).first>=0)return "integral_idempotent_pair_whole_source_classes";\n if(seven_triangular_source(A))return "triangular_seven_graph_quotient_source_classes";'}]
 for change in changes:
  assert source.count(change['old'])==1;source=source.replace(change['old'],change['new'])
 child.write_text(source);records.append({'parent':info(parent),'new_source':info(child),'replacements':changes})
receipt={'status':'PASS_EXACT_TWO_PLUS_TWO_SEVEN_QUOTIENT_ENGINE_DERIVATIONS','source_derivations':records,
 'literal_binding':info(literal_path),'proof':info(proof),'canonical_table':T,'program':info(Path(__file__)),
 'scope':'Only the exact seven-element source opposite N3. No live predecessor is changed; completed runtime controls are still required.'}
(OUT/'engine_derivations.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'sources':[x['new_source'] for x in records],'derivation':info(OUT/'engine_derivations.json')}))
