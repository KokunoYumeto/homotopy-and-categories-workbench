#!/usr/bin/env python3
"""Bind the complete V19 retained stream to the independently checked probe.

This does not validate the exhaustive census's discarded branches. It checks
only literal retained-stream identity, closed producer states, per-profile
counts, standalone table extraction and each individual checker receipt.
"""
from pathlib import Path
from datetime import datetime, timezone
import gzip, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
WORK = Path('/workspace/library-files/FINMON_CP2_work')
OLD = WORK/'acyclic_v19'
NEW = WORK/'acyclic_v20/profile2378_probe'

def record(path):
    data=path.read_bytes()
    return dict(path=str(path),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
def read(path):
    return json.loads(path.read_text())

old = OLD/'five_32_v19.tables.jsonl.gz'
new = NEW/'profile2378.tables.jsonl.gz'
x,y=gzip.decompress(old.read_bytes()),gzip.decompress(new.read_bytes())
assert x==y and x.endswith(b'\n')
lines=x.splitlines(keepends=True)
assert len(lines)==24
profile=[2,3,2,1,4,4,2,4,3,2]
rows=[json.loads(line) for line in lines]
assert all(r['profile']==profile and len(r['products'])==89 for r in rows)
old_summary=read(OLD/'five_32_v19.summary.json')
assert old_summary['status']=='COMPLETE' and old_summary['skipped_profiles']==0
assert old_summary['profiles']==7390 and old_summary['retained']==24
assert read(OLD/'five_32_v19.exit.json')['returncode']==0
assert read(NEW/'exit.json')['returncode']==0
new_summary=read(NEW/'summary.json')
assert new_summary['status']=='ONE_PROFILE_PRODUCER_COMPLETE_ONLY'
assert new_summary['profiles']==1 and new_summary['retained']==24
log=[json.loads(line) for line in (OLD/'five_32_v19.profiles.jsonl').read_text().splitlines()]
assert len(log)==7390 and log[2378]['profile']==profile
assert sum(r['retained'] for r in log)==24 and log[2378]['retained']==24
for field in ('tables','h1pass','h2pass','retained'):
    assert log[2378][field]==new_summary[field]
receipts=[]
for i,(raw,r) in enumerate(zip(lines,rows),1):
    stem=NEW/'candidate_checks'/f'candidate_{i:04d}'
    literal=Path(str(stem)+'.json')
    checkpath=Path(str(stem)+'.verified.json')
    d=read(literal);c=read(checkpath)
    assert d['arrows']==32 and d['table']==r
    assert c['literal']==record(literal)
    assert c['raw_record_sha256']==hashlib.sha256(raw).hexdigest()
    for field in ('closed_single_record_stream','certificate'):
        assert c[field]==record(Path(c[field]['path']))
    assert gzip.decompress(Path(c['closed_single_record_stream']['path']).read_bytes())==raw
    for run in c['runs']:
        assert run['returncode']==0
        for field in ('stdout','stderr'):
            assert run[field]==record(Path(run[field]['path']))
    producer=read(Path(c['runs'][0]['stdout']['path']))
    checked=read(Path(c['runs'][1]['stdout']['path']))
    assert producer==c['producer_summary'] and checked==c['independent_checker_summary']
    assert producer['status']=='COMPLETE' and checked['status']=='PASS'
    assert producer['records']==checked['records']==1
    assert checked['positive_H3']==0
    zero=checked['square_zero']==1
    assert checked['unexcluded_records']==int(not zero)
    assert c['status']==('CHECKED_LITERAL_SQUARE_ZERO' if zero else 'REQUIRES_INDEPENDENT_INTEGRAL_CUP_CHECK')
    receipts.append(dict(index=i,status=c['status'],receipt=record(checkpath)))
result=dict(status='PASS_CLOSED_V19_AND_ONE_PROFILE_V20_RETAINED_STREAM_IDENTITY_AND24_LITERAL_CHECKS',
    utc=datetime.now(timezone.utc).isoformat(),source=record(Path(__file__)),
    original_stream=record(old),regenerated_stream=record(new),
    uncompressed_sha256=hashlib.sha256(x).hexdigest(),uncompressed_bytes=len(x),records=24,
    original_profile_index=2378,profile=profile,
    original_producer_summary=record(OLD/'five_32_v19.summary.json'),
    original_producer_exit=record(OLD/'five_32_v19.exit.json'),
    original_profile_log=record(OLD/'five_32_v19.profiles.jsonl'),
    regenerated_producer_summary=record(NEW/'summary.json'),
    regenerated_producer_exit=record(NEW/'exit.json'),
    regenerated_derivation=record(NEW/'derivation.json'),
    watcher=record(ROOT/'acyclic/code/watch_profile2378_candidates.py'),
    square_zero=16,integral_checks_required=8,record_receipts=receipts,
    observed_sessions=dict(original_producer=dict(session=72041,exit_code=0),
       original_waiting_verifier=dict(session=12752,exit_code=1,
         reason='Intentional fail-closed retained-table gate: integral/cup treatment required; no scope completion.'),
       one_profile_producer=dict(session=70727,exit_code=0),watcher=dict(session=5153,exit_code=0)),
    scope='Only the complete retained literal streams and their individual checks are joined. No global32 exclusion, exhaustive branch-certificate completion, or CP2 upper witness is asserted by this receipt.')
assert sum(r['status']=='CHECKED_LITERAL_SQUARE_ZERO' for r in receipts)==16
out=ROOT/'acyclic/outputs/five32_retained_stream_identity_verified.json'
with out.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(status=result['status'],receipt=record(out))))
