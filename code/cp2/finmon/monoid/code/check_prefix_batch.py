#!/usr/bin/env python3
"""Run the independent prefix checker on every current literal hull prefix."""
from pathlib import Path
import json,subprocess,sys,time,argparse

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('--resume',action='store_true');a=p.parse_args()
    out=ROOT/'certificates/projective_prefix_batch_verified.json';results=json.loads(out.read_text()) if a.resume and out.exists() else []
    done={r['file'] for r in results if r['status']=='PASS'}
    for path in sorted((ROOT/'certificates').glob('hull_*.json')):
        if path.name in done:continue
        rec=json.loads(path.read_text())
        if not isinstance(rec,dict) or 'projectives' not in rec or 'tensor_differentials' not in rec:continue
        start=time.monotonic();p=subprocess.run([sys.executable,str(ROOT/'code/projective_prefix_check.py'),path.name],text=True,capture_output=True)
        result={'file':path.name,'status':'PASS' if p.returncode==0 else 'FAIL','exit_code':p.returncode,'seconds':time.monotonic()-start}
        if p.returncode:result.update(stdout=p.stdout,stderr=p.stderr)
        else:result['verification']=json.loads(p.stdout)
        previous=[r for r in results if r['file']==path.name]
        if previous:
            history=ROOT/'certificates/projective_prefix_superseded_attempts.json'
            attempts=json.loads(history.read_text()) if history.exists() else []
            attempts.extend(previous);history.write_text(json.dumps(attempts,indent=2)+'\n')
            results=[r for r in results if r['file']!=path.name]
        results.append(result);out.write_text(json.dumps(results,indent=2)+'\n')
        print(path.name,result['status'],round(result['seconds'],2),flush=True)
    print('TOTAL',len(results),'PASS',sum(r['status']=='PASS' for r in results),'FAIL',sum(r['status']!='PASS' for r in results),flush=True)


if __name__=='__main__':main()
