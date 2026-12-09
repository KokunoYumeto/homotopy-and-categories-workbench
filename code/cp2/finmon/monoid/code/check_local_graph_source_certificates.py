#!/usr/bin/env python3
"""Independent rational checks of sufficient graph-source certificates.

No producer import or classification rerun.  Check the literal eigenvector
identities or all inclusions in a terminating radical-power upper bound,
then bind every certificate to each full catalog multiplication table.
"""
from pathlib import Path
from fractions import Fraction as Q
import collections, datetime, gzip, hashlib, json, time

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/graph_source_gate_v2')
SOURCE_RECEIPT = OUT/'source_witnesses_produced.json'

def info(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for data in iter(lambda: f.read(1048576), b''): h.update(data)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}
def check_ref(ref):
    actual = info(Path(ref['path']))
    assert actual['sha256'] == ref['sha256']
    if 'bytes' in ref: assert actual['bytes'] == ref['bytes']

def reduced_rows(rows, width):
    rows = [[Q(x) for x in row] for row in rows]
    assert all(len(row) == width for row in rows)
    cursor = 0; pivots = []
    for column in range(width):
        index = next((i for i in range(cursor, len(rows)) if rows[i][column]), None)
        if index is None: continue
        rows[cursor], rows[index] = rows[index], rows[cursor]
        divisor = rows[cursor][column]; rows[cursor] = [x/divisor for x in rows[cursor]]
        for i in range(len(rows)):
            if i != cursor and rows[i][column]:
                factor = rows[i][column]
                rows[i] = [a-factor*b for a, b in zip(rows[i], rows[cursor])]
        pivots.append(column); cursor += 1
        if cursor == len(rows): break
    return list(zip(pivots, rows[:cursor]))

def in_span(basis, vector):
    vector = [Q(x) for x in vector]
    for pivot, row in basis:
        factor = vector[pivot]
        vector = [a-factor*b for a, b in zip(vector, row)]
    return not any(vector)

def product(table, v, w):
    result = [Q(0)]*len(table)
    for i, a in enumerate(v):
        for j, b in enumerate(w):
            if table[i][j] >= 0: result[table[i][j]] += a*b
    return result

