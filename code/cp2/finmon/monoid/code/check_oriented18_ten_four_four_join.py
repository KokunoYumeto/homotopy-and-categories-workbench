#!/usr/bin/env python3
"""Derived full join for the completed10/4/4 band and fourteen C2-source pieces."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,csv,hashlib,json
R=Path(__file__).resolve().parents[2]
W=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
p=argparse.ArgumentParser();p.add_argument('m',type=int);p.add_argument('n',type=int);p.add_argument('s',type=int)
p.add_argument('--proof',required=True,type=Path);p.add_argument('--label',required=True);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
assert a.m+a.n+a.s==18
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(path):return {'path':str(path),'sha256':sha(path),'bytes':Path(path).stat().st_size}
def read(path):return json.loads(Path(path).read_text())
seen=set()
def bind(x):
 if isinstance(x,dict):
  if 'path'in x and 'sha256'in x:
   key=(x['path'],x['sha256'])
   if key not in seen:
    assert sha(x['path'])==x['sha256'],x['path']
    if 'bytes'in x:assert Path(x['path']).stat().st_size==x['bytes']
    seen.add(key)
  for y in x.values():bind(y)
 elif isinstance(x,list):
  for y in x:bind(y)
W=W/'combined_small_corners'
stem=f'm{a.m}_n{a.n}_s{a.s}_combined'
path=W/(stem+'.complete_verified.json');d=read(path);bind(d)
assert d['status']=='PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_COMBINED_SMALL_CORNER_PARTITION'
assert d['profile']==[a.m,a.n,a.s]and d['separate_C2_source_classes_still_required_for_profile']==14
prepath=W/(stem+'.prelaunch_verified.json');pre=read(prepath);bind(pre)
assert pre['status']=='PASS_REVIEWED_CONTROLLED_COMBINED_SMALL_CORNER_PROFILE_PRELAUNCH'
prod=d['producer'];checks=d['independent_checks']
assert prod['status']=='COMPLETE'and prod['profile']==d['profile']
assert all(checks[k]['status']=='PASS'for k in ['scope','literal','stream_join'])
for k in ['raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','proper_biset_retracts','wrong_H1','wrong_H2','square_zero','positive_H3','analytic_scope_gates']:
 assert prod[k]==checks['scope'][k],k
assert prod['biset_state_orbits']==sum(prod[k]for k in ['proper_biset_retracts','wrong_H1','wrong_H2','retained'])
assert prod['retained']==prod['square_zero']+prod['positive_H3']==checks['literal']['records']==checks['stream_join']['retained_literal_categories_matched']
assert prod['biset_state_orbits']==checks['stream_join']['action_orbits_read']
for k in ['square_zero','positive_H3']:assert prod[k]==checks['literal'][k]
assert prod['unexcluded']==checks['literal']['unexcluded_records']==0
exits=[]
for item in d['files']:
 if item['path'].endswith('.exit.json'):
  record=read(item['path']);assert record.get('observed_exit_code',record.get('returncode'))==0;exits.append(item)
assert len(exits)==4
assert d['profile']==[10,4,4]
assert d['source_class_partition']['all']==157131
assert d['source_class_partition']['graph_whole_source']==62093
assert d['source_class_partition']['semicentral_after_graph']==21946
assert d['source_class_partition']['integral_pair_after_previous']==31760
assert d['source_class_partition']['finite_source_classes']==41332
assert len(d['source_class_partition']['retained_source_indices'])==41332
c2path=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2/complete_scope_independent_review_bindings.json')
c2=read(c2path);bind(c2)
assert c2['status']=='PASS_C2_SOURCE18_COMPLETE_JOIN_AND_INDEPENDENT_REFEREE_BINDINGS'
full=read(c2['own_complete_scope']['path']);bind(full)
assert full['expected_source_pieces']==full['completed_source_pieces']==34
c2row=next(x for x in full['profiles']if x['profile']==d['profile'])
assert c2row['source_classes']==14 and c2row['retained']==c2row['square_zero']+c2row['positive_H3']==2458
assert (c2row['square_zero'],c2row['positive_H3'])==(2066,392)
assert prod['source_monoids']==157131
assert prod['biset_state_orbits']==10551481 and prod['retained']==1189875
out={'status':'PASS_DERIVED_COMPLETE_ORIENTED_BUDGET_WITH_COMPLETE_SEPARATE_C2_SOURCES',
 'C2_complete_join':info(c2path),'C2_profile_counts':c2row,
 'utc':datetime.now(timezone.utc).isoformat(),'profile':d['profile'],'program':info(Path(__file__)),
 'complete_receipt':info(path),'prelaunch':info(prepath),'observed_zero_exits':exits,
 'proof_section':info(a.proof.resolve()),'producer_exact_counts':prod,'distinct_file_bindings':len(seen),
 'scope':'Proof review is separate from this executable join. Every exact census/analytic/retained/literal/ordered-link total and all source/input/build/closed-execution bindings join. The157131 band and14 C2 source classes exhaust this whole piece in the jointly oriented22-budget scope; it is not independently asserted for the unrestricted ordered profile.'}
destination=a.out.resolve();destination.parent.mkdir(parents=True,exist_ok=True)
with destination.open('x')as f:f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps({'status':out['status'],'profile':d['profile'],'distinct_file_bindings':len(seen),'biset_orbits':prod['biset_state_orbits'],'retained':prod['retained']}))
