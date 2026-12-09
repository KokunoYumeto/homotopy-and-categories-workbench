#!/usr/bin/env python3
"""Freeze51 proper-image scopes and50 equal-order sources, with exact guards."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
OUT=BASE/'split_branches';OUT.mkdir(exist_ok=False)
def ref(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def exact(r):assert ref(r['path'])==r,r['path']
inputs=json.loads((BASE/'inputs_verified.json').read_text())
assert inputs['status']=='PASS_LITERAL101_HULL_AND_COMPLETE_TWO_THROUGH_FIVE_STATE_INPUTS'
for family in inputs['source_families']:exact(family['sources']);exact(family['zero_flags'])
assert [x['source_classes'] for x in inputs['source_families']]==[1,5,16,29,50]
proper=[x for x in inputs['source_families'] if x['order']<11]
actual=next(x for x in inputs['source_families'] if x['order']==11)
assert sum(x['source_classes'] for x in proper)==51 and actual['source_classes']==50
assert sorted(x['hull_index'] for f in proper+[actual] for x in f['local_to_hull'])==list(range(101))
proof=ref(ROOT/'monoid/sections_eleven_faithful_image_split.tex')
assert proof['sha256']=='cd72e3150028c0eb4d8f50183757ae40ee4e1529a90e783658865e54b5f580ca'
peer=ref(ROOT/'acyclic/outputs/eleven_faithful_image_split_hostile_review.json')
assert peer['sha256']=='2fe6de42ba2738e7d5e20f9fc93ebddd1916694f8ad353515ebbad7077df3c5c'
def derive(parent,child,changes):
 p=CODE/parent;q=CODE/child;original=p.read_text();text=original
 for old,new,why in changes:
  assert text.count(old)==1,(child,why,text.count(old));text=text.replace(old,new)
 back=text
 for old,new,why in reversed(changes):assert back.count(new)==1,(child,why,'inverse');back=back.replace(new,old)
 assert back==original and not q.exists();q.write_text(text)
 return {'parent':ref(p),'child':ref(q),'edits':[{'old':a,'new':b,'reason':c} for a,b,c in changes],'forward_and_inverse_exact':True}
common=[
 ('ck(M>=5&&M<=10&&N>=3&&N<=7&&S>=4&&S<=8&&(ASize==18||ASize==19),"oriented profile");',
  'ck(M==11&&N==3&&(S==4||S==5)&&(ASize==18||ASize==19),"equal-order faithful actual collage profile");',
  'Exact equal-order source branch, with S4 only as a closed executable control.'),
 ('ck(M==10&&N==3&&(S==5||S==6)&&sources.size()==55,"exact fifty-five-source nineteen projection");',
  'ck(sources.size()==50,"exact fifty faithful eleven-element sources");for(auto&A:sources)ck(A.r==3&&A.c==2,"exact three-by-two band shape");',
  'Require the complete50-source isomorphism branch.'),
 ('mask>=0&&mask<8,"ordered exact proof masks"','mask==0,"exact zero external proof flags"',
  'No external algebraic source omission is imported.'),
 ('positive_band_source_with_exact_stable_triangular_and_band_graph_proofs',
  'equal_order_faithful_eleven_actual_CP2_scope',
  'State that CP2 obstructions apply to the original collage, not a proper quotient.'),
]
producer=derive('m10_r3_nineteen_bisets.cpp','faithful_eleven_actual_bisets.cpp',common)
scope_extra=[
 ('zero=0,h3=0,lscopes=0,left_retracts=0;','zero=0,h3=0,survive=0,lscopes=0,left_retracts=0;',
  'Keep an explicit unexcluded-square frontier counter.'),
 ('if(r.reason==2)++zero;else{ck(r.reason==3&&r.h3>0,"remaining exclusion");++h3;}',
  'if(r.reason==2)++zero;else if(r.reason==3){ck(r.h3>0,"positive H3 exclusion");++h3;}else{ck(r.reason==4,"actual collage square frontier");++survive;}',
  'A reason4 is retained; a reason3 requires positive actual H3.'),
 ('ck(r.reason>=-1&&r.reason<=3,"left reason range");','ck(r.reason>=-1&&r.reason<=4,"left reason range including frontier");',
  'Consume every potential candidate rather than stopping the scope audit.'),
 ('<<h3<<",\\\"proper_biset_retracts\\\":"','<<h3<<",\\\"unexcluded\\\":"<<survive<<",\\\"proper_biset_retracts\\\":"',
  'Report actual unexcluded frontiers separately.'),
]
scope=derive('m10_r3_nineteen_scope_check.cpp','faithful_eleven_actual_scope_check.cpp',common+scope_extra)
literal=derive('check_literal_hull_squares.cpp','check_literal_faithful_actual.cpp',[
 ('check(reason==2||reason==4,"square-only reason");','check(reason==2||reason==3||reason==4,"actual collage reason");',
  'Positive H3 is legal for this equal-order actual-collage branch.'),
 ('else{check(augmented.rank==d4.rank+1,"nonzero square augmented rank");++survivors;}',
  'else if(reason==3){check(int(triples.size())-d3.rank-d4.rank>0,"positive actual H3");++positive3;}else{check(augmented.rank==d4.rank+1,"nonzero square augmented rank");++survivors;}',
  'Independently verify actual H3 exclusions and nonzero-square frontiers.'),
])
link=derive('join_biset19_p9_streaming.py','join_faithful_actual_streaming.py',[
 ('assert N in [18,19]','assert m==11 and n==3 and s in [4,5] and N in [18,19]',
  'Confine the linker to the exact actual-collage control and production sizes.'),
 ('assert reason in [-1,0,1,2,3]','assert reason in [-1,0,1,2,3,4]',
  'Link every frontier literal as well as every actual exclusion.'),
])
dimension=[]
for m in range(7,12):
 for s in range(2,6):
  a,b=m-1,2
  dimension.append({'profile':[m,3,s],'arrows':m+3+s,'normalized_pairs':a*a+b*b+s*(a+b),
   'normalized_triples':a**3+b**3+s*(a*a+a*b+b*b)})
assert max(x['normalized_pairs'] for x in dimension)==164
assert max(x['normalized_triples'] for x in dimension)==1628
result={'status':'PASS_EXACT51_PLUS50_IMAGE_SPLIT_AND_SEPARATE_ACTUAL_ENGINE_DERIVATIONS',
 'utc':datetime.now(timezone.utc).isoformat(),'program':ref(__file__),
 'input_manifest':ref(BASE/'inputs_verified.json'),'split_proof':proof,'split_peer':peer,
 'proper_image':{'source_classes':51,'source_families':proper,'finite_profiles':[[m,3,s] for m in range(7,11) for s in range(2,6)],
   'one_state_scope':'Unconditional fixed-state theorem; no numerical run needed.',
   'allowed_filters':['source-fixed-state zero products','H1(F2) nonzero','H2(F2) not one-dimensional','literal zero square'],
   'forbidden_filters':['positive target H3','proper target biset retraction as CP2-only obstruction']},
 'equal_order':{'source_classes':50,'source_family':actual,'production_profile':[11,3,5],'control_profile':[11,3,4],
   'allowed_scope':'The source quotient is an isomorphism. The original actual collage has five states; ordinary CP2 homology/retraction obstructions are valid.'},
 'source_derivations':[producer,scope,literal,link],
 'dimension_controls':dimension,
 'square_only_parent':{'derivations':ref(BASE/'engine_derivations.json'),'builds':ref(BASE/'builds_verified.json'),'controls':ref(BASE/'controls_verified.json')},
 'frontier_integral_control':ref(BASE/'small_control_frontier_integral_verified.json'),
 'scope':'Exact reduction and executable preparation only; neither finite production branch is complete.'}
p=OUT/'split_and_derivations_verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(ref(p)))