start = time.monotonic(); produced = json.loads(SOURCE_RECEIPT.read_text())
assert produced['status'] == 'PRODUCED_EXACT_SUFFICIENT_GRAPH_SOURCE_WITNESSES_REQUIRES_INDEPENDENT_CHECK'
for key in ['proof', 'inventory', 'program']: check_ref(produced[key])
inventory = json.loads(Path(produced['inventory']['path']).read_text())
results = []; arithmetic_checks = 0
for order_row in produced['orders']:
    m = order_row['order']
    inv = next(row for row in inventory['profiles'] if row['profile'][0] == m)
    for key in ['source', 'family_certificates', 'source_mapping']: check_ref(order_row[key])
    assert order_row['source'] == inv['source_catalog'] and order_row['source_rows'] == inv['band_sources']
    families = []; keys = set(); family_gate_counts = collections.Counter()
    with gzip.open(order_row['family_certificates']['path'], 'rt') as f:
        for line in f:
            record = json.loads(line); q = record['dimension']; table = record['multiplication']; chi = record['row_character']
            assert record['family_index'] == len(families) and len(table) == len(chi) == q
            assert q == m-4 and chi[0] == 1
            assert all(len(row) == q and all(-1 <= x < q for x in row) for row in table)
            assert all(table[0][a] == table[a][0] == a for a in range(q))
            assert all(x in [-1, 0, 1] for x in chi)
            for a in range(q):
                for b in range(q):
                    assert (0 if table[a][b] < 0 else chi[table[a][b]]) == chi[a]*chi[b]
            key = (tuple(map(tuple, table)), tuple(chi)); assert key not in keys; keys.add(key)
            gate = record['gate']; family_gate_counts[gate] += 1
            if gate == 'projective_row_character':
                witness = record['projectivity']; v, den = witness['numerator'], witness['denominator']
                assert len(v) == q and all(type(x) is int for x in v) and type(den) is int and den > 0
                assert sum(a*b for a, b in zip(chi, v)) == den
                for a in range(q):
                    e = [0]*q; e[a] = 1
                    assert product(table, e, v) == [chi[a]*x for x in v]
                    arithmetic_checks += q
                assert product(table, v, v) == [den*x for x in v]
                arithmetic_checks += q+1
            elif gate == 'nilpotent_character_kernel':
                powers = record['kernel_power_upper_bases']
                assert powers and not powers[-1] and record['nilpotence_exponent'] == len(powers)
                generators = []
                for a in range(1, q):
                    vector = [0]*q; vector[a] = 1; vector[0] = -chi[a]; generators.append(vector)
                spans = [reduced_rows(rows, q) for rows in powers]
                assert all(in_span(spans[0], v) for v in generators)
                assert all(sum(a*b for a, b in zip(chi, v)) == 0 for v in powers[0])
                for level in range(len(powers)-1):
                    for v in powers[level]:
                        for w in generators:
                            assert in_span(spans[level+1], product(table, v, w))
                            arithmetic_checks += 1
            else:
                assert gate == 'retain'
                # No necessity or completeness of the sufficient tests is assumed.
            families.append(record)
    assert len(families) == order_row['contracted_literal_families']
    counts = collections.Counter(); seen = set(); used_families = set()
    with Path(order_row['source']['path']).open() as source, gzip.open(order_row['source_mapping']['path'], 'rt') as mapping:
        assert mapping.readline() == 'source_index\trows\tcolumns\tfamily_index\tgate\n'
        for line in source:
            z = line.rstrip('\n').split('\t'); sid, size, r, c = map(int, z[:4])
            mapped = mapping.readline().rstrip('\n').split('\t')
            assert len(mapped) == 5 and list(map(int, mapped[:3])) == [sid, r, c]
            assert size == m and sid not in seen; seen.add(sid)
            family_id = int(mapped[3]); gate = mapped[4]; counts[gate] += 1
            if (r, c) != (2, 2):
                assert family_id == -1 and gate == 'retain_other_minimal_shape'; continue
            assert 0 <= family_id < len(families); used_families.add(family_id)
            record = families[family_id]; assert gate == record['gate']
            full = list(map(int, z[4])); band = list(map(int, z[5]))
            assert len(full) == m*m and len(band) == 4 and len(set(band)) == 4
            def mul(a, b): return full[a*m+b]
            for a in range(4):
                for b in range(4): assert mul(band[a], band[b]) == band[2*(a//2)+b%2]
            outside = sorted(set(range(m))-set(band)); assert outside[0] == 0
            table = [[-1 if mul(a, b) in band else outside.index(mul(a, b)) for b in outside] for a in outside]
            chi = []
            for a in outside:
                image = [[band.index(mul(a, band[2*i+j])) for j in range(2)] for i in range(2)]
                assert all(image[i][1] == image[i][0]+1 and image[i][0] in [0, 2] for i in range(2))
                chi.append((image[1][0]-image[0][0])//2)
            assert table == record['multiplication'] and chi == record['row_character']
        assert not mapping.readline()
    assert seen == set(range(inv['band_sources'])) and used_families == set(range(len(families)))
    assert dict(counts) == order_row['counts']
    results.append({'order': m, 'source_rows': len(seen), 'contracted_families_checked': len(families),
                    'source_counts': dict(counts), 'family_counts': dict(family_gate_counts),
                    'eligible_sources': counts['projective_row_character']+counts['nilpotent_character_kernel'],
                    'retained_sources': counts['retain']+counts['retain_other_minimal_shape'],
                    'source': order_row['source'], 'family_certificates': order_row['family_certificates'],
                    'source_mapping': order_row['source_mapping']})
    print(json.dumps(results[-1]), flush=True)

result = {'status': 'PASS_ALL_LITERAL_SUFFICIENT_GRAPH_SOURCE_CERTIFICATES_AND_COMPLETE_CATALOG_MAPS',
          'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'program': info(Path(__file__)),
          'produced_receipt': info(SOURCE_RECEIPT), 'proof': produced['proof'], 'inventory': produced['inventory'],
          'orders': results, 'literal_coefficient_and_subspace_checks': arithmetic_checks,
          'seconds': time.monotonic()-start,
          'scope': 'Every full source-table row is linked. All eligible sources have a checked sufficient projectivity or nilpotence witness. The checker makes no claim that retained sources cannot satisfy a different sufficient test. No action-census completion or whole-budget exclusion follows from this source gate alone.'}
path = OUT/'source_witnesses_independently_verified.json'; assert not path.exists()
path.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'seconds': result['seconds']}), flush=True)
