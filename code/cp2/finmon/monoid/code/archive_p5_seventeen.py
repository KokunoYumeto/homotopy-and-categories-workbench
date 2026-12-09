#!/usr/bin/env python3
"""Join the four complete fresh P5-source seventeen-arrow scopes.

This publication script checks existing complete receipts; it does not
promote a producer prefix. All streams are new work from this project.
"""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parent
RUN=Path('/tmp/FINMON_CP2_p5_seventeen')
DEST=ROOT/'certificates/p5_seventeen'
DEST.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
profiles=[];aggregate={};files=[]
for n,s in [(4,8),(6,6),(7,5),(8,4)]:
 stem=f'p5_n{n}_s{s}'
 a=read(RUN/(stem+'.out'))
 b=read(RUN/(stem+'.scope_verified.json'))
 c=read(RUN/(stem+'.literal_verified.json'))
 d=read(RUN/(stem+'.stream_join_verified.json'))
 assert a['status']=='COMPLETE' and b['status']==c['status']==d['status']=='PASS'
 assert a['profile']==b['profile']==d['profile']==[5,n,s]
 for key in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:
  assert a[key]==b[key],(stem,key)
 assert a['square_zero']==b['retained_zero_square']==c['square_zero']
 assert a['positive_H3']==b['retained_positive_H3']==c['positive_H3']
 assert a['retained']==c['records']==d['retained_literal_categories_matched']
 assert a['state_orbits']==d['action_orbits_read']
 assert a['unexcluded']==c['unexcluded_records']==0
 for key in ['raw_actions','state_orbits','retained','square_zero','positive_H3','wrong_H1','wrong_H2']:
  aggregate[key]=aggregate.get(key,0)+a[key]
 for key in ['associativity_equations','cocycle_equations','primitive_equations']:
  aggregate[key]=aggregate.get(key,0)+c[key]
 profiles.append({'profile':[5,n,s],'producer':a,'independent_scope':b,'independent_literal':c,'independent_exact_linkage':d})
 for p in sorted(RUN.glob(stem+'.*')):
  if not p.is_file():continue
  q=DEST/p.name
  if q.exists() or q.is_symlink():assert digest(q)==digest(p),(q,'different existing bytes')
  else:q.symlink_to(p.resolve())
  files.append({'path':str(q.relative_to(BASE)),'bytes':p.stat().st_size,'sha256':digest(p)})
codes=['p5_seventeen_targets.cpp','p5_seventeen_scope_check.cpp','p5_eight_corner_inputs.py','p5_eight_corner.cpp','p5_eight_corner_check.cpp','join_biset_streams.py','archive_p5_seventeen.py']
external={}
for name,rel in [('literal_checker','code/check_p5_bisets_all_sizes.cpp'),('cup_producer','code/linear17_cup_producer.hpp')]:
 external[name]={'path':rel,'sha256':digest(BASE/rel)}
manifest={'status':'COMPLETE_FOUR_P5_SOURCE_SEVENTEEN_PROFILES','profiles':profiles,'aggregate':aggregate,'files':files,'source_codes':{name:digest(ROOT/'code'/name) for name in codes},'external_dependencies':external,'scope_theorems':['CP2:A-mixed-five-reductions','CP2:A-P5-eight-corner-scope','CP2:A-rectangular-band-act-normal-forms'],'scope_note':'These four positive-source profiles are complete. This manifest does not assert completion of every two-object seventeen-arrow profile.'}
(DEST/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'status':manifest['status'],'aggregate':aggregate,'files':len(files)},indent=2))
