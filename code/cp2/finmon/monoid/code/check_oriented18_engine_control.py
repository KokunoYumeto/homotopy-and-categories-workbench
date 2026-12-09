#!/usr/bin/env python3
"""Bind the complete17-arrow control and literal high-bit validation of new18 code."""
from pathlib import Path
import gzip,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OLD=Path('/tmp/FINMON_CP2_triangular17_runs/m9_n4_s4_full_retract')
NEW=OUT/'control_m9_n4_s4'
def path(stem,suffix):return Path(str(stem)+suffix)
def read(p):return json.loads(p.read_text())
def digest(p,compressed=False):
 h=hashlib.sha256();length=0
 with (gzip.open(p,'rb') if compressed else p.open('rb')) as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b);length+=len(b)
 return {'sha256':h.hexdigest(),'bytes':length}
def info(p):return {'path':str(p),**digest(p)}

old=read(path(OLD,'.out'));new=read(path(NEW,'.producer.json'));scope=read(path(NEW,'.scope_verified.json'))
assert old['status']==new['status']=='COMPLETE' and scope['status']=='PASS'
keys=['profile','source_monoids','all_target_monoids',
 'raw_right_actions_over_band_forms','right_action_state_orbits',
 'left_action_scopes','raw_left_actions','biset_state_orbits','retained',
 'square_zero','positive_H3','unexcluded','proper_biset_retracts','wrong_H1','wrong_H2',
 'right_DFS_nodes','left_DFS_nodes']
for k in keys:assert old[k]==new[k],(k,old[k],new[k])
assert old['nonprojective_targets_excluding_P5']==new['nonprojective_targets_including_P5']==6
for k in keys:
 if k in scope:assert new[k]==scope[k],k
for k,v in new['analytic_scope_gates'].items():assert v==old['analytic_scope_gates'][k]
assert new['analytic_scope_gates']==scope['analytic_scope_gates']
assert set(old['analytic_scope_gates'])-set(new['analytic_scope_gates'])=={
 'acyclic_target_fixed_state','trivial_right_side','unique_fixed_state'}
streams=[]
for suffix in ['.right_actions.tsv.gz','.left_actions.tsv.gz','.left_scopes.tsv.gz','.certificates.tsv.gz']:
 a,b=path(OLD,suffix),path(NEW,suffix);x,y=digest(a,True),digest(b,True)
 assert x==y,suffix
 streams.append({'suffix':suffix,'old':info(a),'new':info(b),'decompressed':x})
def rows(p):
 with gzip.open(p,'rt') as f:
  header=next(f);out={}
  for line in f:
   z=list(map(int,line.split()));key=tuple(z[:2]);assert key not in out;out[key]=z
 return header,out
ha,a=rows(path(OLD,'.right_scopes.tsv.gz'));hb,b=rows(path(NEW,'.right_scopes.tsv.gz'));assert ha==hb
for k,v in b.items():assert a[k]==v,k
omitted={k:v for k,v in a.items() if k not in b}
assert all(all(x==0 for x in v[2:]) for v in omitted.values())

oldlit=read(path(OLD,'.literal_verified.json'));newlit=read(OUT/'wide_m9_n4_s4.literal_verified.json')
assert oldlit==newlit and newlit['status']=='PASS'
oldp5=read(Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_p5/p5_p5_s8.literal_verified.json'))
newp5=read(OUT/'wide_p5_p5_s8.literal_verified.json');assert oldp5==newp5
high=read(OUT/'wide_controls/controls_verified.json')
assert high['status']=='PASS_HIGH_PAIR_POSITIVE_AND_SIX_NEGATIVE_CONTROLS'
assert high['normalized_dimensions'][1]==140 and high['high_corrupt_cochain_bit']>=128
link=read(path(NEW,'.stream_join_verified.json'));oldlink=read(path(OLD,'.stream_join_verified.json'))
assert link['status']=='PASS'
for k in ['profile','action_orbits_read','retained_literal_categories_matched','reasons','ordered_literal_prefix_sha256']:
 assert link[k]==oldlink[k],k
assert link['right_action_orbits_read']==new['right_action_state_orbits']
assert link['action_orbits_read']==new['biset_state_orbits']
assert link['retained_literal_categories_matched']==new['retained']==newlit['records']

derivations=[]
for filename in ['producer_source_derivation.json','scope_checker_source_derivation.json',
 'literal_checker_source_derivation.json','stream_linker_source_derivation.json']:
 p=OUT/filename;d=read(p);text=Path(d['old_path']).read_text()
 assert hashlib.sha256(text.encode()).hexdigest()==d['old_sha256']
 for c in d['changes']:
  assert text.count(c['old'])==c.get('occurrences',1),(filename,c['old'][:80]);text=text.replace(c['old'],c['new'])
 assert text==Path(d['new_path']).read_text()
 assert hashlib.sha256(text.encode()).hexdigest()==d['new_sha256']
 derivations.append(info(p))
sources=[ROOT/'monoid/code'/x for x in [
 'triangular18_oriented_bisets.cpp','triangular18_oriented_scope_check.cpp',
 'check_literal_bisets18_wide.cpp','join_biset18_streaming.py',
 'oriented18_band_inputs.py','check_literal18_wide_controls.py',
 'check_oriented18_engine_control.py']]
proofs=[ROOT/'monoid'/x for x in ['sections_two_object18_orientation.tex',
 'sections_small_source_oriented.tex','sections_p5_row_independent.tex',
 'sections_seventeen_retract.tex']]
receipt={'status':'PASS_COMPLETE_ORIENTED_ENGINE_CONTROL_AND_WIDE_LITERALS',
 'control_profile':[9,4,4],'new_producer':new,'independent_scope':scope,
 'exact_complete_decompressed_streams':streams,
 'right_scope_comparison':{'new_rows':len(b),'old_rows':len(a),'omitted_old_zero_scope_rows':len(omitted)},
 'literal_control_records':newlit['records']+newp5['records'],
 'high_bit_control':info(OUT/'wide_controls/controls_verified.json'),
 'stream_link':info(path(NEW,'.stream_join_verified.json')),
 'derivations':derivations,'source_and_proof_bindings':[info(p) for p in sources+proofs],
 'receipt_bindings':[info(path(NEW,x)) for x in ['.producer.json','.scope_verified.json']]+[
 info(OUT/'wide_m9_n4_s4.literal_verified.json'),info(OUT/'wide_p5_p5_s8.literal_verified.json')],
 'scope_note':'Validation of the separate band-source engine, S<=8 only. No18-arrow finite profile is claimed complete by this control. C2 sources at9/10 and the P5 nine-state profile require separate engines.'}
(OUT/'engine_control_complete_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'same_literal_records':newlit['records'],
 'same_biset_orbits':new['biset_state_orbits'],'old_zero_scopes_removed':len(omitted)}))
