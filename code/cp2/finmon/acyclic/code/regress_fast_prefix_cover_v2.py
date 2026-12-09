#!/usr/bin/env python3
"""Compare the separately frozen fast stream join against exact Python receipts."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess

ROOT=Path(__file__).resolve().parents[2]
OLD=Path('/home/agent/FINMON_CP2_work/acyclic_v15')
NEW=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v16')
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17')
OUT=WORK/'fast_prefix_regressions_v2'
BIN=WORK/'check_prefix_stream_cover_v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def binding(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def load(p):return json.loads(p.read_text())
OUT.mkdir(exist_ok=True)
records=[]
for n in [27,28,29,30,31]:
    old=lambda s:OLD/f'five_{n}_v15.{s}'
    new=lambda s:NEW/f'five_{n}_v16.{s}'
    reference=new('v15_regression.json');ref=load(reference)
    assert ref['status']=='PASS_EXACT_V15_V16_SUBTREE_REGRESSION'
    result=OUT/f'five_{n}.cpp_subtree.json'
    argv=[str(BIN),'regression',str(old('partial_long_prunes.jsonl.gz')),str(new('partial_long_prunes.jsonl.gz')),
          str(old('universal_prunes.jsonl.gz')),str(new('universal_prunes.jsonl.gz')),str(old('tables.jsonl.gz')),str(new('tables.jsonl.gz')),str(result)]
    with (OUT/f'five_{n}.cpp_subtree.stdout').open('xb')as out,(OUT/f'five_{n}.cpp_subtree.stderr').open('xb')as err:
        subprocess.run(argv,stdout=out,stderr=err,check=True)
    got=load(result);assert got['status']=='PASS_FAST_EXACT_PARTIAL_CYLINDER_AND_FULL_RECORD_REGRESSION'
    fields=['old_partial_prefixes','identical_partial_prefixes','old_partial_prefixes_inside_strict_new_ancestor','new_partial_prefixes','old_partial_prefix_counts','universal_records','universal_profile_accounting','tables','table_profile_accounting']
    for key in fields:assert got[key]==ref[key],(n,key)
    for x in got['inputs']:assert sha(Path(x['path']))==x['sha256']
    disjoint=OUT/f'five_{n}.cpp_disjoint.json'
    argv2=[str(BIN),'disjoint',str(new('partial_long_prunes.jsonl.gz')),str(new('universal_prunes.jsonl.gz')),str(new('tables.jsonl.gz')),str(disjoint)]
    with (OUT/f'five_{n}.cpp_disjoint.stdout').open('xb')as out,(OUT/f'five_{n}.cpp_disjoint.stderr').open('xb')as err:
        subprocess.run(argv2,stdout=out,stderr=err,check=True)
    joined=load(disjoint);scope=load(new('scope.json'))
    assert joined['status']=='PASS_FAST_PREFIX_DISJOINT_FROM_ALL_FULL_RECORDS'and scope['status']=='PASS'
    assert joined['partial_prefix_records']==scope['partial_prefix_checker']['records']
    assert joined['counts']['universal_records']==scope['universal_prune_checker']['records']
    assert joined['counts']['retained_tables']==scope['search_summary']['retained']
    assert joined['profile_counts']['universal_records']==[{'profile':x['profile'],'records':x['records']}for x in scope['universal_prune_checker']['profile_counts']]
    for x in joined['inputs']:assert sha(Path(x['path']))==x['sha256']
    records.append({'arrows':n,'python_reference':binding(reference),'cpp_regression':binding(result),'cpp_disjoint':binding(disjoint),'python_scope':binding(new('scope.json'))})
    print(json.dumps({'status':'PASS_ALL_MATHEMATICAL_FIELDS_AND_INPUT_DIGESTS','arrows':n,'old_prefixes':ref['old_partial_prefixes'],'new_prefixes':ref['new_partial_prefixes']}),flush=True)
receipt={'status':'PASS_CPP_PYTHON_EXACT_PREFIX_JOIN_REGRESSION27_THROUGH31','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'comparisons':records,'cpp_source':binding(ROOT/'acyclic/code/check_prefix_stream_cover_v2.cpp'),'independent_infrastructure':binding(ROOT/'monoid/code/check_universal_short_prunes.cpp'),'binary':binding(BIN),'regression_source':binding(Path(__file__).resolve()),'scope':'Every mathematical aggregate and per-profile field, plus all input byte hashes, agrees with the complete frozen Python31 and smaller receipts. This comparison does not replace independent graph-validity or full-nerve checks.'}
target=OUT/'regression_verified.json'
with target.open('x')as f:f.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'receipt':str(target)}),flush=True)
