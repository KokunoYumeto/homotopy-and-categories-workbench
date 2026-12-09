#!/usr/bin/env python3
"""Fresh v17 production after reviewed source projection and actual regressions.

No completed32+ exclusion is inferred by this launcher. Independent literal
checks, complete scope, and provenance joins remain mandatory afterward.
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import subprocess
import time

ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def load(p):return json.loads(p.read_text())
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def fresh(p,j):
    with p.open('x')as f:f.write(json.dumps(j,indent=2)+'\n')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def check_binding(x):
    p=Path(x['path']);assert sha(p)==x['sha256']
    if 'bytes'in x:assert p.stat().st_size==x['bytes']
def main():
    p=argparse.ArgumentParser();p.add_argument('arrows',type=int);a=p.parse_args()
    assert a.arrows in [32,33], 'Only independently capacity-checked next budgets are enabled'
    stem=WORK/f'five_{a.arrows}_v17'
    assert not list(WORK.glob(stem.name+'.*')),'A fresh stem is required; previous bytes must be preserved'
    projection=load(WORK/'source_projection.json')
    assert projection['status']=='PASS_EXACT_V17_PROFILE_ONLY_SOURCE_PROJECTION'
    for key in ['parent_source','producer_source','actual_binary','source_manifest','build_manifest','derivation_source']:
        check_binding(projection[key])
    for x in projection['proofs']:check_binding(x)
    dependencies=[]
    for n in [27,28,29,30]:
        prior=WORK/f'five_{n}_v17'
        for ext,status in [('scope.json','PASS'),('provenance.json','PASS_COMPLETE_V17_SCOPE_AND_PROVENANCE'),('v16_regression.json','PASS_V16_V17_EXACT_PROFILE_AND_STREAM_REGRESSION')]:
            file=Path(str(prior)+'.'+ext);j=load(file);assert j['status']==status and j['arrows']==n
            dependencies.append(bind(file))
    binary=Path(projection['actual_binary']['path'])
    argv=[str(binary),str(a.arrows),str(stem)]
    launch={'status':'FRESH_PRODUCTION_LAUNCH_NO_EXCLUSION_CLAIM','arrows':a.arrows,'utc':now(),'argv':argv,
            'source_projection':bind(WORK/'source_projection.json'),'source':projection['producer_source'],
            'binary':projection['actual_binary'],'build_manifest':projection['build_manifest'],
            'proofs':projection['proofs'],'completed_actual27_through30_validation':dependencies,
            'capacity_preflight':bind(ROOT/'acyclic/outputs/two_binary_forest_preflight.json'),
            'runner_source':bind(Path(__file__).resolve()),
            'scope':'Scheduling only: the independent31 v16 comparison may remain active. Every32+ claim still requires its own complete producer, independent certificates, exact scope and provenance.'}
    if a.arrows==32:
        stop=ROOT/'acyclic/outputs/five32_v15_intentionally_stopped.json'
        j=load(stop);assert j['status']=='INTENTIONALLY_STOPPED_INCOMPLETE_SUPERSEDED_BY_V17'
        launch['preserved_predecessor_stop']=bind(stop)
    fresh(Path(str(stem)+'.launch.json'),launch)
    start=time.monotonic()
    try:
        with Path(str(stem)+'.summary.json').open('xb')as out,Path(str(stem)+'.stderr').open('xb')as err:
            rc=subprocess.run(argv,stdout=out,stderr=err).returncode
    except KeyboardInterrupt:
        fresh(Path(str(stem)+'.interrupted.json'),{'status':'INTERRUPTED_INCOMPLETE','utc':now(),'arrows':a.arrows,'launch':bind(Path(str(stem)+'.launch.json'))})
        raise
    exit_record={'status':'PRODUCER_EXIT_ZERO_CHECKS_REQUIRED'if rc==0 else'PRODUCER_FAILED_INCOMPLETE','returncode':rc,'utc':now(),'elapsed_seconds':time.monotonic()-start,'launch':bind(Path(str(stem)+'.launch.json')),'summary':bind(Path(str(stem)+'.summary.json')),'stderr':bind(Path(str(stem)+'.stderr'))}
    fresh(Path(str(stem)+'.exit.json'),exit_record)
    assert rc==0,exit_record
    summary=load(Path(str(stem)+'.summary.json'));assert summary['status']=='COMPLETE'and summary['skipped_profiles']==0 and summary['arrows']==a.arrows
    print(json.dumps({'status':'PRODUCER_COMPLETE_INDEPENDENT_CHECKS_REQUIRED','arrows':a.arrows,'profiles':summary['profiles'],'retained':summary['retained'],'elapsed_seconds':time.monotonic()-start}),flush=True)
if __name__=='__main__':main()
