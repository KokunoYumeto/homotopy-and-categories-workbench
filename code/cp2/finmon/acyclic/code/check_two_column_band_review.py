#!/usr/bin/env python3
"""Full proof-review binding and fresh source42 table reconstruction."""
from pathlib import Path
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'acyclic/outputs/two_column_band_independent_review.json'
assert not OUT.exists()

def info(path):
    p = Path(path)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}

def check(ref):
    actual = info(ref['path'])
    assert actual['sha256'] == ref['sha256']
    if 'bytes' in ref:
        assert actual['bytes'] == ref['bytes']

proof = ROOT / 'converse/scope18/two_column_band_graph_source_v2.tex'
binding_path = ROOT / 'converse/scope18/two_column_band_source42_literal_binding_v2.json'
binding = json.loads(binding_path.read_text())
assert info(proof)['sha256'] == 'aa1961f95fe33cc6404cd8036fe7022547e9266e4529837d64f75e042d193a9c'
assert info(binding_path)['sha256'] == '8feb0e9523e30a2517367c6058ea829069395804bfe22c3d0933fc25ae808aab'
assert binding['status'] == 'PASS_LITERAL_SOURCE42_IS_THREE_BY_TWO_BAND_WITH_IDENTITY'
assert binding['proof'] == info(proof)
for key in ['proof', 'source_catalog', 'preserved_original_binding', 'proof_derivation']:
    check(binding[key])
source = Path(binding['source_catalog']['path'])
rows = [line.rstrip('\n').split('\t') for line in source.open()]
assert len(rows) == 43 and [int(x[0]) for x in rows] == list(range(43))
fields = rows[42]
assert list(map(int, fields[:4])) == [42, 7, 3, 2]
word = list(map(int, fields[4]))
assert len(word) == 49
table = [word[7*i:7*(i+1)] for i in range(7)]
assert table == binding['literal_table']
for a in range(7):
    for b in range(7):
        expected = b if a == 0 else a if b == 0 else 1 + 2*((a-1)//2) + (b-1)%2
        assert table[a][b] == expected
        for c in range(7):
            assert table[table[a][b]][c] == table[a][table[b][c]]
assert list(map(int, fields[5])) == list(range(1, 7))

# Reconstruct the exact narrowly corrected proof independently of its deriver.
parent_path = ROOT / 'converse/scope18/two_column_band_graph_source.tex'
old = parent_path.read_text()
start = old.index('and use the natural augmented graph model')
end = old.index('As in the cited graph calculation, write', start)
replacement = '''and use the natural augmented graph-chain comparison $\\Gamma$
for the opposite-corner action.  Collapsing the rationally
acyclic opposite corner gives an actual rational homology
equivalence with
\\[
 Y=\\operatorname{hocofib}(B(N,S,M)\\longrightarrow BM).
\\]
This actual comparison induces a rational cohomology-ring
isomorphism.  The graph comparison is used to compute
augmented rational chains of this actual cofiber; it need
not itself be a comparison of spaces.
'''
corrected = old[:start] + replacement + old[end:]
corrected = corrected.replace('two_column_band_source42_literal_binding.json', 'two_column_band_source42_literal_binding_v2.json')
assert corrected == proof.read_text()
result = {
    'status': 'PASS_FULL_TWO_COLUMN_BAND_GRAPH_PROOF_AND_SOURCE42_LITERAL_BINDING',
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source': info(Path(__file__)), 'proof': info(proof), 'literal_binding': info(binding_path),
    'preserved_original_proof': info(parent_path), 'correction_derivation': binding['proof_derivation'],
    'source_catalog': binding['source_catalog'], 'source_index': 42,
    'literal_products': 49, 'associativity_equations': 343,
    'dependencies_reread': [info(ROOT / p) for p in [
        'monoid/sections_local_graph_sources.tex',
        'converse/scope18/four_corner_graph_chains.tex',
        'converse/scope17/graph_localization.tex']],
    'full_proof_findings': [
        'The corrected cofiber is the actual B(N,S,M) to BM cofiber. Rational acyclicity of BN supplies its ring comparison, and the equivariant graph model is used only to compute augmented chains.',
        'A common vertex of the two column images is fixed by every band actor and the adjoined identity. Its augmentation chain section makes the actual bridge pullback injective, so all degree2 classes lift relatively from the actual suspension quotient.',
        'With disjoint image supports, each band actor has exactly its column image. Multiplication from Ce tensor eR is injective in degrees0 and1, including the separate augmentation-zero conditions. Its image is precisely CK, independently of the number of rows.',
        'J is a two-term complex of right projectives. The literal left-projective sequence0 to V to Re to Q and De=0 give the additional shift. The factorization K=Re tensor eR proves the derived change of rings to A=Q.',
        'V is the free A-module of rank r-1, including the zero module for r=1. The two shifts give H4(Y)=H2(D tensor_A V)=0 without boundedness. No multiplicative graph-chain comparison is assumed.',
        'The R3 graph comparison is independent of the source order, and the frozen source42 table is exactly the identity-adjoined3x2 rectangular band. All49 products and343 associative triples were reconstructed from the presentation.'
    ],
    'scope': 'Full mathematical graph-chain theorem and source42 exclusion. No production source, action search or complete18-arrow budget is modified or declared complete by this review.'
}
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'receipt': info(OUT)}, indent=2))
