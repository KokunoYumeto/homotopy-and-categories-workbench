#!/usr/bin/env python3
"""Independently reconstruct full row-module sections and the 165-line join."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import datetime
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
B = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
W = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
H = W / 'remaining_faithful_hulls11'
OUT = B / 'remaining_four_row_projective_independent_review_001.json'
refs = {}


def ref(path):
    data = path.read_bytes()
    value = dict(path=str(path), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    refs[str(path)] = value
    return value


def check(value):
    path = Path(value['path'])
    if not path.is_absolute():
        path = R / path
    actual = ref(path)
    assert actual['sha256'] == value['sha256']
    if 'bytes' in value:
        assert actual['bytes'] == value['bytes']
    return path


def walk(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            check(value)
        for child in value.values():
            walk(child)
    elif isinstance(value, list):
        for child in value:
            walk(child)


candidate_path = H / 'four_row_projectivity_sections.json'
verified_path = H / 'four_row_projectivity_verified.json'
joined_path = H / 'four_row_projectivity_input_scope_join.json'
candidates = json.loads(candidate_path.read_text())
verified = json.loads(verified_path.read_text())
joined = json.loads(joined_path.read_text())
assert ref(verified_path)['sha256'] == '6abb5bd47497329e4d0ab52f64ce7861ec23cc04d5730ec4d9725a1396a2e86d'
assert ref(joined_path)['sha256'] == 'abde68faea74334e16bb0cd347db828a35a5effde801737b3467f67d2e2333fd'
for document in [candidates, verified, joined]:
    walk(document)
hulls = json.loads(check(candidates['hull_data']).read_text())['records']
lookup = {hull['global_index']: hull for hull in hulls}
assert set(lookup) == set(range(165))
assert len(hulls) == 165
assert {x['hull_index'] for x in candidates['records']} == {i for i, hull in lookup.items() if hull['shape'] == [4, 2]}
assert len(candidates['records']) == 153
assert verified['certificate'] == ref(candidate_path)
assert joined['verified_sections'] == ref(verified_path)
assert joined['section_candidates'] == ref(candidate_path)
positive = set()
counts = Counter()
equations = 0
details = []
for candidate in candidates['records']:
    index = candidate['hull_index']
    hull = lookup[index]
    table = hull['table']
    size = len(table)
    core = hull['minimal_band']
    assert candidate['shape'] == hull['shape'] == [4, 2]
    assert candidate['order'] == hull['order'] == size
    assert candidate['literal_table_sha256'] == hashlib.sha256(json.dumps(table, separators=(',', ':')).encode()).hexdigest()
    outside = [a for a in range(size) if a not in core]
    q = len(outside)
    assert candidate['outside'] == outside and candidate['contracted_algebra_dimension'] == q
    assert candidate['full_row_dimension'] == 3
    if not candidate['projective_section_found']:
        assert candidate['section'] is None
        continue
    # Independent three-coordinate model, rather than the peer checker's
    # four-coordinate permutation columns. Column j represents [j+1]-[0].
    row_of = {core[2 * row + column]: row for row in range(4) for column in range(2)}
    actions = {}
    for actor in range(size):
        matrix = [[0] * 3 for _ in range(3)]
        base = row_of[table[actor][core[0]]]
        for column in range(3):
            image = row_of[table[actor][core[2 * (column + 1)]]]
            if image:
                matrix[image - 1][column] += 1
            if base:
                matrix[base - 1][column] -= 1
        actions[actor] = matrix
    for actor in core:
        assert actions[actor] == [[0] * 3 for _ in range(3)]
        equations += 9
    section = [[Fraction(entry) for entry in row] for row in candidate['section']]
    assert len(section) == 3 * q and all(len(row) == 3 for row in section)
    cover = [[actions[actor][coordinate][generator] for generator in range(3) for actor in outside]
             for coordinate in range(3)]
    for coordinate in range(3):
        for column in range(3):
            assert sum(cover[coordinate][k] * section[k][column] for k in range(3 * q)) == int(coordinate == column)
            equations += 1
    position = {actor: i for i, actor in enumerate(outside)}
    for actor in outside:
        for generator in range(3):
            for basis_index, basis_actor in enumerate(outside):
                row = generator * q + basis_index
                for column in range(3):
                    lhs = sum(section[generator * q + old][column]
                              for old, old_actor in enumerate(outside)
                              if table[actor][old_actor] == basis_actor)
                    rhs = sum(section[row][j] * actions[actor][j][column] for j in range(3))
                    assert lhs == rhs
                    equations += 1
    positive.add(index)
    counts[size] += 1
    details.append(dict(hull_index=index, order=size, contracted_dimension=q, section_equations='PASS'))
assert len(positive) == 109 and counts == {9: 1, 10: 10, 11: 98}
assert equations == 17136
assert positive == {row['hull_index'] for row in verified['projective_hulls']}
assert verified['projective_counts_by_order'] == {'9': 1, '10': 10, '11': 98}
assert verified['literal_coefficient_equations'] == 20079

inputs = json.loads(check(joined['input_manifest']).read_text())
walk(inputs)
rows = []
seen = set()
branch_counts = Counter()
for family in inputs['source_families']:
    order = family['order']
    lines = check(family['sources']).read_bytes().splitlines(keepends=True)
    assert len(lines) == family['source_classes'] == len(family['local_to_hull'])
    assert check(family['zero_flags']).read_text() == 'source_index\tproof_mask\n' + ''.join(f'{i}\t0\n' for i in range(len(lines)))
    for local, line in enumerate(lines):
        mapping = family['local_to_hull'][local]
        gid = mapping['hull_index']
        hull = lookup[gid]
        assert gid not in seen
        seen.add(gid)
        line_hash = hashlib.sha256(line).hexdigest()
        assert mapping['local_index'] == local and mapping['line_sha256'] == line_hash
        fields = line.decode().strip().split('\t')
        assert len(fields) == 8
        assert list(map(int, fields[:4])) == [local, order, *hull['shape']]
        word = [ord(value) - 48 for value in fields[4]]
        assert word == [value for table_row in hull['table'] for value in table_row]
        assert [ord(value) - 48 for value in fields[5]] == hull['minimal_band']
        assert hull['order'] == order and mapping['shape'] == hull['shape']
        branch = 'proper14' if order < 11 else 'actual151'
        hit = gid in positive
        rows.append(dict(order=order, local_index=local, hull_index=gid, shape=hull['shape'], source_line_sha256=line_hash,
                         branch=branch, gate='unconditional_rational_projective_row' if hit else 'not_excluded_by_this_supplement'))
        branch_counts[branch, hit] += 1
assert seen == set(range(165)) and rows == joined['rows']
assert branch_counts == {('proper14', True): 11, ('proper14', False): 3,
                         ('actual151', True): 98, ('actual151', False): 53}
proper = [row for row in rows if row['branch'] == 'proper14' and row['hull_index'] not in positive]
actual = [row for row in rows if row['branch'] == 'actual151' and row['hull_index'] not in positive]
assert proper == joined['proper_image_remaining'] and actual == joined['actual_equal_order_remaining']
assert [(row['order'], row['local_index'], row['hull_index']) for row in proper] == [(10, 0, 1), (10, 3, 4), (10, 12, 153)]
proofs = [R / 'monoid/sections_remaining_four_row_projective.tex',
          R / 'monoid/sections_remaining_four_row_projective_scope.tex',
          R / 'monoid/sections_projective_rows_actor_hulls.tex',
          R / 'monoid/sections_remaining_faithful_hulls11_v2.tex']
read_sources = [R / 'monoid/code/check_remaining_four_row_projectivity.py',
                R / 'monoid/code/join_remaining_row_projectivity_scope_v2.py']
result = dict(status='PASS_FULL_PROJECTIVE_ROW_PROOF_AND_INDEPENDENT109_SECTIONS_165_INPUT_JOIN',
              utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), program=ref(Path(__file__)),
              proofs=[ref(path) for path in proofs], fully_read_checkers=[ref(path) for path in read_sources],
              certificate=ref(candidate_path), peer_verification=ref(verified_path), input_join=ref(joined_path),
              full_mathematical_read=True,
              proof_checks=['The full three-dimensional augmentation module, not a chosen character or quotient, is a direct summand of A^3 by the exact supplied section.',
                            'Every outside basis multiplication and every band annihilation equation is checked over exact rational numbers; the identity proves the cover is onto.',
                            'The two-column projective-row theorem is unconditional: the disjoint column-support case has a two-term ordinary tensor and H4=0, while the shared-vertex case has the actual augmentation section and suspension product obstruction.',
                            'For proper targets, the actual H2 isomorphism transfers unconditional rational products, with no higher-homology or boundedness premise. Equal-order target maps are actual isomorphisms.',
                            'All44 absent sections and every3x3 hull remain outside this supplement. Frozen165 input lines and all-zero flags are unchanged.'],
              verified_section_count=109, sections_by_order=dict(counts), independent_three_coordinate_equations=equations,
              peer_four_coordinate_equations=20079, source_lines_joined=165, literal_sections=details,
              rows=rows, proper_remaining=proper, actual_remaining=actual,
              file_bindings=list(refs.values()),
              scope='Unconditional rational cup obstruction for exactly109 literal hulls. No finite census is rerun or claimed complete by this review.')
with OUT.open('x') as stream:
    json.dump(result, stream, indent=2)
    stream.write('\n')
print(json.dumps(dict(status=result['status'], receipt=ref(OUT), sections=109, equations=equations,
                      proper_remaining=len(proper), actual_remaining=len(actual))))
