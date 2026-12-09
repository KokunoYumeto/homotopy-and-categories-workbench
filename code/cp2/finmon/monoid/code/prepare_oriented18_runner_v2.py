#!/usr/bin/env python3
"""Separate prelaunch-binding successor; preserve bytes of two active v1 jobs."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
oldpath=C/'run_oriented18_profile.py';old=oldpath.read_text();text=old;changes=[]
def rep(a,b):
 global text
 assert text.count(a)==1,(a[:100],text.count(a));text=text.replace(a,b);changes.append({'old':a,'new':b})
rep("'join_biset18_streaming.py','run_oriented18_profile.py']",
    "'join_biset18_streaming.py','run_oriented18_profile_v2.py']")
rep(" assert z.returncode==0,(cmd,z.returncode)\n return read(out)",
    " Path(str(out)+'.exit.json').write_text(json.dumps({'command':cmd,'observed_exit_code':z.returncode},indent=2)+'\\n')\n assert z.returncode==0,(cmd,z.returncode)\n return read(out)")
rep('frozen=[info(p) for p in sources+proofs+bins+input_paths]',r'''binding_path=OUT/'input_build_bindings_verified.json';binding=read(binding_path)
assert binding['status']=='PASS_EXACT_UPSTREAM_INPUT_AND_REPRODUCIBLE_BUILD_BINDINGS'
bound={x['path']:x['sha256'] for x in binding['inputs']}
for key in ['input_inventory','normal_forms_manifest','completed_engine_control']:
 x=binding[key];assert sha(Path(x['path']))==x['sha256'];bound[x['path']]=x['sha256']
for x in binding['engine_source_bindings']+binding['build_dependencies']:
 assert sha(Path(x['path']))==x['sha256'];bound[x['path']]=x['sha256']
for x in binding['builds']:
 for key in ['source','binary']:
  d=x[key];assert sha(Path(d['path']))==d['sha256'];bound[d['path']]=d['sha256']
for p in input_paths+bins+proofs+sources[:-2]+[sources[-1]]:
 assert str(p) in bound and sha(p)==bound[str(p)],('verified upstream or build binding',str(p))
input_paths.append(binding_path)
frozen=[info(p) for p in sources+proofs+bins+input_paths]
path('.prelaunch_verified.json').write_text(json.dumps({'status':'PASS_EXACT_VERIFIED_INPUTS_AND_BUILDS_BEFORE_LAUNCH','profile':profile,'bindings':frozen,'upstream_binding_receipt':info(binding_path)},indent=2)+'\n')''')
new=C/'run_oriented18_profile_v2.py';new.write_text(text)
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
d={'status':'SEPARATE_PRELAUNCH_BOUND_RUNNER_SOURCE','old_path':str(oldpath),
 'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_path':str(new),
 'new_sha256':hashlib.sha256(text.encode()).hexdigest(),'changes':changes,
 'scope_note':'Two already-running v1 processes retain their exact source bytes and will be independently joined to the same input/build binding receipt. All later launches use explicit prelaunch assertions.'}
(out/'runner_v2_source_derivation.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps({'status':d['status'],'sha256':d['new_sha256']}))
