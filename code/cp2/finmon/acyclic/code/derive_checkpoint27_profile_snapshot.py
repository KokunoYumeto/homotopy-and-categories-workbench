#!/usr/bin/env python3
"""Freeze path inventories and derive checkpoint27's closed-only, current-scope snapshot."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

R = Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
W = Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
parent = R / 'code/snapshot_checkpoint26_closed_profiles.py'
target = W / 'code/snapshot_checkpoint27_closed_profiles.py'
derivation = W / 'checkpoint27_snapshot_derivation.json'
inventory = W / 'checkpoint27_closed_profile_inventory_001.json'
assert not target.exists() and not derivation.exists() and not inventory.exists()

def ref(p):
    p = Path(p); h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return dict(path=str(p), bytes=p.stat().st_size, sha256=h.hexdigest())

start = datetime.now(timezone.utc).isoformat()
sources = []
for kind, folder in [('four', W / 'scope19/engine_v2/objects4_production_001'),
                     ('linear', W.parent / 'three19/linear/production_001'),
                     ('star', W.parent / 'three19/star/production_001')]:
    paths = sorted(str(p) for p in folder.glob('profile_*.complete.json'))
    sources.append(dict(kind=kind, folder=str(folder), directory_observed_utc=datetime.now(timezone.utc).isoformat(),
                        captured_complete_receipt_paths=paths, path_count=len(paths)))
with inventory.open('x') as f:
    json.dump(dict(status='CAPTURED_COMPLETE_RECEIPT_PATHS_PENDING_VALIDATION', utc_started=start,
                   utc_finished=datetime.now(timezone.utc).isoformat(), sources=sources,
                   scope='Immutable directory path sets for checkpoint27. The derived snapshot must validate every captured receipt; later arrivals are outside this capture. No complete scope or receipt validity is inferred by this inventory.'), f, indent=2)
    f.write('\n')

s = parent.read_text(); edits = []
def change(before, after):
    global s
    assert s.count(before) == 1, (before, s.count(before))
    s = s.replace(before, after)
    edits.append(dict(before=before, after=after))

change("R=Path(__file__).resolve().parents[1];W=Path('/workspace/library-files/FINMON_CP2_work')",
       "R=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');W=Path('/workspace/library-files/FINMON_CP2_work')")
change('result=[]',
       f"capture_path=Path({str(inventory)!r});capture=read(capture_path)\nassert ref(capture_path)=={ref(inventory)!r}\nassert capture['status']=='CAPTURED_COMPLETE_RECEIPT_PATHS_PENDING_VALIDATION'\nassert [x['kind'] for x in capture['sources']]==['four','linear','star']\nresult=[]")
change("for kind,folder in [('four',W/'acyclic_reviews/scope19/engine_v2/objects4_production_001'),('linear',W/'three19/linear/production_001'),('star',W/'three19/star/production_001')]:",
       "for captured in capture['sources']:\n kind=captured['kind'];folder=Path(captured['folder'])")
change(" files=sorted(folder.glob('profile_*.complete.json'));records=[];counts=Counter();indices=[]",
       " files=[Path(p) for p in captured['captured_complete_receipt_paths']];assert len(files)==len(set(files))==captured['path_count']\n assert files==sorted(files) and all(p.parent==folder and p.name.startswith('profile_') and p.name.endswith('.complete.json') for p in files)\n records=[];counts=Counter();indices=[]")
change("linear_proof=read(R/'outputs/linear_binary_middle_root_review.json');assert linear_proof['remaining_profiles']==559 and linear_proof['required_numerical_profiles']==550\nlinear_supp=read(R/'converse/scope19/linear19_binary_middle_supplement.json');required_linear=set(linear_supp['required_numerical_local_indices']);assert len(required_linear)==550",
       "linear_review_path=W/'root_checked_records/linear_small_extreme_root_review.json';linear_proof=read(linear_review_path)\nassert ref(linear_review_path)['sha256']=='cb579ff04b844bb6f64aee52c26a96a3b29889e11efff936818469611e570f02'\nassert linear_proof['remaining_profiles']==540 and linear_proof['required_numerical_profiles']==538 and linear_proof['remaining_large_original_indices']==[79,251]\nlinear_supp_path=R/'converse/scope19/linear19_small_extreme_supplement.json';linear_supp=read(linear_supp_path)\nassert ref(linear_supp_path)==linear_proof['scope_receipt'];bind(linear_proof);bind(linear_supp)\nrequired_linear=set(linear_supp['required_numerical_local_indices']);assert len(required_linear)==538\nlinear_manifest=read(result[1]['manifest']['path']);linear_originals=linear_manifest['bindings']['original_indices']\nassert [linear_originals[i] for i in sorted(required_linear)]==linear_supp['required_numerical_original_indices']\nassert linear_supp['remaining_large_corner_original_indices']==[79,251] and linear_supp['remaining_small_corner_capacity_original_indices']==[]\nassert set(linear_supp['remaining_original_indices'])==set(linear_supp['required_numerical_original_indices'])|{79,251}")
change("remaining_four=3672-len(set(schedule['old_complete_indices'])|set(result[0]['closed_local_indices'])|proved_four)",
       "assert len(proved_four)==744\nrequired_four=set(range(3672))-proved_four;assert len(required_four)==2928\nclosed_four_v1=set(schedule['old_complete_indices']);closed_four_v2=set(result[0]['closed_local_indices'])\nassert len(closed_four_v1)==797 and not closed_four_v1&closed_four_v2\nfour_required_closed=(closed_four_v1|closed_four_v2)&required_four\nremaining_four=len(required_four-four_required_closed)\nassert remaining_four==3672-len(closed_four_v1|closed_four_v2|proved_four)\nassert len(required_star)==60\nstar_manifest=read(result[2]['manifest']['path']);star_originals=star_manifest['bindings']['original_indices']\nassert [star_originals[i] for i in sorted(required_star)]==star_supp['required_numerical_original_indices']")
change("out=W/'root_checked_records/checkpoint26_closed_profile_snapshot.json'",
       "out=W/'acyclic_reviews/checkpoint27_closed_profile_snapshot.json'\nscope_bindings=dict(linear_root_review=ref(linear_review_path),linear_supplement=ref(linear_supp_path),star_root_review=ref(R/'outputs/last_large_star_root_review.json'),star_supplement=ref(R/'converse/scope19/star19_last_large_supplement.json'),four_pendant=ref(R/'acyclic/outputs/pendant_arbitrary_stalk_nineteen_scope.json'),four_original_selection=ref(R/'acyclic/outputs/four19_v2_selected_schedule.json'))")
change("program=ref(Path(__file__)),new_scopes=result",
       "program=ref(Path(__file__)),captured_path_inventory=ref(capture_path),capture_started_utc=capture['utc_started'],capture_finished_utc=capture['utc_finished'],accepted_scope_bindings=scope_bindings,new_scopes=result")
change("pendant_proved_profiles=744,linear_structural_residuals=559,linear_required_numerical_profiles=550,linear_required_closed_profiles=linear_required_closed,linear_large_profiles=9,linear_after_closed_engine_profiles=559-linear_required_closed",
       "pendant_proved_profiles=744,four_required_numerical_profiles=2928,four_required_closed_profiles=len(four_required_closed),four_required_V1_closed_profiles=len(closed_four_v1&required_four),four_required_V2_closed_profiles=len(closed_four_v2&required_four),linear_structural_residuals=540,linear_required_numerical_profiles=538,linear_required_closed_profiles=linear_required_closed,linear_large_profiles=2,linear_large_original_indices=[79,251],linear_after_closed_engine_profiles=540-linear_required_closed")
change("logical=R/'outputs/checkpoint26_closed_profile_snapshot.json'",
       "logical=R/'acyclic/outputs/checkpoint27_closed_profile_snapshot.json'")
change("Only immutable completed producer/checker receipts present at the initial directory snapshots are counted. Later closures and all live partial attempts remain separate. No all-four, all-linear or all-star completion is asserted.",
       "Only immutable completed producer/checker receipts in the frozen checkpoint27 directory inventories are counted. Required counts use exact intersections with accepted2928four/538linear/60star index sets; two large linear originals79/251 remain separate. Proof-redundant historical closures are preserved in raw totals and excluded from required coverage. Later closures and every partial attempt remain separate. No all-four, all-linear, all-star or global19 completion is asserted.")
assert s.split(' for p in files:', 1)[1].split(' result.append(', 1)[0] == parent.read_text().split(' for p in files:', 1)[1].split(' result.append(', 1)[0]
with target.open('x') as f:
    f.write(s)
back = s
for e in reversed(edits):
    assert back.count(e['after']) == 1
    back = back.replace(e['after'], e['before'])
assert back == parent.read_text()
with derivation.open('x') as f:
    json.dump(dict(status='PASS_EXACT_CHECKPOINT27_SNAPSHOT_DERIVATION_NOT_SNAPSHOT_COMPLETION', program=ref(__file__),
                   parent=ref(parent), successor=ref(target), inventory=ref(inventory), exact_edits=edits,
                   per_profile_validation_body_byte_identical=True,
                   scope='Frozen path capture plus accepted triangle scope and exact required-index intersections. Parent26 and all production sources/schedules remain unchanged.'), f, indent=2)
    f.write('\n')
print(json.dumps(dict(derivation=ref(derivation), program=ref(target), inventory=ref(inventory), captured=[{'kind':x['kind'],'paths':x['path_count']} for x in sources])), flush=True)
