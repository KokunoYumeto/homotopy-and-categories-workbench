#!/usr/bin/env python3
"""Bind a complete v20 scope to actual sources, builds, proofs and execution."""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bound(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def check_item(x):
 p=Path(x['path']);assert sha(p)==x['sha256'];return bound(p)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('stem',type=Path);parser.add_argument('arrows',type=int);args=parser.parse_args()
 file=lambda s:Path(str(args.stem)+'.'+s);work=args.stem.parent
 assert not file('provenance.json').exists()
 summary=json.loads(file('summary.json').read_text());scope=json.loads(file('scope.json').read_text())
 assert summary['status']=='COMPLETE'and summary['skipped_profiles']==0 and summary['arrows']==args.arrows
 assert scope['status']=='PASS'and scope['arrows']==args.arrows and scope['search_summary']==summary
 manifest_path=work/'source_manifest.json';m=json.loads(manifest_path.read_text())
 assert m['status']=='FROZEN_V20_GENERATED_LONG_GRAPH_DERIVATIVE'
 producer=OWN/'code/search_five_v20.cpp';assert Path(m['source']).resolve()==producer.resolve()and m['source_sha256']==sha(producer)
 parent=Path(m['parent_source']['path']);check_item(m['parent_source']);assert parent.resolve()==(OWN/'code/search_five_v19.cpp').resolve()
 source=parent.read_text()
 for edit in m['changes']:
  assert source.count(edit['before'])==1
  source=source.replace(edit['before'],edit['after'])
 assert source.encode()==producer.read_bytes()
 parent_manifest=check_item(m['parent_source_manifest'])
 derivation=check_item(m['derivation_source']);schema=check_item(m['schema']);fragment=check_item(m['fragment'])
 proofs=[check_item(item)for item in m['proofs']]
 assert {Path(p['path']).name for p in proofs}=={'universal_short_all_fields.tex','tree_stalk_gates.tex','partial_long_graphs.tex','two_binary_stalks_five_labels.tex','short_map_forest.tex','partial_short_restriction.tex','generated_subcategory_graphs.tex'}
 build_path=work/'build_manifest.json';build=json.loads(build_path.read_text());assert build['status']=='BUILD_EXIT_ZERO'
 assert Path(build['producer_source']).resolve()==producer.resolve()and build['producer_source_sha256']==sha(producer)
 assert build['source_manifest_sha256']==sha(manifest_path)
 binary=Path(build['binary']);assert build['binary_sha256']==sha(binary)
 assert build['argv']==['g++','-std=c++17','-O2','-fno-inline',str(producer),'-lz','-o',str(binary)]
 assert build['build_launch_sha256']==sha(work/'build_launch.json')and build['build_exit_sha256']==sha(work/'build_exit.json')
 assert json.loads((work/'build_exit.json').read_text())['observed_exit_code']==0
 launch=json.loads(file('launch.json').read_text());exit_record=json.loads(file('exit.json').read_text())
 assert launch['argv']==[str(binary),str(args.arrows),str(args.stem)]and Path(launch['cwd']).resolve()==ROOT
 assert launch['source_manifest_sha256']==sha(manifest_path)and launch['build_manifest_sha256']==sha(build_path)
 assert launch['binary_sha256']==sha(binary)and exit_record['returncode']==0
 auditor=OWN/'code/audit_scope_v20.py';assert scope['scope_auditor_source_sha256']==sha(auditor)
 scope_derivation_path=work/'scope_derivation.json';sd=json.loads(scope_derivation_path.read_text())
 assert sd['source_sha256']==sha(auditor)and sd['parent_sha256']==sha(Path(sd['parent']))
 text=Path(sd['parent']).read_text()
 for edit in sd['changes']:
  assert text.count(edit['before'])==edit['occurrences'];text=text.replace(edit['before'],edit['after'])
 assert text.encode()==auditor.read_bytes()
 assert sd['derivation_source_sha256']==sha(OWN/'code/derive_v20_scope.py')
 imports=[OWN/'code'/name for name in ['profile_gates.py','compare_partial_subtree_cover.py','compare_v10_v11_regression.py']]
 assert scope['subtree_join_source_sha256']==sha(imports[1])
 checked={'profiles.jsonl':'profile_sha256','tables.jsonl.gz':'table_gzip_sha256',
          'universal_prunes.jsonl.gz':'universal_prune_gzip_sha256','universal_prunes.verified.json':'universal_prune_receipt_sha256',
          'partial_long_prunes.jsonl.gz':'partial_prefix_gzip_sha256','partial_long_prunes.verified.json':'partial_prefix_receipt_sha256'}
 for suffix,key in checked.items():assert sha(file(suffix))==scope[key]
 checker_sources=[]
 for key in ['universal_checker_source','partial_prefix_checker_source']:
  item=scope[key];checker_sources.append(check_item(item))
  if 'infrastructure'in item:checker_sources.append(check_item(item['infrastructure']))
 checker_derivation_path=work/'prefix_checkers_derivation.json';cd=json.loads(checker_derivation_path.read_text())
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
 extra={}
 for key in ['fast_subtree_checker_receipt','fast_subtree_checker_source','fast_subtree_checker_infrastructure',
             'fast_subtree_cpp_python_regression','fast_subtree_checker_binary','new_partial_checker_regression']:
  extra[key]=check_item(scope[key])
 result={'status':'PASS_COMPLETE_V20_SCOPE_AND_PROVENANCE','arrows':args.arrows,
  'all_profiles':scope['all_euler_profiles'],'profiles_after_theorems':scope['profiles_after_theorems'],
  'retained_tables':summary['retained'],'producer_source':bound(producer),'parent_producer_source':bound(parent),
  'source_derivation':derivation,'producer_fragment':fragment,'parent_source_manifest':parent_manifest,'schema':schema,'actual_binary':bound(binary),'source_manifest':bound(manifest_path),
  'build_manifest':bound(build_path),'proofs':proofs,'producer_launch':bound(file('launch.json')),'producer_exit':bound(file('exit.json')),
  'scope_auditor':bound(auditor),'scope_derivation':bound(scope_derivation_path),'scope_auditor_imports':[bound(p)for p in imports],
  'summary':bound(file('summary.json')),'scope_receipt':bound(file('scope.json')),
  'checked_streams_and_receipts':[bound(file(s))for s in checked],'independent_checker_sources':checker_sources,
  'independent_checker_derivation':bound(checker_derivation_path),'independent_checker_build':bound(checker_build_path),'generated_gate_dependency':bound(generated_dependency),'provenance_source':bound(Path(__file__)),**extra,
  'scope':'Complete independently regenerated mathematical scope, all per-record certificates, exact source transformations, actual producer exit0 and selected build, all proof and checker dependencies. Incomplete predecessors are never used as complete censuses.'}
 file('provenance.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k]for k in ['status','arrows','all_profiles','profiles_after_theorems','retained_tables']}))
if __name__=='__main__':main()
