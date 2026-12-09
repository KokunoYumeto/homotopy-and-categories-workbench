#!/usr/bin/env python3
"""Bind the actual21-record adapter control and exercise the frozen H3 checker."""
from pathlib import Path
from datetime import datetime,timezone
import gzip,hashlib,json,resource,subprocess,time
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
HULL=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
BIN=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3/builds/check_literal_bisets19_p9_1')
OUT=BASE/'hull_h3_adapter/final_controls_001';OUT.mkdir(exist_ok=False)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert ref(BIN)['sha256']=='3711b116f6fc479b81dfbd64ba73644774e37fa1487890afd0774136b4ae8361'
adapter=BASE/'code/check_faithful_h3_subset_v2.py'
assert ref(adapter)['sha256']=='f5a831a71dc11731211bd4021b3a1c7a99e8875549f8c8e14edc99e5b1228226'
receipt_path=BASE/'hull_h3_adapter/control_002/complete_verified.json'
j=json.loads(receipt_path.read_text())
assert j['status']=='PASS_EXACT_H3_SUBSET_AND_LITERAL_RECORD_PARTITION'
assert j['profile']==[11,3,3] and j['original_retained_records']==284
assert j['counts']=={'square_zero_original':263,'selected_original':21,'unexcluded_original':0}
assert j['independent_H3_result']['positive_H3']==21 and j['independent_H3_execution']['exit_code']==0
for r in list(j['streams'].values())+[j['partition_ledger'],j['program'],j['checker_binary'],j['checker_source'],j['closed_receipt']]:assert ref(r['path'])==r
stages=[]
def run(name,path,success,error=None):
 stdout=OUT/(name+'.stdout');stderr=OUT/(name+'.stderr');started=time.monotonic()
 with stdout.open('wb') as f,stderr.open('wb') as g:p=subprocess.run([str(BIN),str(path)],stdout=f,stderr=g)
 observed={'name':name,'command':[str(BIN),str(path)],'exit_code':p.returncode,'seconds':time.monotonic()-started,'input':ref(path),'stdout':ref(stdout),'stderr':ref(stderr)}
 (OUT/(name+'.observed.json')).write_text(json.dumps(observed,indent=2)+'\n');stages.append(observed)
 assert (p.returncode==0)==success
 if error:assert error in stderr.read_text()
 return json.loads(stdout.read_text()) if success else None
old=HULL/'eight_positive_H3_square_controls.tsv.gz'
old_result=run('eight_prior_positive_H3',old,True)
assert old_result['records']==old_result['positive_H3']==8 and old_result['square_zero']==old_result['unexcluded_records']==0
with gzip.open(j['streams']['selected_H3']['path'],'rb') as f:
 assert next(f)==HEADER;positive=next(f).rstrip(b'\n').split(b'\t')
with gzip.open(j['streams']['square_zero_original']['path'],'rb') as f:
 assert next(f)==HEADER;zero=next(f).rstrip(b'\n').split(b'\t')
bad_zero=zero.copy();bad_zero[3]=b'3';bad_zero[5]=b'-'
bad_alpha=positive.copy();bad_alpha[4]=b'0x0'
bad_table=positive.copy();word=bytearray(bad_table[2]);word[0]=ord('.');bad_table[2]=bytes(word)
for name,fields,error in [('false_positive_H3',bad_zero,'positive H3'),('zero_generator',bad_alpha,'nonboundary generator'),('untyped_identity',bad_table,'typed domain')]:
 path=OUT/(name+'.tsv.gz')
 with gzip.GzipFile(filename=str(path),mode='wb',mtime=0) as f:f.write(HEADER+b'\t'.join(fields)+b'\n')
 run(name,path,False,error)
out=OUT/'complete_verified.json'
result={'status':'PASS_H3_ADAPTER_ACTUAL21_AND_EIGHT_PRIOR_POSITIVES_WITH_THREE_REJECTIONS',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),'adapter':ref(adapter),
 'adapter_control':ref(receipt_path),'derivation':ref(BASE/'hull_h3_adapter/v2_derivation.json'),
 'original_records':284,'unchanged_zero_square_records':263,'independently_verified_positive_H3_records':21,
 'old_positive_control':old_result,'observed_stages':stages,
 'scope':'Control and source-validation evidence only. No actual11/3/5 or whole-budget exclusion is claimed.'}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(out)))
