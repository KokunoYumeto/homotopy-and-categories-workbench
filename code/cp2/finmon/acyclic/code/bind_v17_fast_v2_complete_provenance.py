#!/usr/bin/env python3
"""Bind a complete v17 mathematical scope to literal source, build and proofs."""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bound(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def main():
 p=argparse.ArgumentParser();p.add_argument('stem',type=Path);p.add_argument('arrows',type=int);args=p.parse_args()
 file=lambda s:Path(str(args.stem)+'.'+s);work=args.stem.parent
 assert not file('provenance_fast.json').exists()
 summary=json.loads(file('summary.json').read_text());scope=json.loads(file('scope_fast.json').read_text())
 assert summary['status']=='COMPLETE'and summary['skipped_profiles']==0 and summary['arrows']==args.arrows
 assert scope['status']=='PASS'and scope['arrows']==args.arrows and scope['search_summary']==summary
 source_manifest_path=work/'source_manifest.json';source_manifest=json.loads(source_manifest_path.read_text())
 producer=OWN/'code/search_five_v17.cpp';assert Path(source_manifest['source']).resolve()==producer.resolve()
 assert source_manifest['source_sha256']==sha(producer)
 parent=OWN/'code/search_five_v16.cpp';assert source_manifest['parent_source_sha256']==sha(parent)
 proofs=[]
 for name,expected in source_manifest['proofs'].items():
  path=ROOT/name;assert sha(path)==expected;proofs.append(bound(path))
 build_path=work/'build_manifest.json';build=json.loads(build_path.read_text());assert build['status']=='BUILD_EXIT_ZERO'
 assert Path(build['producer_source']).resolve()==producer.resolve()and build['producer_source_sha256']==sha(producer)
 assert build['source_manifest_sha256']==sha(source_manifest_path)
 binary=Path(build['binary']);assert build['binary_sha256']==sha(binary)
 assert build['argv']==['g++','-std=c++17','-O2','-fno-inline',str(producer),'-lz','-o',str(binary)]
 auditor=OWN/'code/audit_scope_v17_fast_v2.py';assert scope['scope_auditor_source_sha256']==sha(auditor)
 imports=[OWN/'code'/name for name in ['profile_gates.py','compare_partial_subtree_cover.py','compare_v10_v11_regression.py']]
 assert scope['subtree_join_source_sha256']==sha(imports[1])
 checked={'profiles.jsonl':'profile_sha256','tables.jsonl.gz':'table_gzip_sha256','universal_prunes.jsonl.gz':'universal_prune_gzip_sha256','universal_prunes.verified.json':'universal_prune_receipt_sha256','partial_long_prunes.jsonl.gz':'partial_prefix_gzip_sha256','partial_long_prunes.verified.json':'partial_prefix_receipt_sha256'}
 for suffix,key in checked.items():assert sha(file(suffix))==scope[key]
 for key in ['universal_checker_source','partial_prefix_checker_source']:
  item=scope[key];assert sha(Path(item['path']))==item['sha256']
  if 'infrastructure'in item:
   dependency=item['infrastructure'];assert sha(Path(dependency['path']))==dependency['sha256']
 result={'status':'PASS_COMPLETE_V17_FAST_SCOPE_AND_PROVENANCE','arrows':args.arrows,'all_profiles':scope['all_euler_profiles'],'profiles_after_theorems':scope['profiles_after_theorems'],'retained_tables':summary['retained'],'producer_source':bound(producer),'parent_producer_source':bound(parent),'actual_binary':bound(binary),'source_manifest':bound(source_manifest_path),'build_manifest':bound(build_path),'proofs':proofs,'scope_auditor':bound(auditor),'scope_auditor_imports':[bound(p)for p in imports],'summary':bound(file('summary.json')),'scope_receipt':bound(file('scope_fast.json')),'checked_streams_and_receipts':[bound(file(s))for s in checked],'provenance_source':bound(Path(__file__)),'scope':'Complete independent mathematical scope bound to the actual producer, selected build, all new proofs, imported scope sources and independently checked closed streams. Incomplete predecessors are never used as complete censuses.'}
 for key in ['fast_subtree_checker_receipt','fast_subtree_checker_source','fast_subtree_checker_infrastructure','fast_subtree_cpp_python_regression','fast_subtree_checker_binary']:
  item=scope[key];assert sha(Path(item['path']))==item['sha256'];result[key]=bound(Path(item['path']))
 regression=file('v16_regression.json')
 if regression.exists():
  reg=json.loads(regression.read_text());assert reg['status']=='PASS_V16_V17_EXACT_PROFILE_AND_STREAM_REGRESSION'
  assert reg['arrows']==args.arrows and reg['new_summary_sha256']==sha(file('summary.json')) and reg['new_profile_log_sha256']==sha(file('profiles.jsonl'))
  for suffix,item in reg['streams'].items():assert sha(file(suffix))==item['new_gzip_sha256']
  assert reg['comparison_source_sha256']==sha(OWN/'code/compare_v16_v17_profiles.py')
  result['exact_closed_v16_regression']=bound(regression)
 file('provenance_fast.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k]for k in ['status','arrows','all_profiles','profiles_after_theorems','retained_tables']}))
if __name__=='__main__':main()
