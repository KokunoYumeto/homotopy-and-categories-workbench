#!/usr/bin/env python3
"""Separate full-source review, exact frontier reconstruction and snapshot join."""
from pathlib import Path
from collections import Counter
import csv
import datetime
import gzip
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
B = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
W = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
BASE = W / 'remaining_faithful_hull_square11'
OUT = B / 'eleven_three_five_complete_independent_review_001.json'
bindings = {}


def ref(path):
    path = Path(path)
    if str(path) not in bindings:
        h = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1048576), b''):
                h.update(block)
        bindings[str(path)] = dict(path=str(path), bytes=path.stat().st_size, sha256=h.hexdigest())
    return bindings[str(path)]


def verify(record):
    path = Path(record['path'])
    if not path.is_absolute():
        path = R / path
    actual = ref(path)
    assert actual['sha256'] == record['sha256']
    if 'bytes' in record:
        assert actual['bytes'] == record['bytes']
    return path


def walk(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            verify(value)
        for child in value.values():
            walk(child)
    elif isinstance(value, list):
        for child in value:
            walk(child)


def load(path):
    value = json.loads(Path(path).read_text())
    walk(value)
    return value


def maps(code, states):
    value = int(code)
    assert 0 <= value < states ** states
    return [(value // states ** position) % states for position in range(states)]


def category_words(source_table, target_table, right_maps, left_maps, states):
    # Reconstruct by typed arrow kinds and the four possible product types,
    # not by the producer/linker's bulk table-installation code.
    m, n = len(source_table), len(target_table)
    arrows = [('M', 0), ('N', 0)] + [('M', i) for i in range(1, m)] + [('N', i) for i in range(1, n)] + [('S', i) for i in range(states)]
    number = {arrow: i for i, arrow in enumerate(arrows)}
    domain = {'M': 0, 'N': 1, 'S': 0}
    codomain = {'M': 0, 'N': 1, 'S': 1}
    word = []
    for kind_f, f in arrows:
        for kind_g, g in arrows:
            if domain[kind_f] != codomain[kind_g]:
                word.append('.')
                continue
            if kind_f == kind_g == 'M':
                answer = ('M', source_table[f][g])
            elif kind_f == kind_g == 'N':
                answer = ('N', target_table[f][g])
            elif kind_f == 'S' and kind_g == 'M':
                answer = ('S', right_maps[g][f])
            elif kind_f == 'N' and kind_g == 'S':
                answer = ('S', left_maps[f][g])
            else:
                raise AssertionError('Unexpected composable arrow kinds')
            word.append(chr(48 + number[answer]))
    return [''.join(str(domain[k]) for k, i in arrows), ''.join(str(codomain[k]) for k, i in arrows), ''.join(word)]


whole_path = BASE / 'remaining_hulls_complete_mixed_field_join.json'
assert ref(whole_path)['sha256'] == 'a5d74fd6634d4c719d6bfbfb4ede85f0e75408c40b417c392d704f4e0f47ee57'
whole = load(whole_path)
assert whole['status'] == 'PASS_WHOLE_NINETEEN_ELEVEN_THREE_FIVE'
assert whole['profile'] == [11, 3, 5]
section_peer = B / 'remaining_four_row_projective_independent_review_001.json'
assert ref(section_peer)['sha256'] == '5dc39182dcc94551122939a55226784ca875f00d6106378b753bddf0a685bcc0'
projective = load(section_peer)
positive = {row['hull_index'] for row in projective['literal_sections']}
assert len(positive) == 109
inputs = load(verify(whole['inputs']))
hulls = {row['global_index']: row for row in load(verify(whole['complete_hull_data']))['records']}
assert set(hulls) == set(range(165))
families = {family['order']: family for family in inputs['source_families']}
assert [(m, families[m]['source_classes']) for m in sorted(families)] == [(9, 1), (10, 13), (11, 151)]
targets_path = R / 'outputs/monoid_census/monoids_3_ordinary.tsv'
target_lines = targets_path.read_text().splitlines()[1:]
targets = [[[ord(line.split()[0][3 * i + j]) - 48 for j in range(3)] for i in range(3)] for line in target_lines]
assert len(targets) == 7
assert [i for i, table in enumerate(targets) if all(table[a][b] == b for a in [1, 2] for b in [1, 2])] == [3]
sections = load(W / 'remaining_faithful_hulls11/four_row_projectivity_sections.json')
section_by_id = {row['hull_index']: row for row in sections['records'] if row['projective_section_found']}
assert set(section_by_id) == positive

totals = Counter()
frontiers = []
piece_results = []
stage_count = 0
for branch_ref in whole['finite_branch_receipts']:
    branch_path = verify(branch_ref)
    branch = load(branch_path)
    proper = branch['mode'] == 'proper'
    expected = [[m, 3, s] for m in (9, 10) for s in (2, 3, 4, 5)] if proper else [[11, 3, 5]]
    assert branch['profiles'] == [x['profile'] for x in branch['pieces']] == expected
    assert branch['source_classes'] == (14 if proper else 151)
    assert branch['inputs'] == whole['inputs']
    executions = []
    for piece in branch['pieces']:
        m, n, states = piece['profile']
        family = families[m]
        assert piece['source_family'] == family
        ids = {row['local_index']: row['hull_index'] for row in family['local_to_hull']}
        p, s, literal, joined = [piece[name] for name in ('producer', 'scope', 'literal', 'stream_join')]
        assert p['status'] == 'COMPLETE' and s['status'] == literal['status'] == joined['status'] == 'PASS'
        assert p['scope_mode'] == s['scope_mode'] == 'faithful_hull_square_only_no_higher_homology_or_retract_prunes'
        for key in ('profile', 'raw_right_actions_over_band_forms', 'right_action_state_orbits', 'left_action_scopes',
                    'raw_left_actions', 'biset_state_orbits', 'wrong_H1', 'wrong_H2', 'square_zero',
                    'positive_H3', 'unexcluded', 'proper_biset_retracts', 'analytic_scope_gates'):
            assert p[key] == s[key]
        assert p['positive_H3'] == p['proper_biset_retracts'] == 0 and p['analytic_scope_gates'] == {}
        assert s['analytically_omitted_left_records'] == s['analytically_omitted_left_scopes'] == 0
        prefix = Path(piece['executions']['producer']['command'][7])
        assert prefix.parent == branch_path.parent and prefix.name == f'm{m}_n{n}_s{states}'
        for kind in ('producer', 'scope', 'literal', 'stream_join'):
            execution = piece['executions'][kind]
            assert execution['observed_exit_code'] == 0
            short = 'link' if kind == 'stream_join' else kind
            assert load(Path(str(prefix) + '.' + short + '.exit.json')) == execution
            if kind != 'stream_join':
                assert json.loads(verify(execution['stdout']).read_text()) == piece[kind]
            executions.append(execution)
            stage_count += 1
        rights = {}
        with gzip.open(Path(str(prefix) + '.right_actions.tsv.gz'), 'rt') as stream:
            for row in csv.DictReader(stream, delimiter='\t'):
                index = int(row['right_index'])
                assert index == len(rights) and row['gate'] == 'enumerate'
                source = int(row['source_index'])
                assert source in ids
                action = [maps(code, states) for code in row['maps_codes'].split(',')]
                assert len(action) == m and action[0] == list(range(states))
                rights[index] = (source, action)
        assert len(rights) == p['right_action_state_orbits'] == joined['right_action_orbits_read']
        counts = Counter()
        ordered = hashlib.sha256()
        all_literal = hashlib.sha256()
        frontier_bytes = []
        cert_path = Path(str(prefix) + '.certificates.tsv.gz')
        with gzip.open(Path(str(prefix) + '.left_actions.tsv.gz'), 'rt') as actions, gzip.open(cert_path, 'rb') as certificates:
            header = next(certificates)
            assert header == b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
            all_literal.update(header)
            previous_right = -1
            for row in csv.DictReader(actions, delimiter='\t'):
                rid, target, reason = int(row['right_index']), int(row['target_index']), int(row['reason'])
                assert rid in rights and rid >= previous_right and target == 3 and reason in (0, 1, 2, 4)
                previous_right = rid
                counts['bisets'] += 1
                if reason == 0:
                    assert int(row['H1']) != 0
                    counts['wrong_H1'] += 1
                    continue
                if reason == 1:
                    assert int(row['H1']) == 0 and int(row['H2']) != 1
                    counts['wrong_H2'] += 1
                    continue
                assert int(row['H1']) == 0 and int(row['H2']) == 1
                line = next(certificates)
                assert line.endswith(b'\n')
                all_literal.update(line)
                columns = line.rstrip(b'\n').decode().split('\t')
                assert len(columns) == 6 and int(columns[3]) == reason
                ordinal = counts['retained']
                counts['retained'] += 1
                ordered.update(('\t'.join(columns[:4]) + '\n').encode())
                if reason == 2:
                    assert int(columns[4], 16) > 0
                    int(columns[5], 16)
                    counts['F2zero'] += 1
                else:
                    assert not proper and columns[5] == '-'
                    local, right_maps = rights[rid]
                    global_id = ids[local]
                    assert global_id in positive and hulls[global_id]['shape'] == [4, 2]
                    left_maps = [list(range(states))] + [maps(code, states) for code in row['maps_codes'].split(',')]
                    assert len(left_maps) == 3
                    words = category_words(hulls[global_id]['table'], targets[target], right_maps, left_maps, states)
                    assert columns[:3] == words
                    table_sha = hashlib.sha256(json.dumps(hulls[global_id]['table'], separators=(',', ':')).encode()).hexdigest()
                    assert section_by_id[global_id]['literal_table_sha256'] == table_sha
                    assert section_by_id[global_id]['full_row_dimension'] == 3
                    frontiers.append(dict(profile=[m, n, states], certificate_ordinal_zero_based=ordinal,
                                          certificate_line_sha256=hashlib.sha256(line).hexdigest(), right_index=rid,
                                          source_local_index=local, source_global_hull_index=global_id,
                                          source_table_sha256=table_sha, projective_section_hull_index=global_id,
                                          literal_prefix_sha256=hashlib.sha256(('\t'.join(columns[:4]) + '\n').encode()).hexdigest(),
                                          resolution='unconditional_rational_projective_full_row_two_column_theorem'))
                    counts['Qzero'] += 1
                    frontier_bytes.append(line)
            assert next(certificates, None) is None
        assert Path(str(prefix) + '.potentials.tsv').read_bytes() == b''.join(frontier_bytes)
        assert counts['bisets'] == p['biset_state_orbits'] == joined['action_orbits_read']
        assert counts['retained'] == p['retained'] == literal['records'] == joined['retained_literal_categories_matched']
        assert counts['F2zero'] == p['square_zero'] == literal['square_zero']
        assert counts['Qzero'] == p['unexcluded'] == literal['unexcluded_records']
        assert counts['wrong_H1'] == p['wrong_H1'] and counts['wrong_H2'] == p['wrong_H2']
        assert ordered.hexdigest() == joined['ordered_literal_prefix_sha256']
        counts['rights'] = len(rights)
        totals.update(counts)
        piece_results.append(dict(profile=[m, n, states], counts=dict(counts),
                                  original_uncompressed_certificate_sha256=all_literal.hexdigest(),
                                  retained_ordered_prefix_sha256=ordered.hexdigest(), compressed_stream_EOF=True))
    assert executions == branch['observed_stages']
assert stage_count == whole['observed_zero_stage_exits'] == 36
assert dict(totals) == whole['totals']
assert totals['retained'] == 21141 and totals['F2zero'] == 21065 and totals['Qzero'] == 76
assert frontiers == whole['frontier_records']
assert Counter((x['source_local_index'], x['source_global_hull_index']) for x in frontiers) == {(96, 109): 38, (127, 140): 38}
assert whole['higher_homology_hints_used_as_premises'] is False and whole['higher_homology_adapter_executed'] is False
old_three_peer = B / 'eleven_three_by_two_family_independent_review_001.json'
assert ref(old_three_peer)['sha256'] == '392710d72f987bd7f84cd73061b5fe1b9bbfd7f3ccb3a1947b8f91c9d2c56478'

# Independently check the exact single-row snapshot update and its untouched
# 90 rows. Completion of the present budget does not imply global19 closure.
old_snapshot = R / 'monoid/certificates/two_object19_2_complete_snapshot.json'
new_snapshot = R / 'monoid/certificates/two_object19_3_complete_snapshot.json'
assert ref(new_snapshot)['sha256'] == '8e20197539a7c4b5975f40aa836077421076adcb0c99b920cdbbc6386cd6a756'
old, new = load(old_snapshot), load(new_snapshot)
assert len(old['profiles']) == len(new['profiles']) == 91
assert [i for i, pair in enumerate(zip(old['profiles'], new['profiles'])) if pair[0] != pair[1]] == [65]
assert old['profiles'][65]['profile'] == new['profiles'][65]['profile'] == [11, 3, 5]
expected_row = dict(old['profiles'][65])
expected_row.update(status='PROVED_COMPLETE_SOURCE_AND_FINITE_JOIN', proof='CP2:A-oriented-nineteen-eleven-three-five',
                    finite_completion_receipt=ref(R / 'monoid/certificates/eleven_three_five_complete.json'))
assert new['profiles'][65] == expected_row
assert new['complete_profiles'] == old['complete_profiles'] + [[11, 3, 5]]
assert new['pending_profiles'] == [x for x in old['pending_profiles'] if x != [11, 3, 5]]
assert new['complete_budget_count'] == 3 and new['pending_profile_count'] == len(new['pending_profiles']) == 29
initial = load(verify(new['initial_inventory']))
assert set(map(tuple, new['complete_profiles'] + new['pending_profiles'])) == set(map(tuple, initial['pending_profiles']))
assert not set(map(tuple, new['complete_profiles'])) & set(map(tuple, new['pending_profiles']))
assert new['unrestricted_proved_lower_bound'] == 19
proof = R / 'monoid/sections_oriented19_eleven_three_five.tex'
read_sources = [R / 'monoid/code/join_eleven_remaining_hulls_complete.py',
                R / 'monoid/code/finalize_eleven_three_five_nineteen.py']
result = dict(status='PASS_FULL_ELEVEN_THREE_FIVE_PROOF_76_FRONTIERS_AND_EXACT_THREE_OF32_SNAPSHOT',
              utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), program=ref(Path(__file__)),
              whole_join=ref(whole_path), whole_proof=ref(proof), full_read_sources=[ref(path) for path in read_sources],
              projective_section_peer=ref(section_peer), completed_three_by_two_peer=ref(old_three_peer),
              full_mathematical_read=True,
              proof_checks=['Proper images retain the needed integral H1/H2 and mod2 H2 isomorphism. Only these low groups and actual square pullback are used; no target H3/retract or boundedness argument enters.',
                            'All76 new actual151 frontiers remain explicitly nonzero-square mod2 records. Their independently reconstructed typed tables have the exact projective full-row sources109/140, so unconditional rational product vanishing excludes the original collages.',
                            'The equal-order quotient and its coend are actual isomorphisms. The complete accepted source-shape proof, other order-three corner gate, and previously closed3x2 family exhaust the original budget without a full order11 monoid census.',
                            'The no-new-H3-adapter statement applies to the new proper14/actual151 branches; the older3x2 family keeps its separately verified actual-isomorphism H3 certificates.'],
              all36_observed_stage_exits_zero=True, retained_records_consumed=21141,
              F2_square_zero_records=21065, unconditional_Q_projective_frontiers=76,
              independently_reconstructed_frontier_tables=76, frontier_records=frontiers,
              pieces=piece_results, totals=dict(totals), previous_snapshot=ref(old_snapshot),
              new_snapshot=ref(new_snapshot), changed_snapshot_rows=[65], unchanged_snapshot_rows=90,
              complete_budgets=3, pending_budgets=29, verified_bindings=list(bindings.values()),
              scope='Complete the single(11,3,5) budget. Proper14 and actual151 source/control/independent-scope/literal receipts are freshly rebound; all retained streams are consumed through EOF and every76 frontier table is separately rebuilt. This is not a fresh execution of the literal binary on all21141 records, which was already independently completed and remains source-bound. No global19 exclusion is claimed.')
with OUT.open('x') as stream:
    json.dump(result, stream, indent=2)
    stream.write('\n')
print(json.dumps(dict(status=result['status'], receipt=ref(OUT), retained=21141, frontiers=76, changed_rows=[65], complete=3, pending=29)))
