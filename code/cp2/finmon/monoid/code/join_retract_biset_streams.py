#!/usr/bin/env python3
"""Independent exact action-stream to literal-category/cup-stream linkage.
Every retained action record is rebuilt as a typed category, in recorded order,
and matched byte-for-byte to the certificate's source/target/table/reason.
This script imports neither an action search nor a cup producer/checker.
"""
from pathlib import Path
import argparse,gzip,hashlib,json,time
p=argparse.ArgumentParser();p.add_argument('--m',type=int,required=True);p.add_argument('--n',type=int,required=True);p.add_argument('--s',type=int,required=True)
p.add_argument('--target-catalog',type=Path,required=True);p.add_argument('--p5-band-input',type=Path);p.add_argument('--sources',type=Path);p.add_argument('--right-actions',type=Path)
p.add_argument('--left-actions',type=Path,required=True);p.add_argument('--certificates',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();m,n,s=a.m,a.n,a.s;started=time.monotonic();total=m+n+s;cross=m+n
assert total in [16,17]
def decode(code):
 f=[]
 for _ in range(s):f.append(code%s);code//=s
 assert not code
 return f
def table(word,k):
 assert len(word)==k*k
 return [[int(x) for x in word[k*i:k*(i+1)]] for i in range(k)]
Ttargets=[table(line.split('\t')[0],n) for line in a.target_catalog.read_text().splitlines()[1:]]
right={};source_tables={}
if a.p5_band_input:
 assert m==5 and not a.sources and not a.right_actions
 T=[[0]*5 for _ in range(5)]
 for i in range(5):T[0][i]=T[i][0]=i
 for i in range(2):
  for j in range(2):
   for k in range(2):
    for l in range(2):T[1+2*i+j][1+2*k+l]=1+2*i+l
 source_tables[0]=T
 for ri,line in enumerate(a.p5_band_input.read_text().splitlines()):
  vals=list(map(int,line.split()));assert len(vals)==4*s
  right[ri]=(0,[list(range(s))]+[vals[k*s:(k+1)*s] for k in range(4)])
else:
 assert a.sources and a.right_actions
 for line in a.sources.read_text().splitlines():
  f=line.split('\t');source_tables[int(f[0])]=table(f[4],m)
 with gzip.open(a.right_actions,'rt') as f:
  assert next(f)=='right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate\n'
  for line in f:
   z=line.rstrip('\n').split('\t');rid=int(z[0]);assert rid not in right
   right[rid]=(int(z[1]),[decode(int(c)) for c in z[3].split(',')])
src=[0,1]+[0]*(m-1)+[1]*(n-1)+[0]*s
dst=[0,1]+[0]*(m-1)+[1]*(n-1)+[1]*s
src_word=''.join(map(str,src));dst_word=''.join(map(str,dst));assert len(src)==total
ma=[0]+list(range(2,m+1));na=[1]+list(range(m+1,m+n));checked=0;all_records=0;reasons={};digest=hashlib.sha256()
with gzip.open(a.left_actions,'rt') as actions,gzip.open(a.certificates,'rt') as certs:
 header=next(actions);assert header in ['right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n','right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3\n','right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code\n']
 assert next(certs)=='source\ttarget\tcomposition\treason\talpha\tprimitive\n'
 for line in actions:
  z=line.rstrip('\n').split('\t');assert len(z)==8;all_records+=1;reason=int(z[4])
  if reason<2:continue
  rid,target=int(z[0]),int(z[1]);source,R=right[rid];A=source_tables[source];B=Ttargets[target];L=[list(range(s))]+[decode(int(c)) for c in z[2].split(',')]
  assert len(R)==m and len(L)==n
  T=[[-1]*total for _ in range(total)]
  for x in range(total):T[x][src[x]]=x;T[dst[x]][x]=x
  for x in range(m):
   for y in range(m):T[ma[x]][ma[y]]=ma[A[x][y]]
  for x in range(n):
   for y in range(n):T[na[x]][na[y]]=na[B[x][y]]
  for x in range(s):
   for j in range(1,m):T[cross+x][ma[j]]=cross+R[j][x]
   for j in range(1,n):T[na[j]][cross+x]=cross+L[j][x]
  word=''.join('.' if x<0 else chr(48+x) for row in T for x in row)
  c=next(certs).rstrip('\n').split('\t');assert len(c)==6
  assert c[:4]==[src_word,dst_word,word,str(reason)],(all_records,rid,target,'literal category mismatch')
  digest.update(('\t'.join(c[:4])+'\n').encode());checked+=1;reasons[reason]=reasons.get(reason,0)+1
 assert next(certs,None) is None
inputs={name:{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for name,path in vars(a).items() if isinstance(path,Path) and name!='out'}
result={'status':'PASS','profile':[m,n,s],'action_orbits_read':all_records,'retained_literal_categories_matched':checked,'reasons':reasons,'ordered_literal_prefix_sha256':digest.hexdigest(),'inputs':inputs,'seconds':time.monotonic()-started}
a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='inputs'}))
