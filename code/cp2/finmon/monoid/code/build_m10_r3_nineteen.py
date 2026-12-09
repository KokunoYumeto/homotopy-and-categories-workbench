#!/usr/bin/env python3
"""Four observed reproducible55-source builds; all compiler temporaries external."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/m10_r3_v2')
OUT=BASE/'builds';OUT.mkdir(exist_ok=False);TEMP=OUT/'compiler_tmp';TEMP.mkdir()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
derivpath=BASE/'projection_and_derivations_verified.json'
deriv=json.loads(derivpath.read_text());assert deriv['status']=='PASS_EXACT_FIFTY_FIVE_SOURCE_NINETEEN_PROJECTION_AND_GUARD_DERIVATIONS'
rows=[];environment=os.environ.copy();environment['TMPDIR']=str(TEMP)
for item in deriv['source_derivations']:
    parent=Path(item['parent']['path']);source=Path(item['new_source']['path'])
    assert info(parent)==item['parent']and info(source)==item['new_source']
    text=parent.read_text();assert len(item['replacements'])==1
    for edit in item['replacements']:
        assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
    assert text==source.read_text()
    for repeat in [1,2]:
        name=source.stem+'_'+str(repeat);binary=OUT/name
        stdout=OUT/(name+'.stdout');stderr=OUT/(name+'.stderr')
        command=['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096',
                 '-std=c++17',str(source),'-lz','-o',str(binary)]
        start=time.monotonic()
        with stdout.open('w')as f,stderr.open('w')as g:
            proc=subprocess.Popen(command,cwd=ROOT,stdout=f,stderr=g,env=environment)
            while True:
                done,status,usage=os.wait4(proc.pid,os.WNOHANG)
                if done:code=os.waitstatus_to_exitcode(status);proc.returncode=code;break
                time.sleep(.2)
        execution={'command':command,'observed_exit_code':code,'seconds':time.monotonic()-start,
                   'max_rss_kib_wait4':usage.ru_maxrss,'compiler_TMPDIR':str(TEMP),
                   'stdout':info(stdout),'stderr':info(stderr)}
        exitfile=OUT/(name+'.exit.json');exitfile.write_text(json.dumps(execution,indent=2)+'\n')
        assert code==0,execution
        rows.append({'source':info(source),'binary':info(binary),'execution':execution,'exit_record':info(exitfile)})
        print(json.dumps({'source':source.name,'repeat':repeat,'exit':code,'seconds':execution['seconds']}),flush=True)
    assert rows[-1]['binary']['sha256']==rows[-2]['binary']['sha256']
assert len(rows)==4
result={'status':'PASS_FOUR_OBSERVED_REPRODUCIBLE_M10_NINETEEN_BUILDS',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'builds':rows,
 'derivations':info(derivpath),'included_cup_header':info(ROOT/'monoid/code/cup19_p9_producer.hpp'),
 'program':info(Path(__file__)),'scope':'Both sourceguard-only binary pairs are byte-identical; finite S5/S6 execution scope remains separate.'}
p=BASE/'builds_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(info(p)))
