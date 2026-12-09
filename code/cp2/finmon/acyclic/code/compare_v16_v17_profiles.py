#!/usr/bin/env python3
"""Exact profile-only v17 reduction: all uncut v16 counters and bytes persist."""
from pathlib import Path
from collections import Counter
import argparse,gzip,hashlib,json

def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def forest(h):return(h[0]==h[1]==2 and h[5]<=5)or(h[9]==h[8]==2 and h[5]<=5)
def main():
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);args=p.parse_args();old=lambda s:Path(str(args.old)+'.'+s);new=lambda s:Path(str(args.new)+'.'+s)
 os=json.loads(old('summary.json').read_text());ns=json.loads(new('summary.json').read_text());assert os['status']==ns['status']=='COMPLETE'and os['skipped_profiles']==ns['skipped_profiles']==0 and os['arrows']==ns['arrows']
 op=[json.loads(x)for x in old('profiles.jsonl').read_text().splitlines()];np=[json.loads(x)for x in new('profiles.jsonl').read_text().splitlines()];assert len(op)==len(np)==os['profiles']==ns['profiles']
 cut=set();newly=0
 for x,y in zip(op,np):
  h=tuple(x['profile']);assert y['profile']==x['profile']and y['f_vector']==x['f_vector']and y['binary_forest_skip']==forest(h)
  for k in x:
   if k.endswith('_skip'):assert x[k]==y[k]
  if forest(h):
   cut.add(h);newly+=not any(v for k,v in x.items()if k.endswith('_skip'))
   for k in x:
    if k not in['profile','f_vector']and not k.endswith('_skip'):assert int(y[k])==0
  else:assert {k:v for k,v in y.items()if k!='binary_forest_skip'}==x
 assert ns['binary_forest_profiles']==len(cut)
 streams={}
 for suffix,keys in [('partial_long_prunes.jsonl.gz',['partial_long03_pruned','partial_long14_pruned']),('universal_prunes.jsonl.gz',['universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned']),('tables.jsonl.gz',['retained'])]:
  counts=Counter();by=Counter();memo={}
  with gzip.open(old(suffix),'rb')as before,gzip.open(new(suffix),'rb')as after:
   for line in before:
    assert line.endswith(b'\n')and line.startswith(b'{"profile":[')
    prefix=line[:line.index(b']')+1]
    if prefix not in memo:memo[prefix]=tuple(json.loads(prefix[len(b'{"profile":'):]))
    h=memo[prefix];by[h]+=1;counts['old_records']+=1
    if h in cut:counts['removed_by_proved_profile']+=1
    else:assert after.readline()==line;counts['identical_remaining']+=1
   assert after.read()==b'','New or reordered record on an uncut profile'
  assert counts['old_records']==sum(os[k]for k in keys)and counts['identical_remaining']==sum(ns[k]for k in keys)
  assert by==Counter({tuple(x['profile']):sum(x[k]for k in keys)for x in op if sum(x[k]for k in keys)})
  streams[suffix]={'old_gzip_sha256':sha(old(suffix)),'new_gzip_sha256':sha(new(suffix)),**{k:counts[k]for k in['old_records','removed_by_proved_profile','identical_remaining']}}
 result={'status':'PASS_V16_V17_EXACT_PROFILE_AND_STREAM_REGRESSION','arrows':ns['arrows'],'profiles':len(op),'all_new_gate_profiles':len(cut),'newly_removed_residual_profiles':newly,'streams':streams,'old_summary_sha256':sha(old('summary.json')),'new_summary_sha256':sha(new('summary.json')),'old_profile_log_sha256':sha(old('profiles.jsonl')),'new_profile_log_sha256':sha(new('profiles.jsonl')),'comparison_source_sha256':sha(Path(__file__)),'scope':'Every profile flag is independently reconstructed. Every counter on every uncut profile and every uncut raw record byte is identical. All omitted profiles satisfy the newly proved predicate; individual new-run checks and full scope are separate.'}
 out=new('v16_regression.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
