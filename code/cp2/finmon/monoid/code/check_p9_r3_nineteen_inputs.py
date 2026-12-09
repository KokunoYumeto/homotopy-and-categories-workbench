#!/usr/bin/env python3
"""No-import literal/signature/Burnside reconstruction of the P9 act inputs."""
from pathlib import Path
from itertools import product,permutations,combinations_with_replacement
from collections import Counter
import datetime,gzip,hashlib,json,math
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3')
OUT=BASE/'normal_forms_independent_verified.json';assert not OUT.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
parts=[]
for p in product(range(4),repeat=4):
    if p[0]!=0 or max(p)==0:continue
    if all(p[i]<=1+max(p[:i]) for i in range(1,4)):parts.append(p)
assert len(parts)==14
sizes=[len(set(p)) for p in parts]
def typed_perms(types):
    return [p for p in permutations(range(len(types))) if all(types[i]==types[p[i]] for i in range(len(types)))]
def signature(maps,S):
    core=set().union(*(set(f) for f in maps));orbit_sets=set()
    for x in core:
        assert all(maps[4+j][x]==maps[j][x] for j in range(4))
        orbit_sets.add(frozenset(maps[j][x] for j in range(4)))
    assert set().union(*orbit_sets)==core and sum(map(len,orbit_sets))==len(core)
    orbits=[]
    for orbit in orbit_sets:
        x=min(orbit);values=tuple(maps[j][x] for j in range(4));labels={}
        part=tuple(labels.setdefault(y,len(labels)) for y in values)
        assert part in parts and set(values)==set(orbit)
        assert all(tuple(maps[j][y] for j in range(4))==values for y in orbit)
        orbits.append((part,tuple(sorted(orbit))))
    orbits.sort();types=[x[0] for x in orbits]
    lookup={v:i for i,(_,o) in enumerate(orbits) for v in o}
    tails=[(lookup[maps[0][x]],lookup[maps[4][x]]) for x in range(S) if x not in core]
    canonical=min(tuple(sorted((p[a],p[b]) for a,b in tails)) for p in typed_perms(types))
    counts=tuple(types.count(t) for t in parts)
    return (counts,len(tails)),(tuple(types),canonical),len(core)
def burnside(types,t):
    h=len(types);group=typed_perms(types);total=0
    for p in group:
        unvisited=set(product(range(h),repeat=2));lengths=[]
        while unvisited:
            start=min(unvisited);x=start;length=0
            while x in unvisited:
                unvisited.remove(x);length+=1;x=(p[x[0]],p[x[1]])
            assert x==start;lengths.append(length)
        polynomial=[1]+[0]*t
        for length in lengths:
            next_poly=[0]*(t+1)
            for degree,coefficient in enumerate(polynomial):
                for q in range(degree,t+1,length):next_poly[q]+=coefficient
            polynomial=next_poly
        total+=polynomial[t]
    assert total%len(group)==0
    return total//len(group),len(group)
rows=[];equations=0
for S in [6,7]:
    tsv=BASE/f'inputs/band_r2_c4_s{S}.tsv';payload=BASE/f'inputs/band_r2_c4_s{S}.json.gz'
    with gzip.open(payload,'rt') as f:data=json.load(f)
    assert (data['rows'],data['columns'],data['states'])==(2,4,S)
    lines=tsv.read_text().splitlines();assert len(lines)==len(data['forms'])
    seen=set();actual=Counter();local_eq=0
    for index,(line,rec) in enumerate(zip(lines,data['forms'])):
        z=list(map(int,line.split()));assert len(z)==3+8*S and z[0]==index and z[2]==0
        maps=[z[3+i*S:3+(i+1)*S] for i in range(8)]
        assert all(0<=y<S for f in maps for y in f)
        assert rec['index']==index and rec['maps']==maps and rec['fixed_states']==0
        assert not any(all(f[x]==x for f in maps) for x in range(S))
        for i,j,k,l,x in product(range(2),range(4),range(2),range(4),range(S)):
            assert maps[4*k+l][maps[4*i+j][x]]==maps[4*i+l][x];local_eq+=1
        stratum,key,core_size=signature(maps,S)
        assert core_size==z[1]==rec['core_size'] and key not in seen
        seen.add(key);actual[stratum]+=1
    expected={};strata=[]
    for h in range(1,S//2+1):
        for chosen in combinations_with_replacement(range(14),h):
            core=sum(sizes[i] for i in chosen)
            if core>S:continue
            types=[parts[i] for i in chosen];t=S-core
            counts=tuple(chosen.count(i) for i in range(14));key=(counts,t)
            assert key not in expected
            number,group_order=burnside(types,t);expected[key]=number
            strata.append({'partition_multiplicities':counts,'transients':t,
                           'independent_Burnside_count':number,'typed_group_order':group_order})
    assert dict(actual)==expected and len(seen)==sum(expected.values())
    if S==6:
        old=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs/band_r2_c4_s6.tsv')
        assert tsv.read_bytes()==old.read_bytes();old_control=info(old)
    else:old_control=None
    equations+=local_eq
    rows.append({'states':S,'normal_forms':len(seen),'strata':strata,
                 'literal_action_equations':local_eq,'input':info(tsv),'full_maps':info(payload),
                 'exact_closed_S6_input':old_control})
assert [r['normal_forms'] for r in rows]==[546,1737]
result={'status':'PASS_INDEPENDENT_COMPLETE_P9_RIGHT_ACT_NORMAL_FORMS',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
 'producer':info(ROOT/'monoid/code/p9_r3_nineteen_band_inputs.py'),
 'derivations':info(BASE/'derivations_and_projection.json'),'rows':rows,
 'total_literal_action_equations':equations,
 'scope':'Every no-fixed-state right act of the fixed labelled2x4band on6or7states occurs once up to state permutation. Literal signatures give distinctness and the independent typed-permutation Burnside sum gives every stratum cardinality. No biset obstruction is inferred.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'receipt':info(OUT),'counts':[r['normal_forms'] for r in rows],'equations':equations}))
