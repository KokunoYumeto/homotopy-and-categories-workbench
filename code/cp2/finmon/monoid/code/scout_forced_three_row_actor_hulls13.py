#!/usr/bin/env python3
"""Fresh labelled faithful actor cover, with exact candidate row sections."""
from pathlib import Path
from itertools import product, combinations
from fractions import Fraction as F
from datetime import datetime, timezone
import hashlib, json

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/ordinary13_forced_hulls')
OUT = BASE / 'forced_three_row_hulls13_scout.json'
assert not OUT.exists()

def ref(p):
    b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def compose(a,b): return tuple(a[b[i]] for i in range(len(b)))
def mul(a,b): return compose(a[0],b[0]),compose(b[1],a[1])
t=(0,0,1)
actors=sorted((r,c) for r in product(range(3),repeat=3) for c in product(range(2),repeat=2)
              if all(t[r[i]]-t[r[0]]==(c[1]-c[0])*t[i] for i in range(3)))
assert len(actors)==24
assert all(mul(a,b) in actors for a,b in product(actors,repeat=2))
band={((i,i,i),(j,j)) for i,j in product(range(3),range(2))}
unit=((0,1,2),(0,1))
forced={((0,0,2),(0,1)),((1,1,2),(0,1)),((2,2,0),(1,0)),((2,2,1),(1,0))}
base=band|{unit}|forced
extras=sorted(set(actors)-base)
assert len(base)==11 and len(extras)==13

def solve(eqs,n):
    pivots={}
    for raw in eqs:
        row=list(map(F,raw))
        for p,b in sorted(pivots.items()):
            if row[p]:
                scale=row[p];row=[x-scale*y for x,y in zip(row,b)]
        p=next((j for j in range(n) if row[j]),None)
        if p is None:
            if row[-1]:return None
            continue
        scale=row[p];pivots[p]=[x/scale for x in row]
    x=[F(0)]*n
    for p,row in sorted(pivots.items(),reverse=True):x[p]=row[-1]-sum(row[j]*x[j] for j in range(p+1,n))
    assert all(sum(F(a)*b for a,b in zip(row[:-1],x))==F(row[-1]) for row in eqs)
    return x

def section(matrices,regular):
    q=len(matrices);d=len(matrices[0]);n=q*d*d
    cover=[[matrices[a][i][j] for j in range(d) for a in range(q)] for i in range(d)]
    eq=[]
    for i,j in product(range(d),repeat=2):
        row=[0]*(n+1)
        for k in range(q*d):row[k*d+j]=cover[i][k]
        row[-1]=int(i==j);eq.append(row)
    for a,block,i,j in product(range(q),range(d),range(q),range(d)):
        row=[0]*(n+1)
        for k in range(q):row[(block*q+k)*d+j]+=regular[a][i][k]
        for k in range(d):row[(block*q+i)*d+k]-=matrices[a][k][j]
        eq.append(row)
    answer=solve(eq,n)
    return None if answer is None else [[str(answer[i*d+j]) for j in range(d)] for i in range(q*d)]

records=[];tried=0;counts={}
for k in range(3):
    for choice in combinations(extras,k):
        tried+=1;chosen=base|set(choice)
        if any(mul(a,b) not in chosen for a,b in product(chosen,repeat=2)):continue
        ordered=[unit]+sorted(band)+sorted(chosen-band-{unit})
        positions={a:i for i,a in enumerate(ordered)}
        table=[[positions[mul(a,b)] for b in ordered] for a in ordered]
        n=len(table);K=list(range(1,7));outside=[0]+list(range(7,n));q=len(outside)
        pos={a:i for i,a in enumerate(outside)}
        V=[];L=[]
        for a in outside:
            r=ordered[a][0]
            V.append([[int(r[j+1]==i+1)-int(r[0]==i+1) for j in range(2)] for i in range(2)])
            L.append([[int(table[a][b]==c) for b in outside] for c in outside])
        X=section(V,L)
        counts[n]=counts.get(n,0)+1
        records.append({'index':len(records),'order':n,'shape':[3,2],
                        'actors':[{'row':list(a[0]),'column':list(a[1])} for a in ordered],
                        'table':table,'minimal_band':K,'outside':outside,
                        'row_dimension':2,'projective_section':X,
                        'row_action_matrices':V,'contracted_left_regular_matrices':L})
assert tried==92
result={'status':'EXACT_FORCED_FAITHFUL_ACTOR_SCOUT_NOT_YET_INDEPENDENTLY_VERIFIED',
        'utc':datetime.now(timezone.utc).isoformat(),'program':ref(Path(__file__)),
        'all_actors':[[list(r),list(c)] for r,c in actors],
        'forced_actors':[[list(r),list(c)] for r,c in sorted(forced)],
        'tested_subsets':tried,'closed_counts':counts,'records':records,
        'projective_sections_found':sum(r['projective_section'] is not None for r in records),
        'unresolved_indices':[r['index'] for r in records if r['projective_section'] is None],
        'scope':'Labelled faithful images containing the four necessary profiles, order at most13. No ordinary source monoid census, no projective-dimension conclusion from absent sections, no act exclusion yet.'}
BASE.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(ref(OUT)))
print(json.dumps({k:result[k] for k in ('tested_subsets','closed_counts','projective_sections_found','unresolved_indices')}))
