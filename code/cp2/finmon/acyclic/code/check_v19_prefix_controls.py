#!/usr/bin/env python3
"""Independent positive/malformed controls for literal short-cycle fillings."""
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import gzip,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
OUT=WORK/'prefix_controls';OUT.mkdir(exist_ok=True)
PY=ROOT/'acyclic/code/check_partial_restrictions_v19.py';CPP=WORK/'check_partial_restrictions_v19'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def refresh(r):
 A,U,L,E,B,V,H,C,W,D=r['profile'];p,q,s=r['p'],r['q'],r['r'];flat=p+q+s
 r['prefix_length']=next((i for i,x in enumerate(flat)if x<0),len(flat))
 r['vertex_counts']=[A*V+U*C,B*W+V*D];r['raw_short_completions']=str(U**p.count(-1)*V**q.count(-1)*W**s.count(-1));return r
input_path=WORK/'five_30_v19.partial_long_prunes.jsonl.gz';samples={};old=None
for line in gzip.open(input_path,'rt'):
 r=json.loads(line)
 if r.get('short_restriction_gate'):samples.setdefault((r['restriction_side'],len(r['cycle_basis_and_fillings'])),r)
 elif old is None:old=r
assert set(samples)=={(s,d)for s in ['012','234']for d in range(4)}
cases=[]
def add(name,records,positive=False):cases.append((name,records,positive))
for (side,dim),r in samples.items():add(f'actual_{side}_dimension{dim}',[deepcopy(r)],True)
r=deepcopy(samples['012',2]);entries=r['cycle_basis_and_fillings']
for key in ['cycle','filling']:entries[0][key]=hex(int(entries[0][key],16)^int(entries[1][key],16))
add('changed_complete_basis_and_fillings',[r],True)
r=deepcopy(samples['012',0]);A,U,L,E,B,V,H,C,W,D=r['profile'];C=70;r['profile'][7]=C;r['q']=[-1]*(B*C);r['r']=[-1]*(C*D);refresh(r)
r['chain_dimensions']=[A+B+U,A*B,A*B+A*V+U*C+B*C,A*B*C]
assert int(r['raw_short_completions'])>2**128
add('empty_kernel_unbounded_raw_count',[r],True)
for side in ['012','234']:
 base=samples[side,1]
 for key in ['short_restriction_gate','restriction_side','chain_dimensions','known_triples','cycle_basis_and_fillings']:
  r=deepcopy(base);del r[key];add('missing_'+key+side,[r])
 r=deepcopy(base);r['short_restriction_gate']=False;add('false_flag'+side,[r])
 r=deepcopy(base);r['restriction_side']='234'if side=='012'else'012';add('wrong_restriction_side'+side,[r])
 r=deepcopy(base);r['connected_graph']='14'if side=='012'else'03';add('wrong_legacy_side'+side,[r])
 r=deepcopy(base);r['chain_dimensions'][2]+=1;add('wrong_chain_dimensions'+side,[r])
 r=deepcopy(base);r['known_triples']+=1;add('wrong_known_triple_count'+side,[r])
 r=deepcopy(base);r['cycle_basis_and_fillings'][0]['cycle']=hex(int(r['cycle_basis_and_fillings'][0]['cycle'],16)^1);add('not_a_two_cycle'+side,[r])
 r=deepcopy(base);r['cycle_basis_and_fillings'][0]['filling']=hex(int(r['cycle_basis_and_fillings'][0]['filling'],16)^1);add('wrong_filling_boundary'+side,[r])
 r=deepcopy(base);r['cycle_basis_and_fillings'][0]['cycle']=hex(1<<r['chain_dimensions'][1]);add('cycle_out_of_range'+side,[r])
 r=deepcopy(base);r['cycle_basis_and_fillings'][0]['filling']=hex(1<<r['chain_dimensions'][3]);add('filling_out_of_range'+side,[r])
 r=deepcopy(base);r['cycle_basis_and_fillings']=[];add('missing_nonzero_kernel_basis'+side,[r])
 r=deepcopy(base);r['tree_stalk_gate']=True;add('conflicting_tree_flag'+side,[r])
 r=deepcopy(base);r['short_forest_gate']=True;add('conflicting_forest_flag'+side,[r])
 r=deepcopy(base);r['raw_short_completions']=str(int(r['raw_short_completions'])+1);add('raw_plus_one'+side,[r])
