"""Compare full profile coverage and account for every old retained table.

Used for the complete 27-arrow v10/v11 regression.  Each old literal table is
parsed independently into its three short product arrays and matched to an
actual independently checked v11 prune record.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(record):
    return tuple(tuple(record[name]) for name in ('profile', 'p', 'q', 'r'))


def short_record(record):
    h = record['profile']
    endpoints = [(i,j) for i in range(5) for j in range(i+1,5)]
    source = list(range(5)); target = list(range(5)); hom = {}
    for (i,j), size in zip(endpoints,h):
        hom[i,j] = list(range(len(source),len(source)+size))
        source.extend([i]*size);target.extend([j]*size)
    entries = iter(record['products']); product = {}
    for a in range(5,len(source)):
        for b in range(5,len(source)):
            if target[a] == source[b]:
                c = next(entries)
                assert c in hom[source[a],target[b]]
                product[a,b] = c
    assert next(entries, None) is None
    result = {'profile':h}
    for name,i in zip(('p','q','r'),range(3)):
        result[name] = [product[a,b]-hom[i,i+2][0]
                        for a in hom[i,i+1] for b in hom[i+1,i+2]]
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('old');parser.add_argument('new');parser.add_argument('out',type=Path)
    a=parser.parse_args();old=lambda ext:Path(a.old+'.'+ext);new=lambda ext:Path(a.new+'.'+ext)
    old_rows=[json.loads(line) for line in old('profiles.jsonl').read_text().splitlines()]
    new_rows=[json.loads(line) for line in new('profiles.jsonl').read_text().splitlines()]
    assert len(old_rows)==len(new_rows)
    for x,y in zip(old_rows,new_rows):
        for field in x:
            if field in ('profile','f_vector') or field.endswith('_skip'):
                assert x[field]==y[field]
    receipt=json.loads(new('universal_prunes.verified.json').read_text())
    assert receipt['status']=='PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE'
    assert receipt['inputs'][0]['sha256']==digest(new('universal_prunes.jsonl.gz'))
    with gzip.open(new('universal_prunes.jsonl.gz'),'rt') as f:
        prunes={key(json.loads(line)) for line in f}
    retained=0;matched=set()
    with gzip.open(old('tables.jsonl.gz'),'rt') as f:
        for line in f:
            k=key(short_record(json.loads(line)))
            assert k in prunes
            retained+=1;matched.add(k)
    assert retained==sum(x['retained'] for x in old_rows)
    assert sum(x['retained'] for x in new_rows)==0
    result={'status':'PASS_COMPLETE_PROFILE_AND_OLD_TABLE_REGRESSION',
            'profiles':len(old_rows),'old_retained_tables':retained,
            'distinct_old_short_tuples':len(matched),'every_old_table_accounted_by_checked_prune':True,
            'old_profile_sha256':digest(old('profiles.jsonl')),
            'new_profile_sha256':digest(new('profiles.jsonl')),
            'old_table_gzip_sha256':digest(old('tables.jsonl.gz')),
            'new_prune_gzip_sha256':digest(new('universal_prunes.jsonl.gz')),
            'independent_prune_receipt_sha256':digest(new('universal_prunes.verified.json')),
            'comparison_source_sha256':digest(Path(__file__))}
    a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':main()
