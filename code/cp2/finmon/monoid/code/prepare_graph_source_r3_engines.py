#!/usr/bin/env python3
"""Bind the checked source-class gate and derive R3-only action engines."""
from pathlib import Path
import gzip, hashlib, json
ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
WITNESSES = BASE/'graph_source_gate_v2'
OUT = BASE/'graph_source_r3'; OUT.mkdir(exist_ok=True)
def info(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''): h.update(block)
    return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': h.hexdigest()}
def verify(ref):
    actual = info(Path(ref['path'])); assert actual['sha256'] == ref['sha256']
    if 'bytes' in ref: assert actual['bytes'] == ref['bytes']
receipt_path = WITNESSES/'source_witnesses_independently_verified.json'
receipt = json.loads(receipt_path.read_text())
assert receipt['status'] == 'PASS_ALL_LITERAL_SUFFICIENT_GRAPH_SOURCE_CERTIFICATES_AND_COMPLETE_CATALOG_MAPS'
review_paths = [ROOT/'converse/scope18/local_graph_sources_hostile_review.json',
                ROOT/'converse/scope18/local_graph_source_certificates_hostile_review.json']
for path in review_paths:
    assert str(json.loads(path.read_text())['status']).startswith('PASS')
flags = []
for row in receipt['orders']:
    for key in ['source', 'family_certificates', 'source_mapping']: verify(row[key])
    out = OUT/f'order{row["order"]}_flags.tsv'; assert not out.exists()
    omit = []; ids = []
    with gzip.open(row['source_mapping']['path'], 'rt') as source, out.open('w') as target:
        assert source.readline() == 'source_index\trows\tcolumns\tfamily_index\tgate\n'
        target.write('source_index\tomit\n')
        for line in source:
            z = line.rstrip('\n').split('\t'); sid, r, c, family = map(int, z[:4])
            flag = int(z[4] in ['projective_row_character', 'nilpotent_character_kernel'])
            if flag: assert (r, c) == (2, 2); omit.append(sid)
            ids.append(sid); target.write(f'{sid}\t{flag}\n')
    assert ids == list(range(row['source_rows'])) and len(omit) == row['eligible_sources']
    flags.append({'order': row['order'], 'source_rows': row['source_rows'],
                  'omitted_source_classes': len(omit), 'retained_source_classes': row['retained_sources'],
                  'flags': info(out), 'source': row['source'], 'witness_mapping': row['source_mapping']})

parser = '''vector<int>graph_flags(sources.size());{ifstream gf(argv[8]);ck(bool(gf),"graph-source flag file");string gl;ck(bool(getline(gf,gl))&&gl=="source_index\\tomit","graph-source flag header");for(size_t i=0;i<sources.size();++i){ck(bool(getline(gf,gl)),"complete source flag row");istringstream in(gl);int index,flag;string extra;ck(bool(in>>index>>flag)&&!(in>>extra)&&index==int(i)&&sources[i].id==index&&(flag==0||flag==1),"ordered binary source flags");if(flag)ck(sources[i].r==2&&sources[i].c==2,"graph-source minimal shape");graph_flags[i]=flag;}ck(!getline(gf,gl),"source flag suffix");}ck(N==3&&targets.size()==1&&targets[0].r==1&&targets[0].c==2&&targets[0].g==1,"only the right-zero-three graph corner");\n '''
records = []
for parent_name, child_name, producer in [
    ('triangular18_oriented_bisets.cpp', 'triangular18_graph_r3_bisets.cpp', True),
    ('triangular18_rowsign_mask_scope_check.cpp', 'triangular18_graph_r3_scope_check.cpp', False)]:
    parent = ROOT/'monoid/code'/parent_name; child = ROOT/'monoid/code'/child_name
    assert not child.exists(); source = parent.read_text(); changes = []
    def change(old, new):
        global source
        assert source.count(old) == 1, (parent_name, old)
        source = source.replace(old, new); changes.append({'old': old, 'new': new})
    change('argc==8,"usage:', 'argc==9,"usage:')
    change('TARGET.tsv PREFIX"', 'TARGET.tsv PREFIX GRAPH_FLAGS.tsv"')
    anchor = ' map<pair<int,int>,vector<Band>>bands;'
    change(anchor, ' '+parser+anchor)
    if producer:
        change(' for(auto&A:sources){for(auto&B:bands[{A.r,A.c}])',
               ' for(auto&A:sources){if(graph_flags[A.id]){++gates["projective_or_local_graph_source_classes"];continue;}for(auto&B:bands[{A.r,A.c}])')
    else:
        change(' for(auto&A:sources){\n  uint64_t first=next_right;',
               ' for(auto&A:sources){\n  if(graph_flags[A.id]){ck(rr.ended||stoi(rr.row[1])>A.id,"omitted graph source has right records");++gates["projective_or_local_graph_source_classes"];continue;}\n  uint64_t first=next_right;')
    change('positive_band_source_no_global_fixed_state', 'positive_band_source_no_fixed_state_with_checked_graph_source_partition')
    child.write_text(source)
    records.append({'parent': info(parent), 'new_source': info(child), 'replacements': changes})
result = {'status': 'PASS_EXACT_GRAPH_SOURCE_FLAGS_AND_FIVE_EDIT_R3_ENGINE_DERIVATIONS',
          'witness_receipt': info(receipt_path), 'proof': receipt['proof'],
          'hostile_reviews': [info(path) for path in review_paths], 'orders': flags,
          'source_derivations': records, 'program': info(Path(__file__)),
          'scope': 'Full source and target catalogs are still read and validated. Only complete source classes carrying checked witnesses are omitted, and only for the unique right-zero-three target. Independent scope rejects any right record at an omitted source. All original finite action laws, stabilizers, retractions, rank checks and literal output remain unchanged. No runtime completion is asserted.'}
p = OUT/'inputs_and_engine_derivations.json'; assert not p.exists(); p.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'status': result['status'], 'derivation': info(p), 'sources': [x['new_source'] for x in records]}))
