#!/usr/bin/env python3
"""Freeze the already reviewed extreme-corner cut at eighteen and nineteen.

Two independent exact textual paths reconstruct the same source: from the
closed eighteen-arrow V2, and from the live nineteen-arrow V1. Neither parent
is modified. No run or completion is implied by this source derivation.
"""
from pathlib import Path
import ast,datetime,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OUT=BASE/'scope19/engine_v2'
def ref(p):
 p=Path(p);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def apply(text,edits):
 for a,b in edits:
  assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b,1)
 return text
def inverse(text,edits):return apply(text,[(b,a)for a,b in reversed(edits)])
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:f.write(data)
def link(kind,p):
 q=ROOT/'acyclic'/kind/p.name;assert not q.exists();q.symlink_to(p)

def main():
 old=ROOT/'code/multiobject18_v2_bisets.cpp'
 assert ref(old)['sha256']=='2b6e2c8fc601b9e2aa9fa18a2cb9105c981cc154d09ae18f081ca5648bee2dad'
 dpath=BASE/'scope19/engine_v1/engine_derivation_and_capacity.json'
 d=json.loads(dpath.read_text())
 producer=next(x for x in d['derivatives']if Path(x['target']['path']).name=='multiobject19_bisets.cpp')
 guard_edits=[(x['before'],x['after'])for x in producer['edits']]
 delta=[
 ('// V2: exact18 source/sink proper minimal-group reduction;17 validation remains unchanged.',
  '// V2: exact18/19 source/sink proper minimal-group reduction;17 validation remains unchanged.'),
 ('// Its lower-budget premise is the completed global17 theorem, so the\n   // seventeen-arrow validation mode deliberately does not enable it.',
  '// The completed global18 exclusion validates this cut at nineteen;\n   // the original eighteen control uses global17, and seventeen stays unchanged.'),
 ('if(n==18){bool reduce=false;', 'if(n==18||n==19){bool reduce=false;')]
 from18=apply(old.read_text(),guard_edits+delta)
 assert inverse(from18,guard_edits+delta)==old.read_text()
 deriver=ROOT/'code/derive_multiobject18_v2.py'
 tree=ast.parse(deriver.read_text());extreme=[]
 for node in tree.body:
  if isinstance(node,ast.Expr)and isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Name)and node.value.func.id=='once':
   extreme.append(tuple(ast.literal_eval(x)for x in node.value.args))
 assert len(extreme)==7
 old19=Path(producer['target']['path']);assert ref(old19)==producer['target']
 from19=apply(old19.read_text(),extreme+delta)
 assert from18==from19 and inverse(from19,extreme+delta)==old19.read_text()
 target=BASE/'code/multiobject19_v2_bisets.cpp';write(target,from19);link('code',target)
 dependencies=[ROOT/'converse/scope18/extreme_corner_reduction.tex',BASE/'notes/nineteen_extreme_corner_engine.tex',ROOT/'converse/scope18/global_eighteen_complete.tex',ROOT/'outputs/global_eighteen_complete_root_review.json',ROOT/'converse/scope18/global_eighteen_complete_independent.json',ROOT/'outputs/multiobject18_v2_derivation.json',ROOT/'converse/scope18/multiobject18_v2_source_review.json',Path('/workspace/library-files/FINMON_CP2_work/multiobject18/v2_regression/verified.json')]
 result={'status':'PASS_EXACT_MULTI19_EXTREME_CORNER_V2_DUAL_DERIVATION','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'target':ref(target),'parent19':ref(old19),'parent18':ref(old),'original18_deriver':ref(deriver),'nineteen_v1_derivation':ref(dpath),'from18_edits':[{'before':a,'after':b}for a,b in guard_edits+delta],'from19_edits':[{'before':a,'after':b}for a,b in extreme+delta],'dual_source_reconstruction':True,'inverse_source_reconstruction':True,'dependencies':[ref(p)for p in dependencies],'unchanged_support':d['unchanged_support'],'unchanged_cup_header':ref(BASE/'code/cup19_multiobject_producer.hpp'),'unchanged_checkers':[ref(BASE/'code/check_four19.cpp'),ref(BASE/'code/check_five19.cpp')],'unchanged_profiles_and_capacities':d['profiles'],'scope':'Only the proved actual extreme-corner complete-choice cut is added to nineteen. Seventeen stays unchanged; eighteen matches the closed old V2 exactly. No production transition or nineteen completion is asserted.'}
 p=OUT/'derivation_verified.json';write(p,json.dumps(result,indent=2)+'\n');logical=ROOT/'acyclic/outputs/multiobject19_v2_derivation_verified.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'source':ref(target),'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
