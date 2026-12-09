"""Exact ordered regression for the new partial-prefix pruning step.

Every old complete universal record is either in one recorded disjoint
prefix cylinder or is byte-for-byte the next new complete record.  This
checks the implementation's subtree accounting; individual connectedness
witnesses are checked by a separately authored program.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()


def full_key(record):
    values=tuple(record['p']+record['q']+record['r'])
    assert all(type(x) is int and x>=0 for x in values)
    return tuple(record['profile']),values


class PrefixCursor:
    def __init__(self,path):
        self.stream=gzip.open(path,'rb');self.current=None;self.previous=None
        self.last_read=None;self.records=0;self.by_profile=Counter();self.advance()

    def advance(self):
        if self.current is not None:self.previous=self.current
        line=self.stream.readline()
        if not line:self.current=None;return
        assert line.endswith(b'\n');r=json.loads(line)
        values=tuple(r['p']+r['q']+r['r']);length=r['prefix_length']
        assert 0<=length<=len(values)
        assert all(x>=0 for x in values[:length]) and all(x==-1 for x in values[length:])
        item=(tuple(r['profile']),values[:length])
        if self.last_read is not None:
            assert self.last_read<item,'Prefix records are not strictly ordered'
            if self.last_read[0]==item[0]:
                assert item[1][:len(self.last_read[1])]!=self.last_read[1],'Prefix cylinders overlap'
        self.last_read=item;self.current=item;self.records+=1;self.by_profile[item[0]]+=1

    def covers(self,key):
        while self.current is not None and self.current<=key:self.advance()
        prior=self.previous
        return prior is not None and prior[0]==key[0] and key[1][:len(prior[1])]==prior[1]

    def finish(self):
        while self.current is not None:self.advance()
        self.stream.close()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('old');p.add_argument('new');a=p.parse_args()
    old_path=Path(a.old+'.universal_prunes.jsonl.gz')
    new_path=Path(a.new+'.universal_prunes.jsonl.gz')
    prefix_path=Path(a.new+'.partial_long_prunes.jsonl.gz')
    old_summary=json.loads(Path(a.old+'.summary.json').read_text())
    new_summary=json.loads(Path(a.new+'.summary.json').read_text())
    assert old_summary['status']==new_summary['status']=='COMPLETE'
    assert old_summary['arrows']==new_summary['arrows']
    old_profiles=[json.loads(x) for x in Path(a.old+'.profiles.jsonl').read_text().splitlines()]
    new_profiles=[json.loads(x) for x in Path(a.new+'.profiles.jsonl').read_text().splitlines()]
    assert len(old_profiles)==len(new_profiles)
    for x,y in zip(old_profiles,new_profiles):
        for field in ('profile','f_vector','binary_act_skip','short_composite_skip','long_composite_skip','two_double_graph_skip','four_double_skip'):
            assert x[field]==y[field]
    cursor=PrefixCursor(prefix_path);old_count=covered=remaining=0;last=None
    by_covered=Counter();by_remaining=Counter()
    with gzip.open(old_path,'rb') as old,gzip.open(new_path,'rb') as new:
        for line in old:
            assert line.endswith(b'\n');record=json.loads(line);key=full_key(record)
            if last is not None:assert last<key,'Old full short tuples are not strictly ordered'
            last=key;old_count+=1
            if cursor.covers(key):covered+=1;by_covered[key[0]]+=1
            else:
                assert new.readline()==line,'Remaining complete record differs or is missing'
                remaining+=1;by_remaining[key[0]]+=1
        assert new.read()==b'','Unaccounted new full universal records'
    cursor.finish()
    assert cursor.records==new_summary['partial_long03_pruned']+new_summary['partial_long14_pruned']
    assert old_count==sum(old_summary[k] for k in ('universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned'))
    assert remaining==sum(new_summary[k] for k in ('universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned'))
    assert cursor.by_profile==Counter({tuple(r['profile']):r['partial_long03_pruned']+r['partial_long14_pruned'] for r in new_profiles if r['partial_long03_pruned']+r['partial_long14_pruned']})
    report={'status':'PASS_EXACT_PARTIAL_SUBTREE_REGRESSION','arrows':new_summary['arrows'],
            'profiles':len(new_profiles),'old_universal_records':old_count,
            'covered_old_records':covered,'identical_remaining_records':remaining,
            'partial_prefix_records':cursor.records,'individual_prefix_validity_is_separate':True,
            'old_universal_gzip_sha256':digest(old_path),'new_universal_gzip_sha256':digest(new_path),
            'partial_prefix_gzip_sha256':digest(prefix_path),'comparison_source_sha256':digest(Path(__file__)),
            'profile_accounting':[{'profile':list(h),'old_records_covered':by_covered[h],
                                    'identical_remaining':by_remaining[h],'partial_prefixes':cursor.by_profile[h]}
                                  for h in sorted(set(by_covered)|set(by_remaining)|set(cursor.by_profile))]}
    Path(a.new+'.subtree_regression.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='profile_accounting'}))


if __name__=='__main__':main()
