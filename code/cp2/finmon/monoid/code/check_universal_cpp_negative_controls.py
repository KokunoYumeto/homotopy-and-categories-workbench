#!/usr/bin/env python3
"""Required negative controls for the frozen standalone universal checker."""
from pathlib import Path
import copy,gzip,hashlib,importlib.util,json,subprocess

ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent
DEST=ROOT/'certificates/universal_cpp/negative_controls';DEST.mkdir(exist_ok=True)
control=ROOT/'certificates/universal_cpp/all_square_positive_control.jsonl.gz'
with gzip.open(control,'rt') as f:original=json.loads(next(f));assert next(f,None) is None
spec=importlib.util.spec_from_file_location('independent_python_checker',BASE/'code/check_universal_short_prunes_v12.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
actual=module.construct_and_check(original,return_complex=True);chains,boundary=actual['_complex']
assert len(original['square_certificate']['cochains'])>=2
bad_cocycle_bit=next(column&-column for column in boundary[3] if column)
bad_primitive_bit=next(column&-column for column in boundary[4] if column)
cases=[]
def add(name,change,error):
 record=copy.deepcopy(original);change(record);cases.append((name,record,error))
add('malformed_alpha_hex',lambda r:r['square_certificate']['cochains'][0].update(alpha='0xg'),'hex cochain digit')
add('alpha_out_of_range',lambda r:r['square_certificate']['cochains'][0].update(alpha=hex(1<<len(chains[2]))),'cochain out-of-range bit')
add('primitive_out_of_range',lambda r:r['square_certificate']['cochains'][0].update(square_primitive=hex(1<<len(chains[3]))),'cochain out-of-range bit')
add('noncocycle_alpha',lambda r:r['square_certificate']['cochains'][0].update(alpha=hex(int(r['square_certificate']['cochains'][0]['alpha'],16)^bad_cocycle_bit)),'basis element cocycle')
add('dependent_basis',lambda r:r['square_certificate']['cochains'].__setitem__(1,copy.deepcopy(r['square_certificate']['cochains'][0])),'H2 basis independent modulo coboundaries')
add('incomplete_basis',lambda r:r['square_certificate']['cochains'].pop(),'complete H2 basis length')
add('corrupted_primitive',lambda r:r['square_certificate']['cochains'][0].update(square_primitive=hex(int(r['square_certificate']['cochains'][0]['square_primitive'],16)^bad_primitive_bit)),'square primitive equation')
results=[]
for name,record,error in cases:
 source=DEST/(name+'.jsonl.gz');receipt=DEST/(name+'.unexpected_pass.json')
 assert not receipt.exists(),'Negative fixture has an unexpected old receipt'
 with gzip.open(source,'wt') as f:f.write(json.dumps(record,separators=(',',':'))+'\n')
 command=['/tmp/check_universal_short_prunes_cpp',str(source),'--expected-arrows','29','--out',str(receipt)]
 child=subprocess.run(command,capture_output=True,text=True)
 (DEST/(name+'.stdout')).write_text(child.stdout);(DEST/(name+'.stderr')).write_text(child.stderr)
 assert child.returncode!=0 and error in child.stderr and not receipt.exists(),(name,child.returncode,child.stderr)
 results.append({'case':name,'status':'REJECTED_AS_REQUIRED','exit_code':child.returncode,'expected_error':error,'observed_error':child.stderr.strip(),'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
source=DEST/'truncated_gzip.jsonl.gz';source.write_bytes(control.read_bytes()[:-8]);receipt=DEST/'truncated_gzip.unexpected_pass.json';assert not receipt.exists()
child=subprocess.run(['/tmp/check_universal_short_prunes_cpp',str(source),'--expected-arrows','29','--out',str(receipt)],capture_output=True,text=True)
(DEST/'truncated_gzip.stderr').write_text(child.stderr)
assert child.returncode!=0 and 'gzip CRC or EOF' in child.stderr and not receipt.exists(),child.stderr
results.append({'case':'truncated_gzip','status':'REJECTED_AS_REQUIRED','exit_code':child.returncode,'expected_error':'gzip CRC or EOF','observed_error':child.stderr.strip(),'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
cpp=json.loads((ROOT/'certificates/universal_cpp/all_square_positive_control.cpp_verified.json').read_text());python=json.loads((ROOT/'certificates/universal_cpp/all_square_positive_control.python_verified.json').read_text())
for key in ['status','records','reasons','profile_counts','equations','inputs','ordered_record_and_literal_comparison_sha256']:assert cpp[key]==python[key],key
result={'status':'PASS_STANDALONE_CPP_NEGATIVE_CONTROLS','positive_control_exact_cpp_python_comparison':True,'positive_ordered_digest':cpp['ordered_record_and_literal_comparison_sha256'],'negative_cases':results,'cpp_source_sha256':hashlib.sha256((ROOT/'code/check_universal_short_prunes.cpp').read_bytes()).hexdigest(),'generator_note':'Malformed cochains, basis changes and a truncated gzip are newly authored fixtures derived from one actually verified square-zero record. No negative fixture is a proof-scope input.'}
(ROOT/'certificates/universal_cpp/negative_controls_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'negative_cases':len(results),'positive_control_cpp_python_exact_match':True}),flush=True)
