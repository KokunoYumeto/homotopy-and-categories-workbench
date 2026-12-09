#!/usr/bin/env python3
"""Fresh exact cardinality frontier.  This does not complete a19-arrow search."""
from pathlib import Path
import collections,datetime,hashlib,json,math
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
BASE.mkdir(exist_ok=True)
OUT=BASE/'initial_inventory.json';assert not OUT.exists()
small={(12,1,6),(13,1,5),(12,2,5),(13,2,4)}
special={(5,3,11):'CP2:A-eight-source-right-zero-all-states',
 (6,3,10):'CP2:A-eight-source-right-zero-all-states',
 (7,3,9):'CP2:A-eight-source-right-zero-all-states',
 (8,3,8):'CP2:A-eight-source-right-zero-all-states',
 (12,3,4):'CP2:A-twelve-three-four-nineteen',
 (5,9,5):'CP2:A-P5-oriented-five',(5,10,4):'CP2:A-P5-oriented-five',
 (6,9,4):'CP2:A-six-oriented-four'}
raw=sorted((m,n,19-m-n) for m in range(5,19) for n in range(1,19) if 19-m-n>=1)
assert len(raw)==math.comb(14,2)==91
large=[p for p in raw if p[1]>=3 and p[2]>=4]
assert len(large)==math.comb(9,2)==36 and set(special)<=set(large)
rows=[]
for profile in raw:
 m,n,s=profile
 if s<=3:status,gate='PROVED_CROSS_AT_MOST_THREE','CP2:A-three-cross-reduction and one/two-cross lemmas'
 elif n<=2 and m<=11:status,gate='PROVED_BOUNDED_ELEVEN_EXACT_ORBITS','CP2:A-bounded-eleven-acts'
 elif profile==(14,1,4):status,gate='PROVED_FOUR_STATE_ORDINARY','CP2:A-four-state-fourteen'
 elif profile in small:status,gate='PENDING_SMALL_CORNER_ACTUAL_OR_RATIONAL',None
 elif profile in special:status,gate='PROVED_STRUCTURAL_PROFILE',special[profile]
 else:
  assert profile in large
  status,gate='PENDING_ORIENTED_COLLAGE',None
 rows.append({'profile':list(profile),'status':status,'proof':gate,
              'requires_positive_rational_source_H2':True,'right_act_has_no_global_fixed_state':True,
              'finite_completion_receipt':None})
pending=[r['profile'] for r in rows if r['status'].startswith('PENDING')]
assert len(pending)==32 and sum(r['status']=='PENDING_ORIENTED_COLLAGE' for r in rows)==28
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
result={'status':'PASS_EXACT_NINETEEN_CARDINALITY_INVENTORY_ONLY',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
 'proof':info(ROOT/'monoid/sections_two_object19_scope.tex'),
 'baseline':info(ROOT/'outputs/global_eighteen_complete_root_review.json'),
 'arrow_budget':19,'raw_positive_profiles':91,'large_corner_and_cross_profiles':36,
 'pending_small_corner_profiles':[list(x) for x in sorted(small)],'pending_profiles':pending,
 'pending_profile_count':32,'status_counts':dict(collections.Counter(r['status'] for r in rows)),
 'profiles':rows,'scope':'Initial complete oriented two-object19 cardinality frontier. New proof statements require their separate hostile review; this inventory certifies arithmetic and labels, not any fresh numerical exclusion.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
link=ROOT/'monoid/certificates/two_object19_initial_inventory.json';assert not link.exists();link.symlink_to(OUT)
print(json.dumps({'receipt':info(OUT),'pending':pending,'counts':result['status_counts']}))
