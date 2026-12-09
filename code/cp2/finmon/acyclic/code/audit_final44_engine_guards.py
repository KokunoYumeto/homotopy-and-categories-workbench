#!/usr/bin/env python3
"""Independent exact source projection-wrapper/engine/build provenance review."""
from pathlib import Path
import datetime,hashlib,json
B=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
R=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/final_m10_projection')
OUT=B/'acyclic/outputs/final44_engine_guard_build_independent_review.json'
assert not OUT.exists()
def ref(p):
 p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def read(p):return json.loads(Path(p).read_text())
seen={}
def refs(z):
 if isinstance(z,dict):
  if {'path','sha256'}<=set(z):
   p=Path(z['path']);p=p if p.is_absolute()else B/p
   a=ref(p);assert a['sha256']==z['sha256'] and ('bytes'not in z or a['bytes']==z['bytes']);seen[str(p)]=a
  for v in z.values():refs(v)
 elif isinstance(z,list):
  for v in z:refs(v)
der=read(R/'engine_derivations.json');build=read(R/'builds_verified.json');refs(der);refs(build)
assert der['status']=='PASS_EXACT_ONE_GUARD_REPLACEMENT_PER_ENGINE'
assert build['status']=='PASS_FOUR_OBSERVED_REPRODUCIBLE_FINAL44_ENGINE_BUILDS'
old='ck(sources.size()==size_t(M==5?1:M==6?5:M==7?43:M==8?510:M==9?8044:157131),"complete positive band-source count");'
new='ck(M==10&&N==3&&(S==4||S==5)&&sources.size()==44,"exact forty-four-source projection");'
assert len(der['source_derivations'])==2
for item in der['source_derivations']:
 a=Path(item['parent']['path']).read_bytes();b=Path(item['new_source']['path']).read_bytes()
 assert item['replacements']==[{'old':old,'new':new}]
 assert a.count(old.encode())==b.count(new.encode())==1
 assert a.replace(old.encode(),new.encode())==b and b.replace(new.encode(),old.encode())==a
assert len(build['builds'])==4
for item in build['builds']:
 ex=item['execution'];assert ex==read(item['exit_record']['path']) and ex['observed_exit_code']==0
 cmd=ex['command'];assert cmd==['g++','-O1','--param=ggc-min-expand=5','--param=ggc-min-heapsize=4096','-std=c++17',item['source']['path'],'-lz','-o',item['binary']['path']]
 assert ex['stdout']['bytes']==ex['stderr']['bytes']==0
for i in (0,2):
 a,b=build['builds'][i:i+2]
 assert a['source']==b['source'] and a['binary']['sha256']==b['binary']['sha256']
 assert Path(a['binary']['path']).read_bytes()==Path(b['binary']['path']).read_bytes()
prior=B/'acyclic/outputs/refined_small_corner_sources_independent_review.json'
assert ref(prior)['sha256']=='2394b8079e1fd7bd2b9e49cba97d6b481ee9bc343fc291c2f9cdbbc5d7ada509'
projection=B/'monoid/certificates/final_m10_projection_verified.json'
assert ref(projection)['sha256']=='fbfc05e87153cc2593c917a476d7742324122a680329beaa106d9bab14923d97'
p=read(projection);assert p['finite_source_count']==44 and p['all_projected_associativity_equations']==44000
root=B/'outputs/final44_projection_root_review.json';assert ref(root)['sha256']=='43e95f9b1e6af86844581922c3bf4142209c5ff62e7dd9c9b3ec0511103a64ea'
result={'status':'PASS_FULL_PROJECTION_WRAPPER_EXACT_ENGINE_GUARDS_AND_REPRODUCIBLE_BUILD_BINDINGS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source':ref(__file__),'prior_full_engine_review':ref(prior),'projection':ref(projection),'root_independent_projection_review':ref(root),
 'projection_wrapper_full_read':ref(B/'monoid/code/prepare_final_m10_projection_v2.py'),'engine_deriver_full_read':ref(B/'monoid/code/prepare_final_m10_engines.py'),
 'build_wrapper_full_read':ref(B/'monoid/code/build_final_m10_engines.py'),'engine_derivation':ref(R/'engine_derivations.json'),'builds':ref(R/'builds_verified.json'),
 'verified_bindings':list(seen.values()),'full_read_findings':['The projection wrapper preserves every table, minimal-band coordinate and actor field, renumbering only the first field. All flags are zero and the complete source complement is separately proof-bound.','Both successor engines differ from fully reviewed parents in exactly one count guard; inverse substitutions recover every parent byte. The new guard only accepts M10,N3,S4or5 and44 sources.','Four recorded compiler exits are zero; both independently invoked build pairs are byte-identical. No runtime action or certificate completion is inferred from compilation.'],
 'scope':'The full projection/data reconstruction is independently owned by converse and root. This receipt reviews the complete projection wrapper and exact engine/build sources and bindings; executable S4 controls and S5 completion remain separate.'}
physical=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/outputs')/OUT.name
assert not physical.exists();physical.write_text(json.dumps(result,indent=2)+'\n');OUT.symlink_to(physical)
print(json.dumps(ref(OUT)))
