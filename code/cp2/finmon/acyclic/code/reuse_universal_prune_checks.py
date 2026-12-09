"""Exactly reuse a closed v11 prune check inside a closed v12 run.

The complete old-reason substream must be byte-for-byte equal to the old
checked stream.  New square records are retained separately and checked
by the standalone v12 checker.  The final receipt lists both dependencies.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

PASS='PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE'


def digest(path,uncompressed=False):
    h=hashlib.sha256()
    with (gzip.open(path,'rb') if uncompressed else path.open('rb')) as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()


def write(path,obj):
    temp=Path(str(path)+'.tmp');temp.write_text(json.dumps(obj,indent=2)+'\n');temp.replace(path)


def profile_rows(counter):
    return [{'profile':list(h),'records':n} for h,n in sorted(counter.items())]


def counters(receipt):
    return Counter({tuple(row['profile']):row['records'] for row in receipt['profile_counts']})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['split','join']);p.add_argument('old');p.add_argument('new');a=p.parse_args()
    old=lambda ext:Path(a.old+'.'+ext);new=lambda ext:Path(a.new+'.'+ext)
    old_source=old('universal_prunes.jsonl.gz');new_source=new('universal_prunes.jsonl.gz');square_source=new('square_prunes.jsonl.gz')
    osum=json.loads(old('summary.json').read_text());nsum=json.loads(new('summary.json').read_text())
    assert osum['status']==nsum['status']=='COMPLETE' and osum['arrows']==nsum['arrows']
    if a.mode=='split':
        assert not square_source.exists(),'Do not overwrite a prior closed split'
        old_hash=hashlib.sha256();square_hash=hashlib.sha256();old_profiles=Counter();square_profiles=Counter();reasons=Counter();literal_old_bytes=0
        # Simultaneous reading proves byte equality directly, beyond digest equality.
        with gzip.open(new_source,'rb') as source,gzip.open(old_source,'rb') as prior,square_source.open('wb') as dest:
            with gzip.GzipFile(filename='',mode='wb',fileobj=dest,mtime=0,compresslevel=6) as square:
                for line in source:
                    assert line.endswith(b'\n');r=json.loads(line);h=tuple(r['profile']);reason=r['reason'];reasons[reason]+=1
                    if reason in ('H3_positive','H2_zero'):
                        assert prior.readline()==line,'Old-reason stream differs in bytes or order'
                        old_hash.update(line);old_profiles[h]+=1;literal_old_bytes+=len(line)
                    else:
                        assert reason=='all_squares_zero';square.write(line);square_hash.update(line);square_profiles[h]+=1
                assert prior.read()==b'','Old checked stream has unmatched records'
        assert reasons['H3_positive']==osum['universal_H3_pruned']==nsum['universal_H3_pruned']
        assert reasons['H2_zero']==osum['universal_H2zero_pruned']==nsum['universal_H2zero_pruned']
        assert reasons['all_squares_zero']==nsum['universal_square_pruned']
        out={'status':'PASS_EXACT_OLD_PRUNE_SUBSTREAM_EQUALITY','arrows':nsum['arrows'],
             'old_source':str(old_source),'new_source':str(new_source),'square_source':str(square_source),
             'old_gzip_sha256':digest(old_source),'new_gzip_sha256':digest(new_source),'square_gzip_sha256':digest(square_source),
             'old_substream_sha256':old_hash.hexdigest(),'square_substream_sha256':square_hash.hexdigest(),
             'literal_old_bytes_compared':literal_old_bytes,'records':sum(reasons.values()),'reasons':dict(reasons),
             'old_profiles':profile_rows(old_profiles),'square_profiles':profile_rows(square_profiles),
             'split_source_sha256':digest(Path(__file__))}
        assert out['old_substream_sha256']==digest(old_source,True)
        assert out['square_substream_sha256']==digest(square_source,True)
        write(new('prune_split.json'),out)
        print(json.dumps({'status':out['status'],'old_records':sum(old_profiles.values()),'new_square_records':sum(square_profiles.values())}))
        return
    split=json.loads(new('prune_split.json').read_text())
    assert split['status']=='PASS_EXACT_OLD_PRUNE_SUBSTREAM_EQUALITY'
    for path,key in [(old_source,'old_gzip_sha256'),(new_source,'new_gzip_sha256'),(square_source,'square_gzip_sha256')]:
        assert digest(path)==split[key]
    assert split['split_source_sha256']==digest(Path(__file__))
    base_path=old('universal_prunes.verified.json');square_path=new('square_prunes.verified.json')
    base=json.loads(base_path.read_text());square=json.loads(square_path.read_text())
    for receipt,path in [(base,old_source),(square,square_source)]:
        assert receipt['status']==PASS and len(receipt['inputs'])==1
        assert receipt['inputs'][0]['sha256']==digest(path)
        assert receipt['inputs'][0]['records']==receipt['records']
    assert counters(base)==Counter({tuple(x['profile']):x['records'] for x in split['old_profiles']})
    assert counters(square)==Counter({tuple(x['profile']):x['records'] for x in split['square_profiles']})
    assert set(base['reasons'])<=set(('H3_positive','H2_zero'))
    assert set(square['reasons'])<=set(('all_squares_zero',))
    reasons=Counter(base['reasons'])+Counter(square['reasons'])
    assert dict(reasons)==split['reasons']
    assert base['records']+square['records']==split['records']==sum(reasons.values())
    assert reasons['H3_positive']==nsum['universal_H3_pruned']
    assert reasons['H2_zero']==nsum['universal_H2zero_pruned']
    assert reasons['all_squares_zero']==nsum['universal_square_pruned']
    dependencies=[]
    for role,path,receipt in [('identical_old_substream',base_path,base),('new_square_substream',square_path,square)]:
        dependencies.append({'role':role,'receipt_path':str(path),'receipt_sha256':digest(path),
                             'checker_sha256':receipt['checker_sha256'],'input':receipt['inputs'][0],
                             'ordered_record_and_literal_comparison_sha256':receipt.get('ordered_record_and_literal_comparison_sha256'),
                             'per_record_receipt':receipt.get('per_record_receipt')})
    out={'status':PASS,'records':split['records'],'reasons':dict(reasons),
         'profile_counts':profile_rows(counters(base)+counters(square)),
         'equations':dict(Counter(base['equations'])+Counter(square['equations'])),
         'inputs':[{'path':str(new_source),'sha256':digest(new_source),'records':split['records']}],
         'verification_dependencies':dependencies,'exact_substream_join_path':str(new('prune_split.json')),
         'exact_substream_join_sha256':digest(new('prune_split.json')),
         'checker_sha256':digest(Path(__file__)),
         'scope_note':'Every full v12 record is independently checked: old reasons by direct byte-for-byte equality with the closed checked v11 stream; new square reasons by the standalone independent v12 checker. All exact count and per-profile joins passed. Enumeration completeness is a separate obligation.'}
    write(new('universal_prunes.verified.json'),out)
    print(json.dumps({'status':PASS,'records':out['records'],'reasons':out['reasons'],'method':'exact reuse plus independently checked new squares'}))


if __name__=='__main__':main()
