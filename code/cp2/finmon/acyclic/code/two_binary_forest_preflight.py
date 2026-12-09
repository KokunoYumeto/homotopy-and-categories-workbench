#!/usr/bin/env python3
"""Independent arithmetic preflight for the newly proved five-label forest gate."""
from pathlib import Path
from collections import Counter
import hashlib,json,time
LOW=[2,1,1,1,2,1,1,2,1,2]
def tuples(n):
 h=[0]*10
 def rec(i,left):
  if i==9:
   if left>=LOW[i]:h[i]=left;yield tuple(h)
   return
  for x in range(LOW[i],left-sum(LOW[i+1:])+1):h[i]=x;yield from rec(i+1,left-x)
 yield from rec(0,n-5)
def vector(h):
 A,U,L,E,B,V,M,C,W,D=h
 return [5,sum(h),A*B+A*V+A*M+U*C+U*W+L*D+B*C+B*W+V*D+C*D,A*B*C+A*B*W+A*V*D+U*C*D+B*C*D,A*B*C*D]
def oldflags(h):
 A,U,L,E,B,V,M,C,W,D=h
 return [A==B==C==D==2,min(U,V,W)==1,L==1 or M==1,(A==B==2 and(C<4 or V<4))or(C==D==2 and(B<4 or V<4)),(max(A,U,L)<=2)or(max(M,W,D)<=2),(U<=2 and L<=2)or(A<=2 and L<=2 and B<=3)or(W<=2 and M<=2)or(D<=2 and M<=2 and C<=3)]
def newflag(h):return(h[0]==h[1]==2 and h[5]<=5)or(h[9]==h[8]==2 and h[5]<=5)
start=time.monotonic();out=[]
for n in range(27,34):
 allprofiles=[];old=[];new=[]
 for h in tuples(n):
  f=vector(h)
  if f[0]-f[1]+f[2]-f[3]+f[4]!=3:continue
  allprofiles.append(h)
  if not any(oldflags(h)):
   old.append(h)
   if not newflag(h):new.append(h)
 record={'arrows':n,'euler_profiles':len(allprofiles),'previous_residual':len(old),'newly_proved':len(old)-len(new),'new_residual':len(new),'newly_proved_profiles':[h for h in old if newflag(h)],'new_residual_profiles':new}
 for path in [Path(f'/workspace/library-files/FINMON_CP2_work/acyclic_v16/five_{n}_v16.profiles.jsonl')]:
  if path.exists()and Path(str(path).replace('.profiles.jsonl','.summary.json')).stat().st_size:
   logs=[json.loads(l)for l in path.read_text().splitlines()];assert [tuple(r['profile'])for r in logs]==allprofiles
   for r in logs:assert r['f_vector']==vector(r['profile'])
   record['closed_v16_profile_log_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 out.append(record);print(json.dumps({k:v for k,v in record.items()if not isinstance(v,list)}),flush=True)
root=Path(__file__).resolve().parents[1];(root/'outputs/two_binary_forest_preflight.json').write_text(json.dumps({'status':'COMPLETE_ARITHMETIC_PREFLIGHT_ONLY','scope':'Counts and proved profile predicates only; remaining composition families are not excluded.','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'seconds':time.monotonic()-start,'rows':out},indent=2)+'\n')
