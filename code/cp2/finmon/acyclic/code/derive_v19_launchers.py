#!/usr/bin/env python3
"""Freeze explicit launch/verification derivatives; never modify version18."""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
CODE=ROOT/'acyclic/code'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
changes=[]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def derive(parent,target,replacements):
    before=(CODE/parent).read_text();after=before;edits=[]
    for old,new,count in replacements:
        assert after.count(old)==count,(parent,old,after.count(old),count)
        after=after.replace(old,new);edits.append({'before':old,'after':new,'occurrences':count})
    with (CODE/target).open('x')as stream:stream.write(after)
    changes.append({'parent':str(CODE/parent),'parent_sha256':sha(CODE/parent),
                    'target':str(CODE/target),'target_sha256':sha(CODE/target),'changes':edits})

high_bit=r'''high_path=WORK/'high_bit_controls/verified.json';high=json.loads(high_path.read_text())
assert high['status']=='PASS_V19_HIGH_BIT_FILLINGS_AND_KNOWN38_GUARD'
assert high['highest_valid_filling_bit']>=64
assert high['positive_controls']==1 and high['negative_controls']==2
assert high['known38_restriction_eligibility']==[False,False]
for key in ['python_source','cpp_source','cpp_binary','control_source','known38_literal',
            'producer_guard_source','producer_source','producer_guard_binary','producer_guard_stdout']:checked(high[key])
for case in high['cases']:checked(case['input'])
'''

restriction_preflight=r'''restriction_maxima=[0]*6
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
'''

derive('run_v18_next.py','run_v19_next.py',[
 ('v18','v19',4),
 ('V18_INDEPENDENT_CHECKS_SCOPES_AND_V17_SUBTREE_REGRESSIONS','V19_INDEPENDENT_CHECKS_SCOPES_AND_V18_SUBTREE_REGRESSIONS',1),
 ('PASS_COMPLETE_V18_SCOPE_AND_PROVENANCE','PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE',1),
 ('FROZEN_V18_COMPLETE_SHORT_FOREST_DERIVATIVE','FROZEN_V19_PARTIAL_SHORT_RESTRICTION_DERIVATIVE',1),
 ("args=parser.parse_args()","parser.add_argument('--preflight-only',action='store_true');args=parser.parse_args()",1),
 ("manifest_path=WORK/'source_manifest.json';manifest=json.loads(manifest_path.read_text())",high_bit+"manifest_path=WORK/'source_manifest.json';manifest=json.loads(manifest_path.read_text())",1),
 ("manifest['parent_source'],manifest['derivation_source'],manifest['schema']","manifest['parent_source'],manifest['parent_source_manifest'],manifest['derivation_source'],manifest['schema']",1),
 ("stem=WORK/f'five_{args.arrows}_v19'",restriction_preflight+"stem=WORK/f'five_{args.arrows}_v19'",1),
 ("'independently_recomputed_maxima_internal_C2_C3_C4_universalC2':maxima,","'independently_recomputed_maxima_internal_C2_C3_C4_universalC2':maxima,\n        'restriction_capacity_preflight':preflight_result,'high_bit_and_known38_controls':bound(high_path),",1),
 ('No version18 execution at31','No version19 execution at31',1),
])

derive('finish_v18_next.py','finish_v19_next.py',[
 ('v18','v19',5),
 ('V18_INDEPENDENT_CHECKS_SCOPES_AND_V17_SUBTREE_REGRESSIONS','V19_INDEPENDENT_CHECKS_SCOPES_AND_V18_SUBTREE_REGRESSIONS',1),
 ('PASS_FULL_V18_CPP_PYTHON_AND_FROZEN_V16_PREFIX_REGRESSION','PASS_FULL_V19_CPP_PYTHON_AND_FROZEN_V18_PREFIX_REGRESSION',1),
 ('PASS_COMPLETE_V18_SCOPE_AND_PROVENANCE','PASS_COMPLETE_V19_SCOPE_AND_PROVENANCE',1),
 ("fast_reg_path=FAST_WORK/'fast_prefix_regressions_v2/regression_verified.json'", "high_path=WORK/'high_bit_controls/verified.json';high=read(high_path)\n assert high['status']=='PASS_V19_HIGH_BIT_FILLINGS_AND_KNOWN38_GUARD'\n for key in ['python_source','cpp_source','cpp_binary','control_source','known38_literal','producer_guard_source','producer_source','producer_guard_binary','producer_guard_stdout']:checked(high[key])\n fast_reg_path=FAST_WORK/'fast_prefix_regressions_v2/regression_verified.json'",1),
 ("'controls':bind(controls_path),'partial_checker_regression':bind(checker_reg_path),'fast_regression':bind(fast_reg_path)","'controls':bind(controls_path),'partial_checker_regression':bind(checker_reg_path),'fast_regression':bind(fast_reg_path),\n       'high_bit_and_known38_controls':bind(high_path)",1),
])

receipt={'status':'EXACT_SEPARATE_V19_LAUNCH_AND_WAITING_DRIVER_DERIVATION',
 'deriver':str(Path(__file__)),'deriver_sha256':sha(Path(__file__)),'derivatives':changes,
 'scope':'Version18 files remain immutable; no production is launched by this derivation.'}
with (WORK/'launchers_derivation.json').open('x')as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'derivatives':[{k:r[k]for k in ['target','target_sha256']}for r in changes]}))
