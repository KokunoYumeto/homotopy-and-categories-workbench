#!/usr/bin/env python3
"""Positive and malformed-record controls for both independent v18 checkers."""
from copy import deepcopy
from datetime import datetime,timezone
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
OUT=WORK/'prefix_controls';OUT.mkdir(exist_ok=True)
PY=ROOT/'acyclic/code/check_partial_short_forests_v18.py'
CPP=WORK/'check_partial_short_forests_v18_fixed'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def write_records(path,records):
 with path.open('xb')as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0)as z:
   for r in records:z.write((json.dumps(r,separators=(',',':'))+'\n').encode())
def refresh(r):
 A,U,L,E,B,V,H,C,W,D=r['profile']
 p,q,s=r['p'],r['q'],r['r'];flat=p+q+s
 r['prefix_length']=next((i for i,v in enumerate(flat)if v<0),len(flat))
 r['vertex_counts']=[A*V+U*C,B*W+V*D]
 r['raw_short_completions']=str(U**p.count(-1)*V**q.count(-1)*W**s.count(-1))
 return r
samples={}
input_path=WORK/'five_30_v18.partial_long_prunes.jsonl.gz'
with gzip.open(input_path,'rt')as f:
 for line in f:
  r=json.loads(line);key=('forest'if r.get('short_forest_gate')else'tree'if r.get('tree_stalk_gate')else'single')+r['connected_graph']
  if key not in samples:samples[key]=r
assert len(samples)==6
cases=[]
def add(name,records,positive=False):cases.append((name,records,positive))
for name,r in samples.items():add('actual_'+name,[deepcopy(r)],True)
source=deepcopy(samples['forest03']);sink=deepcopy(samples['forest14'])
r=deepcopy(source);r['p']=[0,1,0,1,1,0,1,0];refresh(r)
add('duplicate_reversed_edges_and_isolate',[r],True)
r=deepcopy(source);r['p']=[0]*8;r['forest_edges']=0;r['forest_components']=3;refresh(r)
add('all_loops_discarded',[r],True)
r=deepcopy(source);r['profile'][7]=70;r['q']=[-1]*(r['profile'][4]*70);r['r']=[-1]*(70*r['profile'][9]);refresh(r)
assert int(r['raw_short_completions'])>2**128
add('unbounded_raw_literal_count',[r],True)

for side,base in [('03',source),('14',sink)]:
 for key in ['forest_vertices','forest_edges','forest_components']:
  r=deepcopy(base);r[key]+=1;add('wrong_'+key+side,[r])
 r=deepcopy(base);del r['short_forest_gate'];add('missing_forest_flag'+side,[r])
 r=deepcopy(base);r['short_forest_gate']=False;add('false_forest_flag'+side,[r])
 r=deepcopy(base);r['tree_stalk_gate']=True;add('mixed_gate_flags'+side,[r])
 r=deepcopy(base);r['connected_graph']='14'if side=='03'else'03';add('wrong_side'+side,[r])
 r=deepcopy(base);r['raw_short_completions']=str(int(r['raw_short_completions'])+1);add('raw_count_plus_one'+side,[r])
 r=deepcopy(base);r['raw_short_completions']=str(int(r['raw_short_completions'])-1);add('raw_count_minus_one'+side,[r])

