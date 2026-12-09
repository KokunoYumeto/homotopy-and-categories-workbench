"""Bind an existing exact-reuse receipt to the actual checker source files.

This additional audit leaves the frozen split program, split proof, and
joined receipt unchanged.
"""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('stem');a=p.parse_args()
    root=Path(__file__).resolve().parents[2]
    joined_path=Path(a.stem+'.universal_prunes.verified.json')
    joined=json.loads(joined_path.read_text())
    assert joined['status']=='PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE'
    join_source=root/'acyclic/code/reuse_universal_prune_checks.py'
    assert joined['checker_sha256']==digest(join_source)
    split_path=Path(joined['exact_substream_join_path']);split=json.loads(split_path.read_text())
    assert digest(split_path)==joined['exact_substream_join_sha256']
    assert split['split_source_sha256']==digest(join_source)
    assert split['status']=='PASS_EXACT_OLD_PRUNE_SUBSTREAM_EQUALITY'
    checkers={
        'identical_old_substream':root/'monoid/code/check_universal_short_prunes.py',
        'new_square_substream':root/'code/check_universal_short_prunes_v12.py'}
    assert {x['role'] for x in joined['verification_dependencies']}==set(checkers)
    bound=[]
    for dependency in joined['verification_dependencies']:
        role=dependency['role'];source=checkers[role];source_sha=digest(source)
        receipt_path=Path(dependency['receipt_path']);receipt=json.loads(receipt_path.read_text())
        assert digest(receipt_path)==dependency['receipt_sha256']
        assert dependency['checker_sha256']==receipt['checker_sha256']==source_sha
        assert receipt['status']=='PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE'
        assert len(receipt['inputs'])==1 and receipt['inputs'][0]==dependency['input']
        source_input=receipt['inputs'][0];input_path=Path(source_input['path'])
        assert digest(input_path)==source_input['sha256']
        split_key='old_gzip_sha256' if role=='identical_old_substream' else 'square_gzip_sha256'
        assert source_input['sha256']==split[split_key]
        if receipt.get('per_record_receipt'):
            detail=receipt['per_record_receipt'];assert digest(Path(detail['path']))==detail['sha256']
        bound.append({'role':role,'checker_source':str(source),'checker_source_sha256':source_sha,
                      'receipt_path':str(receipt_path),'receipt_sha256':digest(receipt_path),
                      'literal_input':source_input,'records':receipt['records']})
    assert len(joined['inputs'])==1
    actual_input=joined['inputs'][0]
    assert digest(Path(actual_input['path']))==actual_input['sha256']==split['new_gzip_sha256']
    assert sum(x['records'] for x in bound)==joined['records']==split['records']
    out={'status':'PASS_ACTUAL_CHECKER_SOURCE_AND_REUSE_PROVENANCE',
         'joined_receipt_path':str(joined_path),'joined_receipt_sha256':digest(joined_path),
         'split_path':str(split_path),'split_sha256':digest(split_path),
         'join_source':str(join_source),'join_source_sha256':digest(join_source),
         'independent_checks':bound,'records':joined['records'],
         'audit_source_sha256':digest(Path(__file__))}
    Path(a.stem+'.prune_reuse_provenance.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'status':out['status'],'records':out['records']}))


if __name__=='__main__':main()
