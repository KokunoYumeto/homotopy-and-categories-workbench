#!/usr/bin/env python3
"""Freeze the independent scope auditor extension for complete-short forests."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OWN=ROOT/'acyclic';WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
parent=OWN/'code/audit_scope_v17_fast_v2.py';target=OWN/'code/audit_scope_v18.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(parent)=='ebcd2cc0cfc34a52e738b0ff83f91afe3bcccb9e29a5272e39c532e0eefa40b7'
source=parent.read_text();changes=[]
def replace(before,after,count=1):
 global source
 assert source.count(before)==count,(before,source.count(before),count)
 source=source.replace(before,after);changes.append({'before':before,'after':after,'occurrences':count})
replace('Join the full v17 profile scope','Join the full v18 profile scope')
replace("'scope_fast.json'","'scope.json'",2)
replace("        'tree_stalk14_pruned': 'tree_stalk14_pruned',",
        "        'tree_stalk14_pruned': 'tree_stalk14_pruned',\n        'short_forest03_pruned': 'short_forest03_pruned',\n        'short_forest14_pruned': 'short_forest14_pruned',")
replace("'v16_singleton_or_two_component_tree_stalk'","'v18_singleton_two_component_or_complete_short_forest'")
replace("('partial_long03_pruned', 'partial_long14_pruned', 'tree_stalk03_pruned', 'tree_stalk14_pruned'):",
        "('partial_long03_pruned', 'partial_long14_pruned', 'tree_stalk03_pruned', 'tree_stalk14_pruned', 'short_forest03_pruned', 'short_forest14_pruned'):")
replace("        'tree_stalk14_pruned': row['tree_stalk14_pruned'],",
        "        'tree_stalk14_pruned': row['tree_stalk14_pruned'],\n        'short_forest03_pruned': row['short_forest03_pruned'],\n        'short_forest14_pruned': row['short_forest14_pruned'],")
replace("'tree_stalk03_pruned', 'tree_stalk14_pruned', 'partial_raw_short_completions')}",
        "'tree_stalk03_pruned', 'tree_stalk14_pruned', 'short_forest03_pruned', 'short_forest14_pruned', 'partial_raw_short_completions')}")
replace("        assert 0 <= row['tree_stalk14_pruned'] <= row['partial_long14_pruned']",
        "        assert 0 <= row['tree_stalk14_pruned'] <= row['partial_long14_pruned']\n        for side in ['03', '14']:\n            assert row['short_forest'+side+'_pruned'] >= 0\n            assert row['tree_stalk'+side+'_pruned'] + row['short_forest'+side+'_pruned'] <= row['partial_long'+side+'_pruned']")
replace("        'monoid/code/check_partial_long_prunes_v16.py',\n        'monoid/code/check_partial_long_prunes_v16.cpp'])",
        "        'acyclic/code/check_partial_short_forests_v18.py',\n        'acyclic/code/check_partial_short_forests_v18_fixed.cpp'])")
marker='    # A separately reviewed C++ streaming join checks exactly the same ordered'
addition='''    checker_regression_path = args.stem.parent / 'prefix_checker_regression/verified.json'
    checker_regression = json.loads(checker_regression_path.read_text())
    assert checker_regression['status'] == 'PASS_FULL_V18_CPP_PYTHON_AND_FROZEN_V16_PREFIX_REGRESSION'
    for key in ['python_source', 'cpp_source', 'cpp_binary', 'support', 'regression_source',
                'checker_derivation', 'frozen_old_receipt', 'controls']:
        item = checker_regression[key]
        assert digest(Path(item['path'])) == item['sha256']
    assert checker_regression['python_source']['sha256'] == digest(root / 'acyclic/code/check_partial_short_forests_v18.py')
    assert checker_regression['cpp_source']['sha256'] == digest(root / 'acyclic/code/check_partial_short_forests_v18_fixed.cpp')
    assert checker_regression['support']['sha256'] == digest(root / 'monoid/code/check_universal_short_prunes.cpp')
    assert [row['label'] for row in checker_regression['comparisons']] == ['old_v16_30', 'actual_v18_30']
    for row in checker_regression['comparisons']:
        for key in ['python', 'cpp']:
            item = row[key]
            assert digest(Path(item['path'])) == item['sha256']

'''
replace(marker,addition+marker)
replace("regression_path = args.stem.parent / 'fast_prefix_regressions_v2/regression_verified.json'",
        "regression_path = Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17/fast_prefix_regressions_v2/regression_verified.json')")
replace("        'partial_prefix_checker_source': partial_checker_source,",
        "        'partial_prefix_checker_source': partial_checker_source,\n        'new_partial_checker_regression': {'path': str(checker_regression_path), 'sha256': digest(checker_regression_path)},")
replace('satisfying the singleton or exactly-two-component tree-stalk graph predicate with correct priority',
        'satisfying the singleton, exactly-two-component tree-stalk or completed-short-map forest predicate with correct six-way priority')
assert not target.exists();target.write_text(source)
out=WORK/'scope_derivation.json';assert not out.exists()
record={'status':'FROZEN_INDEPENDENT_V18_SCOPE_EXTENSION','parent':str(parent),'parent_sha256':sha(parent),
        'source':str(target),'source_sha256':sha(target),'changes':changes,'derivation_source_sha256':sha(Path(__file__)),
        'scope':'Only new forest subset counters, checker version and independently regressed checker bindings are added. Profile enumeration and all older proof predicates remain unchanged.'}
out.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:record[k]for k in ['status','source_sha256']}))
