"""Independent profile scope audit, with exact C++ table/certificate stream join.
Version2 adds the25-arrow H4-pruned search and full TSV certificates.
"""
import argparse,hashlib,itertools,json,gzip
from pathlib import Path
PAIRS=list(itertools.combinations(range(5),2))
def tuples_with_sum(total,lower):
 if len(lower)==1:
  if total>=lower[0]:yield (total,)
  return
 for first in range(lower[0],total-sum(lower[1:])+1):
  for tail in tuples_with_sum(total-first,lower[1:]):yield (first,)+tail

def fvector(profile):
 h=dict(zip(PAIRS,profile));f=[5]
 for d in range(1,5):
  f.append(sum(__import__('math').prod(h[a,b] for a,b in zip(v,v[1:])) for v in itertools.combinations(range(5),d+1)))
 return f

def existing(path):return path if path.exists() else Path(str(path)+'.gz')
def text_stream(path):return gzip.open(path,'rt') if str(path).endswith('.gz') else path.open()
def digest(path):
 sha=hashlib.sha256()
 with (gzip.open(path,'rb') if str(path).endswith('.gz') else path.open('rb')) as inf:
  while chunk:=inf.read(1048576):sha.update(chunk)
 return sha.hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('directory');ap.add_argument('largest',type=int);args=ap.parse_args();directory=Path(args.directory);records=[]
 for n in range(19,args.largest+1):
  stem=directory/f'five_{n}';summary=json.loads(Path(str(stem)+'.summary.json').read_text());assert summary['status']=='COMPLETE'
  lower=[2 if j==i+1 else 1 for i,j in PAIRS]
  expected={h for h in tuples_with_sum(n-5,lower) if sum((-1)**d*x for d,x in enumerate(fvector(h)))==3}
  profile_path=Path(str(stem)+'.profiles.jsonl');actual=[json.loads(s) for s in profile_path.read_text().splitlines()]
  assert len(actual)==len(expected)==summary['profiles'] and {tuple(r['profile']) for r in actual}==expected
  for r in actual:
   assert r['f_vector']==fvector(tuple(r['profile']))
   if 'four_double_skip' in r:assert r['four_double_skip']==all(r['profile'][j]==2 for j in (0,4,7,9))
  if 'four_double_profiles' in summary:
   assert summary['four_double_profiles']==sum(r['four_double_skip'] for r in actual)
   assert summary['top_pruned_branches']==sum(r['top_pruned_branches'] for r in actual)
  mapping={'nodes':'nodes','tables':'labelled_associative_tables','h1pass':'h1pass','h2pass':'h2pass','retained':'retained'}
  for profile_key,total_key in mapping.items():assert sum(r[profile_key] for r in actual)==summary[total_key]
  tables_path=existing(Path(str(stem)+'.tables.jsonl'));linecount=sum(1 for _ in text_stream(tables_path));assert linecount==summary['retained']
  record={'arrows':n,'profiles':len(expected),'labelled_tables':summary['labelled_associative_tables'],'retained':linecount,'profile_sha256':digest(profile_path),'tables_sha256':digest(tables_path),'search_seconds':summary['seconds']}
  if linecount and n>=25:
   cs=json.loads(Path(str(stem)+'.cpp_certify_summary.json').read_text());vs=json.loads(Path(str(stem)+'.cpp_verify_summary.json').read_text());js=json.loads(Path(str(stem)+'.stream_join.json').read_text());cp=Path(str(stem)+'.certificates.tsv.gz')
   assert cs['status']=='COMPLETE' and vs['status']==js['status']=='PASS'
   assert cs['records']==vs['records']==js['records']==linecount
   assert cs['square_zero']==vs['square_zero']==linecount and cs['unexcluded']==vs['unexcluded_records']==vs['positive_H3']==0
   for key in ('associativity_equations','cocycle_equations','primitive_equations'):assert cs[key]==vs[key]
   assert js['tables_sha256']==record['tables_sha256'] and js['certificate_sha256']==digest(cp)
   assert {tuple(r['profile']):r['records'] for r in js['profile_records']}=={tuple(r['profile']):r['retained'] for r in actual if r['retained']}
   record.update(certificate_sha256=js['certificate_sha256'],certificate_records=linecount,associativity_checks=vs['associativity_equations'],cocycle_checks=vs['cocycle_equations'],primitive_checks=vs['primitive_equations'],top_pruned_branches=summary['top_pruned_branches'],four_double_profiles=summary['four_double_profiles'],table_count_scope='after exact H4 and structural pruning',stream_join='byte-for-byte reconstructed source JSON matched every full certificate table')
  elif linecount:
   cs=json.loads(Path(str(stem)+'.certify_summary.json').read_text());vs=json.loads(Path(str(stem)+'.certificates.jsonl.verification.json').read_text());cp=existing(Path(str(stem)+'.certificates.jsonl'))
   assert cs['status']=='COMPLETE' and vs['status']=='PASS'
   assert cs['tables_checked']==vs['records']==linecount and cs['survivors']==0 and vs['outcomes']=={'zero-square':linecount}
   assert cs['input_sha256']==digest(tables_path)
   assert cs['certificate_sha256']==vs['certificate_sha256']==digest(cp)
   record.update(certificate_sha256=digest(cp),certificate_records=linecount,associativity_checks=vs['associativity_checks'])
  records.append(record)
 output={'status':'PASS','scope':'Every five-object acyclic CP2 candidate with at most '+str(args.largest)+' arrows','structural_gate':'dimension; total support chain; four adjacent sizes >=2; Euler characteristic 3; at25 accepted four-double rational-product vanishing and exact H4 rank-one pruning','records':records}
 (directory/f'scope_through_{args.largest}.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output,indent=2))
if __name__=='__main__':main()
