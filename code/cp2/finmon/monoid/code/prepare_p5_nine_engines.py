#!/usr/bin/env python3
"""Separate S8 control/S9 P5 engines, with no materialization of9^9 maps."""
from pathlib import Path
import collections,hashlib,itertools,json,math
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
IN=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
nf=json.loads((IN/'normal_forms_complete_manifest.json').read_text())
inputs=[]
for s in [8,9]:
 p=IN/f'band_r2_c2_s{s}.tsv';d=next(x for x in nf['families'] if (x['rows'],x['columns'],x['states'])==(2,2,s))
 assert sha(p)==d['tsv_sha256'];rows=[];cost=[];omitted=[]
 for line in p.read_text().splitlines():
  z=list(map(int,line.split()));assert z[0]==len(rows) and z[2]==0
  R=[z[3+k*s:3+(k+1)*s] for k in range(4)];assert len(z)==3+4*s
  rows.append(' '.join(map(str,z[3:]))+'\n')
  if R[0]==R[2] and R[1]==R[3]:omitted.append(z[0]);continue
  core=set(sum(R,[]));vertices=sorted({(R[0][x],R[1][x]) for x in core})
  vertex={x:j for j,v in enumerate(vertices) for x in v}
  types=[(vertex[R[0][x]],vertex[R[2][x]]) for x in range(s)]
  freq=collections.Counter(types);tail=[x for x in range(s) if x not in core];count=0
  for sigma in itertools.product(range(len(vertices)),repeat=len(vertices)):
   number=1
   for x in tail:number*=freq[sigma[types[x][0]],sigma[types[x][1]]]
   count+=number
  cost.append({'right_index':z[0],'centralizer_maps':count})
 q=IN/f'p5_no_fixed_s{s}.tsv';word=''.join(rows)
 if q.exists():assert q.read_text()==word
 else:q.write_text(word)
 assert len(rows)==(31 if s==8 else 62)
 inputs.append({'states':s,'source_band_input':str(p),'source_band_sha256':sha(p),
  'input':str(q),'input_sha256':sha(q),'no_fixed_normal_forms':len(rows),
  'row_independent_indices':omitted,'remaining_right_forms':len(cost),
  'exact_centralizer_counts':cost,'maximum_centralizer':max(x['centralizer_maps'] for x in cost),
  'all_state_permutations':math.factorial(s),'not_materialized_transformation_space':s**s})

derivations=[]
def derive(oldname,newname,changes):
 oldpath=C/oldname;old=oldpath.read_text();text=old;used=[]
 for a,b,count in changes:
  assert text.count(a)==count,(oldname,a[:100],text.count(a),count)
  text=text.replace(a,b);used.append({'old':a,'new':b,'occurrences':count})
 p=C/newname;p.write_text(text)
 derivations.append({'old_path':str(oldpath),'old_sha256':hashlib.sha256(old.encode()).hexdigest(),
  'new_path':str(p),'new_sha256':sha(p),'changes':used})
gate='else if(fixed==0&&int(core.size())==S)gate="full_regular_core_wedge";'
newgate=gate+'else if(fixed==0&&R[0]==R[2]&&R[1]==R[3])gate="row_independent_core";'
oldcomposition='need(E<=5000,"centralizer memory bound");vector<vector<int>>C(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(encode(mul(ends[a],ends[b])));'
newcomposition=r'''vector<vector<int>>C;if(E<=2000){C.assign(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(encode(mul(ends[a],ends[b])));}
  unordered_map<uint64_t,int>product_cache;
  auto compose=[&](int a,int b){if(!C.empty())return C[a][b];uint64_t key=uint64_t(a)*E+b;auto it=product_cache.find(key);if(it!=product_cache.end())return it->second;int v=index.at(encode(mul(ends[a],ends[b])));if(product_cache.size()>=1048576)product_cache.clear();product_cache.emplace(key,v);return v;};'''
