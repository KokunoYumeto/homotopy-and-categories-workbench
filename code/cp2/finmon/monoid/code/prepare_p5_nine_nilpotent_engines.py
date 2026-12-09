#!/usr/bin/env python3
"""Derive the P5/nine-state engines with the proved four-corner chain gate.

No old source is changed.  Producer and checker use different literal tests
for the single exceptional nilpotent monoid.  All previous gates retain
priority; target catalog, right normal forms and finite enumeration stay exact.
"""
from pathlib import Path
import hashlib, json
ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/nilpotent_four_corner')
OUT.mkdir(exist_ok=True)
def info(p): return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
helpers = {
 'p5_nine_bisets.cpp': '''bool nil_corner(const Mat&T){for(int u=1;u<4;++u)for(int v=1;v<4;++v)if(u!=v){int a=6-u-v;bool ok=T[a][a]==u;for(int i:{u,v}){ok=ok&&T[a][i]==i&&T[i][a]==u;for(int j:{u,v})ok=ok&&T[i][j]==j;}if(ok)return true;}return false;}\n''',
 'p5_nine_scope_check.cpp': '''bool nil_corner(const Mat&T){const array<int,16>B={0,1,2,3,1,1,2,1,2,1,2,1,3,1,2,1};array<int,4>p={0,1,2,3};do{bool ok=true;for(int i=0;i<4;++i)for(int j=0;j<4;++j)ok=ok&&T[p[i]][p[j]]==p[B[4*i+j]];if(ok)return true;}while(next_permutation(p.begin()+1,p.end()));return false;}\n'''
}
records = []
for filename, helper in helpers.items():
    parent = ROOT / 'monoid/code' / filename
    child = parent.with_name(filename.replace('p5_nine_', 'p5_nine_nilpotent_'))
    assert not child.exists()
    source = parent.read_text(); replacements = []
    def replace(old, new):
        nonlocal_dummy = None
        global source
        assert source.count(old) == 1, (filename, old)
        source = source.replace(old, new); replacements.append({'old': old, 'new': new})
    replace('struct Target{int index,r,c,g;Mat T;};\n',
            'struct Target{int index,r,c,g;Mat T;};\n'+helper)
    replace('gate="row_independent_core";if(!gate.empty())',
            'gate="row_independent_core";else if(!nil_corner(t.T))gate="four_corner_graph_chains";if(!gate.empty())')
    if filename.endswith('bisets.cpp'):
        old = 'need(all_targets==vector<int>({0,0,0,7,35,228,2237,31559})[N],"complete catalog count");'
        new = old+'need(count_if(targets.begin(),targets.end(),[](const Target&t){return nil_corner(t.T);})==1,"unique exceptional nilpotent corner");'
    else:
        old = 'ck(ni==vector<int>({0,0,0,7,35,228,2237,31559})[N],"catalog count");'
        new = old+'ck(count_if(targets.begin(),targets.end(),[](const Target&t){return nil_corner(t.T);})==1,"unique exceptional nilpotent corner");'
    replace(old, new)
    child.write_text(source)
    records.append({'parent': info(parent), 'new_source': info(child), 'replacements': replacements})
proofs = [ROOT/'converse/scope18/four_corner_graph_chains.tex',
          ROOT/'monoid/certificates/four_corner_graph_chains_hostile_review.json',
          ROOT/'outputs/post14_graph_and_mask_root_review.json']
assert info(proofs[0])['sha256'] == '67c01d006cdc0faab30ac08fd9667d732ea2d79427ede9b155368f6e05bf091a'
receipt = {'status': 'PASS_EXACT_THREE_EDIT_FOUR_CORNER_GATE_DERIVATIONS',
           'source_derivations': records, 'proofs_and_reviews': [info(p) for p in proofs],
           'program': info(Path(__file__)),
           'scope': 'All six nonprojective corners are still in the complete35-monoid input. Previous gates retain priority; the new proved gate omits five remaining target types, leaving the unique nilpotent corner. No runtime or whole-profile closure is claimed here.'}
path = OUT/'engine_derivation.json'; assert not path.exists()
path.write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({'status': receipt['status'], 'derivation': info(path),
                  'new_sources': [x['new_source'] for x in records]}))
