#!/usr/bin/env python3
"""Derive V20 scope/provenance and closed-control joins without old-file edits."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20')
def info(p):return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def transform(parent_name,dest_name,edit):
 parent=OWN/'code'/parent_name;dest=OWN/'code'/dest_name;source=parent.read_text();changes=[]
 def replace(before,after,occurrences=1):
  nonlocal source
  assert source.count(before)==occurrences,(parent_name,before,source.count(before),occurrences)
  source=source.replace(before,after);changes.append({'before':before,'after':after,'occurrences':occurrences})
 edit(replace,source)
 with dest.open('x')as f:f.write(source)
 return {'parent':str(parent),'parent_sha256':info(parent)['sha256'],'source':str(dest),'source_sha256':info(dest)['sha256'],
         'derivation_source_sha256':info(Path(__file__))['sha256'],'changes':changes}
def scope(replace,old):
 replace('full v19 profile scope','full v20 profile scope')
 replace("        'short_restriction14_pruned': 'short_restriction14_pruned',",
         "        'short_restriction14_pruned': 'short_restriction14_pruned',\n        'generated_long03_pruned': 'generated_long03_pruned',\n        'generated_long14_pruned': 'generated_long14_pruned',")
 replace("'v19_singleton_tree_forest_or_short_cycle_filling'","'v20_with_generated_long_connectivity'")
 replace("'short_restriction03_pruned', 'short_restriction14_pruned'",
         "'short_restriction03_pruned', 'short_restriction14_pruned', 'generated_long03_pruned', 'generated_long14_pruned'",2)
 replace("        'short_restriction14_pruned': row['short_restriction14_pruned'],",
         "        'short_restriction14_pruned': row['short_restriction14_pruned'],\n        'generated_long03_pruned': row['generated_long03_pruned'],\n        'generated_long14_pruned': row['generated_long14_pruned'],")
 replace("            assert row['short_restriction'+side+'_pruned'] >= 0",
         "            assert row['short_restriction'+side+'_pruned'] >= 0\n            assert row['generated_long'+side+'_pruned'] >= 0")
 replace("row['short_restriction'+side+'_pruned'] <= row['partial_long'+side+'_pruned']",
         "row['short_restriction'+side+'_pruned'] + row['generated_long'+side+'_pruned'] <= row['partial_long'+side+'_pruned']")
 for lang in ('py','cpp'):
  before='acyclic/code/check_partial_restrictions_v19.'+lang
  replace(before,'acyclic/code/check_partial_generated_v20.'+lang,old.count(before))
 replace('PASS_FULL_V19_CPP_PYTHON_AND_FROZEN_V18_PREFIX_REGRESSION','PASS_FULL_V20_CPP_PYTHON_AND_FROZEN_V19_PREFIX_REGRESSION')
 replace("'checker_derivation', 'frozen_old_receipt', 'controls']:","'checker_derivation', 'frozen_old_receipt', 'controls', 'checker_build']:")
 replace("['old_v18_30', 'actual_v19_30']","['old_v19_30', 'actual_v20_30']")
 replace('completed-short-map forest or explicit short-cycle filling predicate with correct eight-way priority,',
         'completed-short-map forest, explicit short-cycle filling or generated-long connectivity predicate with correct ten-way priority,')
sd=transform('audit_scope_v19.py','audit_scope_v20.py',scope)
with (WORK/'scope_derivation.json').open('x')as f:f.write(json.dumps(sd,indent=2)+'\n')

def provenance(replace,old):
 replace('complete v19 scope','complete v20 scope')
 replace('FROZEN_V19_PARTIAL_SHORT_RESTRICTION_DERIVATIVE','FROZEN_V20_GENERATED_LONG_GRAPH_DERIVATIVE')
 replace('search_five_v19.cpp','search_five_v20.cpp')
 replace('search_five_v18.cpp','search_five_v19.cpp')
 replace("derivation=check_item(m['derivation_source']);schema=check_item(m['schema'])",
         "derivation=check_item(m['derivation_source']);schema=check_item(m['schema']);fragment=check_item(m['fragment'])")
 replace("'short_map_forest.tex','partial_short_restriction.tex'}",
         "'short_map_forest.tex','partial_short_restriction.tex','generated_subcategory_graphs.tex'}")
 replace("json.loads((work/'build_exit.json').read_text())['returncode']==0",
         "json.loads((work/'build_exit.json').read_text())['observed_exit_code']==0")
 replace('audit_scope_v19.py','audit_scope_v20.py')
 replace('derive_v19_scope.py','derive_v20_scope.py')
 start=" checker_derivation_path=work/'checker_derivation.json';cd=json.loads(checker_derivation_path.read_text())\n"
 end=' extra={}\n'
 before=old[old.index(start):old.index(end)]
 after=""" checker_derivation_path=work/'prefix_checkers_derivation.json';cd=json.loads(checker_derivation_path.read_text())
 assert cd['status']=='FROZEN_V20_INDEPENDENT_GENERATED_PREFIX_CHECKERS'
 for key in ['deriver','schema','proof']:check_item(cd[key])
 assert cd['schema']['sha256']==schema['sha256']
 assert cd['proof']['sha256']==sha(OWN/'notes/generated_subcategory_graphs.tex')
 assert [item['language']for item in cd['items']]==['python','cpp']
 for item in cd['items']:
  for key in ['parent','source','fragment']:check_item(item[key])
  text=Path(item['parent']['path']).read_text()
  for edit in item['changes']:
   assert text.count(edit['before'])==1;text=text.replace(edit['before'],edit['after'])
  assert text.encode()==Path(item['source']['path']).read_bytes()
 assert cd['items'][0]['source']['sha256']==sha(OWN/'code/check_partial_generated_v20.py')
 assert cd['items'][1]['source']['sha256']==sha(OWN/'code/check_partial_generated_v20.cpp')==scope['partial_prefix_checker']['checker_sha256']
 checker_build_path=work/'checker_build_manifest.json';cb=json.loads(checker_build_path.read_text())
 assert cb['status']=='BUILD_EXIT_ZERO'
 for key in ['source','binary','support','launch','exit']:check_item(cb[key])
 assert cb['source']['sha256']==cd['items'][1]['source']['sha256']
 assert cb['support']['sha256']==sha(ROOT/'monoid/code/check_universal_short_prunes.cpp')
 assert json.loads(Path(cb['exit']['path']).read_text())['returncode']==0
 assert cb['argv']==['g++','-std=c++17','-O1',cb['source']['path'],'-lz','-lcrypto','-o',cb['binary']['path']]
 regression=json.loads(Path(scope['new_partial_checker_regression']['path']).read_text())
 assert regression['cpp_binary']['sha256']==cb['binary']['sha256']
 generated_dependency=OWN/'notes/short_composite_gates.tex'
