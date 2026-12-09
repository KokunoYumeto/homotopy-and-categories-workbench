#!/usr/bin/env python3
"""Compact final scope join and full source-review record for the root checker."""
from pathlib import Path
import collections
import datetime
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'acyclic/outputs/stable_syzygy_scope_complete.json'
assert not OUT.exists()
CACHE = {}


def info(p):
    p = Path(p)
    if str(p) not in CACHE:
        CACHE[str(p)] = {'path': str(p), 'bytes': p.stat().st_size,
                         'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
    return CACHE[str(p)]


def check(ref):
    got = info(ref['path'])
    assert got['sha256'] == ref['sha256']
    if 'bytes' in ref:
        assert got['bytes'] == ref['bytes']


root_path = ROOT / 'outputs/stable_syzygy_sources_root_review.json'
root = json.loads(root_path.read_text())
assert root['status'] == 'PASS_ROOT_INDEPENDENT_ALL_POSITIVE_STABLE_SYZYGY_WITNESSES_AND_COMPLETE_SOURCE_MAP'
assert info(root_path)['sha256'] == '42314d0ece7448809be9f17f72a9d9b9b5b33feb4891a0722a341436ca6c5ed0'
assert root['checker']['sha256'] == '6bbebdace9d557072ffe1d5cab3406ce11046e5e58ada75a451a1f3d1ac7d8ac'
for key in ['checker', 'proof_review', 'prior_scope_root_review', 'scope', 'search_summary', 'witness_stream', 'source_map']:
    check(root[key])
scope = json.loads(Path(root['scope']['path']).read_text())
summary = json.loads(Path(root['search_summary']['path']).read_text())
prior = json.loads(Path(scope['previous_scope']['path']).read_text())
proof_review = json.loads(Path(root['proof_review']['path']).read_text())
prior_review = json.loads(Path(root['prior_scope_root_review']['path']).read_text())
assert proof_review['status'] == 'PASS_ROOT_FULL_STABLE_RETURN_AND_GRAPH_LOCALIZATION_PROOFS'
assert proof_review['proof'] == summary['proof'] == scope['proof']
assert prior_review['scope'] == scope['previous_scope']
for ref in [scope['previous_scope'], scope['program'], summary['program'], summary['scope'], summary['details'], summary['proof'], proof_review['peer_review']]:
    check(ref)
assert summary['scope'] == root['scope']
assert summary['details'] == root['witness_stream']
assert scope['source_map'] == root['source_map']
positives = []
group_dimensions = {}
ordered = hashlib.sha256()
with gzip.open(root['witness_stream']['path'], 'rb') as f:
    for index, line in enumerate(f):
        ordered.update(line)
        d = json.loads(line)
        assert d['group'] == index
        assert d['dimension'] == scope['algebras'][index]['dimension']
        group_dimensions[index] = d['dimension']
        if d['status'] == 'POSITIVE_EXACT_FIRST_SYZYGY_WITNESS':
            assert d['witness'] is not None
            positives.append(index)
        else:
            assert d['status'] == 'NO_WITNESS_FOUND_NO_EXCLUSION' and d['witness'] is None
assert index + 1 == root['groups'] == summary['records'] == 9565
assert positives == summary['positive_group_indices']
assert len(positives) == root['positive_groups'] == 2219
assert ordered.hexdigest() == root['uncompressed_witness_sha256'] == summary['uncompressed_details_sha256']
positive = set(positives)
by_order = collections.defaultdict(list)
seen = set()
all_mapped = collections.defaultdict(list)
map_digest = hashlib.sha256()
with gzip.open(root['source_map']['path'], 'rb') as f:
    header = next(f)
    map_digest.update(header)
    assert header == b'order\tsource_index\talgebra_group\tcanonical_basis_original_labels\n'
    for line in f:
        map_digest.update(line)
        m, sid, gid, labels = line.decode().rstrip('\n').split('\t')
        m, sid, gid = int(m), int(sid), int(gid)
        assert (m, sid) not in seen
        seen.add((m, sid))
        assert len(labels.split(',')) == group_dimensions[gid]
        all_mapped[m].append(sid)
        if gid in positive:
            by_order[m].append(sid)
assert len(seen) == root['mapped_sources'] == 40976
assert map_digest.hexdigest() == root['uncompressed_source_map_sha256']
rows = []
for old, grouped, checked in zip(prior['orders'], scope['orders'], root['orders']):
    m = old['order']
    assert grouped['order'] == checked['order'] == m
    check(old['source'])
    assert old['source'] == grouped['source'] == checked['source']
    previous = old['r3_remaining_indices']
    removed = by_order[m]
    remaining = sorted(set(previous) - set(removed))
    assert removed == checked['positive_source_indices']
    assert remaining == checked['remaining_indices']
    assert all_mapped[m] == grouped['eligible_indices']
    assert set(grouped['untouched_indices']).issubset(remaining)
    assert len(previous) == len(removed) + len(remaining)
    rows.append({'order': m, 'source_catalog': old['source'], 'catalog_size': old['source_rows'],
                 'previous_remaining': len(previous), 'mapped_2x2_sources': len(all_mapped[m]),
                 'new_certified_sources': len(removed), 'remaining': len(remaining),
                 'untouched_non2x2': len(grouped['untouched_indices']),
                 'removed_indices_sha256': hashlib.sha256(json.dumps(removed, separators=(',', ':')).encode()).hexdigest(),
                 'remaining_indices_sha256': hashlib.sha256(json.dumps(remaining, separators=(',', ':')).encode()).hexdigest()})
assert [x['new_certified_sources'] for x in rows] == [0, 0, 1, 69, 691, 11357]
assert [x['remaining'] for x in rows] == [0, 0, 8, 69, 1504, 29975]
assert sum(x['previous_remaining'] for x in rows) == 43674
assert sum(x['new_certified_sources'] for x in rows) == 12118
assert sum(x['remaining'] for x in rows) == 31556
assert sum(x['untouched_non2x2'] for x in rows) == 2698
result = {
    'status': 'PASS_COMPLETE_POSITIVE_STABLE_SYZYGY_SOURCE_SCOPE_AND_INDEPENDENT_CHECKER_REVIEW',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'program': info(Path(__file__)), 'scope_theorem': info(ROOT / 'acyclic/notes/stable_syzygy_source_scope.tex'),
    'root_complete_witness_and_source_check': info(root_path), 'independent_checker': root['checker'],
    'mathematical_proof': summary['proof'], 'proof_review': root['proof_review'],
    'prior_scope_review': root['prior_scope_root_review'], 'grouping': root['scope'],
    'search_summary': root['search_summary'], 'witness_stream': root['witness_stream'],
    'source_map': root['source_map'], 'orders': rows,
    'algebra_groups': 9565, 'positive_groups': 2219, 'mapped_sources': 40976,
    'principal_projectives': root['counts']['principal_projectives'],
    'equation_counts': root['counts'],
    'source_checker_full_read_findings': [
        'Read the complete independent Fraction checker. Its elimination, coordinate recovery and determinant routines use exact arithmetic and do not import the FLINT search or grouping program.',
        'Every claimed character kernel has full rank q-1 and vanishing character. Every Ae witness is idempotent, its basis spans exactly the principal left ideal, and the selected generator columns are checked literally.',
        'The full block action on V^r plus the principal projectives is independently reconstructed; every scalar intertwining equation and a nonzero determinant prove the claimed module isomorphism.',
        'All algebra records, including negative records, are read to complete gzip EOF and digest. Only the explicitly positive records support source exclusions. The source map is complete and strictly ordered, every literal table and character is reconstructed, and non2x2 sources are retained.',
        'This join additionally checks the exact prior-root-scope link, recomputes every removed/complement list from the closed source map, and binds the full independent receipt and its actual checker source.'
    ],
    'applicability': {
        'N3': 'All finite nonempty left-R3 bisets with bounded rational homology; no state-count or Betti-number bound.',
        'N4_S_at_most4': 'Within the six required nonprojective order4 targets, five have the proved natural graph chains. The nilpotent sixth is separately excluded for source order<=10 and at most4states. No nilpotent-target conclusion for larger state sets is inferred.'
    },
    'scope': 'Complete additional source exclusions after the original graph/semicentral/integral-pair cuts. This receipt does not include later triangular quotient cuts, and does not assert that any remaining finite action budget has completed.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT), 'counts': [{k: r[k] for k in ['order', 'previous_remaining', 'new_certified_sources', 'remaining']} for r in rows]}, indent=2))
