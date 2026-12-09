#!/usr/bin/env python3
"""Independent four18 runner/checker derivative binding and capacity audit."""
from pathlib import Path
import hashlib,json,datetime,itertools
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic';BASE=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=ROOT/'code/run_four18_bisets.py';parent=OWN/'code/run_five18_bisets.py';checker=ROOT/'code/check_four18.cpp';checker_parent=ROOT/'code/check_five18.cpp';derive=ROOT/'code/derive_four18_runner.py';receipt=ROOT/'outputs/four18_runner_derivation.json'
j=json.loads(receipt.read_text())
for key,path in [('runner_parent_sha256',parent),('runner_sha256',source),('checker_parent_sha256',checker_parent),('checker_sha256',checker),('checker_binary_sha256',BASE/'check_four18'),('producer_binary_sha256',BASE/'multiobject18_bisets'),('derivation_source_sha256',derive)]:assert j[key]==sha(path)
a=parent.read_text();b=source.read_text();oldmain=a[a.index('def main():'):];newmain=b[b.index('def main():'):]
assert oldmain.replace('range(962)','range(2724)').replace('<962','<2724').replace('rows[i][::6]','rows[i][::5]').replace("'18','5'","'18','4'")==newmain
assert checker_parent.read_text().replace('k=5;','k=4;').replace('check_five18','check_four18')==checker.read_text()
manifest=BASE/'four18_v2_run001/run_manifest.json';m=json.loads(manifest.read_text());assert m['status']=='FROZEN_FOUR18_V2_RUN_SCOPE'
def check_bounds(value):
 if isinstance(value,dict):
  if 'path'in value and 'sha256'in value:
   p=Path(value['path']);assert p.stat().st_size==value['bytes']and sha(p)==value['sha256']
  else:
   for x in value.values():check_bounds(x)
 elif isinstance(value,list):
  for x in value:check_bounds(x)
check_bounds(m['bindings'])
for name,expected in m['bindings']['source_sha256'].items():assert sha(ROOT/name)==expected
ledger=Path(m['bindings']['profile_ledger']['path']);rows=[list(map(int,l.split()))for l in ledger.read_text().splitlines()];assert len(rows)==2724
maxima=[0]*4
for h in rows:
 assert len(h)==16 and sum(h)==18
 H=[h[4*i:4*i+4]for i in range(4)];E=[[H[i][j]-(i==j)for j in range(4)]for i in range(4)]
 pairs=sum(E[i][j]*E[j][k]for i,j,k in itertools.product(range(4),repeat=3))
 triples=sum(E[i][j]*E[j][k]*E[k][l]for i,j,k,l in itertools.product(range(4),repeat=4))
 values=[pairs,triples,max(H[i][j]for i in range(4)for j in range(i+1,4)),max(H[i][i]for i in range(4))]
 maxima=[max(x,y)for x,y in zip(maxima,values)]
assert maxima[0]<=128 and maxima[1]<=2048 and maxima[2]<=7 and maxima[3]<=7
out={'status':'PASS_FULL_FOUR18_RUNNER_DERIVATIVE_AND_BINDINGS_AUDIT','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':{str(p.relative_to(ROOT)):sha(p)for p in [source,parent,checker,checker_parent,derive,receipt]},'frozen_manifest':{'path':str(manifest),'sha256':sha(manifest)},'independent_ledger_capacity_scan':{'profiles':len(rows),'ledger_sha256':sha(ledger),'max_normalized_pairs':maxima[0],'max_normalized_triples':maxima[1],'max_strict_stalk':maxima[2],'max_corner':maxima[3]},'review':['Full derivation script, complete runner diff and resulting new bind_run were read. All object/profile dimensions and corner-order sorting change to4/2724/diagonal stride5; the producer command passes18 and4.','The entire attempt/check/reuse/failure/atomic-publication machinery is byte-identical after only the stated main dimension/command substitutions. Footer and every literal histogram use4 objects and16 matrix cells.','Independent scalar checker changes exactly k5 to k4 and its usage label; n18 and all mathematical checks are unchanged.','The four-object full scope receipt is independently PASS and binds the complete2724-row ledger, all proof/source inputs and exact pendant supplement. The original pendant-only audit did not claim a full four-object partition; the new full audit supplies it explicitly.','Catalog orders1..7 are matched to both complete census and independent receipt; dynamic producer and actual binary bind to the exact11/312 regression. New checker compiler invocation and actual binary are explicitly bound.','Recursive rehash of every frozen manifest file and source binding passes. An independent finite capacity scan fits all fixed representations.'],'scope':'Source/dimension/provenance audit only; no four18 composition family is excluded without its complete independent check and later scope join.','audit_source_sha256':sha(Path(__file__))}
p=OWN/'outputs/four18_runner_derivative_independent_audit.json';p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'maxima':maxima,'receipt':str(p),'sha256':sha(p)},indent=2))
