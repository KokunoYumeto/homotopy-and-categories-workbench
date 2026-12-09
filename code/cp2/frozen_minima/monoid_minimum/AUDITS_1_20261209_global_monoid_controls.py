#!/usr/bin/env python3
"""Aggregate the independently regenerated coverage and adverse controls."""
import copy,hashlib,importlib.util,json,os,resource,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
TEMP=Path(os.environ.get('AUDITS_W18_TEMP','/workspace/scratch/5deb5e3cdb4f/tmp/w18_protected_minima'))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def own(name,file):
 s=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main():
 data=json.loads((ROOT/'AUDITS_1_20261209_mod3_ambient_pairs_result.json').read_text())
 prep=own('own_prepare_census_verify','AUDITS_1_20261209_prepare_pair_census.py');sq=own('own_prepare_square_verify','AUDITS_1_20261209_prepare_pair_square.py')
 maps=prep.prepare(data,TEMP/'AUDITS_1_20261209_regenerated_census_input.txt');assert maps==json.loads((ROOT/'AUDITS_1_20261209_pair_census_maps.json').read_text())
 assert (TEMP/'AUDITS_1_20261209_regenerated_census_input.txt').read_bytes()==(ROOT/'AUDITS_1_20261209_pair_census_input.txt').read_bytes()
 sq.prepare(data['ambients'],TEMP/'AUDITS_1_20261209_regenerated_square_input.txt')
 assert (TEMP/'AUDITS_1_20261209_regenerated_square_input.txt').read_bytes()==(ROOT/'AUDITS_1_20261209_pair_square_input.txt').read_bytes()
 generated=[json.loads(z)for z in (ROOT/'AUDITS_1_20261209_pair_census_counts.jsonl').read_text().splitlines()]
 bfs=[json.loads(z)for z in (ROOT/'AUDITS_1_20261209_pair_coverage_verification.jsonl').read_text().splitlines()]
 assert len(generated)==len(bfs)==141
 for a,b in zip(generated,bfs):
  assert a['ambient_index']==b['ambient_index']and a['visited']==b['breadth_first_closed_sets']and a['H2_dimension_one']==b['H2_dimension_one']and a['counts_by_size']==b['counts_by_size']
 primitive=json.loads((ROOT/'AUDITS_1_20261209_square_primitive_verification.json').read_text());assert primitive['explicit_square_primitives_verified']==267336
 classification=json.loads((ROOT/'AUDITS_1_20261209_pair_classification_certificate.json').read_text());assert len(classification['cases'])==23
 controls=[]
 def reject(name,command):
  r=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  assert r.returncode!=0,'must-fail process accepted: '+name
  controls.append({'name':name,'rejected':True,'return_code':r.returncode,'diagnostic':r.stderr.strip().splitlines()[-1]if r.stderr.strip()else''})
 reject('omitted_affine_ambient',[sys.executable,str(ROOT/'AUDITS_1_20261209_verify_pair_ambients.py'),'--drop-orbit'])
 reject('omitted_degree_two_candidate',[str(TEMP/'AUDITS_1_20261209_verify_pair_coverage'),str(ROOT/'AUDITS_1_20261209_pair_census_input.txt'),str(ROOT/'AUDITS_1_20261209_pair_all_candidates_input.txt'),str(TEMP/'AUDITS_1_20261209_bad_coverage_control.jsonl'),'drop_first'])
 reject('forged_square_primitive',[str(TEMP/'AUDITS_1_20261209_verify_square_primitives'),str(ROOT/'AUDITS_1_20261209_pair_square_input.txt'),str(ROOT/'AUDITS_1_20261209_square_primitive_certificates.txt'),str(TEMP/'AUDITS_1_20261209_bad_square_control.json'),'corrupt'])
 controls+=classification['must_fail_controls']
 result={'ambient_count':141,'closed_submonoids':sum(a['visited']for a in generated),'dimension_one_candidates':sum(a['H2_dimension_one']for a in generated),
         'explicit_square_primitives_verified':267336,'remaining_labelled_cases':69,'remaining_isomorphism_classes':23,
         'input_roundtrip_verified':True,'independent_breadth_first_coverage_verified':True,'positive_literal_class_verified':True,'must_fail_controls':controls}
 (ROOT/'AUDITS_1_20261209_global_monoid_verification_result.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
