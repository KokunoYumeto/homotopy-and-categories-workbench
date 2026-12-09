#!/usr/bin/env python3
"""Timestamped closed-profile snapshot only; no whole-scope completion claim."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import hashlib,json
R=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');W=Path('/workspace/library-files/FINMON_CP2_work')
def read(p):return json.loads(Path(p).read_text())
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return dict(path=str(p),bytes=p.stat().st_size,sha256=h.hexdigest())
seen={}
def bind(x):
 if isinstance(x,dict):
  if'path'in x and'sha256'in x:
   p=Path(x['path']);k=str(p)
   if k not in seen:seen[k]=ref(p)
   assert seen[k]['sha256']==x['sha256'],k
   if'bytes'in x:assert seen[k]['bytes']==x['bytes'],k
  for y in x.values():bind(y)
 elif isinstance(x,list):
  for y in x:bind(y)
capture_path=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/checkpoint27_closed_profile_inventory_001.json');capture=read(capture_path)
assert ref(capture_path)=={'path': '/workspace/library-files/FINMON_CP2_work/acyclic_reviews/checkpoint27_closed_profile_inventory_001.json', 'bytes': 293060, 'sha256': '2e604eedb4d0913565cb309fa0325860768055944994f9e58de812981fe701ff'}
assert capture['status']=='CAPTURED_COMPLETE_RECEIPT_PATHS_PENDING_VALIDATION'
assert [x['kind'] for x in capture['sources']]==['four','linear','star']
result=[]
schedule=read(R/'acyclic/outputs/four19_v2_selected_schedule.json')
for captured in capture['sources']:
 kind=captured['kind'];folder=Path(captured['folder'])
 mp=folder/'run_manifest.json';mref=ref(mp);manifest=read(mp)
 ledger=Path(schedule['ledger']['path'])if kind=='four'else Path(manifest['bindings']['ledger']['path'])
 rows=[list(map(int,l.split()))for l in ledger.read_text().splitlines()]
 allowed=set(schedule['selected_indices'])if kind=='four'else set(range(len(rows)))
 files=[Path(p) for p in captured['captured_complete_receipt_paths']];assert len(files)==len(set(files))==captured['path_count']
 assert files==sorted(files) and all(p.parent==folder and p.name.startswith('profile_') and p.name.endswith('.complete.json') for p in files)
 records=[];counts=Counter();indices=[]
 for p in files:
  x=read(p);bind(x);i=x['index'];assert i in allowed and i not in indices;indices.append(i)
  assert x['status']=='CHECKED_COMPLETE'and x['manifest_sha256']==mref['sha256']
  assert x['profile'if kind=='four'else'profile_matrix']==rows[i]
  marker=read(x['producer_marker']['path']);bind(marker)
  assert marker['status']=='PRODUCER_CLOSED_EXIT_ZERO'and marker['generator']==x['generator']
  assert marker['manifest_sha256']==mref['sha256']
  pe=marker['exit'if kind=='four'else'generator_exit'];assert read(pe['path'])['returncode']==0
  assert read(x['checker_exit']['path'])['returncode']==0 and read(x['checker_stdout']['path'])==x['checker']
  a=x['generator'];b=x['checker'];assert b['status']=='PASS'and b['unexcluded_records']==a['surviving']==0
  assert b['records']==a['hom_orbit_candidates_written']==b['square_zero']+b['positive_H3']
  assert b['square_zero']==a['square_zero']and b['positive_H3']==a['third_positive']
  if kind=='four':assert x['certificate']==marker['certificate']and x['stream_info']==marker['stream_info']
  else:
   assert ref(x['certificate_file'])['sha256']==x['certificate_gzip_sha256']==marker['certificate_gzip_sha256']
   assert x['records']==b['records']==marker['stream_info']['records']
  records.append(ref(p));counts.update(literal_records=b['records'],square_zero=b['square_zero'],positive_H3=b['positive_H3'],weighted_tables=a['corner_representative_tables'],normalized_tables=a['normalized_associative_tables'])
 result.append(dict(scope=kind,manifest=mref,required_selected_profiles=len(allowed),closed_profiles=len(files),missing_selected_profiles=len(allowed-set(indices)),closed_local_indices=indices,closed_receipts=records,counts=dict(counts),failure_files_present=len(list((folder/'failures').glob('*.json'))),complete_scope=False))
proof=read(R/'outputs/binary_adjacent_three_corners_root_review.json')
assert proof['remaining_linear_profiles_after_this_theorem']==632
linear_review_path=W/'root_checked_records/linear_small_extreme_root_review.json';linear_proof=read(linear_review_path)
assert ref(linear_review_path)['sha256']=='cb579ff04b844bb6f64aee52c26a96a3b29889e11efff936818469611e570f02'
assert linear_proof['remaining_profiles']==540 and linear_proof['required_numerical_profiles']==538 and linear_proof['remaining_large_original_indices']==[79,251]
linear_supp_path=R/'converse/scope19/linear19_small_extreme_supplement.json';linear_supp=read(linear_supp_path)
assert ref(linear_supp_path)==linear_proof['scope_receipt'];bind(linear_proof);bind(linear_supp)
required_linear=set(linear_supp['required_numerical_local_indices']);assert len(required_linear)==538
linear_manifest=read(result[1]['manifest']['path']);linear_originals=linear_manifest['bindings']['original_indices']
assert [linear_originals[i] for i in sorted(required_linear)]==linear_supp['required_numerical_original_indices']
assert linear_supp['remaining_large_corner_original_indices']==[79,251] and linear_supp['remaining_small_corner_capacity_original_indices']==[]
assert set(linear_supp['remaining_original_indices'])==set(linear_supp['required_numerical_original_indices'])|{79,251}
linear_required_closed=len(required_linear&set(result[1]['closed_local_indices']))
star_proof=read(R/'outputs/last_large_star_root_review.json');assert star_proof['remaining_profiles']==60 and star_proof['remaining_large_original_indices']==[]
pendant=read(R/'acyclic/outputs/pendant_arbitrary_stalk_nineteen_scope.json');proved_four={x['previous_index']for x in pendant['supports'][0]['proved_rows']}
star_supp=read(R/'converse/scope19/star19_last_large_supplement.json');required_star=set(star_supp['required_numerical_local_indices'])
assert len(proved_four)==744
required_four=set(range(3672))-proved_four;assert len(required_four)==2928
closed_four_v1=set(schedule['old_complete_indices']);closed_four_v2=set(result[0]['closed_local_indices'])
assert len(closed_four_v1)==797 and not closed_four_v1&closed_four_v2
four_required_closed=(closed_four_v1|closed_four_v2)&required_four
remaining_four=len(required_four-four_required_closed)
assert remaining_four==3672-len(closed_four_v1|closed_four_v2|proved_four)
assert len(required_star)==60
star_manifest=read(result[2]['manifest']['path']);star_originals=star_manifest['bindings']['original_indices']
assert [star_originals[i] for i in sorted(required_star)]==star_supp['required_numerical_original_indices']
star_required_closed=len(required_star&set(result[2]['closed_local_indices']))
old=read(R/'outputs/four19_v2_selected_partition_root_review.json');assert old['old_complete_profiles']==797
out=W/'acyclic_reviews/checkpoint27_closed_profile_snapshot.json'
scope_bindings=dict(linear_root_review=ref(linear_review_path),linear_supplement=ref(linear_supp_path),star_root_review=ref(R/'outputs/last_large_star_root_review.json'),star_supplement=ref(R/'converse/scope19/star19_last_large_supplement.json'),four_pendant=ref(R/'acyclic/outputs/pendant_arbitrary_stalk_nineteen_scope.json'),four_original_selection=ref(R/'acyclic/outputs/four19_v2_selected_schedule.json'))
data=dict(status='PASS_TIMESTAMPED_CLOSED_SUBSCOPE_SNAPSHOT_NOT_WHOLE_COMPLETION',utc=datetime.now(timezone.utc).isoformat(),program=ref(Path(__file__)),captured_path_inventory=ref(capture_path),capture_started_utc=capture['utc_started'],capture_finished_utc=capture['utc_finished'],accepted_scope_bindings=scope_bindings,new_scopes=result,preserved_four_V1_profiles=797,preserved_four_V1_literal_records=3524597,total_four_closed_at_snapshot=797+result[0]['closed_profiles'],remaining_four_at_snapshot=remaining_four,pendant_proved_profiles=744,four_required_numerical_profiles=2928,four_required_closed_profiles=len(four_required_closed),four_required_V1_closed_profiles=len(closed_four_v1&required_four),four_required_V2_closed_profiles=len(closed_four_v2&required_four),linear_structural_residuals=540,linear_required_numerical_profiles=538,linear_required_closed_profiles=linear_required_closed,linear_large_profiles=2,linear_large_original_indices=[79,251],linear_after_closed_engine_profiles=540-linear_required_closed,star_structural_residuals=60,star_required_closed_profiles=star_required_closed,star_after_closed_engine_profiles=60-star_required_closed,fresh_rehashed_bindings=len(seen),scope='Only immutable completed producer/checker receipts in the frozen checkpoint27 directory inventories are counted. Required counts use exact intersections with accepted2928four/538linear/60star index sets; two large linear originals79/251 remain separate. Proof-redundant historical closures are preserved in raw totals and excluded from required coverage. Later closures and every partial attempt remain separate. No all-four, all-linear, all-star or global19 completion is asserted.')
with out.open('x')as f:json.dump(data,f,indent=2);f.write('\n')
logical=R/'acyclic/outputs/checkpoint27_closed_profile_snapshot.json';assert not logical.exists();logical.symlink_to(out)
print(json.dumps(dict(receipt=ref(out),utc=data['utc'],four_total_closed=data['total_four_closed_at_snapshot'],new_counts=[dict(scope=x['scope'],closed=x['closed_profiles'],records=x['counts'].get('literal_records',0))for x in result])))
