#!/usr/bin/env python3
"""Launch a fresh v19 exact-arrow census after complete closed control bindings."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,hashlib,itertools,json,math,subprocess
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def bound(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def checked(item):assert sha(Path(item['path']))==item['sha256']
def write(p,value):
 with p.open('x')as f:f.write(json.dumps(value,indent=2)+'\n')
parser=argparse.ArgumentParser();parser.add_argument('arrows',type=int,choices=[31,32,33]);parser.add_argument('--preflight-only',action='store_true');args=parser.parse_args()
controls_path=WORK/'regressions27_30_verified.json';controls=json.loads(controls_path.read_text())
assert controls['status']=='PASS_ALL27_THROUGH30_V19_INDEPENDENT_CHECKS_SCOPES_AND_V18_SUBTREE_REGRESSIONS'
assert [row['arrows']for row in controls['results']]==[27,28,29,30]
checked(controls['prefix_checker_regression']);checked(controls['driver_source'])
for row in controls['results']:
 for key in ['scope','provenance','regression']:checked(row[key])
 assert json.loads(Path(row['scope']['path']).read_text())['status']=='PASS'
 assert json.loads(Path(row['provenance']['path']).read_text())['status']=='PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE'
high_path=WORK/'high_bit_controls/verified.json';high=json.loads(high_path.read_text())
assert high['status']=='PASS_V19_HIGH_BIT_FILLINGS_AND_KNOWN38_GUARD'
assert high['highest_valid_filling_bit']>=64
assert high['positive_controls']==1 and high['negative_controls']==2
assert high['known38_restriction_eligibility']==[False,False]
for key in ['python_source','cpp_source','cpp_binary','control_source','known38_literal',
            'producer_guard_source','producer_source','producer_guard_binary','producer_guard_stdout']:checked(high[key])
for case in high['cases']:checked(case['input'])
manifest_path=WORK/'source_manifest.json';manifest=json.loads(manifest_path.read_text())
assert manifest['status']=='FROZEN_V19_PARTIAL_SHORT_RESTRICTION_DERIVATIVE'
source=Path(manifest['source']);assert sha(source)==manifest['source_sha256']
for item in manifest['proofs']+[manifest['parent_source'],manifest['parent_source_manifest'],manifest['derivation_source'],manifest['schema']]:checked(item)
build_path=WORK/'build_manifest.json';build=json.loads(build_path.read_text())
assert build['status']=='BUILD_EXIT_ZERO'and build['source_manifest_sha256']==sha(manifest_path)
assert build['producer_source_sha256']==sha(source)
binary=Path(build['binary']);assert sha(binary)==build['binary_sha256']
preflight_path=OWN/'outputs/two_binary_forest_preflight.json';preflight=json.loads(preflight_path.read_text())
# All version17 profile predicates and all row-capacity formulas are unchanged.
assert preflight['status']=='COMPLETE_ARITHMETIC_PREFLIGHT_ONLY'
rows=preflight['rows'];row=next(r for r in rows if r['arrows']==args.arrows)
assert row['new_residual_profiles']
profile_source=OWN/'code/two_binary_forest_preflight.py'
assert preflight['source_sha256']==sha(profile_source)
maxima=[0]*5
for h in row['new_residual_profiles']:
    d=dict(zip(itertools.combinations(range(5),2),h))
    cells=[sum(math.prod(d[pair]for pair in zip(word,word[1:]))
               for word in itertools.combinations(range(5),degree+1))for degree in [2,3,4]]
    universal=d.copy();universal[0,3]=h[0]*h[5]+h[1]*h[7]
    universal[1,4]=h[4]*h[8]+h[5]*h[9];universal[0,4]=1
    universal_f2_bound=sum(universal[a,b]*universal[b,c]for a,b,c in itertools.combinations(range(5),3))
    values=[h[1]*h[7]*h[9]+h[0]*h[5]*h[9]+h[0]*h[4]*h[8],*cells,universal_f2_bound]
    maxima=[max(a,b)for a,b in zip(maxima,values,strict=True)]
assert all(x<=limit for x,limit in zip(maxima,[128,128,256,256,512],strict=True))
restriction_maxima=[0]*6
for h in row['new_residual_profiles']:
    A,U,L,T,B,V,H,C,W,D=h
    for X,Y,Z,J,K in [(A,B,C,U,V),(B,C,D,V,W)]:
        values=[X+Y+J,Y+Z+K,X*Y,Y*Z,X*Y+X*K+J*Z+Y*Z,X*Y*Z]
        assert all(0<value<=128 for value in values),(h,values)
        restriction_maxima=[max(a,b)for a,b in zip(restriction_maxima,values,strict=True)]
preflight_result={'status':'PASS_V19_ALL_RESIDUAL_PROFILE_CAPACITIES_ONLY','arrows':args.arrows,
 'profiles':len(row['new_residual_profiles']),
 'restriction_dimensions':['X+Y+J','Y+Z+K','X*Y','Y*Z','X*Y+X*K+J*Z+Y*Z','X*Y*Z'],
 'maxima_restriction_dimensions':restriction_maxima,
 'maxima_internal_C2_C3_C4_universalC2':maxima,
 'predecessor_arithmetic':bound(preflight_path),'predecessor_arithmetic_source':bound(profile_source),
 'launcher_source':bound(Path(__file__)),'source_manifest':bound(manifest_path),
 'scope':'All old and newly used fixed-width matrix dimensions checked before any production starts.'}
if args.preflight_only:
 write(WORK/f'launch_preflight_{args.arrows}.json',preflight_result)
 print(json.dumps(preflight_result),flush=True)
 raise SystemExit(0)
stem=WORK/f'five_{args.arrows}_v19';argv=[str(binary),str(args.arrows),str(stem)]
assert not list(WORK.glob(stem.name+'.*')),'Never overwrite any prior attempt'
launch={'argv':argv,'cwd':str(ROOT),'utc':datetime.now(timezone.utc).isoformat(),
        'source_manifest_sha256':sha(manifest_path),'build_manifest_sha256':sha(build_path),
        'binary_sha256':sha(binary),'launcher_sha256':sha(Path(__file__)),
        'complete27_30_validation':bound(controls_path),'capacity_preflight':bound(preflight_path),
        'capacity_preflight_source':bound(profile_source),
        'independently_recomputed_maxima_internal_C2_C3_C4_universalC2':maxima,
        'restriction_capacity_preflight':preflight_result,'high_bit_and_known38_controls':bound(high_path),
        'count_implementation_note':bound(OWN/'notes/v19_scope_and_counts.md'),
        'scope':'Fresh producer attempt only; complete mathematical exclusion requires all later independent checks and joins. No version19 execution at31 is inferred from older proofs.'}
write(Path(str(stem)+'.launch.json'),launch)
try:
 with Path(str(stem)+'.summary.json').open('xb')as out,Path(str(stem)+'.stderr').open('xb')as err:
  rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
except KeyboardInterrupt:
 write(Path(str(stem)+'.interrupted.json'),{'status':'INTERRUPTED_INCOMPLETE','utc':datetime.now(timezone.utc).isoformat(),
       'launch':bound(Path(str(stem)+'.launch.json')),'scope':'No complete producer exit or exclusion is asserted.'})
 raise
write(Path(str(stem)+'.exit.json'),{'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()})
assert rc==0,rc
summary=json.loads(Path(str(stem)+'.summary.json').read_text())
assert summary['status']=='COMPLETE'and summary['skipped_profiles']==0
print(json.dumps({'status':'PRODUCER_COMPLETE_ONLY','arrows':args.arrows,'summary':summary}),flush=True)
