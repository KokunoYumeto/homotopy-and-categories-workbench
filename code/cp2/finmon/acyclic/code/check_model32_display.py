#!/usr/bin/env python3
"""Check the literal manuscript32 tables and displayed integral witnesses.

The tables and four short arrays below are independently transcribed from the
manuscript. No constructor or finite-search module is imported.
"""
from pathlib import Path
from itertools import combinations, product
from collections import defaultdict
from datetime import datetime, timezone
import hashlib, json

ROOT=Path(__file__).resolve().parents[2]
def record(path):
    data=path.read_bytes()
    return dict(path=str(path),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))

hom={
    (0,1):[5,6],(0,2):[7,8,9],(0,3):[10,11],(0,4):[12],
    (1,2):[13,14,15,16],(1,3):[17,18,19,20],(1,4):[21,22],
    (2,3):[23,24,25,26],(2,4):[27,28,29],(3,4):[30,31],
}
tables={
    (0,1,2):[[7,7,8,8],[8,9,7,9]],
    (0,1,3):[[10,10,11,10],[10,11,10,10]],
    (0,2,3):[[10,10,10,11],[10,10,11,10],[10,11,10,10]],
    (1,2,3):[[17,17,18,19],[17,18,20,19],[20,20,19,18],[17,18,19,17]],
    (1,2,4):[[21,21,22],[21,22,22],[22,22,21],[21,22,21]],
    (1,3,4):[[21,21],[21,22],[22,21],[22,22]],
    (2,3,4):[[27,27],[27,28],[28,29],[29,27]],
}
ends={a:ij for ij,arrows in hom.items() for a in arrows}
assert set(ends)==set(range(5,32))
ends.update({i:(i,i) for i in range(5)})
comp={}
for a,b in product(range(32),repeat=2):
    i,j=ends[a];k,l=ends[b]
    if j!=k:continue
    if a<5:z=b
    elif b<5:z=a
    elif (i,l)==(0,4):z=12
    else:z=tables[i,j,l][hom[i,j].index(a)][hom[j,l].index(b)]
    assert ends[z]==(i,l)
    comp[a,b]=z
assoc=0
for a,b,c in product(range(32),repeat=3):
    if (a,b) in comp and (b,c) in comp:
        assert comp[comp[a,b],c]==comp[a,comp[b,c]]
        assoc+=1
assert assoc==481

literal_path=ROOT/'acyclic/outputs/cp2_five_32_literal.json'
literal=json.loads(literal_path.read_text())
assert literal['arrows']==32
assert literal['table']['profile']==[len(hom[ij]) for ij in combinations(range(5),2)]
assert literal['table']['products']==[comp[a,b] for a in range(5,32) for b in range(5,32) if (a,b) in comp]

alpha=defaultdict(int)
for aa,bb,value in [([5],[15,16,17,19,21],1),([7,15],[23,26,27],1),
                    ([8,13],[24,28],-1),([11,18,24],[30],-1)]:
    for a,b in product(aa,bb):
        assert (a,b) in comp and not alpha[a,b]
        alpha[a,b]=value
r=dict(zip(range(13,17),[1,-2,-1,2]))
s=dict(zip(range(23,27),[3,-1,-1,-1]))
y=defaultdict(int);z=defaultdict(int)
for b in r:
    y[5,b]+=r[b];y[6,b]-=r[b]
for b,c in product(r,s):
    for a,d,sign in [(5,30,1),(5,31,-1),(6,30,-1),(6,31,1)]:
        z[a,b,c,d]+=sign*r[b]*s[c]

def boundary(chain):
    result=defaultdict(int)
    for word,value in chain.items():
        if not value:continue
        faces=[word[1:]]+[word[:i]+(comp[word[i],word[i+1]],)+word[i+2:] for i in range(len(word)-1)]+[word[:-1]]
        for i,face in enumerate(faces):result[face]+=((-1)**i)*value
    return {word:v for word,v in result.items() if v}

assert boundary(y)=={} and boundary(z)=={}
triples=[(a,b,c) for a,b,c in product(range(5,32),repeat=3) if (a,b) in comp and (b,c) in comp]
assert len(triples)==128
for a,b,c in triples:
    assert alpha[b,c]-alpha[comp[a,b],c]+alpha[a,comp[b,c]]-alpha[a,b]==0
assert sum(v*alpha[word] for word,v in y.items())==1
assert sum(v*alpha[word[:2]]*alpha[word[2:]] for word,v in z.items())==1

certpath=ROOT/'acyclic/outputs/cp2_five_32_integral_certificate.json'
cert=json.loads(certpath.read_text())
assert cert['composition']==[[a,b,v] for (a,b),v in sorted(comp.items())]
assert cert['alpha']==[alpha[tuple(w)] for w in cert['chains'][2]]
assert cert['two_cycle']==[y[tuple(w)] for w in cert['chains'][2]]
assert cert['four_cycle']==[z[tuple(w)] for w in cert['chains'][4]]
assert cert['f_vector']==[5,27,89,128,64]

result=dict(status='PASS_ALL_SEVEN_MANUSCRIPT32_TABLES_AND_DISPLAYED_INTEGRAL_CYCLES_COCYCLE_PAIRINGS',
    utc=datetime.now(timezone.utc).isoformat(),checker=record(Path(__file__).resolve()),
    manuscript=record(ROOT/'acyclic/notes/five_object_model32.tex'),
    literal=record(literal_path),integral_certificate=record(certpath),
    associativity_equations=assoc,cocycle_equations=len(triples),
    displayed_tables=len(tables),alpha_nonzero_entries=sum(v!=0 for v in alpha.values()),
    two_cycle_boundary_zero=True,four_cycle_boundary_zero=True,
    alpha_two_cycle_pairing=1,square_four_cycle_pairing=1,
    scope='All displayed composition matrices and displayed alpha,r,s,y,z agree exactly with the literal candidate and independently verified integral certificate. Complete associativity and cochain/cycle equations were rechecked directly.')
out=ROOT/'acyclic/outputs/model32_display_verified.json'
with out.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
