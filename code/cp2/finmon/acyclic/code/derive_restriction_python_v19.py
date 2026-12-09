#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
parent=OWN/'code/check_partial_short_forests_v18.py';fragment=OWN/'code/restriction_checker_python_fragment.py'
target=OWN/'code/check_partial_restrictions_v19.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(parent)=='7d2159ab7be9b38b1f290b5c9a4d17ac772c72eb7975c5a119ce57951e1df371'
source=parent.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before));source=source.replace(before,after);changes.append({'before':before,'after':after})
replace('Independent BFS check of v18 singleton/tree/completed-short-forest prefixes.',
        'Independent BFS/literal-boundary check of v19 short restriction prefixes.')
replace('def check_record(record,expected_arrows=None):',fragment.read_text()+'\n\ndef check_record(record,expected_arrows=None):')
replace('    tree=False;forest=None;side=None','    tree=False;forest=None;restriction=None;restriction_side=None;side=None')
replace("    require(side is not None and record['connected_graph']==side,\n            'singleton03/singleton14/tree03/tree14/forest03/forest14 priority')",'''    if side is None and -1 not in p:
        candidate=restriction_data(A,B,C,U,V,p,q,True)
        if candidate['eligible']:side='03';restriction=candidate;restriction_side='012'
    if side is None and -1 not in r:
        candidate=restriction_data(B,C,D,V,W,q,r,False)
        if candidate['eligible']:side='14';restriction=candidate;restriction_side='234'
    require(side is not None and record['connected_graph']==side,
            'singleton/tree/forest/restriction full priority')''')
replace("    missing=[p.count(-1),q.count(-1),r.count(-1)]",'''    restriction_fields=['short_restriction_gate','restriction_side','chain_dimensions','known_triples','cycle_basis_and_fillings']
    restriction_checks=None
    if restriction is not None:
        restriction_checks=verify_restriction_certificate(record,restriction,restriction_side)
    else:require(not any(key in record for key in restriction_fields),'no restriction fields on an older winner')
    missing=[p.count(-1),q.count(-1),r.count(-1)]''')
replace('    return actual', '''    if restriction is not None:
        actual['short_restriction_gate']=True;actual['restriction_side']=restriction_side
        actual['chain_dimensions']=restriction['dimensions'];actual['known_triples']=restriction['known']
        actual['restriction_certificate_checks']=restriction_checks
    return actual''')
replace('graphs=Counter();trees=Counter();forests=Counter();inputs=[]','graphs=Counter();trees=Counter();forests=Counter();restrictions=Counter();inputs=[]')
replace("'short_forest03_pruned','short_forest14_pruned']","'short_forest03_pruned','short_forest14_pruned','short_restriction03_pruned','short_restriction14_pruned']")
replace("                if actual.get('short_forest_gate'):forests[side]+=1;row['short_forest'+side+'_pruned']+=1",
        "                if actual.get('short_forest_gate'):forests[side]+=1;row['short_forest'+side+'_pruned']+=1\n                if actual.get('short_restriction_gate'):restrictions[side]+=1;row['short_restriction'+side+'_pruned']+=1")
replace("            'short_forest03_pruned':forests['03'],'short_forest14_pruned':forests['14'],",
        "            'short_forest03_pruned':forests['03'],'short_forest14_pruned':forests['14'],\n            'short_restriction03_pruned':restrictions['03'],'short_restriction14_pruned':restrictions['14'],")
replace("'v18_singleton_two_component_or_complete_short_forest'","'v19_singleton_tree_forest_or_short_cycle_filling'")
replace('among singleton, two-component tree and completed-short-map forest gates',
        'among singleton, two-component tree, completed-short-map forest and explicit short-cycle filling gates')
assert not target.exists();target.write_text(source)
r={'status':'FROZEN_LITERAL_ROW_KERNEL_PYTHON_V19_CHECKER','parent':str(parent),'parent_sha256':sha(parent),'source':str(target),'source_sha256':sha(target),'fragment_source_sha256':sha(fragment),'derivation_source_sha256':sha(Path(__file__)),'changes':changes}
p=WORK/'python_checker_derivation.json';assert not p.exists();p.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'status':r['status'],'source_sha256':sha(target)}))
