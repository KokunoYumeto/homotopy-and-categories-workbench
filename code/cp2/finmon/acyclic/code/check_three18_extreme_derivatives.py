#!/usr/bin/env python3
"""Independent exact source/hash audit of the two exact18 extreme derivatives."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'converse/scope18'
WORK = Path('/workspace/library-files/FINMON_CP2_work')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def bind(p):
    return {'path': str(p), 'sha256': sha(p), 'bytes': p.stat().st_size}

reports=[]
for kind in ['linear','star']:
    manifest_path=HERE/f'{kind}18_v2_derivation.json'
    m=json.loads(manifest_path.read_text())
    parent=HERE/f'{kind}18_bisets.cpp'
    new=HERE/f'{kind}18_v2_bisets.cpp'
    assert sha(parent)==m['parent_source_sha256']
    assert sha(new)==m['producer_source_sha256']
    text=parent.read_text()
    assert len(m['changes'])==6
    for ch in m['changes']:
        assert text.count(ch['before'])==1
        text=text.replace(ch['before'],ch['after'])
    assert text.encode()==new.read_bytes()
    condition='(nongroup[0]&&left[0])||(nongroup[2]&&right[2])'
    if kind=='star':
        condition='(nongroup[0]&&left[0])||(nongroup[1]&&right[1])||(nongroup[2]&&right[2])'
    exact=f'if(n==18&&({condition})){{proved_corner_choices++;return;}}'
    assert text.count(exact)==1
    assert text.count('if(n==18&&')==1
    assert m['proof_sha256']==sha(HERE/'extreme_corner_reduction.tex')
    assert m['global17_proof_sha256']==sha(ROOT/'sections/global_seventeen.tex')
    assert m['global17_dependency_record_sha256']==sha(ROOT/'outputs/global17_dependency_record.json')
    assert m['derivation_source_sha256']==sha(HERE/'derive_three18_extreme_v2.py')
    binary=Path(m['binaries']['producer']['path'])
    assert sha(binary)==m['binaries']['producer']['sha256']
    receipt_path=WORK/f'{kind}18/v2/v2_regressions_verified.json'
    r=json.loads(receipt_path.read_text())
    assert r['status']=='PASS_EXACT17_AND_INDEPENDENT_FILTERED18_THREE_OBJECT_V2'
    assert r['producer_source_sha256']==sha(new)
    assert r['producer_binary_sha256']==sha(binary)
    assert r['derivation_sha256']==sha(manifest_path)
    assert r['regression_source_sha256']==sha(HERE/'check_three18_v2_regressions.py')
    assert r['proof_sha256']==m['proof_sha256']
    assert r['global17_sha256']==m['global17_proof_sha256']
    ledger=HERE/('linear18_residual_profiles_v3.tsv' if kind=='linear' else 'star18_residual_profiles_v2.tsv')
    assert r['scope18_ledger_sha256']==sha(ledger)
    assert [p['arrows'] for p in r['profiles']]==[17,18,18]
    assert r['profiles'][0]['all_footer_fields_identical']
    assert r['profiles'][0]['ordered_stream_identical']
    for p in r['profiles'][1:]:
        assert p['exact_independently_filtered_ordered_stream']
        assert p['old_records']==p['proved_removed_records']+p['retained_records']
        assert p['checker']['status']=='PASS'
        assert p['checker']['records']==p['retained_records']
        assert p['checker']['unexcluded_records']==0
    reports.append({'kind':kind,'parent':bind(parent),'producer':bind(new),
                    'binary':bind(binary),'derivation':bind(manifest_path),
                    'regression':bind(receipt_path),'ledger':bind(ledger),
                    'literal_new_predicate':exact,'controls':r['profiles']})

result={'status':'PASS_FULL_SOURCE_AND_SIDE_AUDIT_THREE_OBJECT18_EXTREME_V2',
        'utc':datetime.now(timezone.utc).isoformat(),
        'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
        'audit_source':bind(Path(__file__)),
        'regression_source':bind(HERE/'check_three18_v2_regressions.py'),
        'scope_note':bind(HERE/'three18_v2_engine_scope.md'),
        'proof':bind(HERE/'extreme_corner_reduction.tex'),
        'prior_full_proof_review':bind(ROOT/'acyclic/outputs/extreme_and_pendant_independent_review.json'),
        'engines':reports,
        'findings':[
          'The source changes are exactly the recorded six replacements. Group testing uses the already checked identity 0 and literal two-sided inverses. No composition, action, normalization, or capacity logic changes.',
          'left means Me=eMe at a minimal idempotent and is used only at source 0. right means eM=eMe and is used at sink 2 in the line and sinks 1,2 in the star. The nongroup flag makes the actual arrow decrease strict; n==18 invokes only the completed17 bound.',
          'At17 the added cut is disabled; actual complete17 ordered streams and every footer field agree. At18 the independent filter tries every literal idempotent and actual group corner, rather than importing the producer minimal-ideal helper. Both independently filtered control streams per engine agree byte for byte, and all retained literals passed the unchanged independent checker.',
          'Corner-impact scouts are not production engines or exclusion certificates. This audit does not promote any unfinished production run.'
        ]}
target=ROOT/'acyclic/outputs/three18_extreme_v2_independent_audit.json'
assert not target.exists()
target.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':str(target),'sha256':sha(target)}))
