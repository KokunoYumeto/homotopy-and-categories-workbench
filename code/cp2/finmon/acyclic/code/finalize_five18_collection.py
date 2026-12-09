#!/usr/bin/env python3
"""Fresh no-import full962-profile scope/receipt/source/stream join for five18."""
from pathlib import Path
from collections import Counter
import datetime,gzip,hashlib,json,re,time
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic';BASE=Path('/workspace/library-files/FINMON_CP2_work/multiobject18');WORK=BASE/'five18_v3_run001';SCOPE=Path('/workspace/library-files/FINMON_CP2_work/five18_scope')
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def digest_record(path):return {'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}
def verify_bound(item):
 p=Path(item['path']);assert p.is_file()and sha(p)==item['sha256']and p.stat().st_size==item['bytes']
def recursive_bounds(value):
 if isinstance(value,dict):
  if set(['path','sha256','bytes'])<=set(value):verify_bound(value)
  else:
   for v in value.values():recursive_bounds(v)
 elif isinstance(value,list):
  for v in value:recursive_bounds(v)
def main():
 start=time.monotonic();manifest_path=WORK/'run_manifest.json';manifest=json.loads(manifest_path.read_text());manifest_hash=sha(manifest_path)
 assert manifest['status']=='FROZEN_FIVE18_V3_RUN_SCOPE'and manifest['arrows']==18 and manifest['objects']==5 and manifest['profiles']==962
 binding=manifest['bindings'];recursive_bounds(binding)
 for name,expected in binding['source_sha256'].items():assert sha(ROOT/name)==expected
 ledger_path=SCOPE/'residual_profiles_v3.tsv';assert binding['profile_ledger']['path']==str(ledger_path)
 rows=[list(map(int,l.split()))for l in ledger_path.read_text().splitlines()];assert len(rows)==len({tuple(h)for h in rows})==962
 for h in rows:assert len(h)==25 and sum(h)==18
 scope_audit_path=ROOT/'converse/scope18/five18_scope_independent_audit.json';audit=json.loads(scope_audit_path.read_text())
 assert audit['status']=='PASS_INDEPENDENT_FULL_SCOPE_PREDICATES_AND_TREE_SUPPLEMENT'
 assert audit['canonical_profiles']==200737 and audit['proved_profiles']==199771 and audit['residual_profiles']==966
 assert audit['checker_source_sha256']==sha(ROOT/'converse/scope18/check_five18_scope.py')
 for name,expected in audit['source_and_proof_sha256'].items():assert sha(ROOT/name)==expected
 for name,expected in audit['frozen_inputs_sha256'].items():assert sha(SCOPE/name)==expected
 oldrows=[list(map(int,l.split()))for l in(SCOPE/'residual_profiles_v2.tsv').read_text().splitlines()]
 supplement_path=SCOPE/'pendant_supplement.json';supp=json.loads(supplement_path.read_text());cut={r['previous_residual_index']:r['profile']for r in supp['proof_rows']}
 assert len(cut)==4 and len(oldrows)==966
 for i,h in cut.items():assert oldrows[i]==h
 assert rows==[h for i,h in enumerate(oldrows)if i not in cut]
 assert supp['new_ledger_sha256']==sha(ledger_path)and supp['original_ledger_sha256']==sha(SCOPE/'residual_profiles_v2.tsv')
 pendant_path=ROOT/'converse/scope18/pendant18_supplements_independent.json';pendant=json.loads(pendant_path.read_text());assert pendant['status']=='PASS_EXACT_BOTH_PENDANT_SUPPLEMENTS'
 assert pendant['five18_previous_full_audit_sha256']==sha(scope_audit_path)
 ps=next(r for r in pendant['records']if r['objects']==5);assert ps['supplement_receipt_sha256']==sha(supplement_path)and ps['new_ledger_sha256']==sha(ledger_path)and ps['full_previous_scope_independent_audit']is True
 assert {int(q.name[8:12])for q in WORK.glob('profile_*.complete.json')}==set(range(962))
 assert not list((WORK/'failures').glob('*.json')),'This first collection should have no unreviewed failure event'
 totals=Counter();records=[]
 for index,h in enumerate(rows):
  p=WORK/f'profile_{index:04d}.complete.json';r=json.loads(p.read_text());assert r['status']=='CHECKED_COMPLETE'and r['index']==index and r['profile']==h
  assert r['manifest_path']==str(manifest_path)and r['manifest_sha256']==manifest_hash and r['profile_ledger_sha256']==sha(ledger_path)
  assert r['source_sha256']==binding['source_sha256']and r['binary_sha256']==binding['producer_binary']['sha256']and r['checker_binary_sha256']==binding['checker_binary']['sha256']and r['proof_sha256']==binding['scope_proof']['sha256']
  marker_path=Path(r['producer_marker']['path']);verify_bound(r['producer_marker']);assert marker_path.name=='producer_complete.json'and marker_path.parent.parent==WORK/'attempts'
  assert re.fullmatch(f'profile_{index:04d}_attempt_[0-9]+',marker_path.parent.name)
  marker=json.loads(marker_path.read_text());assert marker['status']=='PRODUCER_CLOSED_EXIT_ZERO'and marker['index']==index and marker['profile']==h and marker['manifest_sha256']==manifest_hash
  launch=json.loads((marker_path.parent/'launch.json').read_text());assert launch['index']==index and launch['profile']==h and launch['manifest_sha256']==manifest_hash
  assert launch['command']==[str(BASE/'multiobject18_bisets'),'/dev/stdout',str(ROOT/'outputs/monoid_census'),str(ledger_path),str(index),str(index+1),'18','5']
  assert json.loads((marker_path.parent/'generator_exit.json').read_text())['returncode']==0
  stderr=marker_path.parent/'generator.stderr';assert marker['generator_stderr']==str(stderr)and sha(stderr)==marker['generator_stderr_sha256']
  lines=stderr.read_text().splitlines();assert lines[-1].startswith('COMPLETE_PROFILE_RANGE ')
  counts={k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',lines[-1])};assert counts==marker['generator']==r['generator']
  assert counts['first']==index and counts['last']==index+1 and counts['source_profiles']==962 and counts['arrows']==18 and counts['objects']==5 and counts['distributions']==1
  cert=marker_path.parent/'certificates.tsv.gz';assert str(cert)==r['certificate_file']==marker['certificate_file']
  digest=sha(cert);assert digest==r['certificate_gzip_sha256']==marker['certificate_gzip_sha256']
  literal_sha=hashlib.sha256();literal_bytes=literal_count=0;reasons=Counter()
  with gzip.open(cert,'rb')as f:
   header=f.readline();assert header==HEADER;literal_sha.update(header);literal_bytes+=len(header)
   for line in f:
    assert line.endswith(b'\n');fields=line.rstrip(b'\n').split(b'\t');assert len(fields)==6 and len(fields[0])==len(fields[1])==18 and len(fields[2])==324
    actual=[0]*25
    for a,b in zip(fields[0],fields[1]):
     i,j=a-48,b-48;assert 0<=i<5 and 0<=j<5;actual[5*i+j]+=1
    assert actual==h;reason=int(fields[3]);assert reason in(2,3,4);reasons[reason]+=1
    literal_sha.update(line);literal_bytes+=len(line);literal_count+=1
  info={'uncompressed_sha256':literal_sha.hexdigest(),'uncompressed_bytes':literal_bytes,'records':literal_count}
  assert info==marker['stream_info']and all(r[k]==v for k,v in info.items())
  for key in['checker_stdout','checker_stderr']:verify_bound(r[key])
  sout=Path(r['checker_stdout']['path']);serr=Path(r['checker_stderr']['path']);assert sout.parent==serr.parent and sout.parent.parent==marker_path.parent/'checks'
  checked=json.loads(sout.read_text());assert checked==r['checker']and checked['status']=='PASS'
  check_exit=json.loads((sout.parent/'exit.json').read_text());assert check_exit['returncode']==0 and check_exit['input_sha256']==digest and check_exit['checker_binary_sha256']==binding['checker_binary']['sha256']
  assert literal_count==checked['records']==counts['hom_orbit_candidates_written']
  assert reasons[2]==checked['square_zero']==counts['square_zero']and reasons[3]==checked['positive_H3']==counts['third_positive']and reasons[4]==checked['unexcluded_records']==counts['surviving']==0
  for key in['corner_representative_tables','normalized_associative_tables','H1zero_H2one_candidates','biset_arrays','nodes']:totals[key]+=counts[key]
  for key in['records','square_zero','positive_H3','unexcluded_records','associativity_equations','cocycle_equations','primitive_equations']:totals[key]+=checked[key]
  records.append({'index':index,'profile':h,'receipt_sha256':sha(p),'producer_marker_sha256':sha(marker_path),'certificate_gzip_sha256':digest,**info,'generator':counts,'checker':checked})
  if(index+1)%100==0:print(json.dumps({'checked_profiles':index+1,'literal_records':totals['records'],'seconds':time.monotonic()-start}),flush=True)
 summary_files=list(WORK.glob('summary_*.json'));assert len(summary_files)==1;summary=json.loads(summary_files[0].read_text());assert summary['status']=='COMPLETE_REQUESTED_PROFILES'and summary['requested_profiles']==summary['checked_profiles']==962 and summary['failed_profiles']==[]and summary['manifest_sha256']==manifest_hash
 assert summary['literal_records']==totals['records']and summary['weighted_tables']==totals['corner_representative_tables']and summary['unexcluded_records']==totals['unexcluded_records']==0
 out={'status':'PASS_COMPLETE_FIVE18_COLLECTION_AND_SCOPE','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'canonical_profiles':200737,'proved_profiles':199775,'required_finite_profiles':962,'checked_finite_profiles':len(records),'literal_records':totals['records'],'weighted_tables':totals['corner_representative_tables'],'unexcluded_records':totals['unexcluded_records'],'totals':dict(totals),'scope_dependencies':[digest_record(scope_audit_path),digest_record(pendant_path),digest_record(supplement_path)],'source_and_build_manifest':digest_record(manifest_path),'profile_ledger':digest_record(ledger_path),'run_summary':digest_record(summary_files[0]),'finalizer_source':digest_record(Path(__file__)),'scope':'Complete no-import962-row join: prior independently rebuilt200737-row arithmetic scope plus28 tree and4 pendant proof removals; every exact residual row has closed producer and independent literal scalar receipt. Full compressed/decompressed hashes, literal matrices/reasons, footer/counter equality and actual source/proof/catalog bindings checked. Root independent final join remains separate.','profiles':records,'seconds':time.monotonic()-start}
 dest=WORK/'full_scope_join.json';assert not dest.exists();dest.write_text(json.dumps(out,indent=2)+'\n')
 small={k:v for k,v in out.items()if k!='profiles'};small['full_scope_join']=digest_record(dest);(OWN/'outputs/five18_complete_scope_summary.json').write_text(json.dumps(small,indent=2)+'\n');print(json.dumps({k:small[k]for k in['status','canonical_profiles','proved_profiles','required_finite_profiles','checked_finite_profiles','literal_records','weighted_tables','unexcluded_records','seconds']}))
if __name__=='__main__':main()
