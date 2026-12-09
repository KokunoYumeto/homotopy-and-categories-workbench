#!/usr/bin/env python3
"""Exact old-scope subsequence control and observed builds for the S9 P5 engine."""
from pathlib import Path
import gzip,hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OLD=Path('/tmp/FINMON_CP2_p5_seventeen/p5_n4_s8')
NEW=OUT/'p5_nine_control_s8';path=lambda p,s:Path(str(p)+s)
def read(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
started=time.monotonic()
derivation_path=OUT/'p5_nine_engine_inputs_derivation.json';deriv=read(derivation_path)
assert deriv['status']=='SEPARATE_P5_NINE_INPUT_COST_AND_SOURCE_DERIVATION'
for d in deriv['source_derivations']:
 text=Path(d['old_path']).read_text();assert hashlib.sha256(text.encode()).hexdigest()==d['old_sha256']
 for z in d['changes']:
  assert text.count(z['old'])==z['occurrences'];text=text.replace(z['old'],z['new'])
 assert text==Path(d['new_path']).read_text() and hashlib.sha256(text.encode()).hexdigest()==d['new_sha256']
for d in deriv['inputs']:
 assert sha(Path(d['source_band_input']))==d['source_band_sha256']
 assert sha(Path(d['input']))==d['input_sha256']
 rows=[list(map(int,x.split())) for x in Path(d['source_band_input']).read_text().splitlines()]
 assert Path(d['input']).read_text()==''.join(' '.join(map(str,x[3:]))+'\n' for x in rows)
for d in deriv['proofs']:assert sha(Path(d['path']))==d['sha256']
prod=read(path(NEW,'.producer.json'));scope=read(path(NEW,'.scope_verified.json'))
literal=read(path(NEW,'.literal_verified.json'));link=read(path(NEW,'.stream_join_verified.json'))
assert prod['status']=='COMPLETE' and scope['status']==literal['status']==link['status']=='PASS'
assert prod['unexcluded']==literal['unexcluded_records']==0
for k in ['raw_actions','state_orbits','wrong_H1','wrong_H2','right_normal_forms','analytic_scope_gates']:
 assert prod[k]==scope[k],k
assert prod['square_zero']==scope['retained_zero_square']==literal['square_zero']
assert prod['positive_H3']==scope['retained_positive_H3']==literal['positive_H3']
assert prod['retained']==literal['records']==link['retained_literal_categories_matched']
assert prod['state_orbits']==link['action_orbits_read']
oldrows={}
for line in path(OLD,'.scope.jsonl').read_text().splitlines():
 r=json.loads(line);key=(r['right_index'],r['monoid_index']);assert key not in oldrows;oldrows[key]=r
newrows={}
for line in path(NEW,'.scope.jsonl').read_text().splitlines():
 r=json.loads(line);key=(r['right_index'],r['monoid_index']);assert key not in newrows;newrows[key]=r
 assert r==oldrows[key],key
expected_rights={x['right_index'] for x in deriv['inputs'][0]['exact_centralizer_counts']}
assert len(expected_rights)==24
expected_targets={k[1] for k in oldrows}
assert len(expected_targets)==6 and set(newrows)=={(r,t) for r in expected_rights for t in expected_targets}
action_hash=hashlib.sha256();cert_hash=hashlib.sha256();actions=certs=0
with gzip.open(path(OLD,'.actions.tsv.gz'),'rt') as oa,gzip.open(path(OLD,'.certificates.tsv.gz'),'rt') as oc,gzip.open(path(NEW,'.actions.tsv.gz'),'rt') as na,gzip.open(path(NEW,'.certificates.tsv.gz'),'rt') as nc:
 ah=next(oa);ch=next(oc);assert ah==next(na) and ch==next(nc)
 action_hash.update(ah.encode());cert_hash.update(ch.encode())
 for line in oa:
  z=line.rstrip('\n').split('\t');assert len(z)==8
  cert=next(oc) if int(z[4])>=2 else None
  if int(z[0]) not in expected_rights:continue
  assert line==next(na),'action subsequence differs';actions+=1;action_hash.update(line.encode())
  if cert is not None:
   assert cert==next(nc),'literal certificate subsequence differs';certs+=1;cert_hash.update(cert.encode())
 assert next(oc,None) is next(na,None) is next(nc,None) is None
assert actions==prod['state_orbits'] and certs==prod['retained']
for d in link['inputs'].values():assert sha(Path(d['path']))==d['sha256']
buildroot=OUT/'p5_nine_reproducible_builds';buildroot.mkdir(exist_ok=True)
builds=[]
for basename in ['p5_nine_bisets','p5_nine_scope_check']:
 source=ROOT/'monoid/code'/(basename+'.cpp');binary=buildroot/basename;live=Path('/tmp')/basename
 command=['c++','-std=c++17','-O2',str(source.relative_to(ROOT.parent)),'-lz','-o',str(binary)]
 before=info(source);z=subprocess.run(command,cwd=ROOT.parent,capture_output=True,text=True)
 assert z.returncode==0,(command,z.stderr);assert info(source)==before
 assert sha(binary)==sha(live),basename
 builds.append({'command':command,'observed_exit_code':z.returncode,'source_before':before,
  'independent_binary':info(binary),'live_binary':info(live)})
result={'status':'PASS_COMPLETE_P5_NINE_ENGINE_EIGHT_STATE_CONTROL_AND_BUILDS',
 'control_profile':[5,4,8],'old_scope_rows_matched':len(newrows),
 'exact_subsequence_actions':actions,'exact_subsequence_certificates':certs,
 'filtered_action_uncompressed_sha256':action_hash.hexdigest(),
 'filtered_certificate_uncompressed_sha256':cert_hash.hexdigest(),
 'producer':prod,'independent_scope':scope,'independent_literal':literal,'independent_exact_link':link,
 'source_and_input_derivation':info(derivation_path),'builds':builds,
 'cup_header':info(ROOT/'converse/scope18/cup18_producer.hpp'),
 'literal_checker':info(ROOT/'monoid/code/check_literal_bisets18_wide.cpp'),
 'literal_checker_binary':info(Path('/tmp/check_literal_bisets18_wide')),
 'stream_linker':info(ROOT/'monoid/code/join_biset_streams18.py'),
 'bound_closed_files':[info(path(p,s)) for p in [OLD,NEW] for s in ['.actions.tsv.gz','.certificates.tsv.gz','.scope.jsonl']]+
  [info(path(NEW,s)) for s in ['.producer.json','.scope_verified.json','.literal_verified.json','.stream_join_verified.json']],
 'program':info(Path(__file__)),'seconds':time.monotonic()-started,
 'scope_note':'This is the complete17-arrow S8 regression of the separately reviewed S9 engine, not an18-arrow exclusion.'}
(OUT/'p5_nine_engine_control_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'actions':actions,'literal_certificates':certs,'observed_builds':len(builds)}),flush=True)
