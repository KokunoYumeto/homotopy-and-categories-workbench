#!/usr/bin/env python3
"""Negative controls for lost, duplicated and mis-scoped streaming records."""
from pathlib import Path
import gzip,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
GATE=RUNS/'permutation_row_gate';OUT=GATE/'negative_controls';OUT.mkdir(exist_ok=True)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
controlpath=GATE/'control_m6_n7_s5.complete_verified.json';control=json.loads(controlpath.read_text())
assert control['status']=='PASS_FULL_STREAMING_ROW_SIGN_CONTROL_AND_SEPARATE_ANALYTIC_PARTITION'
command=control['execution']['command'];binary=Path(command[0])
oldprefix=Path(command[-1]);right=Path(str(oldprefix)+'.right_actions.tsv.gz');left=Path(str(oldprefix)+'.left_actions.tsv.gz')
with gzip.open(left,'rb') as f:header=f.readline();first=f.readline()
with gzip.open(right,'rt') as f:rh=f.readline();rr=f.readlines()
assert first and rr
cases=[('duplicate_left','duplicate left orbit'),('missing_finite_left','missing left-action orbit'),
       ('wrong_target_scope','unconsumed earlier left scope'),('truncated_left_crc','gzip CRC/EOF'),
       ('right_code_out_of_range','right function code')]
results=[]
for name,expected in cases:
 stem=OUT/name;rp=Path(str(stem)+'.right_actions.tsv.gz');lp=Path(str(stem)+'.left_actions.tsv.gz')
 assert not rp.exists() and not lp.exists()
 if name=='right_code_out_of_range':
  rows=rr.copy();z=rows[0].rstrip('\n').split('\t');maps=z[3].split(',');maps[0]=str(5**5);z[3]=','.join(maps);rows[0]='\t'.join(z)+'\n'
  with gzip.open(rp,'wt') as f:f.write(rh);f.writelines(rows)
 else:rp.symlink_to(right)
 payload=header+first
 if name=='duplicate_left':payload=header+first+first
 elif name=='missing_finite_left':payload=header
 elif name=='wrong_target_scope':
  z=first.decode().rstrip('\n').split('\t');z[1]='0';payload=header+('\t'.join(z)+'\n').encode()
 data=gzip.compress(payload)
 if name=='truncated_left_crc':data=data[:-8]
 lp.write_bytes(data)
 cmd=command[:-1]+[str(stem)];start=time.monotonic();p=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
 assert p.returncode!=0 and expected in p.stderr,(name,p.returncode,p.stderr)
 out=OUT/(name+'.observed.json')
 result={'case':name,'expected_diagnostic':expected,'observed_exit_code':p.returncode,
  'stderr':p.stderr,'stdout':p.stdout,'wall_seconds':time.monotonic()-start,'inputs':[info(rp),info(lp)]}
 out.write_text(json.dumps(result,indent=2)+'\n');results.append(info(out))
receipt={'status':'PASS_FIVE_STREAMING_RECORD_NEGATIVE_CONTROLS','control':info(controlpath),
 'binary':info(binary),'program':info(Path(__file__)),'cases':results,
 'scope':'Each corrupted or incomplete fixture must be rejected. No fixture output is used as an exclusion certificate.'}
(OUT/'negative_controls_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'cases':len(results)}),flush=True)
