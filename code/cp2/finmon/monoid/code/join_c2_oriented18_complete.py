#!/usr/bin/env python3
"""Complete34-piece C2 source scope with the independent core/JSON link audit."""
from pathlib import Path
import collections,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
donepath=OUT/'bisets_all_complete_verified.json';done=read(donepath)
assert done['status']=='PASS_ALL34_REQUIRED_EIGHTEEN_C2_SOURCE_PIECES'
expected={(9,i,n,s) for i in [0,1] for n,s in [(3,6),(4,5),(5,4)]}
expected|={(10,i,n,s) for i in range(14) for n,s in [(3,5),(4,4)]}
assert len(expected)==34
groups={};seen=set();piece_refs=[]
for d in done['pieces']:
 p=Path(d['path']);assert sha(p)==d['sha256'];x=read(p)
 assert x['status']=='PASS_COMPLETE_C2_SOURCE_BISET_PIECE'
 m,n,s=x['profile'];key=(m,x['source_index'],n,s);assert key in expected and key not in seen;seen.add(key)
 prod=x['producer'];scope=x['independent_checks']['scope'];literal=x['independent_checks']['literal'];link=x['independent_checks']['stream_join']
 assert prod['status']=='COMPLETE' and scope['status']==literal['status']==link['status']=='PASS'
 assert not prod['analytic_scope_gates'] and not scope['analytic_scope_gates']
 for k in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms']:assert prod[k]==scope[k],key
 assert prod['state_orbits']==prod['wrong_H1']+prod['wrong_H2']+prod['retained']==link['action_orbits_read']
 assert prod['retained']==prod['square_zero']+prod['positive_H3']==literal['records']==link['retained_literal_categories_matched']
 assert prod['square_zero']==scope['retained_zero_square']==literal['square_zero']
 assert prod['positive_H3']==scope['retained_positive_H3']==literal['positive_H3']
 assert prod['unexcluded']==literal['unexcluded_records']==0
 for f in x['files']:assert sha(Path(f['path']))==f['sha256'],f['path']
 for f in link['inputs'].values():assert sha(Path(f['path']))==f['sha256'],f['path']
 z=groups.setdefault((m,n,s),collections.Counter());z['source_classes']+=1
 for k in ['raw_actions','state_orbits','retained','square_zero','positive_H3','wrong_H1','wrong_H2']:z[k]+=prod[k]
 piece_refs.append(info(p))
assert seen==expected
controlpath=Path(done['control_receipt']['path']);assert sha(controlpath)==done['control_receipt']['sha256'];control=read(controlpath)
assert control['status']=='PASS_ALL_FOUR_EXACT_OLD_C2_CONTROLS' and len(control['controls'])==4
for d in control['controls']:
 assert sha(Path(d['path']))==d['sha256'];x=read(Path(d['path']))
 assert x['exact_old_control']['status']=='PASS_EXACT_OLD_COUNTS_CERTIFICATE_BYTES_AND_REINDEXED_ACTION_STREAM'
prepath=Path(done['prelaunch']['path']);assert sha(prepath)==done['prelaunch']['sha256'];pre=read(prepath)
assert pre['status']=='PASS_COMPLETE_C2_INPUT_BINDINGS_AND_OBSERVED_REPRODUCIBLE_BUILDS'
for d in pre['frozen_dependencies']:assert sha(Path(d['path']))==d['sha256'],d['path']
for b in pre['builds']:
 assert b['observed_exit_code']==0
 for k in ['source','independent_binary','live_binary']:
  d=b[k];assert sha(Path(d['path']))==d['sha256']
 assert b['independent_binary']['sha256']==b['live_binary']['sha256']
auditpath=ROOT/'converse/scope18/c2_input_json_links_verified.json';audit=read(auditpath)
assert str(audit['status']).startswith('PASS'),audit['status']
catalogpath=ROOT/'monoid/certificates/source10_complete_manifest.json';catalog=read(catalogpath)
assert catalog['status']=='PASS_COMPLETE_ORDER10_POSITIVE_SOURCE_CATALOG' and catalog['nontrivial_minimal_group_classes']==14
acts_path=OUT/'full_source_acts_independent_verified.json';acts=read(acts_path)
assert acts['status']=='PASS_ALL34_C2_FULL_SOURCE_RIGHT_ACT_INPUTS' and len(acts['families'])==34
for family in acts['families']:
 p=Path(family['receipt']['path']);assert sha(p)==family['receipt']['sha256']
result={'status':'PASS_COMPLETE_REQUIRED_C2_SOURCE18_SCOPE_AND_INPUT_JOIN',
 'expected_source_pieces':34,'completed_source_pieces':len(seen),
 'profiles':[{'profile':list(k),**dict(v)} for k,v in sorted(groups.items())],
 'totals':dict(sum(groups.values(),collections.Counter())),
 'piece_receipts':piece_refs,'all_piece_pointer':info(donepath),
 'exact_old_controls':info(controlpath),'observed_build_prelaunch':info(prepath),
 'independent_ideal_JSON_TSV_core_stabilizer_audit':info(auditpath),
 'complete_source10_catalog':info(catalogpath),'independent_full_source_acts':info(acts_path),
 'program':info(Path(__file__)),
 'scope_note':'All nontrivial-minimal-group positive source classes at orders9/10 in the required jointly oriented18 budgets. The corresponding band-source pieces and full22-profile join remain separate.'}
(OUT/'complete_scope_join_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'totals':result['totals']}),flush=True)
