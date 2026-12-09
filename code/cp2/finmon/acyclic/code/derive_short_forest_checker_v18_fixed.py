#!/usr/bin/env python3
"""Freeze a BFS-based C++ prefix checker extension, with an exact source diff."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
PARENT=ROOT/'monoid/code/check_partial_long_prunes_v16.cpp'
DEST=ROOT/'acyclic/code/check_partial_short_forests_v18_fixed.cpp'
SUPPORT=ROOT/'monoid/code/check_universal_short_prunes.cpp'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(PARENT)=='d008e50fafe53a54edc8024fdd2458f72f933b707a518c2d71e2d5ba32a061e6'
assert sha(SUPPORT)=='ec095097884440b6bc3d1ab44c38c6e66ec84d930c3faec3ff63f124f13d9492'
source=PARENT.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before))
 source=source.replace(before,after);changes.append({'before':before,'after':after})

replace('// Independent v16 fast checker for singleton/tree-stalk partial prefix certificates.',
        '// Independent v18 BFS checker for singleton/tree/complete-short-forest prefix certificates.')
replace('#include "check_universal_short_prunes.cpp"',
        '#include "../../monoid/code/check_universal_short_prunes.cpp"\n#include <set>')
replace('struct PrefixChecked {Json actual;vector<int>prefix,profile;string graph;BigNatural raw;bool tree=false;};',r'''
struct ImageForest {int vertices=0,edges=0,count=0;bool valid=false;};
ImageForest image_forest(int vertices,const vector<vector<int>>&images){
 std::set<std::pair<int,int>>simple;
 for(const auto&image:images){
  std::set<int>values(image.begin(),image.end());require(values.size()<=2,"short image cardinality at most two");
  for(int v:values)require(v>=0&&v<vertices,"short image vertex range");
  if(values.size()==2)simple.emplace(*values.begin(),*values.rbegin());
 }
 vector<std::pair<int,int>>edges(simple.begin(),simple.end());
 int count=components(vertices,edges).second;
 require(edges.size()<size_t(INT_MAX),"simple short edge count bound");
 return{vertices,int(edges.size()),count,int(edges.size())==vertices-count};
}
struct PrefixChecked {Json actual;vector<int>prefix,profile;string graph;BigNatural raw;bool tree=false,forest=false;};''')
replace('int A=profile[0],U=profile[1],B=profile[4],V=profile[5],C=profile[7],W=profile[8],D=profile[9];',
        'int A=profile[0],U=profile[1],L=profile[2],B=profile[4],V=profile[5],H=profile[6],C=profile[7],W=profile[8],D=profile[9];')
replace('bool tree=false;string graph;','bool tree=false,forest=false;string graph;ImageForest forest_data;')
replace(' require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton03/singleton14/tree03/tree14 priority");',r'''
 if(graph.empty()&&A<=2&&L<=2&&std::find(P.begin(),P.end(),-1)==P.end()){
  vector<vector<int>>images;for(int b=0;b<B;++b){vector<int>image;for(int a=0;a<A;++a)image.push_back(P[a*B+b]);images.push_back(std::move(image));}
  auto found=image_forest(U,images);if(found.valid){graph="03";forest=true;forest_data=found;}
 }
 if(graph.empty()&&D<=2&&H<=2&&std::find(R.begin(),R.end(),-1)==R.end()){
  vector<vector<int>>images;for(int c=0;c<C;++c){vector<int>image;for(int d=0;d<D;++d)image.push_back(R[c*D+d]);images.push_back(std::move(image));}
  auto found=image_forest(W,images);if(found.valid){graph="14";forest=true;forest_data=found;}
 }
 require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton03/singleton14/tree03/tree14/forest03/forest14 priority");''')
replace(' }else require(flag==record.object.end(),"singleton record has no tree flag");',
        ' }else require(flag==record.object.end(),"non-tree winner has no tree flag");')
replace(' if(declared_counts!=record.object.end())require(numbers(declared_counts->second)==vector<int>{count03,count14},"actual known graph component counts");',r'''
 if(declared_counts!=record.object.end())require(numbers(declared_counts->second)==vector<int>{count03,count14},"actual known graph component counts");
 if(forest){
  auto tag=record.object.find("short_forest_gate");require(tag!=record.object.end()&&tag->second.kind==Json::Bool&&tag->second.integer==1,"explicit completed-short-forest flag");
  require(record.at("forest_vertices").num()==forest_data.vertices,"actual forest vertices");
  require(record.at("forest_edges").num()==forest_data.edges,"actual forest edges");
  require(record.at("forest_components").num()==forest_data.count,"actual forest components");
 }else for(const auto&name:{"short_forest_gate","forest_vertices","forest_edges","forest_components"})require(record.object.find(name)==record.object.end(),"no forest fields on an older winner");''')
replace(' return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree};',r'''
 if(forest){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["short_forest_gate"]=flag;
  actual["forest_vertices"]=Json(int64_t(forest_data.vertices));actual["forest_edges"]=Json(int64_t(forest_data.edges));actual["forest_components"]=Json(int64_t(forest_data.count));}
 return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree,forest};''')
replace('struct PrefixTotals {U64 records=0,graph03=0,graph14=0,tree03=0,tree14=0;BigNatural raw;};',
        'struct PrefixTotals {U64 records=0,graph03=0,graph14=0,tree03=0,tree14=0,forest03=0,forest14=0;BigNatural raw;};')
replace('  auto start=std::chrono::steady_clock::now();map<vector<int>,vector<int>>last;',
        '  require(!fs::exists(output),"preserve existing receipt");if(!details.empty())require(!fs::exists(details),"preserve existing detail stream");\n  auto start=std::chrono::steady_clock::now();map<vector<int>,vector<int>>last;')
replace('    if(actual.tree){if(actual.graph=="03"){++row.tree03;++total.tree03;}else{++row.tree14;++total.tree14;}}',
        '    if(actual.tree){if(actual.graph=="03"){++row.tree03;++total.tree03;}else{++row.tree14;++total.tree14;}}\n    if(actual.forest){if(actual.graph=="03"){++row.forest03;++total.forest03;}else{++row.forest14;++total.forest14;}}')
replace('result["gate_version"]=Json("v16_singleton_or_two_component_tree_stalk");',
        'result["short_forest03_pruned"]=Json(int64_t(total.forest03));result["short_forest14_pruned"]=Json(int64_t(total.forest14));result["gate_version"]=Json("v18_singleton_two_component_or_complete_short_forest");')
replace('row["tree_stalk14_pruned"]=Json(int64_t(v.tree14));row["partial_raw_short_completions"]',
        'row["tree_stalk14_pruned"]=Json(int64_t(v.tree14));row["short_forest03_pruned"]=Json(int64_t(v.forest03));row["short_forest14_pruned"]=Json(int64_t(v.forest14));row["partial_raw_short_completions"]')
replace('source_file.parent_path()/"check_universal_short_prunes.cpp"',
        'source_file.parent_path()/"../../monoid/code/check_universal_short_prunes.cpp"')
replace('Every supplied prefix is legal, satisfies the singleton or two-component tree-stalk graph gate, is exactly counted and prefix-free within its profile.',
        'Every supplied prefix is legal, satisfies its priority winner among singleton, two-component tree and completed-short-map forest gates, is exactly counted and prefix-free within its profile.')
assert not DEST.exists();DEST.write_text(source)
binary=WORK/'check_partial_short_forests_v18_fixed';assert not binary.exists()
command=['g++','-std=c++20','-O1',str(DEST),'-lz','-lcrypto','-o',str(binary)]
launch={'argv':command,'checker_source':bind(DEST),'support':bind(SUPPORT),'utc':datetime.now(timezone.utc).isoformat()}
(WORK/'checker_build_fixed_launch.json').write_text(json.dumps(launch,indent=2)+'\n')
with (WORK/'checker_build_fixed.stdout').open('xb')as out,(WORK/'checker_build_fixed.stderr').open('xb')as err:
 rc=subprocess.run(command,cwd=ROOT,stdout=out,stderr=err).returncode
(WORK/'checker_build_fixed_exit.json').write_text(json.dumps({'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()},indent=2)+'\n')
assert rc==0
result={'status':'FROZEN_INDEPENDENT_BFS_V18_PREFIX_CHECKER','utc':datetime.now(timezone.utc).isoformat(),
 'parent':bind(PARENT),'source':bind(DEST),'support':bind(SUPPORT),'python_checker':bind(ROOT/'acyclic/code/check_partial_short_forests_v18.py'),
 'derivation_source':bind(Path(__file__)),'changes':changes,'binary':bind(binary),'compile_argv':command,
 'build_launch':bind(WORK/'checker_build_fixed_launch.json'),'build_exit':bind(WORK/'checker_build_fixed_exit.json'),
 'scope':'Source extension of the independent frozen v16 checker; complete short image graphs checked by all-vertex BFS and the simple-graph Euler equation, not producer DSU. No producer source or algorithm is imported.'}
target=WORK/'checker_derivation.json';assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'source_sha256':sha(DEST),'binary_sha256':sha(binary),'derivation_sha256':sha(target)}))
