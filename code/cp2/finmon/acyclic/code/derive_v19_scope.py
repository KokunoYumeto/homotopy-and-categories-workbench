#!/usr/bin/env python3
"""Exact independent scope/binder extension for explicit restriction certificates."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic';WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent=OWN/'code/audit_scope_v18.py';target=OWN/'code/audit_scope_v19.py'
assert sha(parent)=='3ad3f710160d5a931e7f7830bcfcfe4094293a7db0b03a2442c4722d7021554c'
source=parent.read_text();changes=[]
def replace(before,after,count=1):
 global source
 assert source.count(before)==count,(before,source.count(before),count)
 source=source.replace(before,after);changes.append({'before':before,'after':after,'occurrences':count})
replace('Join the full v18 profile scope','Join the full v19 profile scope')
replace("        'short_forest14_pruned': 'short_forest14_pruned',",
        "        'short_forest14_pruned': 'short_forest14_pruned',\n        'short_restriction03_pruned': 'short_restriction03_pruned',\n        'short_restriction14_pruned': 'short_restriction14_pruned',")
replace("'v18_singleton_two_component_or_complete_short_forest'","'v19_singleton_tree_forest_or_short_cycle_filling'")
replace("'short_forest03_pruned', 'short_forest14_pruned'):","'short_forest03_pruned', 'short_forest14_pruned', 'short_restriction03_pruned', 'short_restriction14_pruned'):")
replace("        'short_forest14_pruned': row['short_forest14_pruned'],",
        "        'short_forest14_pruned': row['short_forest14_pruned'],\n        'short_restriction03_pruned': row['short_restriction03_pruned'],\n        'short_restriction14_pruned': row['short_restriction14_pruned'],")
replace("'short_forest03_pruned', 'short_forest14_pruned', 'partial_raw_short_completions')}",
        "'short_forest03_pruned', 'short_forest14_pruned', 'short_restriction03_pruned', 'short_restriction14_pruned', 'partial_raw_short_completions')}")
replace("            assert row['tree_stalk'+side+'_pruned'] + row['short_forest'+side+'_pruned'] <= row['partial_long'+side+'_pruned']",
        "            assert row['short_restriction'+side+'_pruned'] >= 0\n            assert row['tree_stalk'+side+'_pruned'] + row['short_forest'+side+'_pruned'] + row['short_restriction'+side+'_pruned'] <= row['partial_long'+side+'_pruned']")
replace('check_partial_short_forests_v18.py','check_partial_restrictions_v19.py',2)
replace('check_partial_short_forests_v18_fixed.cpp','check_partial_restrictions_v19.cpp',2)
replace('PASS_FULL_V18_CPP_PYTHON_AND_FROZEN_V16_PREFIX_REGRESSION','PASS_FULL_V19_CPP_PYTHON_AND_FROZEN_V18_PREFIX_REGRESSION')
replace("['old_v16_30', 'actual_v18_30']","['old_v18_30', 'actual_v19_30']")
replace('satisfying the singleton, exactly-two-component tree-stalk or completed-short-map forest predicate with correct six-way priority',
        'satisfying the singleton, exactly-two-component tree-stalk, completed-short-map forest or explicit short-cycle filling predicate with correct eight-way priority')
assert not target.exists();target.write_text(source)
r={'status':'FROZEN_INDEPENDENT_V19_SCOPE_EXTENSION','parent':str(parent),'parent_sha256':sha(parent),'source':str(target),'source_sha256':sha(target),'changes':changes,'derivation_source_sha256':sha(Path(__file__)),'scope':'Only new restriction subset counters, independent matrix-certificate checker version/bindings and proof description change; the complete profile enumeration and all old predicates remain byte-identical.'}
p=WORK/'scope_derivation.json';assert not p.exists();p.write_text(json.dumps(r,indent=2)+'\n')
parent=OWN/'code/bind_v18_complete_provenance.py';target=OWN/'code/bind_v19_complete_provenance.py'
assert sha(parent)=='2ae6929b312ee4814799dd598452686da76125692d60b7106376ff4f3a2a6f95'
source=parent.read_text();changes=[]
replace('complete v18 scope','complete v19 scope')
replace('FROZEN_V18_COMPLETE_SHORT_FOREST_DERIVATIVE','FROZEN_V19_PARTIAL_SHORT_RESTRICTION_DERIVATIVE')
replace('search_five_v18.cpp','search_five_v19.cpp')
replace('search_five_v17.cpp','search_five_v18.cpp')
replace("    ","    ",0) if False else None
replace(" derivation=check_item(m['derivation_source']);schema=check_item(m['schema'])",
        " parent_manifest=check_item(m['parent_source_manifest'])\n derivation=check_item(m['derivation_source']);schema=check_item(m['schema'])")
replace("'two_binary_stalks_five_labels.tex','short_map_forest.tex'}",
        "'two_binary_stalks_five_labels.tex','short_map_forest.tex','partial_short_restriction.tex'}")
replace('audit_scope_v18.py','audit_scope_v19.py')
replace('derive_v18_scope.py','derive_v19_scope.py')
replace('FROZEN_INDEPENDENT_BFS_V18_PREFIX_CHECKER','FROZEN_INDEPENDENT_LITERAL_ROW_KERNEL_V19_PREFIX_CHECKER')
replace("'derivation_source','binary','build_launch','build_exit']","'derivation_source','binary','build_launch','build_exit','fragment']")
replace(" assert cd['source']['sha256']==scope['partial_prefix_checker']['checker_sha256']",''' assert cd['source']['sha256']==scope['partial_prefix_checker']['checker_sha256']
 python_derivation_path=work/'python_checker_derivation.json';pd=json.loads(python_derivation_path.read_text())
 assert pd['status']=='FROZEN_LITERAL_ROW_KERNEL_PYTHON_V19_CHECKER'
 assert pd['parent_sha256']==sha(Path(pd['parent'])) and pd['source_sha256']==sha(Path(pd['source']))
 assert pd['source_sha256']==cd['python_checker']['sha256']
 pytext=Path(pd['parent']).read_text()
 for edit in pd['changes']:
  assert pytext.count(edit['before'])==1;pytext=pytext.replace(edit['before'],edit['after'])
 assert pytext.encode()==Path(pd['source']).read_bytes()
 assert pd['fragment_source_sha256']==sha(OWN/'code/restriction_checker_python_fragment.py')
 assert pd['derivation_source_sha256']==sha(OWN/'code/derive_restriction_python_v19.py')''')
replace('PASS_COMPLETE_V18_SCOPE_AND_PROVENANCE','PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE')
replace("'source_derivation':derivation,'schema':schema,","'source_derivation':derivation,'parent_source_manifest':parent_manifest,'schema':schema,")
replace("'independent_checker_derivation':bound(checker_derivation_path),",
        "'independent_checker_derivation':bound(checker_derivation_path),'python_checker_derivation':bound(python_derivation_path),")
assert not target.exists();target.write_text(source)
r={'status':'FROZEN_V19_PROVENANCE_BINDER_EXTENSION','parent':str(parent),'parent_sha256':sha(parent),'source':str(target),'source_sha256':sha(target),'changes':changes,'derivation_source_sha256':sha(Path(__file__))}
p=WORK/'provenance_derivation.json';assert not p.exists();p.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'scope_sha256':sha(OWN/'code/audit_scope_v19.py'),'binder_sha256':sha(target)}))