r=deepcopy(source);r['p'][-1]=-1;refresh(r);add('incomplete_P_not_a_forest_certificate',[r])
r=deepcopy(sink);r['r'][-1]=-1;refresh(r);add('incomplete_R_not_a_forest_certificate',[r])
r=deepcopy(source);r['p']=[0,0,1,0,1,2,2,0];r['forest_edges']=3;r['forest_components']=1;refresh(r);add('completed_P_triangle',[r])
r=deepcopy(sink);r['p']=[0]*len(r['p']);r['q']=[0]*len(r['q']);r['r']=[0,1,0,2,1,2,0,0];r['forest_edges']=3;r['forest_components']=1;refresh(r);add('completed_R_triangle',[r])
r=deepcopy(source);r['profile'][0]=3;r['p']+=r['p'][:r['profile'][4]];refresh(r);add('source_A_exceeds_two',[r])
r=deepcopy(source);r['profile'][2]=3;refresh(r);add('source_L_exceeds_two',[r])
r=deepcopy(sink);old=r['r'];r['profile'][9]=3;r['r']=[v for c in range(r['profile'][7])for v in [old[2*c],old[2*c+1],old[2*c]]];refresh(r);add('sink_D_exceeds_two',[r])
r=deepcopy(sink);r['profile'][6]=3;refresh(r);add('sink_H_exceeds_two',[r])
r=deepcopy(source);r['q'][0]=0;r['q'][2]=1;refresh(r);add('non_suffix_unknown_cells',[r])
r=deepcopy(source);r['p'][0]=1;add('first_use_violation',[r])
r=deepcopy(source);r['prefix_length']+=1;add('wrong_prefix_length',[r])
r=deepcopy(source);r['forest_edges']=True;add('boolean_instead_of_edge_count',[r])
r=deepcopy(samples['single03']);r.update(short_forest_gate=True,forest_vertices=3,forest_edges=1,forest_components=2);add('old_singleton_priority_over_forest',[r])
r=deepcopy(samples['tree14']);r.update(short_forest_gate=True,forest_vertices=2,forest_edges=1,forest_components=1);add('old_tree_priority_over_forest',[r])
add('duplicate_prefix',[deepcopy(source),deepcopy(source)])
r=deepcopy(source);r['q'][0]=0;refresh(r);add('ancestor_descendant_overlap',[deepcopy(source),r])

reports=[]
for name,records,positive in cases:
 path=OUT/(name+'.jsonl.gz');write_records(path,records)
 result=[]
 expected=5+sum(records[0]['profile'])
 for language,base in [('python',[sys.executable,str(PY)]),('cpp',[str(CPP)])]:
  receipt=OUT/(name+'.'+language+'.verified.json')
  args=base+[str(path),'--expected-arrows',str(expected),'--out',str(receipt)]
  run=subprocess.run(args,cwd=ROOT,capture_output=True,text=True)
  (OUT/(name+'.'+language+'.stdout')).write_text(run.stdout)
  (OUT/(name+'.'+language+'.stderr')).write_text(run.stderr)
  assert (run.returncode==0)==positive,(name,language,run.returncode,run.stderr)
  assert receipt.exists()==positive,(name,language,'receipt publication')
  result.append({'language':language,'returncode':run.returncode,'receipt_sha256':sha(receipt)if positive else None})
 if positive:
  a=json.loads((OUT/(name+'.python.verified.json')).read_text());b=json.loads((OUT/(name+'.cpp.verified.json')).read_text())
  keys=['records','connected_graph_counts','partial_long03_pruned','partial_long14_pruned','tree_stalk03_pruned','tree_stalk14_pruned','short_forest03_pruned','short_forest14_pruned','gate_version','partial_raw_short_completions','profile_counts','inputs','ordered_record_and_graph_comparison_sha256']
  assert all(a[key]==b[key]for key in keys),(name,'independent receipt comparison')
 reports.append({'name':name,'positive':positive,'input':bind(path),'runs':result})
result={'status':'PASS_V18_PREFIX_CHECKER_POSITIVE_AND_NEGATIVE_CONTROLS','utc':datetime.now(timezone.utc).isoformat(),
 'python_source':bind(PY),'cpp_source':bind(ROOT/'acyclic/code/check_partial_short_forests_v18_fixed.cpp'),'cpp_binary':bind(CPP),
 'support':bind(ROOT/'monoid/code/check_universal_short_prunes.cpp'),'control_source':bind(Path(__file__)),
 'actual30_source':bind(input_path),'positive_controls':sum(x['positive']for x in reports),
 'negative_controls':sum(not x['positive']for x in reports),'cases':reports}
p=OUT/'verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','positive_controls','negative_controls']}),flush=True)
