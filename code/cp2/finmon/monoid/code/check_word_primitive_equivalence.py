#!/usr/bin/env python3
"""Compare complete scalar/vector mismatch sets, including invalid cochains."""
from pathlib import Path
import gzip,hashlib,itertools,json,random,time

ROOT=Path(__file__).resolve().parents[1]
inputs=[Path('/tmp/FINMON_CP2_p5_seventeen/p5_n4_s8.certificates.tsv.gz'),Path('/tmp/FINMON_CP2_positive_nine/c2_rees_0_n4_s4.certificates.tsv.gz'),Path('/tmp/FINMON_CP2_triangular17_runs/m8_n3_s6.certificates.tsv.gz')]
rng=random.Random(76039933);categories=0;comparisons=0;nonempty=0;equations=0;started=time.monotonic()
for source in inputs:
 with gzip.open(source,'rt') as f:
  next(f)
  for line in itertools.islice(f,64):
   fields=line.rstrip('\n').split('\t')
   if fields[3]!='2':continue
   s=list(map(int,fields[0]));t=list(map(int,fields[1]));n=len(s)
   flat=[-1 if c=='.' else ord(c)-48 for c in fields[2]];T=[flat[i*n:(i+1)*n] for i in range(n)]
   pairs=[(a,b) for a in range(2,n) for b in range(2,n) if t[a]==s[b]];ix2={w:i for i,w in enumerate(pairs)}
   triples=[(a,b,c) for a,b in pairs for c in range(2,n) if t[b]==s[c]];ix3={w:i for i,w in enumerate(triples)}
   quads=[(a,b,c,d) for a,b,c in triples for d in range(2,n) if t[c]==s[d]];ix4={w:i for i,w in enumerate(quads)}
   faces=[]
   for a,b,c,d in quads:
    row=[ix3[b,c,d],ix3[a,b,c]]
    ab,bc,cd=T[b][a],T[c][b],T[d][c]
    if ab>=2:row.append(ix3[ab,c,d])
    if bc>=2:row.append(ix3[a,bc,d])
    if cd>=2:row.append(ix3[a,b,cd])
    faces.append(row)
   domain=[sum(1<<d for d in range(2,n) if t[c]==s[d]) for c in range(n)]
   fiber=[[0]*n for _ in range(n)]
   for c in range(2,n):
    for d in range(2,n):
     if t[c]==s[d] and T[d][c]>=2:fiber[c][T[d][c]]|=1<<d
   alpha0=int(fields[4],16);w0=int(fields[5],16)
   for trial in range(5):
    alpha,w=alpha0,w0
    if trial:
     for _ in range(trial):alpha^=1<<rng.randrange(len(pairs));w^=1<<rng.randrange(len(triples))
    scalar=set()
    for i,((a,b,c,d),row) in enumerate(zip(quads,faces)):
     lhs=0
     for j in row:lhs^=(w>>j)&1
     rhs=((alpha>>ix2[a,b])&(alpha>>ix2[c,d]))&1
     if lhs!=rhs:scalar.add(i)
    W=[[0]*n for _ in range(n)];U=[0]*n
    for j,(a,b) in enumerate(pairs):
     if alpha>>j&1:U[a]|=1<<b
    for j,(a,b,c) in enumerate(triples):
     if w>>j&1:W[a][b]|=1<<c
    vector=set()
    for a,b,c in triples:
     ab,bc=T[b][a],T[c][b];value=W[b][c]
     if ab>=2:value^=W[ab][c]
     if bc>=2:value^=W[a][bc]
     z=W[a][b]
     if z>>c&1:value^=domain[c]
     while z:
      bit=z&-z;value^=fiber[c][bit.bit_length()-1];z^=bit
     if alpha>>ix2[a,b]&1:value^=U[c]
     assert value&~domain[c]==0
     while value:
      bit=value&-value;vector.add(ix4[a,b,c,bit.bit_length()-1]);value^=bit
    assert scalar==vector,(source,categories,trial)
    if trial==0:assert not scalar
    comparisons+=1;equations+=len(quads);nonempty+=bool(scalar)
   categories+=1
assert nonempty>0
result={'status':'PASS_EXACT_SCALAR_VECTOR_MISMATCH_SET_EQUALITY','categories':categories,'cochain_pairs':comparisons,'nonempty_mismatch_sets':nonempty,'scalar_degree4_equations_compared':equations,'deterministic_seed':76039933,'inputs':[str(p) for p in inputs],'word_checker_sha256':hashlib.sha256((ROOT/'code/check_literal_bisets_word.cpp').read_bytes()).hexdigest(),'seconds':time.monotonic()-started}
(ROOT/'certificates/word_primitive_equivalence.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
