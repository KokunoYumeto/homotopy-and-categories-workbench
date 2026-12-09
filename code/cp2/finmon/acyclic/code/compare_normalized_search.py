"""Exact retained-table set comparison, independent of either C++ generator."""
import argparse,gzip,hashlib,itertools,json,time
from pathlib import Path
PAIRS=list(itertools.combinations(range(5),2))
def context(h):
 ends=[(i,i) for i in range(5)];hom={}
 for p,c in zip(PAIRS,h):hom[p]=list(range(len(ends),len(ends)+c));ends.extend([p]*c)
 pairs=[(a,b) for a in range(5,len(ends)) for b in range(5,len(ends)) if ends[a][1]==ends[b][0]];index={p:i for i,p in enumerate(pairs)}
 target={(i,j):[q for q,(a,b) in enumerate(pairs) if ends[a][0]==i and ends[b][1]==j] for i,j in PAIRS}
 return ends,hom,pairs,index,target
def canonical(table,ctx):
 ends,hom,pairs,index,target=ctx;values=table['products']
 for length in range(2,5):
  for i in range(5-length):
   j=i+length;used=[]
   for q in target[i,j]:
    if values[q] not in used:used.append(values[q])
   used.extend(x for x in hom[i,j] if x not in used);rename=list(range(len(ends)))
   for old,new in zip(used,hom[i,j]):rename[old]=new
   after=[0]*len(values)
   for q,(a,b) in enumerate(pairs):after[index[rename[a],rename[b]]]=rename[values[q]]
   values=after
 return bytes(values)
def read(path):
 cache={};contexts={};keys=set();allrows=kept=0
 with gzip.open(path,'rt') as f:
  for line in f:
   allrows+=1;prefix=line.split('],',1)[0]
   if prefix not in cache:
    h=tuple(json.loads(prefix[prefix.index('['):]+']'));binary=max(h[:4])<=2 or max(h[j] for j in (3,6,8,9))<=2;cache[prefix]=(h,binary)
   h,binary=cache[prefix]
   if binary:continue
   kept+=1
   if h not in contexts:contexts[h]=context(h)
   row=json.loads(line);keys.add((h,canonical(row,contexts[h])))
 return keys,allrows,kept
def main():
 p=argparse.ArgumentParser();p.add_argument('old');p.add_argument('new');p.add_argument('output');a=p.parse_args();start=time.monotonic();old,oldrows,oldkeep=read(a.old);new,newrows,newkeep=read(a.new);assert old==new,(len(old),len(new),len(old-new),len(new-old));digest=hashlib.sha256()
 for h,comp in sorted(old):digest.update(json.dumps([list(h),comp.hex()],separators=(',',':')).encode()+b'\n')
 result={'status':'PASS','old_rows':oldrows,'old_after_binary_gate':oldkeep,'new_rows':newrows,'new_after_binary_gate':newkeep,'exact_normalized_set_size':len(old),'canonical_set_sha256':digest.hexdigest(),'seconds':time.monotonic()-start,'scope':'All retained27-arrow tables after the independently proved objectwise binary-act profile gate'};Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
