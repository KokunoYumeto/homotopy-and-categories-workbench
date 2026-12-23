import subprocess,itertools,sys,time
from concurrent.futures import ThreadPoolExecutor
exe=sys.argv[1]; lim=int(sys.argv[2]); workers=int(sys.argv[3]); out=sys.argv[4]
grp={'0':[], '2':[1], '4':[2], '2+2':[1,1]}; h1={'0':0,'2':1,'4':1,'2+2':2}
def bits(A,g1,B,k):
    n=0
    for a in A:
        for b in B: n+=2 if (a==1 and b==1) else 3
        n+=g1+2*k
    return n+g1*(len(B)+k)
jobs=[(A,H,B,k) for A,H,B in itertools.product(grp,h1,grp) for k in range(9) if bits(grp[A],h1[H],grp[B],k)<=lim]
jobs.sort(key=lambda j:-bits(grp[j[0]],h1[j[1]],grp[j[2]],j[3]))
def run(j):
    A,H,B,k=j
    a=[exe,str(len(grp[A]))]+[str(x) for x in grp[A]]+[str(h1[H])]+[str(len(grp[B]))]+[str(x) for x in grp[B]]+[str(k)]
    return j,subprocess.run(a,capture_output=True,text=True).stdout.strip()
t0=time.time(); res={}
with ThreadPoolExecutor(workers) as ex:
    for j,r in ex.map(run,jobs): res[j]=r
with open(out,'w') as f:
    for A,H,B in itertools.product(grp,h1,grp):
        f.write(' '.join([A,H,B]+[res.get((A,H,B,k),'.') for k in range(9)])+'\n')
print('jobs',len(jobs),'seconds',round(time.time()-t0))
