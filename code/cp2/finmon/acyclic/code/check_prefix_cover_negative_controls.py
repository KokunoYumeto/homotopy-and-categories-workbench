#!/usr/bin/env python3
"""Targeted malformed-cylinder controls for the separate streaming-key join."""
from pathlib import Path
import copy,gzip,hashlib,json,subprocess,datetime
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17')
OUT=WORK/'fast_prefix_regressions_v2/negative_controls'
BIN=WORK/'check_prefix_stream_cover_v2'
OUT.mkdir(parents=True,exist_ok=False)
with gzip.open('/workspace/library-files/FINMON_CP2_work/acyclic_v16/five_30_v16.partial_long_prunes.jsonl.gz','rb')as f:raw=f.readline()
base=json.loads(raw)
def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def gz(name,lines):
    p=OUT/(name+'.jsonl.gz')
    with p.open('xb')as rawfile:
        with gzip.GzipFile(filename='',mode='wb',fileobj=rawfile,mtime=0)as z:
            for line in lines:z.write(line)
    return p
empty=gz('empty',[]);one=gz('valid_one',[raw]);results=[]
def run(name,mode,paths,accept=False):
    receipt=OUT/(name+'.receipt.json');argv=[str(BIN),mode,*map(str,paths),str(receipt)]
    r=subprocess.run(argv,capture_output=True)
    (OUT/(name+'.stdout')).write_bytes(r.stdout);(OUT/(name+'.stderr')).write_bytes(r.stderr)
    assert (r.returncode==0)==accept,(name,r.returncode,r.stderr)
    assert receipt.exists()==accept,(name,'unexpected receipt')
    results.append({'name':name,'accepted':accept,'returncode':r.returncode,'stderr':r.stderr.decode(),'argv':argv})
run('positive_identical_prefix','regression',[one,one,empty,empty,empty,empty],True)
run('duplicate_prefix','disjoint',[gz('duplicate',[raw,raw]),empty,empty])
short=copy.deepcopy(base);flat=short['p']+short['q']+short['r'];k=max(0,short['prefix_length']-1)
flat[k:]=[-1]*(len(flat)-k);i=0
for field in ['p','q','r']:n=len(short[field]);short[field]=flat[i:i+n];i+=n
short['prefix_length']=k
run('ancestor_overlap','disjoint',[gz('overlap',[packed(short),raw]),empty,empty])
run('missing_cover','regression',[one,empty,empty,empty,empty,empty])
changed=copy.deepcopy(base);changed['raw_short_completions']=str(int(changed['raw_short_completions'])+1)
run('same_key_different_bytes','regression',[one,gz('changed_bytes',[packed(changed)]),empty,empty,empty,empty])
complete={k:base[k]for k in ['profile','p','q','r']}
for field in ['p','q','r']:complete[field]=[max(0,x)for x in complete[field]]
full=gz('covered_full',[packed(complete)])
run('full_leaf_in_partial','disjoint',[one,full,empty])
run('unaccounted_new_full','regression',[empty,empty,empty,full,empty,empty])
swapped={'p':base['p'],'profile':base['profile'],**{k:v for k,v in base.items()if k not in ['p','profile']}}
run('noncanonical_leading_order','disjoint',[gz('swapped',[packed(swapped)]),empty,empty])
bad=copy.deepcopy(base);bad['prefix_length']=len(base['p'])+len(base['q'])+len(base['r'])+1
run('length_out_of_range','disjoint',[gz('bad_length',[packed(bad)]),empty,empty])
bad=copy.deepcopy(base);bad['p'][0]=-1
run('unknown_inside_known_prefix','disjoint',[gz('bad_suffix',[packed(bad)]),empty,empty])
dup=raw[:-2]+b',"prefix_length":'+str(base['prefix_length']).encode()+b'}\n'
run('duplicate_declared_length','disjoint',[gz('duplicate_length',[dup]),empty,empty])
escaped=raw[:-2]+b',"prefix_\\u006cength":'+str(base['prefix_length']).encode()+b'}\n'
run('escaped_duplicate_length','disjoint',[gz('escaped_length',[escaped]),empty,empty])
overflow=raw.replace(b'"profile":[',b'"profile":[9223372036854775808,',1)
run('integer_overflow','disjoint',[gz('overflow',[overflow]),empty,empty])
truncated=OUT/'truncated_gzip.jsonl.gz';truncated.write_bytes(one.read_bytes()[:-5])
run('gzip_trailer_truncation','disjoint',[truncated,empty,empty])
receipt={'status':'PASS_STREAM_COVER_POSITIVE_AND13_NEGATIVE_CONTROLS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'positive_controls':1,'negative_controls':13,'records':results,'scope':'Synthetic malformed-input controls target only exact stream-cover logic, not mathematical graph validity. Actual closed mathematical-stream regressions are separate.','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'checker_source_sha256':hashlib.sha256((ROOT/'acyclic/code/check_prefix_stream_cover_v2.cpp').read_bytes()).hexdigest(),'binary_sha256':hashlib.sha256(BIN.read_bytes()).hexdigest()}
with (OUT/'verified.json').open('x')as f:f.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'positive':1,'negative':13}),flush=True)
