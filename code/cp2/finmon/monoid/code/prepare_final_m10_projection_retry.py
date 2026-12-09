#!/usr/bin/env python3
"""Preserve the failed metadata-only attempt and bind the filtered inputs."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/final_m10_projection')
OLD=ROOT/'monoid/code/prepare_final_m10_projection.py';NEW=ROOT/'monoid/code/prepare_final_m10_projection_v2.py'
assert not NEW.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
changes=[
 ("OUT=RUNS/'final_m10_projection';OUT.mkdir(exist_ok=False)","OUT=RUNS/'final_m10_projection/retry_verified_inputs';OUT.mkdir(exist_ok=False)"),
 ("normal_inputs=[]\n","filtered_binding=RUNS/'input_build_bindings_verified.json';verify(read(filtered_binding))\nnormal_inputs=[]\n"),
 ("'normal_forms_manifest':info(normal_manifest),'normal_form_inputs':normal_inputs,","'normal_forms_manifest':info(normal_manifest),'normal_form_inputs':normal_inputs,'filtered_input_binding':info(filtered_binding),")]
text=OLD.read_text()
for a,b in changes:assert text.count(a)==1;text=text.replace(a,b)
NEW.write_text(text)
receipt={'status':'PASS_EXACT_THREE_EDIT_FILTERED_INPUT_BINDING_RETRY','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'parent':info(OLD),'derived':info(NEW),'changes':[{'old':a,'new':b} for a,b in changes],
 'preserved_first_attempt':{'observed_exit_code':1,'tool_chunk_id':'ab7af1','reason':'The raw normal-form manifest does not directly bind the filtered TSV input. The explicit complete input-build binding does; the successor adds that exact binding before the same assertion.',
 'files':[info(x) for x in sorted(BASE.iterdir()) if x.is_file()]},'deriver':info(Path(__file__))}
p=BASE/'projection_retry_derivation.json';assert not p.exists();p.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(info(p)))
