#!/usr/bin/env python3
"""Run only fresh27--30 producer controls of the separately built V20 engine."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,indent=2)+'\n')
manifest_path=WORK/'source_manifest.json';manifest=json.loads(manifest_path.read_text())
assert manifest['status']=='FROZEN_V20_GENERATED_LONG_GRAPH_DERIVATIVE'
source=Path(manifest['source']);assert sha(source)==manifest['source_sha256']
for item in manifest['proofs']+[manifest[name]for name in ['schema','parent_source','parent_source_manifest','derivation_source','fragment']]:
 assert sha(Path(item['path']))==item['sha256']
build_path=WORK/'build_manifest.json';build=json.loads(build_path.read_text())
assert build['status']=='BUILD_EXIT_ZERO' and build['producer_source_sha256']==sha(source)
assert build['source_manifest_sha256']==sha(manifest_path)
assert build['build_launch_sha256']==sha(WORK/'build_launch.json') and build['build_exit_sha256']==sha(WORK/'build_exit.json')
assert json.loads((WORK/'build_exit.json').read_text())['observed_exit_code']==0
binary=Path(build['binary']);assert sha(binary)==build['binary_sha256']
start=time.monotonic()
for n in [27,28,29,30]:
 stem=WORK/f'five_{n}_v20';argv=[str(binary),str(n),str(stem)]
 (WORK/'regression_job_status.json').write_text(json.dumps({'status':'RUNNING_PRODUCER','arrows':n,'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
 write(Path(str(stem)+'.launch.json'),{'argv':argv,'cwd':str(ROOT),'source_manifest_sha256':sha(manifest_path),
       'build_manifest_sha256':sha(build_path),'binary_sha256':sha(binary),'launcher_sha256':sha(Path(__file__)),
       'utc':datetime.now(timezone.utc).isoformat()})
 with Path(str(stem)+'.summary.json').open('xb')as out,Path(str(stem)+'.stderr').open('xb')as err:
  rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
 write(Path(str(stem)+'.exit.json'),{'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()})
 assert rc==0,(n,rc)
 summary=json.loads(Path(str(stem)+'.summary.json').read_text());assert summary['status']=='COMPLETE'
 print(json.dumps({'arrows':n,'status':'PRODUCER_COMPLETE_ONLY','profiles':summary['profiles'],
  'partial':summary['partial_long03_pruned']+summary['partial_long14_pruned'],
  'generated':summary['generated_long03_pruned']+summary['generated_long14_pruned'],
  'universal':summary['universal_H3_pruned']+summary['universal_H2zero_pruned']+summary['universal_square_pruned'],
  'retained':summary['retained'],'elapsed':time.monotonic()-start}),flush=True)
(WORK/'regression_job_status.json').write_text(json.dumps({'status':'ALL_REGRESSION_PRODUCERS_COMPLETE_CHECKS_REQUIRED','arrows':[27,28,29,30],'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