derive('p5_mixed_eighteen.cpp','p5_nine_bisets.cpp',[
 ('// Fresh mixed-five P5-source scopes on7 or8 states, with explicitly recorded',
  '// Fresh no-fixed P5-source8-state control and9-state scope, with explicitly recorded',1),
 ('#include <functional>','#include <functional>\n#include <unordered_map>',1),
 ('using F=array<int,8>;','using F=array<int,9>;',1),
 ('need((S==7||S==8)&&N==5,"mixed-five scope");','need((S==8||S==9)&&N==4,"P5 nine-state scope/control");',1),
 ('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back','if(c>1)targets.push_back',1),
 (' F id{};iota(id.begin(),id.begin()+S,0);',' need(rights.size()==size_t(S==8?31:62),"complete no-fixed right catalog");\n F id{};iota(id.begin(),id.begin()+S,0);',1),
 ('for(auto&f:R)for(int x=0;x<S;++x)core.insert(f[x]);bool trivial=',
  'for(auto&f:R)for(int x=0;x<S;++x)core.insert(f[x]);need(fixed==0,"no fixed right state");bool trivial=',1),
 (gate,newgate,1),('for(int j=S;j<8;++j)','for(int j=S;j<9;++j)',1),
 (oldcomposition,newcomposition,1),('f=C[v[a]][v[b]]','f=compose(v[a],v[b])',1),
 ('nonprojective_targets_excluding_double_P5','nonprojective_targets',1)])

oldcomposition='Mat C(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(code(product(ends[a],ends[b])));'
newcomposition=r'''Mat C;if(E<=2000){C.assign(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(code(product(ends[a],ends[b])));}
  unordered_map<uint64_t,int>product_cache;
  auto compose=[&](int a,int b){if(!C.empty())return C[a][b];uint64_t key=uint64_t(a)*E+b;auto it=product_cache.find(key);if(it!=product_cache.end())return it->second;int value=index.at(code(product(ends[a],ends[b])));if(product_cache.size()>=1048576)product_cache.clear();product_cache.emplace(key,value);return value;};'''
derive('p5_mixed_eighteen_check.cpp','p5_nine_scope_check.cpp',[
 ('// Independent mixed-five7/8-state scope checker. Endomorphisms are',
  '// Independent no-fixed P5-source8-state control and9-state scope checker. Endomorphisms are',1),
 ('using F=array<int,8>;','using F=array<int,9>;',1),
 ('ck((S==7||S==8)&&N==5,"mixed-five profile");','ck((S==8||S==9)&&N==4,"P5 nine-state scope/control");',1),
 ('ck(rights.size()==vector<int>({0,1,3,6,17,44,130,383,1212})[S],"right count");',
  'ck(rights.size()==size_t(S==8?31:62),"complete no-fixed right count");',1),
 ('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back','if(c>1)targets.push_back',1),
 ('++fixed;bool trivial=','++fixed;ck(fixed==0,"no fixed right state");bool trivial=',1),
 (gate,newgate,1),('array<int,8>vertex','array<int,9>vertex',1),
 ('array<array<int,2>,8>type','array<array<int,2>,9>type',1),
 (oldcomposition,newcomposition,1),('C[v[x]][v[y]]!=v[M[x][y]]','compose(v[x],v[y])!=v[M[x][y]]',1)])
result={'status':'SEPARATE_P5_NINE_INPUT_COST_AND_SOURCE_DERIVATION',
 'inputs':inputs,'source_derivations':derivations,
 'proofs':[{'path':str(ROOT/'monoid'/x),'sha256':sha(ROOT/'monoid'/x)} for x in [
 'sections_p5_row_independent.tex','sections_two_object18_orientation.tex','sections_oriented18_computation.tex']],
 'scope_note':'N4 opposite catalog only, all six nonprojective-right monoids. The S8 case is a17-arrow regression; S9 is the separate18-arrow budget. Endomorphisms are constructed by point closure in the producer and by core maps in the independent checker, never by materializing9^9 transformations. Product-cache eviction merely recomputes exact products.'}
(OUT/'p5_nine_engine_inputs_derivation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'costs':[{k:d[k] for k in ['states','remaining_right_forms','maximum_centralizer']} for d in inputs]}))
