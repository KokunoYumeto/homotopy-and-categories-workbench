#!/usr/bin/env python3
"""Positive/negative controls for the independently checked generated graphs."""
from pathlib import Path
from datetime import datetime,timezone
import copy,gzip,hashlib,importlib.util,itertools,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20');OUT=WORK/'prefix_controls'
PY=OWN/'code/check_partial_generated_v20.py';CPP=WORK/'check_partial_generated_v20'
def info(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('independent_prefix_checker',PY)
checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
OUT.mkdir();actual=WORK/'five_30_v20.partial_long_prunes.jsonl.gz';examples={};older=None
with gzip.open(actual,'rt')as stream:
 for line in stream:
  record=json.loads(line)
  if record.get('generated_long_gate'):examples.setdefault(record['connected_graph'],record)
  elif older is None:older=record
  if len(examples)==2 and older is not None:break
assert set(examples)=={'03','14'}
def refresh(record):
 h=record['profile'];A,U,L,E,B,V,H,C,W,D=h
 record['vertex_counts']=[A*V+U*C,B*W+V*D]
 flat=record['p']+record['q']+record['r']
 record['prefix_length']=next((i for i,x in enumerate(flat)if x<0),len(flat))
 record['raw_short_completions']=str(U**record['p'].count(-1)*V**record['q'].count(-1)*W**record['r'].count(-1))
 record.update(checker.generated_graphs(h,record['p'],record['q'],record['r']))
 return record
positive={'actual_generated03':examples['03'],'actual_generated14':examples['14']}
r=copy.deepcopy(examples['03']);r['profile'][5]=3;positive['future_unused_Q_label']=refresh(r)
r=copy.deepcopy(r);r['profile'][1]=2;positive['surjective_P_future_unused_Q_label']=refresh(r)
r=copy.deepcopy(r);r['profile'][9]=65;r['profile'][8]=2;r['r']=[-1]*130
positive['unbounded_raw_count']=refresh(r);assert int(r['raw_short_completions'])>2**128
r={'profile':[3,4,3,1,3,4,3,1,3,3],'p':[0]*9,'q':[-1]*3,'r':[-1]*3,
   'connected_graph':'03','generated_long_gate':True}
positive['empty_Q_single_base_vertex']=refresh(r)
for r in positive.values():assert checker.check_record(r)['generated_long_gate']

# Explicitly enumerate every assignment of the two remaining Q cells of a
# prefix whose future label has not yet appeared. This tests the attachment
# rule against actual tagged graph reconstruction, independently of the proof.
base=positive['surjective_P_future_unused_Q_label'];unknown=[i for i,x in enumerate(base['q'])if x<0]
completion_checks=[]
for values in itertools.product(range(base['profile'][5]),repeat=len(unknown)):
 q=base['q'][:]
 for index,value in zip(unknown,values,strict=True):q[index]=value
 graphs=checker.generated_graphs(base['profile'],base['p'],q,base['r'])
 assert graphs['generated_component_counts'][0]==1
 completion_checks.append({'assigned_values':list(values),**graphs})

cases=[]
def run_case(name,records,valid):
 path=OUT/(name+'.jsonl.gz')
 with gzip.GzipFile(filename='',mode='wb',fileobj=path.open('xb'),mtime=0)as f:
  for r in records:f.write(json.dumps(r,separators=(',',':')).encode()+b'\n')
 runs=[]
 for language,prefix in [('python',[sys.executable,str(PY)]),('cpp',[str(CPP)])]:
  receipt=OUT/(name+'.'+language+'.json')
  argv=prefix+[str(path),'--out',str(receipt)]
  with (OUT/(name+'.'+language+'.stdout')).open('xb')as out,(OUT/(name+'.'+language+'.stderr')).open('xb')as err:
   rc=subprocess.run(argv,cwd=ROOT,stdout=out,stderr=err).returncode
  assert (rc==0)==valid,(name,language,rc)
  assert receipt.exists()==valid
  runs.append({'language':language,'argv':argv,'observed_exit_code':rc,'receipt':info(receipt)if valid else None})
 if valid:
  a=json.loads(Path(runs[0]['receipt']['path']).read_text());b=json.loads(Path(runs[1]['receipt']['path']).read_text())
  for field in ['records','partial_long03_pruned','partial_long14_pruned','generated_long03_pruned','generated_long14_pruned',
                'profile_counts','partial_raw_short_completions','ordered_record_and_graph_comparison_sha256']:
   assert a[field]==b[field],(name,field)
 cases.append({'name':name,'positive':valid,'input':info(path),'runs':runs})
for name,r in positive.items():run_case(name,[r],True)

for side in ('03','14'):
 base=examples[side]
 for field in ['generated_long_gate','generated_vertex_counts','generated_component_counts']:
  r=copy.deepcopy(base);del r[field];run_case('missing_'+field+side,[r],False)
 for value in (False,1):
  r=copy.deepcopy(base);r['generated_long_gate']=value;run_case('nonboolean_true_flag_'+str(value)+side,[r],False)
 for field in ['generated_vertex_counts','generated_component_counts']:
  for coordinate in (0,1):
   r=copy.deepcopy(base);r[field][coordinate]+=1;run_case('wrong_'+field+str(coordinate)+side,[r],False)
 r=copy.deepcopy(base);r['connected_graph']='14'if side=='03'else'03';run_case('wrong_winner_side'+side,[r],False)
 r=copy.deepcopy(base);r['vertex_counts']=r['generated_vertex_counts'][:];run_case('overwrite_full_vertex_sizes'+side,[r],False)
 for field in ['tree_stalk_gate','short_forest_gate','short_restriction_gate']:
  r=copy.deepcopy(base);r[field]=True;run_case('conflicting_'+field+side,[r],False)
 r=copy.deepcopy(base);r['raw_short_completions']=str(int(r['raw_short_completions'])+1);run_case('wrong_raw_count'+side,[r],False)

r=copy.deepcopy(examples['03']);r['p'][-1]=2;refresh(r)
assert r['generated_component_counts'][0]>1
r['generated_component_counts'][0]=1;run_case('new_used_P_label_has_all_C_isolates',[r],False)
r=copy.deepcopy(examples['03']);r['p'][-1]=-1;r['q']=[-1]*len(r['q']);refresh(r)
r['generated_component_counts'][0]=1;r['generated_vertex_counts'][0]=1
run_case('incomplete_P_base',[r],False)
r=copy.deepcopy(examples['03']);r['q'][2:]=[-1]*(len(r['q'])-2);refresh(r)
assert r['generated_component_counts'][0]>1
r['generated_component_counts'][0]=1;run_case('disconnected_known_graph',[r],False)
r=copy.deepcopy(examples['14']);r['r'][-1]=-1;refresh(r)
r['generated_component_counts'][1]=1;r['generated_vertex_counts'][1]=10
run_case('incomplete_R_base',[r],False)
r=copy.deepcopy(older);r.update({'generated_long_gate':True,'generated_vertex_counts':[1,-1],'generated_component_counts':[1,-1]})
run_case('older_priority_winner_rejects_generated_tag',[r],False)
run_case('duplicate_generated_prefix',[examples['03'],examples['03']],False)
descendant=copy.deepcopy(positive['future_unused_Q_label']);descendant['q'][4]=2;refresh(descendant)
# A descendant can acquire an earlier winner, but either that literal-priority
# check or the exact cylinder-overlap check must reject the pair.
run_case('ancestor_descendant_prefix_overlap',[positive['future_unused_Q_label'],descendant],False)

out={'status':'PASS_V20_GENERATED_GRAPH_POSITIVE_AND_NEGATIVE_CONTROLS','utc':datetime.now(timezone.utc).isoformat(),
 'python_source':info(PY),'cpp_source':info(OWN/'code/check_partial_generated_v20.cpp'),'cpp_binary':info(CPP),
 'support':info(ROOT/'monoid/code/check_universal_short_prunes.cpp'),'control_source':info(Path(__file__)),
 'checker_derivation':info(WORK/'prefix_checkers_derivation.json'),'actual30_source':info(actual),
 'positive_controls':sum(c['positive']for c in cases),'negative_controls':sum(not c['positive']for c in cases),
 'future_Q_label_all_raw_completions':completion_checks,'cases':cases,
 'scope':'Both separately implemented checkers accept each positive and reject every malformed or overlapping prefix without writing a receipt. The nine literal Q completions include the initially unused label; every resulting source graph remains connected. This is not an exhaustive category exclusion.'}
write(OUT/'verified.json',out)
print(json.dumps({k:out[k]for k in ['status','positive_controls','negative_controls']}))