r=deepcopy(samples['012',1]);A,U,L,E,B,V,H,C,W,D=r['profile']
unknown=next((a*B+b)*C+c for a in range(A)for b in range(B)for c in range(C)if r['q'][b*C+c]<0)
r['cycle_basis_and_fillings'][0]['filling']=hex(int(r['cycle_basis_and_fillings'][0]['filling'],16)^(1<<unknown));add('coefficient_on_unknown_zero_column',[r])
r=deepcopy(samples['012',2]);r['cycle_basis_and_fillings'][1]=deepcopy(r['cycle_basis_and_fillings'][0]);add('dependent_complete_basis',[r])
r=deepcopy(samples['234',3]);r['cycle_basis_and_fillings'].pop();add('incomplete_basis_dimension3',[r])
r=deepcopy(samples['012',0]);r['cycle_basis_and_fillings']=[{'cycle':'0x0','filling':'0x0'}];add('extra_zero_basis_vector',[r])
r=deepcopy(samples['012',1]);r['p'][-1]=-1;r['q']=[-1]*len(r['q']);refresh(r);add('incomplete_base_map',[r])
r=deepcopy(samples['012',1]);r['q'][-1]=0;refresh(r);add('nonprefix_known_cell',[r])
r=deepcopy(old);r.update(short_restriction_gate=True,restriction_side='012',chain_dimensions=[0,0,0,0],known_triples=0,cycle_basis_and_fillings=[]);add('older_gate_priority',[r])
add('duplicate_prefix',[deepcopy(samples['012',1]),deepcopy(samples['012',1])])
r=deepcopy(samples['012',1]);first=r['q'].index(-1);r['q'][first]=0;refresh(r);r['known_triples']+=r['profile'][0];add('ancestor_descendant',[deepcopy(samples['012',1]),r])
reports=[]
keys=['records','connected_graph_counts','partial_long03_pruned','partial_long14_pruned','tree_stalk03_pruned','tree_stalk14_pruned','short_forest03_pruned','short_forest14_pruned','short_restriction03_pruned','short_restriction14_pruned','gate_version','partial_raw_short_completions','profile_counts','inputs','ordered_record_and_graph_comparison_sha256']
for name,records,positive in cases:
 path=OUT/(name+'.jsonl.gz')
 with path.open('xb')as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0)as z:
   for record in records:z.write((json.dumps(record,separators=(',',':'))+'\n').encode())
 runs=[]
 for language,argv in [('python',[sys.executable,str(PY)]),('cpp',[str(CPP)])]:
  receipt=OUT/(name+'.'+language+'.verified.json')
  run=subprocess.run(argv+[str(path),'--expected-arrows',str(5+sum(records[0]['profile'])),'--out',str(receipt)],cwd=ROOT,capture_output=True,text=True)
  (OUT/(name+'.'+language+'.stdout')).write_text(run.stdout);(OUT/(name+'.'+language+'.stderr')).write_text(run.stderr)
  assert (run.returncode==0)==positive,(name,language,run.stderr)
  assert receipt.exists()==positive
  runs.append({'language':language,'returncode':run.returncode,'receipt_sha256':sha(receipt)if positive else None})
 if positive:
  a=json.loads((OUT/(name+'.python.verified.json')).read_text());b=json.loads((OUT/(name+'.cpp.verified.json')).read_text())
  assert all(a[k]==b[k]for k in keys),(name,'independent checks disagree')
 reports.append({'name':name,'positive':positive,'input':bind(path),'runs':runs})
result={'status':'PASS_V19_LITERAL_FILLING_POSITIVE_AND_NEGATIVE_CONTROLS','utc':datetime.now(timezone.utc).isoformat(),
 'python_source':bind(PY),'cpp_source':bind(ROOT/'acyclic/code/check_partial_restrictions_v19.cpp'),'cpp_binary':bind(CPP),
 'support':bind(ROOT/'monoid/code/check_universal_short_prunes.cpp'),'control_source':bind(Path(__file__)),'actual30_source':bind(input_path),
 'positive_controls':sum(x['positive']for x in reports),'negative_controls':sum(not x['positive']for x in reports),'cases':reports}
p=OUT/'verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','positive_controls','negative_controls']}),flush=True)
