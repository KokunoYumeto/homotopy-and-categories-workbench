#!/usr/bin/env python3
"""Build the separate v19 engine and run small closed producer controls only."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):
 assert not p.exists(),str(p)
 p.write_text(json.dumps(x,indent=2)+'\n')
manifest_path=WORK/'source_manifest.json'
manifest=json.loads(manifest_path.read_text())
source=Path(manifest['source']);assert sha(source)==manifest['source_sha256']
for dep in manifest['proofs']+[manifest['schema'],manifest['parent_source'],manifest['parent_source_manifest'],manifest['derivation_source']]:
 assert sha(Path(dep['path']))==dep['sha256']
binary=WORK/'search_five_v19_O2';assert not binary.exists()
argv=['g++','-std=c++17','-O2','-fno-inline',str(source),'-lz','-o',str(binary)]
write(WORK/'build_launch.json',{'argv':argv,'source_manifest_sha256':sha(manifest_path),'utc':datetime.now(timezone.utc).isoformat()})
with (WORK/'build.stdout').open('xb')as out,(WORK/'build.stderr').open('xb')as err:
 rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
write(WORK/'build_exit.json',{'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()})
assert rc==0
write(WORK/'build_manifest.json',{'status':'BUILD_EXIT_ZERO','producer_source':str(source),'producer_source_sha256':sha(source),
 'binary':str(binary),'binary_sha256':sha(binary),'compiler':subprocess.check_output(['g++','--version'],text=True).splitlines()[0],
 'argv':argv,'source_manifest_sha256':sha(manifest_path),'build_launch_sha256':sha(WORK/'build_launch.json'),
 'build_exit_sha256':sha(WORK/'build_exit.json'),'utc':datetime.now(timezone.utc).isoformat()})
start=time.monotonic()
for n in [27,28,29,30]:
 stem=WORK/f'five_{n}_v19';args=[str(binary),str(n),str(stem)]
 (WORK/'regression_job_status.json').write_text(json.dumps({'status':'RUNNING_PRODUCER','arrows':n,'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
 write(Path(str(stem)+'.launch.json'),{'argv':args,'cwd':str(ROOT),'source_manifest_sha256':sha(manifest_path),
       'build_manifest_sha256':sha(WORK/'build_manifest.json'),'binary_sha256':sha(binary),'launcher_sha256':sha(Path(__file__)),
       'utc':datetime.now(timezone.utc).isoformat()})
 with Path(str(stem)+'.summary.json').open('xb')as out,Path(str(stem)+'.stderr').open('xb')as err:
  rc=subprocess.run(args,cwd=ROOT,stdout=out,stderr=err).returncode
 write(Path(str(stem)+'.exit.json'),{'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()})
 assert rc==0,(n,rc)
 summary=json.loads(Path(str(stem)+'.summary.json').read_text());assert summary['status']=='COMPLETE'
 print(json.dumps({'arrows':n,'status':'PRODUCER_COMPLETE_ONLY','profiles':summary['profiles'],
   'partial':summary['partial_long03_pruned']+summary['partial_long14_pruned'],
   'new_restriction':summary['short_restriction03_pruned']+summary['short_restriction14_pruned'],
   'universal':summary['universal_H3_pruned']+summary['universal_H2zero_pruned']+summary['universal_square_pruned'],
   'retained':summary['retained'],'elapsed':time.monotonic()-start}),flush=True)
(WORK/'regression_job_status.json').write_text(json.dumps({'status':'ALL_REGRESSION_PRODUCERS_COMPLETE_CHECKS_REQUIRED','arrows':[27,28,29,30],'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
