#!/usr/bin/env python3
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
parent=OWN/'code/check_partial_short_forests_v18_fixed.cpp';fragment=OWN/'code/restriction_checker_cpp_fragment.txt'
target=OWN/'code/check_partial_restrictions_v19.cpp';support=ROOT/'monoid/code/check_universal_short_prunes.cpp'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(parent)=='9d50fd58426f901d98345023697baefa7b494334bc749bb2efde81eb2c87cd70'
source=parent.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before));source=source.replace(before,after);changes.append({'before':before,'after':after})
replace('// Independent v18 BFS checker for singleton/tree/complete-short-forest prefix certificates.',
        '// Independent v19 BFS and literal-boundary short-restriction prefix checker.')
replace('struct PrefixChecked {Json actual;vector<int>prefix,profile;string graph;BigNatural raw;bool tree=false,forest=false;};',
        fragment.read_text()+'\nstruct PrefixChecked {Json actual;vector<int>prefix,profile;string graph;BigNatural raw;bool tree=false,forest=false,restriction=false;};')
replace('bool tree=false,forest=false;string graph;ImageForest forest_data;',
        'bool tree=false,forest=false,restriction=false;string graph,restriction_side;ImageForest forest_data;RestrictionData restriction_result;')
replace(' require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton03/singleton14/tree03/tree14/forest03/forest14 priority");',r'''
 if(graph.empty()&&std::find(P.begin(),P.end(),-1)==P.end()){
  auto found=restriction_data(A,B,C,U,V,P,Q,true);if(found.eligible){graph="03";restriction=true;restriction_side="012";restriction_result=std::move(found);}
 }
 if(graph.empty()&&std::find(R.begin(),R.end(),-1)==R.end()){
  auto found=restriction_data(B,C,D,V,W,Q,R,false);if(found.eligible){graph="14";restriction=true;restriction_side="234";restriction_result=std::move(found);}
 }
 require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton/tree/forest/restriction full priority");''')
replace(' vector<int>missing{int(std::count(P.begin(),P.end(),-1)),',r'''
 Json restriction_checks;
 if(restriction)restriction_checks=verify_restriction_certificate(record,restriction_result,restriction_side);
 else for(const auto&name:{"short_restriction_gate","restriction_side","chain_dimensions","known_triples","cycle_basis_and_fillings"})require(record.object.find(name)==record.object.end(),"no restriction fields on an older winner");
 vector<int>missing{int(std::count(P.begin(),P.end(),-1)),''')
replace(' return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree,forest};',r'''
 if(restriction){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["short_restriction_gate"]=flag;
  actual["restriction_side"]=Json(restriction_side);actual["chain_dimensions"]=integers(restriction_result.dimensions);
  actual["known_triples"]=Json(int64_t(restriction_result.known));actual["restriction_certificate_checks"]=restriction_checks;}
 return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree,forest,restriction};''')
replace('forest03=0,forest14=0;BigNatural raw;','forest03=0,forest14=0,restriction03=0,restriction14=0;BigNatural raw;')
replace('    if(actual.forest){if(actual.graph=="03"){++row.forest03;++total.forest03;}else{++row.forest14;++total.forest14;}}',
        '    if(actual.forest){if(actual.graph=="03"){++row.forest03;++total.forest03;}else{++row.forest14;++total.forest14;}}\n    if(actual.restriction){if(actual.graph=="03"){++row.restriction03;++total.restriction03;}else{++row.restriction14;++total.restriction14;}}')
replace('result["gate_version"]=Json("v18_singleton_two_component_or_complete_short_forest");',
        'result["short_restriction03_pruned"]=Json(int64_t(total.restriction03));result["short_restriction14_pruned"]=Json(int64_t(total.restriction14));result["gate_version"]=Json("v19_singleton_tree_forest_or_short_cycle_filling");')
replace('row["short_forest14_pruned"]=Json(int64_t(v.forest14));row["partial_raw_short_completions"]',
        'row["short_forest14_pruned"]=Json(int64_t(v.forest14));row["short_restriction03_pruned"]=Json(int64_t(v.restriction03));row["short_restriction14_pruned"]=Json(int64_t(v.restriction14));row["partial_raw_short_completions"]')
replace('among singleton, two-component tree and completed-short-map forest gates',
        'among singleton, two-component tree, completed-short-map forest and explicit short-cycle filling gates')
assert not target.exists();target.write_text(source)
binary=WORK/'check_partial_restrictions_v19';assert not binary.exists()
argv=['g++','-std=c++20','-O1',str(target),'-lz','-lcrypto','-o',str(binary)]
(WORK/'checker_build_launch.json').write_text(json.dumps({'argv':argv,'source':bind(target),'support':bind(support)},indent=2)+'\n')
with (WORK/'checker_build.stdout').open('xb')as out,(WORK/'checker_build.stderr').open('xb')as err:
 rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
(WORK/'checker_build_exit.json').write_text(json.dumps({'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()},indent=2)+'\n');assert rc==0
r={'status':'FROZEN_INDEPENDENT_LITERAL_ROW_KERNEL_V19_PREFIX_CHECKER','utc':datetime.now(timezone.utc).isoformat(),
 'parent':bind(parent),'source':bind(target),'support':bind(support),'python_checker':bind(OWN/'code/check_partial_restrictions_v19.py'),
 'fragment':bind(fragment),'derivation_source':bind(Path(__file__)),'changes':changes,'binary':bind(binary),'compile_argv':argv,
 'build_launch':bind(WORK/'checker_build_launch.json'),'build_exit':bind(WORK/'checker_build_exit.json')}
p=WORK/'checker_derivation.json';assert not p.exists();p.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'status':r['status'],'source_sha256':sha(target),'binary_sha256':sha(binary)}))
