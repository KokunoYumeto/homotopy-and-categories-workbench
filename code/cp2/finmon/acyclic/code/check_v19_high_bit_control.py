#!/usr/bin/env python3
"""Supplementary high-bit filling controls and the independently known38 model."""
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import gzip,hashlib,importlib.util,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
OUT=WORK/'high_bit_controls';OUT.mkdir(exist_ok=True)
PY=ROOT/'acyclic/code/check_partial_restrictions_v19.py';CPP=WORK/'check_partial_restrictions_v19'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
for line in gzip.open(WORK/'five_30_v19.partial_long_prunes.jsonl.gz','rt'):
 base=json.loads(line)
 if base.get('restriction_side')=='012'and len(base['cycle_basis_and_fillings'])==3:break
else:raise AssertionError('missing literal dimension-three source sample')
r=deepcopy(base);A,U,L,E,B,V,H,oldC,W,D=r['profile'];assert oldC==2
C=9;r['profile'][7]=C
q=[0]*(B*C)
for b in range(B):
 for oldc,newc in [(0,8),(1,0)]:
  value=base['q'][b*2+oldc];q[b*C+newc]=0 if value<0 else value
names={};r['q']=[names.setdefault(v,len(names))for v in q];r['r']=[-1]*(C*D)
for entry in r['cycle_basis_and_fillings']:
 old=int(entry['filling'],16);new=0
 for j in range(A*B*2):
  if old>>j&1:
   ab,c=divmod(j,2);new|=1<<(ab*C+(8 if c==0 else 0))
 entry['filling']=hex(new)
r['prefix_length']=A*B+B*C;r['vertex_counts']=[A*V+U*C,B*W+V*D]
r['raw_short_completions']=str(W**(C*D));r['chain_dimensions']=[A+B+U,A*B,A*B+A*V+U*C+B*C,A*B*C];r['known_triples']=A*B*C
high=max(int(x['filling'],16).bit_length()-1 for x in r['cycle_basis_and_fillings']);assert 64<=high<128
cases=[('valid_high_bit_filling',r,True)]
bad=deepcopy(r);bad['cycle_basis_and_fillings'][-1]['filling']=hex(int(bad['cycle_basis_and_fillings'][-1]['filling'],16)^(1<<high));cases.append(('missing_high_bit',bad,False))
bad=deepcopy(r);bad['cycle_basis_and_fillings'][-1]['filling']=hex(1<<128);cases.append(('bit128_out_of_range',bad,False))
reports=[]
for name,record,positive in cases:
 path=OUT/(name+'.jsonl.gz')
 with path.open('xb')as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0)as z:z.write((json.dumps(record,separators=(',',':'))+'\n').encode())
 receipts=[]
 for language,argv in [('python',[sys.executable,str(PY)]),('cpp',[str(CPP)])]:
  target=OUT/(name+'.'+language+'.verified.json')
  run=subprocess.run(argv+[str(path),'--expected-arrows',str(5+sum(record['profile'])),'--out',str(target)],cwd=ROOT,capture_output=True,text=True)
  (OUT/(name+'.'+language+'.stdout')).write_text(run.stdout);(OUT/(name+'.'+language+'.stderr')).write_text(run.stderr)
  assert (run.returncode==0)==positive,(name,language,run.stderr);assert target.exists()==positive
  if positive:receipts.append(json.loads(target.read_text()))
 if positive:assert receipts[0]['ordered_record_and_graph_comparison_sha256']==receipts[1]['ordered_record_and_graph_comparison_sha256']
 reports.append({'name':name,'positive':positive,'input':bind(path)})
spec=importlib.util.spec_from_file_location('independent_v19_prefix_checker',PY);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
model_path=ROOT/'acyclic/outputs/five_object_cp2_generated38_candidate.json';model=json.loads(model_path.read_text());assert model['arrows']==38
h=model['table']['profile'];products=model['table']['products'];hom={(i,i):[i]for i in range(5)};src=list(range(5));dst=list(range(5));at=0
for i in range(5):
 for j in range(i+1,5):
  hom[i,j]=list(range(len(src),len(src)+h[at]));src.extend([i]*h[at]);dst.extend([j]*h[at]);at+=1
T={};at=0
for a in range(5,38):
 for b in range(5,38):
  if dst[a]==src[b]:T[a,b]=products[at];at+=1
assert at==len(products)
P=[hom[0,2].index(T[a,b])for a in hom[0,1]for b in hom[1,2]]
Q=[hom[1,3].index(T[b,c])for b in hom[1,2]for c in hom[2,3]]
R=[hom[2,4].index(T[c,d])for c in hom[2,3]for d in hom[3,4]]
left=module.restriction_data(h[0],h[4],h[7],h[1],h[5],P,Q,True)
right=module.restriction_data(h[4],h[7],h[9],h[5],h[8],Q,R,False)
assert not left['eligible']and not right['eligible']
binary=WORK/'check_v19_positive38';run=subprocess.run([str(binary)],cwd=ROOT,capture_output=True,text=True)
(OUT/'producer_guard38.stdout').write_text(run.stdout);(OUT/'producer_guard38.stderr').write_text(run.stderr)
assert run.returncode==0 and json.loads(run.stdout)['status']=='PASS_38_MODEL_NOT_PRUNED_BY_V19'
result={'status':'PASS_V19_HIGH_BIT_FILLINGS_AND_KNOWN38_GUARD','utc':datetime.now(timezone.utc).isoformat(),
 'highest_valid_filling_bit':high,'positive_controls':1,'negative_controls':2,'cases':reports,
 'python_source':bind(PY),'cpp_source':bind(ROOT/'acyclic/code/check_partial_restrictions_v19.cpp'),'cpp_binary':bind(CPP),
 'control_source':bind(Path(__file__)),'known38_literal':bind(model_path),'known38_kernel_dimensions':[len(left['kernel']),len(right['kernel'])],
 'known38_restriction_eligibility':[left['eligible'],right['eligible']],
 'producer_guard_source':bind(ROOT/'acyclic/code/check_v19_positive38.cpp'),'producer_source':bind(ROOT/'acyclic/code/search_five_v19.cpp'),
 'producer_guard_binary':bind(binary),'producer_guard_stdout':bind(OUT/'producer_guard38.stdout')}
p=OUT/'verified.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','highest_valid_filling_bit','known38_kernel_dimensions','known38_restriction_eligibility']}),flush=True)
