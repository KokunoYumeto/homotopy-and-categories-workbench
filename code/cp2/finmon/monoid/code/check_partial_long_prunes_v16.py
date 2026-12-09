#!/usr/bin/env python3
"""Independent v16 partial-PQR singleton/tree prefix and exact subtree-count checker.

All graph vertices are retained. Both graphs are reconstructed by BFS from
only fully known edge endpoints. Every prefix is checked for first use,
strict per-profile lexicographic order, and prefix-freeness. Raw suffix
counts use Python's unrestricted integers; they count literal short maps,
not normalized maps, categories, or isomorphism classes.
"""
from collections import deque,Counter
from pathlib import Path
import argparse,gzip,hashlib,json,time

def require(b,message):
 if not b:raise ValueError(message)
def components(n,edges):
 graph=[[] for _ in range(n)]
 for a,b in edges:
  require(0<=a<n and 0<=b<n,'edge range')
  graph[a].append(b);graph[b].append(a)
 seen=[False]*n;count=0
 for start in range(n):
  if seen[start]:continue
  seen[start]=True;queue=deque([start]);count+=1
  while queue:
   for w in graph[queue.popleft()]:
    if not seen[w]:seen[w]=True;queue.append(w)
 return count
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def check_record(record,expected_arrows=None):
 profile=record['profile'];p=record['p'];q=record['q'];r=record['r']
 require(len(profile)==10 and all(type(v) is int and v>0 for v in profile),'positive ten-hom profile')
 if expected_arrows is not None:require(5+sum(profile)==expected_arrows,'ambient arrow count')
 A,U,_,_,B,V,_,C,W,D=profile
 for values,count,bound,name in [(p,A*B,U,'P'),(q,B*C,V,'Q'),(r,C*D,W,'R')]:
  require(len(values)==count and all(type(v) is int and -1<=v<bound for v in values),name+' dimensions/range')
 flat=p+q+r;k=next((i for i,v in enumerate(flat) if v==-1),len(flat))
 require(all(v>=0 for v in flat[:k]) and all(v==-1 for v in flat[k:]),'one global unknown suffix')
 require(type(record['prefix_length']) is int and record['prefix_length']==k,'prefix length')
 for values in [p,q,r]:
  used=0
  for v in values:
   if v<0:break
   require(v<=used,'first-use output labels')
   if v==used:used+=1
 vertices=[A*V+U*C,B*W+V*D]
 require(record['vertex_counts']==vertices,'all-vertex graph sizes')
 edges03=[(a*V+q[b*C+c],A*V+p[a*B+b]*C+c) for a in range(A) for b in range(B) for c in range(C) if p[a*B+b]>=0 and q[b*C+c]>=0]
 edges14=[(b*W+r[c*D+d],B*W+q[b*C+c]*D+d) for b in range(B) for c in range(C) for d in range(D) if q[b*C+c]>=0 and r[c*D+d]>=0]
 counts=[components(vertices[0],edges03),components(vertices[1],edges14)]
 if 'component_counts' in record:
  require(type(record['component_counts']) is list and len(record['component_counts'])==2 and all(type(v) is int for v in record['component_counts']),'integer component-count pair')
 tree=False
 if counts[0]==1:expected_graph='03'
 elif counts[1]==1:expected_graph='14'
 elif counts[0]==2 and (U<=2 or (A<=2 and B<=3)):expected_graph='03';tree=True
 elif counts[1]==2 and (W<=2 or (D<=2 and C<=3)):expected_graph='14';tree=True
 else:expected_graph=None
 require(expected_graph is not None and record['connected_graph']==expected_graph,'singleton03/singleton14/tree03/tree14 priority')
 if tree:
  require(record.get('tree_stalk_gate') is True,'explicit tree-stalk flag')
  require(record.get('component_counts')==counts,'actual known graph component counts')
 else:
  require('tree_stalk_gate' not in record,'singleton record has no tree flag')
  if 'component_counts' in record:require(record['component_counts']==counts,'actual known graph component counts')
 missing=[p.count(-1),q.count(-1),r.count(-1)]
 raw=pow(U,missing[0])*pow(V,missing[1])*pow(W,missing[2])
 require(type(record['raw_short_completions']) is str and record['raw_short_completions']==str(raw),'exact unrestricted raw completion count')
 actual={'prefix':flat[:k],'vertex_counts':vertices,'known_edges':[len(edges03),len(edges14)],'component_counts':counts,'connected_graph':expected_graph,'unassigned_cells':missing,'raw_short_completions':str(raw)}
 if tree:actual['tree_stalk_gate']=True
 return actual

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('sources',nargs='+',type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--expected-arrows',type=int);p.add_argument('--records',type=Path);args=p.parse_args()
 started=time.monotonic();last={};by_profile={};total=0;raw_total=0;graphs=Counter();trees=Counter();inputs=[];ordered=hashlib.sha256();detail=None
 if args.records:
  args.records.parent.mkdir(parents=True,exist_ok=True);detail=gzip.open(args.records,'wt');detail.write('source_index\tline\tprofile\tprefix\tconnected_graph\tcomponents\traw_short_completions\n')
 for source_index,path in enumerate(args.sources):
  count=0
  opener=gzip.open if path.suffix=='.gz' else open
  with opener(path,'rt') as f:
   for line_number,line in enumerate(f,1):
    require(line.endswith('\n'),'unterminated prefix record');record=json.loads(line);actual=check_record(record,args.expected_arrows)
    profile=tuple(record['profile']);prefix=tuple(actual['prefix'])
    if profile in last:
     previous=last[profile];require(previous<prefix,'strict per-profile lexicographic order')
     require(not (len(previous)<=len(prefix) and prefix[:len(previous)]==previous),'prefix-free cylinders')
    last[profile]=prefix
    row=by_profile.setdefault(profile,{'records':0,'partial_long03_pruned':0,'partial_long14_pruned':0,'tree_stalk03_pruned':0,'tree_stalk14_pruned':0,'raw_total':0})
    graph=actual['connected_graph'];raw=int(actual['raw_short_completions']);row['records']+=1;row['partial_long'+graph+'_pruned']+=1;row['raw_total']+=raw
    graphs[graph]+=1;total+=1;count+=1;raw_total+=raw
    if actual.get('tree_stalk_gate'):trees[graph]+=1;row['tree_stalk'+graph+'_pruned']+=1
    joined={'source_index':source_index,'line':line_number,'prefix_record':record,'independent':actual}
    ordered.update(json.dumps(joined,sort_keys=True,separators=(',',':')).encode()+b'\n')
    if detail:detail.write(f"{source_index}\t{line_number}\t{list(profile)}\t{list(prefix)}\t{graph}\t{actual['component_counts']}\t{raw}\n")
  inputs.append({'path':str(path),'sha256':digest(path),'records':count})
 if detail:detail.close()
 rows=[]
 for profile,v in sorted(by_profile.items()):rows.append({'profile':list(profile),'records':v['records'],'partial_long03_pruned':v['partial_long03_pruned'],'partial_long14_pruned':v['partial_long14_pruned'],'tree_stalk03_pruned':v['tree_stalk03_pruned'],'tree_stalk14_pruned':v['tree_stalk14_pruned'],'partial_raw_short_completions':str(v['raw_total'])})
 result={'status':'PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX','records':total,'connected_graph_counts':dict(graphs),'partial_long03_pruned':graphs['03'],'partial_long14_pruned':graphs['14'],'tree_stalk03_pruned':trees['03'],'tree_stalk14_pruned':trees['14'],'gate_version':'v16_singleton_or_two_component_tree_stalk','partial_raw_short_completions':str(raw_total),'profile_counts':rows,'inputs':inputs,'ordered_record_and_graph_comparison_sha256':ordered.hexdigest(),'checker_sha256':digest(Path(__file__)),'seconds':time.monotonic()-started,'integer_arithmetic':'Python unbounded integers; raw suffix count U^rP V^rQ W^rR','scope_note':'Every supplied prefix is legal, satisfies the singleton or two-component tree-stalk graph gate, is exactly counted and prefix-free within its profile. Exhaustive subtree/remaining-record coverage is a separate scope join; this receipt alone does not claim the entire search is complete.'}
 if args.records:result['per_record_receipt']={'path':str(args.records),'sha256':digest(args.records)}
 args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ['status','records','partial_long03_pruned','partial_long14_pruned','partial_raw_short_completions','seconds']}),flush=True)
if __name__=='__main__':main()
