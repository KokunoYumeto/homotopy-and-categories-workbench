#!/usr/bin/env python3
"""Exact runner derivative; immutable attempts and all literal checks unchanged."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
def ref(p):p=Path(p);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def main():
 parent=BASE/'code/run_multiobject19_bisets.py';assert ref(parent)['sha256']=='4b02bc5b2f2a5f244921d4209716513ff36c46912f7df0e7609017e0d6b2a5de'
 old=parent.read_text();text=old;edits=[]
 def once(a,b):
  nonlocal text
  assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b,1);edits.append({'before':a,'after':b})
 once('Immutable four/five-object nineteen-arrow census; no partial is a completion.','Immutable four-object nineteen-arrow V2 census; no partial is a completion.')
 once("ENGINE=BASE/'scope19/engine_v1'\nDERIVE=ENGINE/'engine_derivation_and_capacity.json'\nBUILD=ENGINE/'builds_001/builds_verified.json'\nCONTROL=ENGINE/'closed18_controls_001/controls_verified.json'",
      "ENGINE=BASE/'scope19/engine_v2'\nPARENT_ENGINE=BASE/'scope19/engine_v1'\nDERIVE=ENGINE/'derivation_verified.json'\nBUILD=ENGINE/'builds_001/builds_verified.json'\nCONTROL=ENGINE/'controls_001/controls_verified.json'")
 once("and c['distributions']==1 and c['proved_corner_choices']==0","and c['distributions']==1 and c['proved_corner_choices']>=0")
 start=old.index(" deriv=json.loads(DERIVE.read_text());")
 end=old.index(" graph_path=",start)
 replacement=""" deriv=json.loads(DERIVE.read_text());assert deriv['status']=='PASS_EXACT_MULTI19_EXTREME_CORNER_V2_DUAL_DERIVATION';verify_tree(deriv)
 assert next(p for p in deriv['unchanged_profiles_and_capacities']if p['objects']==k)['ledger']==ref(ledger)
 for parent,key in [('parent18','from18_edits'),('parent19','from19_edits')]:
  text=Path(deriv[parent]['path']).read_text()
  for edit in deriv[key]:assert text.count(edit['before'])==1;text=text.replace(edit['before'],edit['after'],1)
  assert text==Path(deriv['target']['path']).read_text()
 parent_derivation=json.loads(verify(deriv['nineteen_v1_derivation']).read_text());verify_tree(parent_derivation)
 assert parent_derivation['status']=='PASS_EXACT_MULTI19_GUARD_DERIVATION_AND_ALL_PROFILE_CAPACITIES'
 build=json.loads(BUILD.read_text());assert build['status']=='PASS_TWO_REPRODUCIBLE_MULTI19_EXTREME_V2_BUILDS'and build['derivation']==ref(DERIVE);verify_tree(build)
 assert len(build['builds'])==2 and all(b['returncode']==0 for b in build['builds'])
 assert build['builds'][0]['binary']['sha256']==build['builds'][1]['binary']['sha256']
 parent_build_path=PARENT_ENGINE/'builds_001/builds_verified.json';parent_build=json.loads(parent_build_path.read_text());verify_tree(parent_build)
 assert parent_build['status']=='PASS_SIX_ZERO_EXIT_REPRODUCIBLE_MULTI19_BUILDS'and parent_build['derivation']==deriv['nineteen_v1_derivation']
 assert len(parent_build['builds'])==6 and all(b['returncode']==0 for b in parent_build['builds'])
 for name in ('multiobject19_bisets','check_four19','check_five19'):
  pair=[b for b in parent_build['builds']if b['name']==name];assert len(pair)==2 and pair[0]['binary']['sha256']==pair[1]['binary']['sha256']
 control=json.loads(CONTROL.read_text());assert control['status']=='PASS_MULTI19_EXTREME_V2_EXACT18_AND_LITERAL_FILTERED19_CONTROLS'and control['builds']==ref(BUILD)and control['derivation']==ref(DERIVE);verify_tree(control)
 assert control['unchanged_checker_builds']==ref(parent_build_path)
 assert [(c['arrows'],c['index'])for c in control['cases']]==[(18,179),(18,196),(19,3651),(19,3534)]
 assert all(c['ordered_stream_equal_to_expected']and c['producer_execution']['returncode']==c['checker_execution']['returncode']==0 and c['generator']['proved_corner_choices']>0 and c['generator']['surviving']==c['checker']['unexcluded_records']==0 for c in control['cases'])
 assert all(c['all_old_counts_identical']for c in control['cases']if c['arrows']==18)
 assert [(c['old_records'],c['removed'],c['retained'])for c in control['cases']if c['arrows']==19]==[(726,638,88),(444,194,250)]
"""
 once(old[start:end],replacement)
 once("producer=Path(next(b['binary']['path']for b in build['builds']if b['name']=='multiobject19_bisets'and b['trial']==1))",
      "producer=Path(build['builds'][0]['binary']['path'])")
 once("checker=Path(next(b['binary']['path']for b in build['builds']if b['name']==f'check_{word}19'and b['trial']==1))",
      "checker=Path(next(b['binary']['path']for b in parent_build['builds']if b['name']==f'check_{word}19'and b['trial']==1))")
 once("'engine_sources':[d['target']for d in deriv['derivatives']]+[deriv['unchanged_support']]",
      "'engine_sources':[deriv['target'],deriv['unchanged_support'],deriv['unchanged_cup_header'],*deriv['unchanged_checkers']],'parent_engine_derivation':deriv['nineteen_v1_derivation'],'parent_builds':ref(parent_build_path),'extreme_corner_proof':ref(BASE/'notes/nineteen_extreme_corner_engine.tex'),'engine_derivation_source':deriv['source'],'build_source':build['source'],'control_source':control['source']")
 once("'FROZEN_MULTI19_ACYCLIC_RUN_SCOPE'","'FROZEN_MULTI19_EXTREME_V2_ACYCLIC_RUN_SCOPE'")
 once("choices=[4,5],required=True","choices=[4],required=True")
 target=BASE/'code/run_multiobject19_extreme_v2.py';assert not target.exists();target.write_text(text)
 reverse=text
 for e in reversed(edits):assert reverse.count(e['after'])==1;reverse=reverse.replace(e['after'],e['before'],1)
 assert reverse==old
 logical=ROOT/'acyclic/code'/target.name;assert not logical.exists();logical.symlink_to(target)
 result={'status':'PASS_EXACT_MULTI19_EXTREME_V2_RUNNER_DERIVATION','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'parent':ref(parent),'target':ref(target),'edits':edits,'inverse_reconstruction':True,'scope':'Only fresh V2 paths/bindings, acceptance of proved corner counts and the four-object-only entry point change. All attempt, child-exit, stream, literal histogram, checker, interruption, failure, and completion code is unchanged. No original run is stopped or altered.'}
 p=BASE/'scope19/engine_v2/runner_derivation_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
 logical=ROOT/'acyclic/outputs/multiobject19_v2_runner_derivation_verified.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'source':ref(target),'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
