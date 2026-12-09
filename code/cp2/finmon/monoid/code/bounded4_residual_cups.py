#!/usr/bin/env python3
"""Construct and independently verify every bounded-image cup residual."""
from pathlib import Path
import argparse,csv,gzip,json,subprocess,sys,time
from cp23_candidates import build

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('orbits',type=int,nargs='+');p.add_argument('--resume',action='store_true');a=p.parse_args()
    out=ROOT/'certificates/bounded4_residual_cups.json';records=json.loads(out.read_text()) if a.resume and out.exists() else []
    done={r['name'] for r in records if r.get('status')=='PASS'}
    for no in a.orbits:
        inp=json.loads((ROOT/'certificates'/f'bounded4_{no}_input.json').read_text())
        path=Path(f'/tmp/FINMON_CP2_bounded4_{no}_homology.tsv')
        stream=path.open() if path.exists() else gzip.open(ROOT/'certificates'/f'bounded4_{no}_homology.tsv.gz','rt')
        for ix,row in enumerate(csv.DictReader(stream,delimiter='\t')):
            b=list(map(int,row['betti_2_3_4'].split(',')))
            if b[0]!=1 or b[1]!=0 or b[2]==0:continue
            name=f'bounded4_{no}_residual_{ix}'
            if name in done:continue
            S=list(range(17))+list(map(int,row['actors'].split(',')))
            print('START',name,'order',len(S),flush=True);started=time.monotonic()
            result=build([inp['actors'][z] for z in S],inp['balanced_matrix'],name,maxdegree=4,with_bar=True,compress=True)
            check=subprocess.run([sys.executable,str(ROOT/'code/projective_prefix_check.py'),result['certificate']],capture_output=True,text=True)
            assert check.returncode==0,(name,check.stdout,check.stderr)
            proof=json.loads(check.stdout);assert proof['cup_contents']['2']==1 and proof['cup_contents']['4']==0
            result.update(orbit=no,actors=S,status='PASS',verification=proof,seconds=time.monotonic()-started)
            records.append(result);out.write_text(json.dumps(records,indent=2)+'\n')
            print('DONE',name,'seconds',result['seconds'],flush=True)
        stream.close()
    print('COMPLETE',len(records),'residual cups',flush=True)


if __name__=='__main__':main()
