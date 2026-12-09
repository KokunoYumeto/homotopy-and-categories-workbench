"""Independent exact retained-set comparison for v7 adjacent prefix gates.
No search-generator import. Filter a completed v6 stream by independently
computed prefix canonical forms, then compare its full table set with v7.
"""
import argparse,functools,gzip,hashlib,itertools,json,time
from pathlib import Path
PAIRS=list(itertools.combinations(range(5),2))
def normal(v):
 d={};return tuple(d.setdefault(x,len(d)) for x in v)
def transformed(m,rows,cols,p,q):return normal(m[i*cols+j] for i in p for j in q)
@functools.lru_cache(None)
def project(m,rows,cols,left):
 right=list(itertools.permutations(range(cols)));images=[(transformed(m,rows,cols,p,q),q) for p in left for q in right]
 if min(t for t,q in images)!=m:return None
 return tuple(sorted({q for t,q in images if t==m}))
def keep(row):
 ends=[(i,i) for i in range(5)];hom={}
 for pair,size in zip(PAIRS,row['profile']):
  hom[pair]=list(range(len(ends),len(ends)+size));ends.extend([pair]*size)
 products={};it=iter(row['products'])
 for a in range(5,len(ends)):
  for b in range(5,len(ends)):
   if ends[a][1]==ends[b][0]:products[a,b]=next(it)
 try:next(it);raise AssertionError('trailing product')
 except StopIteration:pass
 A,B,C,D=[hom[i,i+1] for i in range(4)]
 maps=[normal(products[x,y] for x in hom[i,i+1] for y in hom[i+1,i+2]) for i in range(3)]
 dims=[len(A),len(B),len(C),len(D)];left=tuple(itertools.permutations(range(len(A))))
 for j,m in enumerate(maps):
  left=project(m,dims[j],dims[j+1],left)
  if left is None:return False
 return True
def key(r):return json.dumps(r,sort_keys=True,separators=(',',':'))
def rows(path):
 with gzip.open(path,'rt') as f:
  for line in f:yield json.loads(line)
def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  while x:=f.read(1048576):h.update(x)
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('v6');p.add_argument('v7');p.add_argument('output');a=p.parse_args();started=time.monotonic();old=set();n=0
 for r in rows(a.v6):
  n+=1
  if keep(r):old.add(key(r))
 new={key(r) for r in rows(a.v7)};assert old==new,{'old_only':list(old-new)[:1],'new_only':list(new-old)[:1]}
 result={'status':'PASS','v6_records':n,'canonical_prefix_retained':len(old),'v7_distinct_tables':len(new),'v6_gzip_sha256':digest(a.v6),'v7_gzip_sha256':digest(a.v7),'exact_retained_set_sha256':hashlib.sha256(('\n'.join(sorted(old))+'\n').encode()).hexdigest(),'seconds':time.monotonic()-started};Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
