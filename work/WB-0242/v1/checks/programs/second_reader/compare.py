# compares the two counts: columns H0 H1 H2, then the numbers for the rank k = 0, 1, 2, ... of H3 ('.': too large for the first program)
def read(fs):
    d={}
    for f in fs:
        for l in open(f):
            p=l.split()
            if len(p)>5: d[tuple(p[:3])]=p[3:]
    return d
a=read(['orbits_output.txt']); b=read(['systems_output.txt'])
same=0; bad=[]; stable=0
for k in a:
    v=[(i,x,y) for i,(x,y) in enumerate(zip(a[k],b[k])) if x!='.']
    for i,x,y in v:
        if x==y: same+=1
        else: bad.append((k,i,x,y))
    if v[-1][2]==b[k][-1]: stable+=1
print('triples',len(a),'with systems',len(b),'values equal',same,'different',bad,'; stable value reached for',stable)
