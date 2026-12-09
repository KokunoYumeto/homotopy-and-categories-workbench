#!/usr/bin/env python3
"""Complete fresh32/33 v17 checks after producer and parser-regression closure."""
from pathlib import Path
import argparse,datetime,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
CODE=ROOT/'acyclic/code'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17')
def load(p):return json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def binding(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def main():
    p=argparse.ArgumentParser();p.add_argument('arrows',type=int);a=p.parse_args();assert a.arrows in [32,33]
    stem=WORK/f'five_{a.arrows}_v17';file=lambda s:Path(str(stem)+'.'+s)
    status=file('verification_status.json');assert not status.exists()
    def update(stage):status.write_text(json.dumps({'status':stage,'arrows':a.arrows,'utc':now()},indent=2)+'\n')
    regression=WORK/'fast_prefix_regressions_v2/regression_verified.json'
    while not regression.exists():update('WAITING_FOR_COMPLETE_CPP_PYTHON_REGRESSION');time.sleep(5)
    reg=load(regression);assert reg['status']=='PASS_CPP_PYTHON_EXACT_PREFIX_JOIN_REGRESSION27_THROUGH31'
    for key in ['cpp_source','independent_infrastructure','binary','regression_source']:
        x=reg[key];assert sha(Path(x['path']))==x['sha256']
    while not file('exit.json').exists():update('WAITING_FOR_CLOSED_PRODUCER');time.sleep(5)
    ex=load(file('exit.json'));assert ex['status']=='PRODUCER_EXIT_ZERO_CHECKS_REQUIRED'and ex['returncode']==0
    assert ex['summary']['sha256']==sha(file('summary.json'))
    summary=load(file('summary.json'));assert summary['status']=='COMPLETE'and summary['skipped_profiles']==0 and summary['arrows']==a.arrows
    assert summary['retained']==0,'Retained complete tables require separate literal integral/cup certification before scope can close'
    def run(label,argv):
        update('RUNNING_'+label.upper())
        launch=file(label+'.launch.json');assert not launch.exists()
        before={'status':'LAUNCHED','argv':argv,'utc':now(),'driver':binding(Path(__file__).resolve()),'regression':binding(regression)}
        if Path(argv[0]).is_file():before['executable']=binding(Path(argv[0]))
        with launch.open('x')as f:f.write(json.dumps(before,indent=2)+'\n')
        with file(label+'.stdout').open('xb')as out,file(label+'.stderr').open('xb')as err:
            rc=subprocess.run(argv,stdout=out,stderr=err).returncode
        record={'status':'EXIT_ZERO'if rc==0 else'FAILED_INCOMPLETE','returncode':rc,'utc':now(),'launch':binding(launch),'stdout':binding(file(label+'.stdout')),'stderr':binding(file(label+'.stderr'))}
        with file(label+'.exit.json').open('x')as f:f.write(json.dumps(record,indent=2)+'\n')
        assert rc==0,(label,rc)
    run('universal_check',['/tmp/check_universal_short_prunes_cpp',str(file('universal_prunes.jsonl.gz')),'--expected-arrows',str(a.arrows),'--out',str(file('universal_prunes.verified.json')),'--records',str(file('universal_prunes.verified.tsv.gz'))])
    run('partial_check',['/tmp/check_partial_long_prunes_v16_cpp',str(file('partial_long_prunes.jsonl.gz')),'--expected-arrows',str(a.arrows),'--out',str(file('partial_long_prunes.verified.json')),'--records',str(file('partial_long_prunes.verified.tsv.gz'))])
    run('prefix_disjoint',[reg['binary']['path'],'disjoint',str(file('partial_long_prunes.jsonl.gz')),str(file('universal_prunes.jsonl.gz')),str(file('tables.jsonl.gz')),str(file('prefix_disjoint.verified.json'))])
    run('scope_join',['python',str(CODE/'audit_scope_v17_fast_v2.py'),str(stem),str(a.arrows)])
    run('provenance_join',['python',str(CODE/'bind_v17_fast_v2_complete_provenance.py'),str(stem),str(a.arrows)])
    update('COMPLETE_INDEPENDENT_CERTIFICATES_SCOPE_AND_PROVENANCE')
    print(json.dumps({'status':'COMPLETE_INDEPENDENT_CERTIFICATES_SCOPE_AND_PROVENANCE','arrows':a.arrows,'profiles':summary['profiles'],'retained':summary['retained']}),flush=True)
if __name__=='__main__':main()
