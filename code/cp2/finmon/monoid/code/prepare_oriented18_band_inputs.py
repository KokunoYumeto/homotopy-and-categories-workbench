#!/usr/bin/env python3
"""Derive and execute new no-fixed-state rectangular-band normal forms.

Only singleton core-orbit types are omitted, by the reviewed positive-source
orientation lemma. Every retained stratum has literal and Burnside checks.
Earlier all-state input files are never modified.
"""
from pathlib import Path
import hashlib,json,os,subprocess
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
OUT.mkdir(parents=True,exist_ok=True)
old=(C/'triangular_band_inputs.py').read_text()
prefix=old[:old.index('\nnormal_receipts=[]')]
prefix=prefix.replace('Fresh complete rectangular-band right-act normal forms and source coordinates.','Fresh complete no-fixed-state rectangular-band right-act normal forms.')
prefix=prefix.replace("OUT=Path('/tmp/FINMON_CP2_triangular_inputs')",f"OUT=Path('{OUT}')")
assert prefix.count('parts=partitions(c);')==1
prefix=prefix.replace('parts=partitions(c);','parts=[p for p in partitions(c) if max(p)>0];')
tail=r'''
families=sorted({(2,2,s) for s in range(4,10)} |
               {(r,c,s) for r,c in [(2,3),(3,2)] for s in range(4,9)} |
               {(r,c,s) for r,c in [(2,4),(4,2)] for s in range(4,7)} |
               {(3,3,s) for s in [4,5]})
receipts=[form_data(r,c,s) for r,c,s in families]
controls=[]
old_roots=[Path('/tmp/FINMON_CP2_triangular_inputs'),
           Path('/tmp/FINMON_CP2_triangular17_inputs'),
           Path('/tmp/FINMON_CP2_positive_nine')]
for r,c,s in families:
 stem=f'band_r{r}_c{c}_s{s}'
 fresh={tuple(map(int,line.split()[3:])) for line in (OUT/(stem+'.tsv')).read_text().splitlines()}
 for folder in old_roots:
  p=folder/(stem+'.tsv')
  if not p.exists():continue
  previous={tuple(map(int,line.split()[3:])) for line in p.read_text().splitlines() if int(line.split()[2])==0}
  assert fresh==previous,(stem,str(p))
  controls.append({'shape':[r,c,s],'previous_input':str(p),
     'previous_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
     'literal_no_fixed_subset_count':len(fresh),'status':'PASS_EXACT_LITERAL_MAP_SET'})
result={'status':'PASS_COMPLETE_NO_FIXED_BAND_NORMAL_FORMS',
 'families':receipts,'exact_previous_subset_controls':controls,
 'scope_theorem':'CP2:A-two-object-positive-orientation',
 'scope_note':'All and only no-global-fixed-state right acts of each stated band; no finite biset exclusion claimed.',
 'seconds':time.monotonic()-start}
(OUT/'normal_forms_complete_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'families':len(receipts),'previous_controls':len(controls),'seconds':result['seconds']}))
'''
new=C/'oriented18_band_inputs.py';new.write_text(prefix+tail)
(OUT/'normal_form_source_derivation.json').write_text(json.dumps({
 'status':'EXACT_SEPARATE_DERIVATION','old_source':str(C/'triangular_band_inputs.py'),
 'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_source':str(new),
 'new_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),
 'mathematical_change':'Exclude singleton core partitions; enumerate every remaining count vector and transient tuple multiset with full literal signature/Burnside checks.'},indent=2)+'\n')
mapping=ROOT/'outputs/external_working_files.json';a=json.loads(mapping.read_text())
if not any(v['path']==str(OUT) for v in a['roots']):
 a['roots'].append({'path':str(OUT),'archive_prefix':'monoid/certificates/two18_inputs',
  'purpose':'New complete no-fixed-state band normal forms and source input bindings for the jointly oriented eighteen-arrow scope; no unfinished census is a premise.'})
 q=mapping.with_suffix('.monoid_new');q.write_text(json.dumps(a,indent=2)+'\n');os.replace(q,mapping)
subprocess.run(['python',str(new)],cwd=ROOT,check=True)
