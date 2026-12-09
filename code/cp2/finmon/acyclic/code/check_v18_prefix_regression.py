#!/usr/bin/env python3
"""Full old/new literal-prefix checker regression, preserving frozen receipts."""
from datetime import datetime,timezone
from pathlib import Path
import gzip,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
OLD=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v16')
OUT=WORK/'prefix_checker_regression';OUT.mkdir(exist_ok=True)
PY=ROOT/'acyclic/code/check_partial_short_forests_v18.py'
CPP=WORK/'check_partial_short_forests_v18_fixed'
def sha(p,decompress=False):
 h=hashlib.sha256()
 with (gzip.open(p,'rb')if decompress else p.open('rb'))as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def execute(label,language,source):
 receipt=OUT/f'{label}.{language}.verified.json';details=OUT/f'{label}.{language}.tsv.gz'
 base=[sys.executable,str(PY)]if language=='python'else[str(CPP)]
 run=subprocess.run(base+[str(source),'--expected-arrows','30','--out',str(receipt),'--records',str(details)],cwd=ROOT,capture_output=True,text=True)
 (OUT/f'{label}.{language}.stdout').write_text(run.stdout);(OUT/f'{label}.{language}.stderr').write_text(run.stderr)
 assert run.returncode==0,(label,language,run.stderr)
 return receipt,details

old_source=OLD/'five_30_v16.partial_long_prunes.jsonl.gz'
old_receipt=OLD/'five_30_v16.partial_long_prunes.verified.json'
old=json.loads(old_receipt.read_text());assert old['status']=='PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX'
assert old['inputs'][0]['sha256']==sha(old_source)
old_pairs=[execute('old_v16_30',lang,old_source)for lang in ['python','cpp']]
new_pairs=[(WORK/'five_30_v18.partial_python.verified.json',WORK/'five_30_v18.partial_python.verified.tsv.gz'),
           (WORK/'five_30_v18.partial_long_prunes.verified.json',WORK/'five_30_v18.partial_cpp.verified.tsv.gz')]
common=['records','connected_graph_counts','partial_long03_pruned','partial_long14_pruned',
        'tree_stalk03_pruned','tree_stalk14_pruned','short_forest03_pruned','short_forest14_pruned',
        'gate_version','partial_raw_short_completions','profile_counts','inputs','ordered_record_and_graph_comparison_sha256']
comparisons=[]
for label,pairs in [('old_v16_30',old_pairs),('actual_v18_30',new_pairs)]:
 a,b=[json.loads(x[0].read_text())for x in pairs]
 assert a['status']==b['status']=='PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX'
 assert all(a[k]==b[k]for k in common),(label,'full mathematical fields')
 assert sha(pairs[0][1],True)==sha(pairs[1][1],True),(label,'literal TSV bytes')
 assert a['checker_sha256']==sha(PY)
 assert b['checker_sha256']==sha(ROOT/'acyclic/code/check_partial_short_forests_v18_fixed.cpp')
 if label=='old_v16_30':
  for k in common:
   if k in ['gate_version','short_forest03_pruned','short_forest14_pruned']:continue
   if k=='profile_counts':
    reduced=[{key:value for key,value in row.items()if key not in ['short_forest03_pruned','short_forest14_pruned']}for row in a[k]]
    assert reduced==old[k]
   else:assert a[k]==old[k],('frozen16 receipt',k)
  assert a['short_forest03_pruned']==a['short_forest14_pruned']==0
  assert sha(pairs[0][1],True)==sha(Path(old['per_record_receipt']['path']),True)
 comparisons.append({'label':label,'records':a['records'],'forest03':a['short_forest03_pruned'],'forest14':a['short_forest14_pruned'],
                     'python':bind(pairs[0][0]),'cpp':bind(pairs[1][0]),'literal_detail_sha256':sha(pairs[0][1],True),
                     'ordered_digest':a['ordered_record_and_graph_comparison_sha256']})
control_path=WORK/'prefix_controls/verified.json';controls=json.loads(control_path.read_text())
assert controls['status']=='PASS_V18_PREFIX_CHECKER_POSITIVE_AND_NEGATIVE_CONTROLS'
assert controls['python_source']['sha256']==sha(PY)and controls['cpp_source']['sha256']==sha(ROOT/'acyclic/code/check_partial_short_forests_v18_fixed.cpp')
assert controls['cpp_binary']['sha256']==sha(CPP)
result={'status':'PASS_FULL_V18_CPP_PYTHON_AND_FROZEN_V16_PREFIX_REGRESSION',
        'utc':datetime.now(timezone.utc).isoformat(),'comparisons':comparisons,
        'frozen_old_receipt':bind(old_receipt),'controls':bind(control_path),
        'python_source':bind(PY),'cpp_source':bind(ROOT/'acyclic/code/check_partial_short_forests_v18_fixed.cpp'),
        'cpp_binary':bind(CPP),'support':bind(ROOT/'monoid/code/check_universal_short_prunes.cpp'),
        'regression_source':bind(Path(__file__)),'checker_derivation':bind(WORK/'checker_derivation.json'),
        'scope':'Every mathematical field, ordered record digest and decompressed detailed TSV byte agrees across both independently implemented checkers. On the full old16 stream the frozen checker digest and TSV bytes are preserved exactly. All positive and negative controls are separate immutable cases.'}
p=OUT/'verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'comparisons':[{k:v for k,v in x.items()if k in ['label','records','forest03','forest14']}for x in comparisons]}),flush=True)
