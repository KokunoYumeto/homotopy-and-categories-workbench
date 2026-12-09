#!/usr/bin/env python3
"""Memory-bounded exact join of ordered right/left/literal biset streams.

Only one right action is held. IDs in both action streams must be monotone;
the right IDs must moreover be contiguous. Every retained category is
reconstructed literally and its table and reason matched in exact order.
All three gzip streams are read through CRC-checked end of file.
"""
from pathlib import Path
import argparse,gzip,hashlib,json,time

parser=argparse.ArgumentParser()
for key in ['m','n','s']:parser.add_argument('--'+key,type=int,required=True)
for key in ['sources','right-actions','target-catalog','left-actions','certificates','out']:parser.add_argument('--'+key,type=Path,required=True)
args=parser.parse_args();m,n,s=args.m,args.n,args.s;N=m+n+s;cross=m+n
assert 7<=m<=11 and n==3 and 2<=s<=5 and N<=19
started=time.monotonic()
def decode(code):
 assert code>=0
 answer=[]
 for _ in range(s):answer.append(code%s);code//=s
 assert code==0
 return answer
def matrix(word,order):
 assert len(word)==order*order
 out=[[ord(x)-48 for x in word[i*order:(i+1)*order]] for i in range(order)]
 assert all(0<=x<order for row in out for x in row)
 return out
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
sources={}
with args.sources.open() as f:
 for line in f:
  z=line.rstrip('\n').split('\t');sid=int(z[0]);assert sid not in sources
  assert len(z[4])==m*m and all(0<=ord(x)-48<m for x in z[4])
  sources[sid]=z[4]
targets=[]
with args.target_catalog.open() as f:
 next(f)
 for line in f:targets.append(matrix(line.split('\t')[0],n))
source_objects=[0,1]+[0]*(m-1)+[1]*(n-1)+[0]*s
target_objects=[0,1]+[0]*(m-1)+[1]*(n-1)+[1]*s
source_word=''.join(map(str,source_objects));target_word=''.join(map(str,target_objects))
ma=[0]+list(range(2,m+1));na=[1]+list(range(m+1,m+n))
checked=0;actions_read=0;right_read=0;reasons={};ordered=hashlib.sha256()
last_left=-1;current_id=-1;current_source=None;current_maps=None;current_table=None
with gzip.open(args.right_actions,'rt') as rights,gzip.open(args.left_actions,'rt') as left,gzip.open(args.certificates,'rt') as certificates:
 assert next(rights)=='right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate\n'
 assert next(left) in ['right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3\n','right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code\n']
 assert next(certificates)=='source\ttarget\tcomposition\treason\talpha\tprimitive\n'
 def next_right():
  global current_id,current_source,current_maps,current_table,right_read
  line=next(rights);assert line.endswith('\n');z=line.rstrip('\n').split('\t');assert len(z)==8
  rid=int(z[0]);assert rid==right_read
  right_read+=1;current_id=rid;new_source=int(z[1]);assert new_source in sources
  if new_source!=current_source:current_table=matrix(sources[new_source],m)
  current_source=new_source
  assert z[7]=='enumerate'
  codes=z[3].split(',');assert len(codes)==m
  current_maps=[decode(int(x)) for x in codes]
 for line in left:
  assert line.endswith('\n');z=line.rstrip('\n').split('\t');assert len(z)==8
  rid,target,reason=int(z[0]),int(z[1]),int(z[4]);assert rid>=last_left and 0<=target<len(targets)
  assert reason in [0,1,2,4]
  last_left=rid;actions_read+=1
  while current_id<rid:next_right()
  assert current_id==rid
  if reason<2:continue
  A=current_table;B=targets[target];R=current_maps
  L=[list(range(s))]+[decode(int(x)) for x in z[2].split(',')];assert len(L)==n
  T=[[-1]*N for _ in range(N)]
  for a in range(N):T[a][source_objects[a]]=a;T[target_objects[a]][a]=a
  for a in range(m):
   for b in range(m):T[ma[a]][ma[b]]=ma[A[a][b]]
  for a in range(n):
   for b in range(n):T[na[a]][na[b]]=na[B[a][b]]
  for x in range(s):
   for a in range(1,m):T[cross+x][ma[a]]=cross+R[a][x]
   for a in range(1,n):T[na[a]][cross+x]=cross+L[a][x]
  word=''.join('.' if x<0 else chr(48+x) for row in T for x in row)
  certificate=next(certificates);assert certificate.endswith('\n');c=certificate.rstrip('\n').split('\t');assert len(c)==6
  assert c[:4]==[source_word,target_word,word,str(reason)],(actions_read,rid,target,'literal table/reason mismatch')
  ordered.update(('\t'.join(c[:4])+'\n').encode());checked+=1;reasons[reason]=reasons.get(reason,0)+1
 assert next(certificates,None) is None
 # Include right actions with no left-action records; all right IDs and the
 # gzip trailer are checked even when the final right acts are gated out.
 while True:
  try:next_right()
  except StopIteration:break
inputs={key:{'path':str(path),'sha256':sha(path)} for key,path in vars(args).items() if isinstance(path,Path) and key!='out'}
result={'status':'PASS','profile':[m,n,s],'method':'streaming monotone right-ID join; every retained full composition word and reason checked','right_action_orbits_read':right_read,'action_orbits_read':actions_read,'retained_literal_categories_matched':checked,'reasons':reasons,'ordered_literal_prefix_sha256':ordered.hexdigest(),'inputs':inputs,'seconds':time.monotonic()-started}
args.out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='inputs'}),flush=True)
