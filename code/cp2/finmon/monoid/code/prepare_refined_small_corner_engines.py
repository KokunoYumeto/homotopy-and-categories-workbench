#!/usr/bin/env python3
"""Frozen successors for reviewed stable/triangular/band graph obstructions.

No completed or running predecessor is edited.  Proof flags are separately
bound to whole catalogs, and all runtime adoption still requires controls.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=BASE/'refined_small_corners'
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def read(p):return json.loads(p.read_text())
def check(ref):assert info(Path(ref['path']))==ref,ref
flagpath=OUT/'proof_flags_verified.json';flags=read(flagpath)
assert flags['status']=='PASS_EXACT_STABLE_AND_TRIANGULAR_PROOF_FLAGS'
for row in flags['orders']:
 for key in ['source','old_graph_flags','proof_flags']:check(row[key])
for ref in flags['dependencies']:check(ref)
proofs=[ROOT/'converse/scope18/two_column_band_graph_source_v2.tex',ROOT/'converse/scope18/two_row_band_row_independent.tex']
literals=[ROOT/'converse/scope18/two_column_band_source42_literal_binding_v2.json',ROOT/'converse/scope18/two_row_band_source41_literal_binding.json']
for path in literals:
 literal=read(path);assert str(literal['status']).startswith('PASS');check(literal['proof']);check(literal['source_catalog'])
pure=[]
for row in flags['orders']:
 m=row['order'];words=Path(row['source']['path']).read_text().splitlines()
 for line in words:
  z=line.split('\t');sid,order,r,c=map(int,z[:4]);assert order==m
  if r*c+1!=m:continue
  K=list(map(int,z[5]));w=list(map(int,z[4]));assert sorted(K)==list(range(1,m))
  T=[w[j*m:(j+1)*m] for j in range(m)]
  for a in range(m):assert T[0][a]==T[a][0]==a
  for i in range(r):
   for j in range(c):
    for k in range(r):
     for l in range(c):assert T[K[i*c+j]][K[k*c+l]]==K[i*c+l]
  pure.append({'order':m,'source_index':sid,'rows':r,'columns':c,'literal_table':T,
    'whole_two_column_gate_when_N3':c==2,'row_independent_gate_when_N3':r==2})
assert [(x['order'],x['source_index'],x['rows'],x['columns']) for x in pure]==[(5,0,2,2),(7,41,2,3),(7,42,3,2),(9,8042,2,4),(9,8043,4,2),(10,157130,3,3)]
records=[]
for role,parent_name,child_name in [
 ('producer','triangular18_combined_bisets.cpp','triangular18_refined_bisets.cpp'),
 ('independent_scope','triangular18_combined_digit_scope_check.cpp','triangular18_refined_scope_check.cpp')]:
 parent=ROOT/'monoid/code'/parent_name;child=ROOT/'monoid/code'/child_name;assert not child.exists()
 text=parent.read_text();start=text.index(' vector<int>graph_flags(sources.size());{');end=text.index('ck((N==3&&targets.size()',start)
 oldparser=text[start:end]
 newparser=''' vector<int>graph_flags(sources.size());proof_flags.assign(sources.size(),0);{ifstream gf(argv[8]);ck(bool(gf),"proof-source flag file");string gl;ck(bool(getline(gf,gl))&&gl=="source_index\\tproof_mask","proof-source flag header");for(size_t i=0;i<sources.size();++i){ck(bool(getline(gf,gl)),"complete source flag row");istringstream in(gl);int index,mask;string extra;ck(bool(in>>index>>mask)&&!(in>>extra)&&index==int(i)&&sources[i].id==index&&mask>=0&&mask<8,"ordered exact proof masks");if(mask)ck(sources[i].r==2&&sources[i].c==2,"proof-source minimal shape");if(mask&4)ck(M==7,"triangular-family order");graph_flags[i]=mask&1;proof_flags[i]=mask;}ck(!getline(gf,gl),"source flag suffix");}'''
 whole=''' if((proof_flags[A.id]&2)&&(N==3||S<=4))return "stable_syzygy_graph_whole_source_classes";
 if((proof_flags[A.id]&4)&&N==3)return "triangular_family_graph_whole_source_classes";
 if(N==3&&A.c==2&&M==A.r*A.c+1)return "two_column_pure_band_graph_whole_source_classes";
'''
 if role=='producer':
  rowgate=''' if(N==3&&A.r==2&&M==A.r*A.c+1){bool equal=true;for(int j=0;j<A.c;++j)if(B.R[j]!=B.R[A.c+j])equal=false;if(equal)return "row_independent_pure_two_row_band_target_scopes";}
'''
 else:
  rowgate=''' if(N==3&&A.r==2&&M==A.r*A.c+1){bool equal=true;for(int j=0;j<A.c;++j)for(int x=0;x<S;++x)if(fn[B.R[j]][x]!=fn[B.R[A.c+j]][x])equal=false;if(equal)return "row_independent_pure_two_row_band_target_scopes";}
'''
 changes=[
  {'old':'string source_gate(const Source&A,int graph){','new':'vector<int>proof_flags;\nstring source_gate(const Source&A,int graph){'},
  {'old':' if(idempotent_pair(A).first>=0)return "integral_idempotent_pair_whole_source_classes";','new':' if(idempotent_pair(A).first>=0)return "integral_idempotent_pair_whole_source_classes";\n'+whole.rstrip('\n')},
  {'old':' if(outside_involution(A)>=0&&row_independent)return "row_independent_six_involution_source";','new':' if(outside_involution(A)>=0&&row_independent)return "row_independent_six_involution_source";\n'+rowgate.rstrip('\n')},
  {'old':oldparser,'new':newparser},
  {'old':'positive_band_source_with_integral_reductions_and_nonidempotent_nil_actor','new':'positive_band_source_with_exact_stable_triangular_and_band_graph_proofs'}]
 for change in changes:
  assert text.count(change['old'])==1,(role,change['old']);text=text.replace(change['old'],change['new'])
 child.write_text(text);records.append({'role':role,'parent':info(parent),'new_source':info(child),'replacements':changes})
receipt={'status':'PASS_EXACT_FIVE_PLUS_FIVE_REFINED_SMALL_CORNER_ENGINE_DERIVATIONS','source_derivations':records,
 'proof_flags':info(flagpath),'pure_band_source_bindings':pure,'proofs':[info(p) for p in proofs],
 'literal_bindings':[info(p) for p in literals],'program':info(Path(__file__)),
 'scope':'Stable witnesses apply only at N3 or N4 with at most four states; triangular flags only at N3. The pure two-column-band and row-independent two-row-band theorems apply at N3 with arbitrary state count. No runtime exclusion is claimed before full source/proof reviews and completed controls.'}
path=OUT/'engine_derivations.json';assert not path.exists();path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'receipt':info(path),'sources':[x['new_source'] for x in records]}))
