#!/usr/bin/env python3
"""Preserve both V19 checkers and add independent literal generated-graph BFS."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20')
def info(p):
 b=p.read_bytes();return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def derive(language,parent_name,dest_name,fragment_name,expected):
 parent=OWN/'code'/parent_name;dest=OWN/'code'/dest_name;fragment=OWN/'code'/fragment_name
 assert info(parent)['sha256']==expected
 source=parent.read_text();changes=[]
 def replace(before,after):
  nonlocal source
  assert source.count(before)==1,(language,before,source.count(before))
  source=source.replace(before,after);changes.append({'before':before,'after':after})
 if language=='python':
  replace('Independent BFS/literal-boundary check of v19 short restriction prefixes.',
          'Independent V20 literal-generated-graph and V19 prefix checker.')
  replace('All graph vertices and all literal raw suffix completions are retained.',
          'Every declared full or generated vertex set and all raw completions are checked.')
  replace('def check_record(record,expected_arrows=None):',fragment.read_text()+'\ndef check_record(record,expected_arrows=None):')
  replace('tree=False;forest=None;restriction=None;restriction_side=None;side=None',
          'tree=False;forest=None;restriction=None;restriction_side=None;generated=None;side=None')
  replace("    require(side is not None and record['connected_graph']==side,\n            'singleton/tree/forest/restriction full priority')",
          "    if side is None:\n        candidate=generated_graphs(h,p,q,r)\n        if candidate['generated_component_counts'][0]==1:side='03';generated=candidate\n        elif candidate['generated_component_counts'][1]==1:side='14';generated=candidate\n    require(side is not None and record['connected_graph']==side,\n            'singleton/tree/forest/restriction/generated full priority')")
  replace("    missing=[p.count(-1),q.count(-1),r.count(-1)]",
          "    generated_fields=['generated_long_gate','generated_vertex_counts','generated_component_counts']\n    if generated is not None:\n        require(record.get('generated_long_gate')is True,'explicit generated-long flag')\n        for name,values in generated.items():\n            require(integer_list(record.get(name),2)and record[name]==values,'actual '+name)\n    else:require(not any(name in record for name in generated_fields),'no generated fields on an older winner')\n    missing=[p.count(-1),q.count(-1),r.count(-1)]")
  replace('    return actual\n',"    if generated is not None:actual['generated_long_gate']=True;actual.update(generated)\n    return actual\n")
  replace('graphs=Counter();trees=Counter();forests=Counter();restrictions=Counter();inputs=[];',
          'graphs=Counter();trees=Counter();forests=Counter();restrictions=Counter();generated=Counter();inputs=[];')
  replace("'short_forest03_pruned','short_forest14_pruned','short_restriction03_pruned','short_restriction14_pruned']",
          "'short_forest03_pruned','short_forest14_pruned','short_restriction03_pruned','short_restriction14_pruned',\n           'generated_long03_pruned','generated_long14_pruned']")
  replace("                if actual.get('short_restriction_gate'):restrictions[side]+=1;row['short_restriction'+side+'_pruned']+=1",
          "                if actual.get('short_restriction_gate'):restrictions[side]+=1;row['short_restriction'+side+'_pruned']+=1\n                if actual.get('generated_long_gate'):generated[side]+=1;row['generated_long'+side+'_pruned']+=1")
  replace("            'gate_version':'v19_singleton_tree_forest_or_short_cycle_filling',",
          "            'generated_long03_pruned':generated['03'],'generated_long14_pruned':generated['14'],\n            'gate_version':'v20_with_generated_long_connectivity',")
  replace('completed-short-map forest and explicit short-cycle filling gates,',
          'completed-short-map forest, explicit short-cycle filling and generated-long connectivity gates,')
 else:
  replace('// Independent v19 BFS and literal-boundary short-restriction prefix checker.',
          '// Independent V20 tagged-generated-vertex BFS and earlier prefix checker.')
  replace('struct PrefixChecked {Json actual;',fragment.read_text()+'struct PrefixChecked {Json actual;')
  replace('bool tree=false,forest=false,restriction=false;};',
          'bool tree=false,forest=false,restriction=false,generated=false;};')
  replace('bool tree=false,forest=false,restriction=false;string graph,restriction_side;ImageForest forest_data;RestrictionData restriction_result;',
          'bool tree=false,forest=false,restriction=false,generated=false;string graph,restriction_side;ImageForest forest_data;RestrictionData restriction_result;GeneratedGraphData generated_result;')
  replace(' require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton/tree/forest/restriction full priority");',
          ' if(graph.empty()){\n  auto found=generated_graphs(profile,P,Q,R);\n  if(found.counts[0]==1){graph="03";generated=true;generated_result=found;}\n  else if(found.counts[1]==1){graph="14";generated=true;generated_result=found;}\n }\n require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton/tree/forest/restriction/generated full priority");')
  replace(' vector<int>missing{int(std::count(P.begin(),P.end(),-1))',
          ' if(generated){\n  const auto&flag=record.at("generated_long_gate");require(flag.kind==Json::Bool&&flag.integer==1,"explicit generated-long flag");\n  require(numbers(record.at("generated_vertex_counts"))==generated_result.vertices,"actual generated vertex counts");\n  require(numbers(record.at("generated_component_counts"))==generated_result.counts,"actual generated component counts");\n }else for(const auto&name:{"generated_long_gate","generated_vertex_counts","generated_component_counts"})require(record.object.find(name)==record.object.end(),"no generated fields on an older winner");\n vector<int>missing{int(std::count(P.begin(),P.end(),-1))')
  replace(' return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree,forest,restriction};',
          ' if(generated){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["generated_long_gate"]=flag;\n  actual["generated_vertex_counts"]=integers(generated_result.vertices);actual["generated_component_counts"]=integers(generated_result.counts);}\n return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree,forest,restriction,generated};')
  replace('restriction03=0,restriction14=0;BigNatural raw;',
          'restriction03=0,restriction14=0,generated03=0,generated14=0;BigNatural raw;')
  replace('    row.raw.add(actual.raw);total.raw.add(actual.raw);',
          '    if(actual.generated){if(actual.graph=="03"){++row.generated03;++total.generated03;}else{++row.generated14;++total.generated14;}}\n    row.raw.add(actual.raw);total.raw.add(actual.raw);')
  replace('result["gate_version"]=Json("v19_singleton_tree_forest_or_short_cycle_filling");',
          'result["generated_long03_pruned"]=Json(int64_t(total.generated03));result["generated_long14_pruned"]=Json(int64_t(total.generated14));result["gate_version"]=Json("v20_with_generated_long_connectivity");')
  replace('row["short_restriction14_pruned"]=Json(int64_t(v.restriction14));row["partial_raw_short_completions"]',
          'row["short_restriction14_pruned"]=Json(int64_t(v.restriction14));row["generated_long03_pruned"]=Json(int64_t(v.generated03));row["generated_long14_pruned"]=Json(int64_t(v.generated14));row["partial_raw_short_completions"]')
  replace('completed-short-map forest and explicit short-cycle filling gates,',
          'completed-short-map forest, explicit short-cycle filling and generated-long connectivity gates,')
 with dest.open('x')as f:f.write(source)
 return {'language':language,'parent':info(parent),'source':info(dest),'fragment':info(fragment),'changes':changes}
items=[derive('python','check_partial_restrictions_v19.py','check_partial_generated_v20.py','generated_graph_checker_python_fragment.py','38182d54dea132edcea2ad7be75fe4e27f3bf44946de95c9af04490fcdb3d03d'),
       derive('cpp','check_partial_restrictions_v19.cpp','check_partial_generated_v20.cpp','generated_graph_checker_cpp_fragment.txt','b79b8f582889df074b1b0222ba0c97a52909430764c19eccd39ade405bf94afa')]
out={'status':'FROZEN_V20_INDEPENDENT_GENERATED_PREFIX_CHECKERS','utc':datetime.now(timezone.utc).isoformat(),
     'deriver':info(Path(__file__)),'schema':info(OWN/'notes/generated_graph_schema_v20.md'),
     'proof':info(OWN/'notes/generated_subcategory_graphs.tex'),'items':items,
     'scope':'Literal tagged vertices plus BFS, independent of producer full-index active-set DSU. Every old checker algorithm and old ordered output is preserved. Actual counts for both eligible graphs, complete-base requirements, all ten winner priorities, tag absence on older gates and raw prefix arithmetic are checked.'}
with (WORK/'prefix_checkers_derivation.json').open('x')as f:f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps([{'language':x['language'],'changes':len(x['changes']),'source_sha256':x['source']['sha256']}for x in items]))
