#!/usr/bin/env python3
"""Check every old30 and new30 prefix in Python/C++ and preserve old digests."""
from pathlib import Path
from datetime import datetime,timezone
import gzip,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20')
OLD=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
OUT=WORK/'prefix_checker_regression';OUT.mkdir()
PY=OWN/'code/check_partial_generated_v20.py';CS=OWN/'code/check_partial_generated_v20.cpp'
CPP=WORK/'check_partial_generated_v20'
def sha(p,decompress=False):
 h=hashlib.sha256()
 with (gzip.open(p,'rb')if decompress else p.open('rb'))as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,indent=2)+'\n')
def execute(label,language,source):
 receipt=(WORK/'five_30_v20.partial_long_prunes.verified.json')if(label=='actual_v20_30'and language=='cpp')else OUT/f'{label}.{language}.verified.json'
 details=OUT/f'{label}.{language}.tsv.gz'
 base=[sys.executable,str(PY)]if language=='python'else[str(CPP)]
 argv=base+[str(source),'--expected-arrows','30','--out',str(receipt),'--records',str(details)]
 write(OUT/f'{label}.{language}.launch.json',{'argv':argv,'input':info(source),'driver':info(Path(__file__))})
 with (OUT/f'{label}.{language}.stdout').open('xb')as out,(OUT/f'{label}.{language}.stderr').open('xb')as err:
  z=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err)
 write(OUT/f'{label}.{language}.exit.json',{'returncode':z.returncode});assert z.returncode==0,(label,language)
 return receipt,details
old_source=OLD/'five_30_v19.partial_long_prunes.jsonl.gz';old_receipt=OLD/'five_30_v19.partial_long_prunes.verified.json'
old=json.loads(old_receipt.read_text());assert old['status']=='PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX'
assert old['inputs'][0]['sha256']==sha(old_source)
old_pairs=[execute('old_v19_30',lang,old_source)for lang in ['python','cpp']]
new_pairs=[execute('actual_v20_30',lang,WORK/'five_30_v20.partial_long_prunes.jsonl.gz')for lang in ['python','cpp']]
common=['records','connected_graph_counts','partial_long03_pruned','partial_long14_pruned',
        'tree_stalk03_pruned','tree_stalk14_pruned','short_forest03_pruned','short_forest14_pruned',
        'short_restriction03_pruned','short_restriction14_pruned','generated_long03_pruned','generated_long14_pruned',
        'gate_version','partial_raw_short_completions','profile_counts','inputs','ordered_record_and_graph_comparison_sha256']
comparisons=[]
for label,pairs in [('old_v19_30',old_pairs),('actual_v20_30',new_pairs)]:
 a,b=[json.loads(pair[0].read_text())for pair in pairs]
 assert a['status']==b['status']=='PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX'
 for field in common:assert a[field]==b[field],(label,field)
 assert sha(pairs[0][1],True)==sha(pairs[1][1],True)
 assert a['checker_sha256']==sha(PY)and b['checker_sha256']==sha(CS)
 if label=='old_v19_30':
  for field in common:
   if field in ['gate_version','generated_long03_pruned','generated_long14_pruned']:continue
   value=a[field]
   if field=='profile_counts':value=[{k:v for k,v in row.items()if not k.startswith('generated_long')}for row in value]
   assert value==old[field],('frozen19 receipt',field)
  assert a['generated_long03_pruned']==a['generated_long14_pruned']==0
  assert sha(pairs[0][1],True)==sha(Path(old['per_record_receipt']['path']),True)
 comparisons.append({'label':label,'records':a['records'],'generated03':a['generated_long03_pruned'],
                     'generated14':a['generated_long14_pruned'],'python':info(pairs[0][0]),'cpp':info(pairs[1][0]),
                     'literal_detail_sha256':sha(pairs[0][1],True),'ordered_digest':a['ordered_record_and_graph_comparison_sha256']})
control_path=WORK/'prefix_controls/verified.json';controls=json.loads(control_path.read_text())
assert controls['status']=='PASS_V20_GENERATED_GRAPH_POSITIVE_AND_NEGATIVE_CONTROLS'
assert controls['python_source']['sha256']==sha(PY)and controls['cpp_source']['sha256']==sha(CS)and controls['cpp_binary']['sha256']==sha(CPP)
build_path=WORK/'checker_build_manifest.json';build=json.loads(build_path.read_text())
assert build['status']=='BUILD_EXIT_ZERO'and build['source']['sha256']==sha(CS)and build['binary']['sha256']==sha(CPP)
out={'status':'PASS_FULL_V20_CPP_PYTHON_AND_FROZEN_V19_PREFIX_REGRESSION','utc':datetime.now(timezone.utc).isoformat(),
 'comparisons':comparisons,'frozen_old_receipt':info(old_receipt),'controls':info(control_path),
 'python_source':info(PY),'cpp_source':info(CS),'cpp_binary':info(CPP),'support':info(ROOT/'monoid/code/check_universal_short_prunes.cpp'),
 'regression_source':info(Path(__file__)),'checker_derivation':info(WORK/'prefix_checkers_derivation.json'),'checker_build':info(build_path),
 'scope':'All mathematical fields, ordered record digests and decompressed per-record TSV bytes agree. The full oldV19 stream preserves its frozen digest and detailed bytes exactly; all new subtype counts on that old stream are zero. Positive/negative controls remain separate immutable cases.'}
write(OUT/'verified.json',out)
print(json.dumps({'status':out['status'],'comparisons':[{k:v for k,v in x.items()if k in ['label','records','generated03','generated14']}for x in comparisons]}),flush=True)
