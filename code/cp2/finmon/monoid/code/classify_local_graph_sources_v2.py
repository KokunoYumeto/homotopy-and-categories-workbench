#!/usr/bin/env python3
"""Produce exact sufficient projective/local row-character witnesses per source.

This does not enumerate or omit any actions.  Every positive band-source
catalog row is assigned either an explicit algebra certificate or 'retain'.
Equal literal contracted algebras share a certificate, but never just a hash.
"""
from pathlib import Path
from fractions import Fraction
from math import gcd, lcm
import collections, datetime, gzip, hashlib, json, time

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work')
OUT = BASE/'monoid_two18_oriented/graph_source_gate_v2'; OUT.mkdir(exist_ok=True)
INVENTORY = BASE/'monoid_two18_inputs/oriented18_cost_inventory.json'
PROOF = ROOT/'monoid/sections_local_graph_sources.tex'

def info(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''): h.update(block)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}

def primitive(v):
    g = 0
    for x in v: g = gcd(g, abs(x))
    if not g: return v
    v = [x//g for x in v]
    if next(x for x in v if x) < 0: v = [-x for x in v]
    return v

def integer_basis(vectors):
    basis = {}
    for vector in vectors:
        v = list(vector)
        for p in sorted(basis):
            if v[p]:
                b = basis[p]; x, y = v[p], b[p]
                v = primitive([y*a-x*c for a, c in zip(v, b)])
        if any(v):
            v = primitive(v); p = next(i for i, x in enumerate(v) if x)
            assert p not in basis; basis[p] = v
    return [basis[p] for p in sorted(basis)]

def analyze(table, chi):
    q = len(chi)
    equations = []
    for a in range(q):
        for k in range(q):
            row = [int(table[a][b] == k)-chi[a]*int(b == k) for b in range(q)]
            if any(row): equations.append(row)
    rows = integer_basis(equations)
    pivots = {next(i for i, x in enumerate(row) if x): row for row in rows}
    projective = None
    for free in range(q):
        if free in pivots: continue
        vector = [Fraction(0)]*q; vector[free] = Fraction(1)
        for p in sorted(pivots, reverse=True):
            row = pivots[p]
            vector[p] = -sum((Fraction(row[j])*vector[j] for j in range(p+1, q)), Fraction(0))/row[p]
        value = sum(Fraction(a)*b for a, b in zip(chi, vector))
        if not value: continue
        vector = [x/value for x in vector]; denominator = lcm(*(x.denominator for x in vector))
        numerator = [int(x*denominator) for x in vector]
        projective = {'numerator': numerator, 'denominator': denominator}
        break
    if projective is not None:
        return {'gate': 'projective_row_character', 'projectivity': projective}
    generators = []
    for a in range(1, q):
        v = [0]*q; v[a] = 1; v[0] = -chi[a]; generators.append(v)
    powers = [generators]
    while powers[-1]:
        products = []
        for v in powers[-1]:
            for a in range(1, q):
                product = [-chi[a]*x for x in v]
                for b, coefficient in enumerate(v):
                    c = table[b][a]
                    if c >= 0: product[c] += coefficient
                products.append(product)
        nxt = integer_basis(products); powers.append(nxt)
        if len(nxt) == len(powers[-2]):
            return {'gate': 'retain', 'failure_of_sufficient_tests': 'nonprojective_character_and_nonzero_stable_kernel_power',
                    'stable_power_dimension': len(nxt)}
        assert len(nxt) < len(powers[-2])
    return {'gate': 'nilpotent_character_kernel', 'kernel_power_upper_bases': powers,
            'nilpotence_exponent': len(powers)}

inventory = json.loads(INVENTORY.read_text())
assert info(PROOF)['sha256'] == '90bbe9d464ed8c9e5fcfc489c92c3358be17e433e6b8dcce8619543d26239964'
results = []; start = time.monotonic()
for order in range(5, 11):
    source_row = next(row for row in inventory['profiles'] if row['profile'][0] == order)
    source = Path(source_row['source_catalog']['path'])
    assert info(source) == source_row['source_catalog']
    family_path = OUT/f'order{order}_families.jsonl.gz'
    mapping_path = OUT/f'order{order}_source_map.tsv.gz'
    assert not family_path.exists() and not mapping_path.exists()
    cache = {}; counts = collections.Counter(); source_ids = []
    with source.open() as inp, gzip.open(family_path, 'wt', compresslevel=6) as families, gzip.open(mapping_path, 'wt', compresslevel=6) as mapping:
        mapping.write('source_index\trows\tcolumns\tfamily_index\tgate\n')
        for line in inp:
            z = line.rstrip('\n').split('\t'); index, m, r, c = map(int, z[:4])
            assert m == order and r >= 2 and c >= 2
            source_ids.append(index)
            if (r, c) != (2, 2):
                mapping.write(f'{index}\t{r}\t{c}\t-1\tretain_other_minimal_shape\n')
                counts['retain_other_minimal_shape'] += 1; continue
            literal = list(map(int, z[4])); K = list(map(int, z[5]))
            assert len(literal) == m*m and len(K) == 4
            mul = lambda a, b: literal[m*a+b]
            for i in range(2):
                for j in range(2):
                    for k in range(2):
                        for l in range(2): assert mul(K[2*i+j], K[2*k+l]) == K[2*i+l]
            outside = [a for a in range(m) if a not in K]; assert outside[0] == 0
            oi = {a: i for i, a in enumerate(outside)}
            table = [[oi.get(mul(a, b), -1) for b in outside] for a in outside]
            chi = []
            for a in outside:
                rows = [K.index(mul(a, K[2*i]))//2 for i in range(2)]
                for i in range(2):
                    for j in range(2): assert mul(a, K[2*i+j]) == K[2*rows[i]+j]
                chi.append(rows[1]-rows[0])
            assert chi[0] == 1
            for a in range(len(outside)):
                for b in range(len(outside)):
                    assert (0 if table[a][b] < 0 else chi[table[a][b]]) == chi[a]*chi[b]
            key = (tuple(tuple(row) for row in table), tuple(chi))
            if key not in cache:
                value = analyze(table, chi); fid = len(cache)
                record = {'family_index': fid, 'dimension': len(outside), 'multiplication': table,
                          'row_character': chi, **value}
                families.write(json.dumps(record, separators=(',', ':'))+'\n')
                cache[key] = (fid, value['gate'])
            fid, gate = cache[key]; counts[gate] += 1
            mapping.write(f'{index}\t{r}\t{c}\t{fid}\t{gate}\n')
            if len(source_ids) % 10000 == 0:
                print(json.dumps({'order': order, 'source_rows': len(source_ids), 'contracted_families': len(cache), 'counts': dict(counts)}), flush=True)
    assert source_ids == list(range(source_row['band_sources']))
    result = {'order': order, 'source_rows': len(source_ids), 'source': info(source),
              'contracted_literal_families': len(cache), 'counts': dict(counts),
              'family_certificates': info(family_path), 'source_mapping': info(mapping_path)}
    results.append(result); print(json.dumps(result), flush=True)
receipt = {'status': 'PRODUCED_EXACT_SUFFICIENT_GRAPH_SOURCE_WITNESSES_REQUIRES_INDEPENDENT_CHECK',
           'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'proof': info(PROOF),
           'inventory': info(INVENTORY), 'program': info(Path(__file__)), 'orders': results,
           'seconds': time.monotonic()-start,
           'scope': 'Every catalog source is assigned. Projective/local tests are sufficient only, and do not replace or close a finite action scope. Residual sources and other minimal shapes are retained.'}
out = OUT/'source_witnesses_produced.json'; assert not out.exists()
out.write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({'status': receipt['status'], 'seconds': receipt['seconds']}), flush=True)
