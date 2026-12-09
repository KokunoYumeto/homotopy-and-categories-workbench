#!/usr/bin/env python3
"""Run separate complete producer regressions; no scope claim without checks."""
from pathlib import Path
import datetime,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
OUT=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v16')
BIN=OUT/'search_five_v16_O2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
source=OUT/'source_manifest.json';manifest=json.loads(source.read_text());assert sha(Path(manifest['source']))==manifest['source_sha256']
write(OUT/'build_manifest.json',{'status':'BUILD_EXIT_ZERO','producer_source':manifest['source'],'producer_source_sha256':manifest['source_sha256'],'binary':str(BIN),'binary_sha256':sha(BIN),'compiler':subprocess.check_output(['g++','--version'],text=True).splitlines()[0],'argv':['g++','-std=c++17','-O2','-fno-inline',manifest['source'],'-lz','-o',str(BIN)],'source_manifest_sha256':sha(source),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
start=time.monotonic()
for n in [27,28,29,30,31]:
 stem=OUT/f'five_{n}_v16'
 write(OUT/'regression_job_status.json',{'status':'RUNNING_PRODUCER','arrows':n,'elapsed_seconds':time.monotonic()-start})
 assert not Path(str(stem)+'.summary.json').exists()
 with Path(str(stem)+'.summary.json').open('wb')as out,Path(str(stem)+'.stderr').open('wb')as err:
  rc=subprocess.run([str(BIN),str(n),str(stem)],stdout=out,stderr=err).returncode
 assert rc==0,(n,rc)
 summary=json.loads(Path(str(stem)+'.summary.json').read_text());assert summary['status']=='COMPLETE'
 print(json.dumps({'arrows':n,'status':'PRODUCER_COMPLETE_ONLY','profiles':summary['profiles'],'partial':summary['partial_long03_pruned']+summary['partial_long14_pruned'],'tree':summary['tree_stalk03_pruned']+summary['tree_stalk14_pruned'],'universal':summary['universal_H3_pruned']+summary['universal_H2zero_pruned']+summary['universal_square_pruned'],'retained':summary['retained'],'elapsed':time.monotonic()-start}),flush=True)
write(OUT/'regression_job_status.json',{'status':'ALL_REGRESSION_PRODUCERS_COMPLETE_CHECKS_REQUIRED','arrows':[27,28,29,30,31],'elapsed_seconds':time.monotonic()-start})
