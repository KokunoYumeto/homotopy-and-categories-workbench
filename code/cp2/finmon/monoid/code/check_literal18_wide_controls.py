#!/usr/bin/env python3
"""Independent high-bit controls for the separately widened literal checker.

The positive example is actual identity padding of a checked17-arrow category.
The Python code independently enumerates every normalized boundary needed to
choose corruptions with a demonstrably nonzero coboundary. It imports neither
the literal checker nor the cup producer.
"""
from pathlib import Path
import gzip, hashlib, json, subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/wide_controls')
OUT.mkdir(parents=True, exist_ok=True)
OLD = Path('/tmp/FINMON_CP2_triangular17_runs/m9_n3_s5_full_retract.certificates.tsv.gz')
CHECK = Path('/tmp/check_literal_bisets18_wide')
PRODUCE = Path('/tmp/produce_literal18_control')

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def info(p):
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha(p)}

with gzip.open(OLD, 'rt') as f:
    header = next(f)
    for oldline in f:
        old = oldline.rstrip('\n').split('\t')
        if old[3] == '2': break
    else: raise AssertionError('no zero-square control')
assert len(old[0]) == 17
oldsrc = list(map(int, old[0])); oldtgt = list(map(int, old[1]))
oldtab = [[-1 if x == '.' else ord(x)-48 for x in old[2][17*i:17*(i+1)]] for i in range(17)]
s = oldsrc + [0]; t = oldtgt + [0]; n = 18
rename = lambda a: 17 if a == 0 else a
T = [[-1]*n for _ in range(n)]
for a in range(17):
    for b in range(17):
        if oldtab[a][b] >= 0: T[rename(a)][rename(b)] = rename(oldtab[a][b])
for a in range(n):
    if s[a] == 0: T[a][0] = a
    if t[a] == 0: T[0][a] = a
for a in range(n):
    for b in range(n):
        assert (T[a][b] >= 0) == (s[a] == t[b])
        if T[a][b] >= 0:
            assert (s[T[a][b]], t[T[a][b]]) == (s[b], t[a])
    assert T[a][s[a]] == a and T[t[a]][a] == a
    for b in range(n):
        if s[a] != t[b]: continue
        for c in range(n):
            if s[b] == t[c]: assert T[T[a][b]][c] == T[a][T[b][c]]
raw = ''.join(map(str, s))+'\t'+''.join(map(str, t))+'\t'+''.join('.' if x < 0 else chr(48+x) for row in T for x in row)+'\n'
input_path = OUT/'identity_padding.table.tsv'; input_path.write_text(raw)
proc = subprocess.run([str(PRODUCE), str(input_path)], capture_output=True, text=True, check=True)
(OUT/'positive_producer.stderr').write_text(proc.stderr)
cert = proc.stdout.splitlines(); assert len(cert) == 2 and cert[0]+'\n' == header
fields = cert[1].split('\t'); assert fields[:3] == raw.rstrip('\n').split('\t') and fields[3] == '2'

C = {1: [(a,) for a in range(2,n)]}
for d in range(2,5):
    C[d] = [c+(a,) for c in C[d-1] for a in range(2,n) if t[c[-1]] == s[a]]
ix = {d: {c:i for i,c in enumerate(C[d])} for d in C}
def boundary(c):
    faces = [c[1:], c[:-1]]
    for i in range(len(c)-1):
        z = T[c[i+1]][c[i]]
        if z >= 2: faces.append(c[:i]+(z,)+c[i+2:])
    word = 0
    for f in faces: word ^= 1 << ix[len(c)-1][f]
    return word
D3 = [boundary(c) for c in C[3]]
D4 = [boundary(c) for c in C[4]]
n2, n3, n4 = (len(C[d]) for d in [2,3,4])
assert n2 == 140 and n2 > 128
u = int(fields[4],16); w = int(fields[5],16)
assert all((v & u).bit_count()%2 == 0 for v in D3)
assert all((v & w).bit_count()%2 == ((u >> ix[2][c[:2]]) & 1)*((u >> ix[2][c[2:]]) & 1) for c,v in zip(C[4],D4))
high = next(j for j in range(128,n2) if any((v >> j)&1 for v in D3))
triple = next(j for j in range(n3) if any((v >> j)&1 for v in D4))

def run(name, row, should_pass, needle=None):
    path = OUT/(name+'.tsv.gz')
    with gzip.open(path,'wt') as f: f.write(header+'\t'.join(row)+'\n')
    z = subprocess.run([str(CHECK), str(path)], capture_output=True, text=True)
    (OUT/(name+'.stdout')).write_text(z.stdout); (OUT/(name+'.stderr')).write_text(z.stderr)
    assert (z.returncode == 0) == should_pass, (name,z.returncode,z.stdout,z.stderr)
    if needle: assert needle in z.stderr, (name,z.stderr)
    data = json.loads(z.stdout) if should_pass else None
    return {'name':name, 'input':info(path), 'returncode':z.returncode,
            'expected_rejection':needle, 'result':data}

results = [run('positive_140_pairs', fields, True)]
cases = [
    ('high_bit_noncocycle',4,hex(u^(1<<high)),'alpha cocycle'),
    ('cochain_range_overflow',4,hex(u|(1<<n2)),'hex overflow'),
    ('zero_boundary_generator',4,'0x0','nonboundary generator'),
    ('corrupt_primitive',5,hex(w^(1<<triple)),'all literal square equations'),
    ('primitive_range_overflow',5,hex(w|(1<<n3)),'hex overflow'),
    ('identity_corruption',2,chr(48+17)+fields[2][1:],'identity laws'),
]
for name,j,value,needle in cases:
    row = fields[:]; row[j] = value
    results.append(run(name,row,False,needle))
receipt = {
    'status':'PASS_HIGH_PAIR_POSITIVE_AND_SIX_NEGATIVE_CONTROLS',
    'profile':[10,3,5], 'normalized_dimensions':[len(C[d]) for d in range(1,5)],
    'high_corrupt_cochain_bit':high, 'corrupt_primitive_bit':triple,
    'independent_python_cocycle_equations':len(D3),
    'independent_python_square_equations':len(D4),
    'old_source':info(OLD), 'old_record_sha256':hashlib.sha256(oldline.encode()).hexdigest(),
    'identity_padded_table':info(input_path), 'controls':results,
    'sources_and_binaries':[info(p) for p in [Path(__file__),
        ROOT/'monoid/code/check_literal_bisets18_wide.cpp',
        ROOT/'monoid/code/produce_literal18_control.cpp',CHECK,PRODUCE]],
    'scope_note':'Control tests only; not a new finite-profile enumeration.'
}
(OUT/'controls_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:receipt[k] for k in ['status','normalized_dimensions','high_corrupt_cochain_bit']}))
