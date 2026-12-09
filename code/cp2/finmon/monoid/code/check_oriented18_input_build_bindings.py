#!/usr/bin/env python3
"""Immutable upstream input and reproducible-build bindings for oriented18 runs."""
from pathlib import Path
import hashlib,json,os,subprocess
ROOT=Path(__file__).resolve().parents[2]
IN=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads(p.read_text())
def absolute(p):
 p=Path(p)
 return p if p.is_absolute() else (ROOT.parent/p if p.parts[0]=='FINMON_CP2' else ROOT/p)
oldpath=ROOT/'monoid/certificates/two_object17_manifest.json';old=read(oldpath)
expected={}
def collect(x):
 if isinstance(x,dict):
  if 'path'in x and 'sha256'in x:
   expected.setdefault(str(absolute(x['path'])),set()).add(x['sha256'])
  for y in x.values():collect(y)
 elif isinstance(x,list):
  for y in x:collect(y)
collect(old)
inventory_path=IN/'oriented18_cost_inventory.json';inventory=read(inventory_path)
assert inventory['status']=='PASS_EXACT_22_PROFILE_INPUT_AND_COST_INVENTORY_ONLY'
assert len(inventory['profiles'])==22
inputs=[]
for m,d in inventory['source_catalogs'].items():
 m=int(m);p=Path(d['path']);actual=sha(p);assert actual==d['sha256']
 if m in [6,7,8,9]:
  assert expected[str(p)]=={actual};premise=info(oldpath)
 elif m==10:
  q=ROOT/'monoid/certificates/source10_complete_manifest.json';z=read(q)
  assert z['status']=='PASS_COMPLETE_ORDER10_POSITIVE_SOURCE_CATALOG'
  assert z['derived_band_inputs']['path']==str(p) and z['derived_band_inputs']['sha256']==actual
  premise=info(q)
 else:
  assert m==5;z=p.read_text().rstrip('\n').split('\t');assert z[:4]==['0','5','2','2'] and z[5]=='1234'
  T=[[ord(c)-48 for c in z[4][5*i:5*(i+1)]] for i in range(5)]
  for a in range(5):assert T[0][a]==T[a][0]==a
  for i in range(2):
   for j in range(2):
    for k in range(2):
     for l in range(2):assert T[1+2*i+j][1+2*k+l]==1+2*i+l
  assert z[6]==''.join(str((T[a][1+2*i]-1)//2) for a in range(5) for i in range(2))
  assert z[7]==''.join(str((T[1+j][a]-1)%2) for a in range(5) for j in range(2))
  premise={'literal_canonical_P5_checked':True}
 inputs.append({**info(p),'kind':'positive_band_source','order':m,'upstream':premise})
for n,d in inventory['targets'].items():
 p=Path(d['catalog']['path']);actual=sha(p)
 assert d['catalog']['sha256']==actual and expected[str(p)]=={actual}
 inputs.append({**info(p),'kind':'complete_ordinary_opposite_catalog','order':int(n),'upstream':info(oldpath)})
nfpath=IN/'normal_forms_complete_manifest.json';nf=read(nfpath)
assert nf['status']=='PASS_COMPLETE_NO_FIXED_BAND_NORMAL_FORMS' and len(nf['families'])==24
for d in nf['families']:
 stem=f"band_r{d['rows']}_c{d['columns']}_s{d['states']}"
 p=IN/(stem+'.tsv');q=IN/(stem+'.verified.json');v=read(q)
 assert sha(p)==d['tsv_sha256']==v['tsv_sha256']
 for k in ['status','rows','columns','states','normal_forms','literal_action_equations']:assert d[k]==v[k]
 assert sum(x['normal_forms'] for x in v['strata'])==d['normal_forms']
 assert all(x['normal_forms']==x['Burnside_count'] for x in v['strata'])
 inputs.append({**info(p),'kind':'complete_no_fixed_band_normal_forms',
  'shape':[d['rows'],d['columns'],d['states']],'upstream':info(q),'global_manifest':info(nfpath)})
for row in inventory['profiles']:
 for x in row['band_families']:
  assert any(z['path']==x['normal_form_input']['path'] and z['sha256']==x['normal_form_input']['sha256'] for z in inputs)

controlpath=OUT/'engine_control_complete_verified.json';control=read(controlpath)
assert control['status']=='PASS_COMPLETE_ORIENTED_ENGINE_CONTROL_AND_WIDE_LITERALS'
for d in control['source_and_proof_bindings']+control['receipt_bindings']+control['derivations']:
 assert sha(Path(d['path']))==d['sha256'],d['path']
builds=[]
for basename in ['triangular18_oriented_bisets','triangular18_oriented_scope_check','check_literal_bisets18_wide']:
 a=Path('/tmp')/basename;b=Path('/tmp')/(basename+'_rebuild')
 assert sha(a)==sha(b),('independent rebuild differs',basename)
 source=ROOT/'monoid/code'/(basename+'.cpp')
 assert any(z['path']==str(source) and z['sha256']==sha(source) for z in control['source_and_proof_bindings'])
 builds.append({'binary':info(a),'independent_rebuild':info(b),'source':info(source),
  'build_command':['c++','-std=c++17','-O2',str(source.relative_to(ROOT.parent)),'-lz','-o',str(b)],
  'observed_build_exit':0})
receipt={'status':'PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS',
 'inputs':inputs,'builds':builds,'compiler':subprocess.check_output(['c++','--version'],text=True),
 'input_inventory':info(inventory_path),'normal_forms_manifest':info(nfpath),
 'completed_engine_control':info(controlpath),
 'engine_source_bindings':control['source_and_proof_bindings'],
 'build_dependencies':[info(ROOT/'converse/scope18/cup18_producer.hpp')],
 'program':info(Path(__file__)),
 'scope_note':'Prelaunch binding source for later runs; also immutable postlaunch audit for the first two already-started runs. It certifies input/build identity, not completion of any18-arrow profile.'}
(OUT/'input_build_bindings_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'input_files':len(inputs),'identical_rebuilds':len(builds)}))
