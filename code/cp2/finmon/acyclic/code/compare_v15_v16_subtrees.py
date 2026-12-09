#!/usr/bin/env python3
"""Exact old/new subtree regression: all lost old leaves are in new cylinders.

No producer is imported. Old partial cylinders must be contained in a new
partial cylinder. Equal cylinders preserve exact original singleton-record
bytes. Every old complete universal/table leaf is covered by a new cylinder
or equals the next new complete record byte for byte.
"""
import argparse,gzip,hashlib,json
from collections import Counter
from pathlib import Path
from compare_partial_subtree_cover import PrefixCursor,full_key
from compare_v10_v11_regression import short_record

def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def prefix_key(r):
 values=tuple(r['p']+r['q']+r['r']);k=r['prefix_length']
 assert 0<=k<=len(values) and all(x>=0 for x in values[:k]) and all(x==-1 for x in values[k:])
 return tuple(r['profile']),values[:k]
class LiteralPrefixCursor:
 def __init__(self,path):self.stream=gzip.open(path,'rb');self.current=None;self.previous=None;self.last=None;self.records=0;self.advance()
 def advance(self):
  if self.current is not None:self.previous=self.current
  line=self.stream.readline()
  if not line:self.current=None;return
  assert line.endswith(b'\n');key=prefix_key(json.loads(line))
  if self.last is not None:
   assert self.last<key
   assert self.last[0]!=key[0]or key[1][:len(self.last[1])]!=self.last[1]
  self.last=key;self.current=(key,line);self.records+=1
 def covering(self,key):
  while self.current is not None and self.current[0]<=key:self.advance()
  if self.previous is None:return None
  prior,line=self.previous
  if prior[0]==key[0]and key[1][:len(prior[1])]==prior[1]:return prior,line
  return None
 def finish(self):
  while self.current is not None:self.advance()
  self.stream.close()

def main():
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);args=p.parse_args()
 old=lambda s:Path(str(args.old)+'.'+s);new=lambda s:Path(str(args.new)+'.'+s)
 os=json.loads(old('summary.json').read_text());ns=json.loads(new('summary.json').read_text())
 assert os['status']==ns['status']=='COMPLETE'and os['arrows']==ns['arrows']and os['skipped_profiles']==ns['skipped_profiles']==0
 op=[json.loads(x)for x in old('profiles.jsonl').read_text().splitlines()];np=[json.loads(x)for x in new('profiles.jsonl').read_text().splitlines()]
 assert len(op)==len(np)==os['profiles']==ns['profiles']
 for x,y in zip(op,np):
  for key in ['profile','f_vector']+[k for k in x if k.endswith('_skip')]:assert x[key]==y[key]
  assert y['nodes']<=x['nodes']
 cursor=LiteralPrefixCursor(new('partial_long_prunes.jsonl.gz'));old_partials=equal=ancestor=0;last=None;by_profile=Counter()
 with gzip.open(old('partial_long_prunes.jsonl.gz'),'rb')as stream:
  for line in stream:
   assert line.endswith(b'\n');record=json.loads(line);key=prefix_key(record)
   if last is not None:assert last<key
   last=key;match=cursor.covering(key);assert match is not None,'An old pruned cylinder is not covered'
   newkey,newline=match
   if newkey==key:assert newline==line;equal+=1
   else:ancestor+=1
   old_partials+=1;by_profile[key[0]]+=1
 cursor.finish();assert cursor.records==ns['partial_long03_pruned']+ns['partial_long14_pruned']
 assert old_partials==os['partial_long03_pruned']+os['partial_long14_pruned']
 def compare_full(suffix,retained=False):
  cursor=PrefixCursor(new('partial_long_prunes.jsonl.gz'));counts=Counter();previous=None;by=Counter()
  with gzip.open(old(suffix),'rb')as before,gzip.open(new(suffix),'rb')as after:
   for line in before:
    assert line.endswith(b'\n');record=json.loads(line);key=full_key(short_record(record)if retained else record)
    if previous is not None:assert previous<=key if retained else previous<key
    previous=key;counts['old']+=1
    if cursor.covers(key):counts['covered']+=1;by[(key[0],'covered')]+=1
    else:assert after.readline()==line;counts['identical_remaining']+=1;by[(key[0],'identical_remaining')]+=1
   assert after.read()==b'','Unaccounted new full record'
  cursor.finish();assert cursor.records==ns['partial_long03_pruned']+ns['partial_long14_pruned']
  for k in ['old','covered','identical_remaining']:counts[k]+=0
  return dict(counts),[{'profile':list(h),'kind':kind,'records':count}for(h,kind),count in sorted(by.items())]
 universal,details=compare_full('universal_prunes.jsonl.gz')
 assert universal['old']==sum(os[k]for k in ['universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned'])
 assert universal['identical_remaining']==sum(ns[k]for k in ['universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned'])
 tables,table_details=compare_full('tables.jsonl.gz',True)
 assert tables['old']==os['retained']and tables['identical_remaining']==ns['retained']
 receipt={'status':'PASS_EXACT_V15_V16_SUBTREE_REGRESSION','arrows':ns['arrows'],'profiles':len(np),'old_partial_prefixes':old_partials,'identical_partial_prefixes':equal,'old_partial_prefixes_inside_strict_new_ancestor':ancestor,'new_partial_prefixes':cursor.records,'old_partial_prefix_counts':[{'profile':list(h),'records':v}for h,v in sorted(by_profile.items())],'universal_records':universal,'universal_profile_accounting':details,'tables':tables,'table_profile_accounting':table_details,'old_files':{s:sha(old(s))for s in ['summary.json','profiles.jsonl','partial_long_prunes.jsonl.gz','universal_prunes.jsonl.gz','tables.jsonl.gz']},'new_files':{s:sha(new(s))for s in ['summary.json','profiles.jsonl','partial_long_prunes.jsonl.gz','universal_prunes.jsonl.gz','tables.jsonl.gz']},'source_sha256':sha(Path(__file__)),'helper_sources':{str(Path(__file__).with_name(name)):sha(Path(__file__).with_name(name))for name in ['compare_partial_subtree_cover.py','compare_v10_v11_regression.py']},'scope':'Exact exhaustive closed old/new profile, partial-cylinder and full-record regression. Individual graph validity and complete mathematical scope are separate independently checked receipts.'}
 dest=new('v15_regression.json');assert not dest.exists();dest.write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps({k:v for k,v in receipt.items()if k in ['status','arrows','profiles','old_partial_prefixes','identical_partial_prefixes','old_partial_prefixes_inside_strict_new_ancestor','new_partial_prefixes','universal_records','tables']}))
if __name__=='__main__':main()