"""
 replace(before,after)
 replace('PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE','PASS_COMPLETE_V20_SCOPE_AND_PROVENANCE')
 replace("'source_derivation':derivation,'parent_source_manifest':parent_manifest,'schema':schema,",
         "'source_derivation':derivation,'producer_fragment':fragment,'parent_source_manifest':parent_manifest,'schema':schema,")
 replace("'independent_checker_derivation':bound(checker_derivation_path),'python_checker_derivation':bound(python_derivation_path),",
         "'independent_checker_derivation':bound(checker_derivation_path),'independent_checker_build':bound(checker_build_path),'generated_gate_dependency':bound(generated_dependency),")
bd=transform('bind_v19_complete_provenance.py','bind_v20_complete_provenance.py',provenance)

def finish(replace,old):
 # Simultaneous version substitution, recorded as one exact transformation.
 updated=old.replace('v19','__NEWLOW__').replace('v18','v19').replace('__NEWLOW__','v20')
 updated=updated.replace('V19','__NEWUP__').replace('V18','V19').replace('__NEWUP__','V20')
 updated=updated.replace('check_partial_restrictions_v20','check_partial_generated_v20')
 updated=updated.replace("'restrictions':summary['short_restriction03_pruned']+summary['short_restriction14_pruned']",
                         "'generated':summary['generated_long03_pruned']+summary['generated_long14_pruned']")
 updated=updated.replace("'new_restriction_records':results[-1]['restrictions']","'new_generated_records':results[-1]['generated']")
 replace(old,updated)
fd=transform('finish_v19_regression_checks.py','finish_v20_regression_checks.py',finish)
out={'status':'FROZEN_V20_SCOPE_PROVENANCE_AND_CONTROL_JOIN_DERIVATIONS','utc':datetime.now(timezone.utc).isoformat(),
 'deriver':info(Path(__file__)),'scope':sd,'provenance':bd,'finish_controls':fd,
 'scope_note':'Profile enumeration/predicates and all literal finite/coverage joins are unchanged. Added subtype counters and actual V20 checker/source/build/proof bindings; exact oldV19 to V20 control-stream coverage is required. No production switch or32 exclusion is asserted.'}
with (WORK/'integration_derivations.json').open('x')as f:f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps({key:{'sha256':value['source_sha256'],'changes':len(value['changes'])}for key,value in [('scope',sd),('provenance',bd),('finish_controls',fd)]}))
