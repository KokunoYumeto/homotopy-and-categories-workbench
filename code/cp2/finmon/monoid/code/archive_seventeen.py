#!/usr/bin/env python3
"""Publish immutable receipt snapshots for complete fresh two-object17 pieces.

No prefix or unfinished checker contributes an exclusion. The full claim is
enabled only by all twenty-one residual positive-source rows, including
their opposite-P5 and both nontrivial-group dependencies. Raw finished
streams stay at their same /tmp paths behind deliverable symlinks.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess

ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent
parser=argparse.ArgumentParser();parser.add_argument('--require-all',action='store_true');args=parser.parse_args()
subprocess.run(['python',str(ROOT/'code/two_object17_inventory.py')],check=True,capture_output=True,text=True)
inventory=json.loads((ROOT/'certificates/two_object17_inventory.json').read_text())
DEST=ROOT/'certificates/seventeen_receipts';DEST.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def snapshot(prefix,suffix):
 p=Path(str(prefix)+'.'+suffix);q=DEST/(prefix.name+'.'+suffix)
 if not q.exists():q.write_bytes(p.read_bytes())
 return q,read(q)

pieces=[];aggregate={};seen=set();files=[];unfinished=[]
for row in inventory['residual_scope_rows']:
 for piece in row.get('finite_pieces',[]):
  prefix=Path(piece['prefix'])
  if str(prefix) in seen:continue
  seen.add(str(prefix))
  if not piece['complete']:
   unfinished.append({'prefix':str(prefix),'profile':row['positive_source_profile'],'producer_complete':piece['producer_complete'],'scope_pass':piece['scope_pass'],'literal_pass':piece['literal_pass'],'exact_linkage_pass':piece['exact_linkage_pass']});continue
  paths=[];receipt=[]
  for suffix in ['out','scope_verified.json','literal_verified.json','stream_join_verified.json']:
   p,a=snapshot(prefix,suffix);paths.append(p);receipt.append(a)
  a,b,c,d=receipt
  assert a['status']=='COMPLETE' and b['status']==c['status']==d['status']=='PASS'
  assert a['profile']==b['profile']==d['profile']
  general='biset_state_orbits' in a
  if general:
   for key in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:
    assert a[key]==b[key],(prefix,key)
   if 'proper_biset_retracts' in a:assert a['proper_biset_retracts']==b['proper_biset_retracts']
   orbit=a['biset_state_orbits'];raw=a['raw_left_actions']
  else:
   for key in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:
    assert a[key]==b[key],(prefix,key)
   assert a['square_zero']==b['retained_zero_square'] and a['positive_H3']==b['retained_positive_H3']
   orbit=a['state_orbits'];raw=a['raw_actions']
  assert a['retained']==c['records']==d['retained_literal_categories_matched']
  assert orbit==d['action_orbits_read']
  assert a['unexcluded']==c['unexcluded_records']==0
  assert a['square_zero']==c['square_zero'] and a['positive_H3']==c['positive_H3']
  assert a['retained']==a['square_zero']+a['positive_H3']
  assert orbit==a['wrong_H1']+a['wrong_H2']+a['retained']+a.get('proper_biset_retracts',0)
  values={'raw_left_action_assignments':raw,'biset_state_orbits':orbit,'proper_biset_retracts':a.get('proper_biset_retracts',0)}
  values.update({k:a[k] for k in ['retained','square_zero','positive_H3','wrong_H1','wrong_H2']})
  values.update({k:c[k] for k in ['associativity_equations','cocycle_equations','primitive_equations']})
  for k,v in values.items():aggregate[k]=aggregate.get(k,0)+v
  piece_files=[]
  for suffix in (['right_actions.tsv.gz','left_actions.tsv.gz'] if general else ['actions.tsv.gz'])+['certificates.tsv.gz']:
   p=Path(str(prefix)+'.'+suffix)
   if 'positive_nine' in str(prefix):folder='positive_nine'
   elif 'p5_seventeen' in str(prefix):folder='p5_seventeen'
   else:folder='triangular17_runs'
   q=ROOT/'certificates'/folder/p.name;q.parent.mkdir(exist_ok=True)
   if not q.exists() and not q.is_symlink():q.symlink_to(p.resolve())
   assert digest(q)==digest(p)
   info={'path':str(q.relative_to(BASE)),'bytes':p.stat().st_size,'sha256':digest(q)};files.append(info);piece_files.append(info)
  for p in paths:files.append({'path':str(p.relative_to(BASE)),'bytes':p.stat().st_size,'sha256':digest(p)})
  pieces.append({'runtime_prefix':str(prefix),'profile':a['profile'],'producer':a,'independent_scope':b,'independent_literal':c,'independent_exact_linkage':d,'immutable_receipt_files':[str(p.relative_to(BASE)) for p in paths],'literal_streams':piece_files})

complete=inventory['completed_residual_positive_source_scopes']==21 and not unfinished
if args.require_all:assert complete,'Every residual positive-source row and every finite dependency must be complete'
source_names=['triangular17_bisets.cpp','triangular17_scope_check.cpp','triangular17_large_end_bisets.cpp','triangular17_retract_scope_check.cpp','triangular17_full_retract_bisets.cpp','triangular17_nine_full_retract_bisets.cpp','triangular17_full_retract_scope_check.cpp','p5_seventeen_targets.cpp','p5_seventeen_scope_check.cpp','p5_eight_corner.cpp','p5_eight_corner_check.cpp','rees_c2_bisets.cpp','rees_c2_biset_check.cpp','join_biset_streams.py','join_retract_biset_streams.py','join_rees_c2_streams.py','join_biset_streaming.py','write_completed_two_object17_section.py','check_literal_bisets_stack.cpp','check_literal_bisets_word.cpp','check_word_primitive_equivalence.py','two_object17_inventory.py','archive_seventeen.py']
deps={}
for label,rel in [('ordinary_targets','outputs/monoid_census/manifest.json'),('positive_corners_through8','outputs/positive_corners/complete.json'),('positive_corners_through8_check','outputs/positive_corners/independent_check.json'),('literal_checker_original','code/check_p5_bisets_all_sizes.cpp'),('cup_producer','code/linear17_cup_producer.hpp'),('normal_form_inputs','monoid/certificates/triangular_inputs/input_manifest.json'),('positive_corners_nine','monoid/certificates/positive_nine/manifest.json'),('additional_seven_state_normal_forms','monoid/certificates/triangular17_inputs/input_manifest.json'),('allocation_free_literal_comparison','monoid/certificates/literal_stack_checker_comparison.json'),('streaming_linker_comparison','monoid/certificates/streaming_join_comparison.json'),('word_literal_stream_comparison','monoid/certificates/literal_word_checker_comparison.json'),('word_equation_mismatch_comparison','monoid/certificates/word_primitive_equivalence.json')]:
 p=BASE/rel
 if p.exists():deps[label]={'path':rel,'sha256':digest(p)}
for n in [3,4,5,6,7]:
 p=BASE/f'outputs/monoid_census/monoids_{n}_ordinary.tsv';deps[f'ordinary_target_{n}']={'path':str(p.relative_to(BASE)),'sha256':digest(p)}
manifest={'status':'PASS_COMPLETE_TWO_OBJECT_SEVENTEEN_SCOPE' if complete else 'PARTIAL_PUBLICATION_ONLY_COMPLETED_PIECES','arithmetic_total':66,'residual_positive_source_rows':21,'completed_residual_positive_source_rows':inventory['completed_residual_positive_source_scopes'],'fresh_finite_positive_source_rows':17,'complete_unique_new_finite_pieces':len(pieces),'complete_pieces':pieces,'aggregate_completed_pieces':aggregate,'unfinished_pieces':unfinished,'scope_rows':inventory['residual_scope_rows'],'files':files,'source_codes':{name:digest(ROOT/'code'/name) for name in source_names},'external_dependencies':deps,'scope_obligations':['CP2:A-two-object-seventeen-scope','CP2:A-act-cones-through-seventeen','CP2:A-three-cross-reduction','CP2:A-high-two-cross','CP2:A-baseline-right-zero-three-six','CP2:A-right-zero-four-states','CP2:A-five-five-seven','CP2:A-P5-eight-corner-scope','CP2:A-C2-Rees-nine-bisets','CP2:A-seventeen-central-actor-retract'],'snapshot_note':'Independent receipt snapshots in seventeen_receipts are immutable after their first complete PASS. Later redundant checkers may update runtime timing fields; those do not replace these proof receipts. All finished raw stream hashes are checked.'}
(ROOT/'certificates/two_object17_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({k:manifest[k] for k in ['status','completed_residual_positive_source_rows','complete_unique_new_finite_pieces','aggregate_completed_pieces']},indent=2))
