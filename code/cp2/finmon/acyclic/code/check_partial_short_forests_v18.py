#!/usr/bin/env python3
"""Independent BFS check of v18 singleton/tree/completed-short-forest prefixes.

No category producer, search, or producer graph implementation is imported.
All graph vertices and all literal raw suffix completions are retained.
"""
from collections import Counter,deque
from pathlib import Path
import argparse,gzip,hashlib,json,time

def require(value,message):
    if not value:raise ValueError(message)

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def components(vertices,edges):
    graph=[[] for _ in range(vertices)]
    for a,b in edges:
        require(0<=a<vertices and 0<=b<vertices,'graph edge range')
        graph[a].append(b);graph[b].append(a)
    seen=set();count=0
    for start in range(vertices):
        if start in seen:continue
        count+=1;seen.add(start);queue=deque([start])
        while queue:
            for nxt in graph[queue.popleft()]:
                if nxt not in seen:seen.add(nxt);queue.append(nxt)
    return count

def image_graph(vertices,image_sets):
    # BFS plus the simple-graph Euler equation is independent of producer DSU.
    edges=set()
    for values in image_sets:
        values=set(values)
        require(len(values)<=2,'image cardinality at most two')
        if len(values)==2:edges.add(tuple(sorted(values)))
    count=components(vertices,edges)
    return {'forest_vertices':vertices,'forest_edges':len(edges),
            'forest_components':count},len(edges)==vertices-count

def integer_list(value,length=None):
    return (type(value) is list and all(type(x) is int for x in value)
            and (length is None or len(value)==length))

def check_record(record,expected_arrows=None):
    h=record['profile'];p=record['p'];q=record['q'];r=record['r']
    require(integer_list(h,10) and all(x>0 for x in h),'positive ten-hom profile')
    if expected_arrows is not None:require(sum(h)+5==expected_arrows,'ambient arrow count')
    A,U,L,_,B,V,H,C,W,D=h
    for values,length,bound,name in [(p,A*B,U,'P'),(q,B*C,V,'Q'),(r,C*D,W,'R')]:
        require(integer_list(values,length) and all(-1<=x<bound for x in values),name+' dimensions/range')
    flat=p+q+r;k=next((i for i,v in enumerate(flat) if v==-1),len(flat))
    require(all(v==-1 for v in flat[k:]),'one global unknown suffix')
    require(type(record['prefix_length']) is int and record['prefix_length']==k,'prefix length')
    for values in [p,q,r]:
        used=0
        for x in values:
            if x<0:break
            require(x<=used,'first-use output labels')
            if x==used:used+=1
    vertices=[A*V+U*C,B*W+V*D]
    require(integer_list(record['vertex_counts'],2) and record['vertex_counts']==vertices,'all-vertex graph sizes')
    edges03=[(a*V+q[b*C+c],A*V+p[a*B+b]*C+c)
             for a in range(A) for b in range(B) for c in range(C)
             if p[a*B+b]>=0 and q[b*C+c]>=0]
    edges14=[(b*W+r[c*D+d],B*W+q[b*C+c]*D+d)
             for b in range(B) for c in range(C) for d in range(D)
             if q[b*C+c]>=0 and r[c*D+d]>=0]
    counts=[components(vertices[0],edges03),components(vertices[1],edges14)]
    if 'component_counts' in record:
        require(integer_list(record['component_counts'],2) and record['component_counts']==counts,
                'actual known universal graph component counts')
    tree=False;forest=None;side=None
    if counts[0]==1:side='03'
    elif counts[1]==1:side='14'
    elif counts[0]==2 and (U<=2 or (A<=2 and B<=3)):side='03';tree=True
    elif counts[1]==2 and (W<=2 or (D<=2 and C<=3)):side='14';tree=True
    else:
        if A<=2 and L<=2 and -1 not in p:
            candidate,valid=image_graph(U,([p[a*B+b] for a in range(A)] for b in range(B)))
            if valid:side='03';forest=candidate
        if side is None and D<=2 and H<=2 and -1 not in r:
            candidate,valid=image_graph(W,([r[c*D+d] for d in range(D)] for c in range(C)))
            if valid:side='14';forest=candidate
    require(side is not None and record['connected_graph']==side,
            'singleton03/singleton14/tree03/tree14/forest03/forest14 priority')
    if tree:
        require(record.get('tree_stalk_gate') is True,'explicit tree-stalk flag')
        require(record.get('component_counts')==counts,'tree gate component counts required')
    else:require('tree_stalk_gate' not in record,'no tree-stalk flag for non-tree winner')
    forest_fields=['short_forest_gate','forest_vertices','forest_edges','forest_components']
    if forest is not None:
        require(record.get('short_forest_gate') is True,'explicit completed-short-forest flag')
        for key,value in forest.items():
            require(type(record.get(key)) is int and record[key]==value,'actual '+key)
    else:
        require(not any(key in record for key in forest_fields),'no forest fields on an older winner')
    missing=[p.count(-1),q.count(-1),r.count(-1)]
    raw=U**missing[0]*V**missing[1]*W**missing[2]
    require(type(record['raw_short_completions']) is str and record['raw_short_completions']==str(raw),
            'exact unrestricted raw completion count')
    actual={'prefix':flat[:k],'vertex_counts':vertices,'known_edges':[len(edges03),len(edges14)],
            'component_counts':counts,'connected_graph':side,'unassigned_cells':missing,
            'raw_short_completions':str(raw)}
    if tree:actual['tree_stalk_gate']=True
    if forest is not None:actual['short_forest_gate']=True;actual.update(forest)
    return actual

def unique_object(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,'duplicate JSON key');out[k]=v
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sources',nargs='+',type=Path);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--expected-arrows',type=int);p.add_argument('--records',type=Path)
    args=p.parse_args();require(not args.out.exists(),'preserve existing receipt')
    started=time.monotonic();last={};by_profile={};total=0;raw_total=0
    graphs=Counter();trees=Counter();forests=Counter();inputs=[];ordered=hashlib.sha256();detail=None
    if args.records:
        require(not args.records.exists(),'preserve existing detail stream')
        args.records.parent.mkdir(parents=True,exist_ok=True)
        detail=gzip.open(args.records,'wt')
        detail.write('source_index\tline\tprofile\tprefix\tconnected_graph\tcomponents\traw_short_completions\n')
    names=['partial_long03_pruned','partial_long14_pruned','tree_stalk03_pruned','tree_stalk14_pruned',
           'short_forest03_pruned','short_forest14_pruned']
    for source_index,path in enumerate(args.sources):
        count=0;opener=gzip.open if path.suffix=='.gz' else open
        with opener(path,'rt') as f:
            for line_number,line in enumerate(f,1):
                require(line.endswith('\n'),'unterminated prefix record')
                record=json.loads(line,object_pairs_hook=unique_object);actual=check_record(record,args.expected_arrows)
                profile=tuple(record['profile']);prefix=tuple(actual['prefix'])
                if profile in last:
                    previous=last[profile];require(previous<prefix,'strict per-profile lexicographic order')
                    require(not(len(previous)<=len(prefix) and prefix[:len(previous)]==previous),'prefix-free cylinders')
                last[profile]=prefix
                row=by_profile.setdefault(profile,{'records':0,'raw_total':0,**{name:0 for name in names}})
                side=actual['connected_graph'];raw=int(actual['raw_short_completions'])
                row['records']+=1;row['partial_long'+side+'_pruned']+=1;row['raw_total']+=raw
                graphs[side]+=1;total+=1;count+=1;raw_total+=raw
                if actual.get('tree_stalk_gate'):trees[side]+=1;row['tree_stalk'+side+'_pruned']+=1
                if actual.get('short_forest_gate'):forests[side]+=1;row['short_forest'+side+'_pruned']+=1
                joined={'source_index':source_index,'line':line_number,'prefix_record':record,'independent':actual}
                ordered.update(json.dumps(joined,sort_keys=True,separators=(',',':')).encode()+b'\n')
                if detail:detail.write(f"{source_index}\t{line_number}\t{list(profile)}\t{list(prefix)}\t{side}\t{actual['component_counts']}\t{raw}\n")
        inputs.append({'path':str(path),'sha256':digest(path),'records':count})
    if detail:detail.close()
    rows=[]
    for h,v in sorted(by_profile.items()):
        rows.append({'profile':list(h),'records':v['records'],**{name:v[name] for name in names},
                     'partial_raw_short_completions':str(v['raw_total'])})
    result={'status':'PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX','records':total,
            'connected_graph_counts':dict(graphs),'partial_long03_pruned':graphs['03'],'partial_long14_pruned':graphs['14'],
            'tree_stalk03_pruned':trees['03'],'tree_stalk14_pruned':trees['14'],
            'short_forest03_pruned':forests['03'],'short_forest14_pruned':forests['14'],
            'gate_version':'v18_singleton_two_component_or_complete_short_forest',
            'partial_raw_short_completions':str(raw_total),'profile_counts':rows,'inputs':inputs,
            'ordered_record_and_graph_comparison_sha256':ordered.hexdigest(),
            'checker_sha256':digest(Path(__file__)),'seconds':time.monotonic()-started,
            'integer_arithmetic':'Python unbounded integers; raw suffix count U^rP V^rQ W^rR',
            'scope_note':'Every supplied prefix is legal, satisfies its priority winner among singleton, two-component tree and completed-short-map forest gates, is exactly counted and prefix-free within its profile. Exhaustive subtree/remaining-record coverage is a separate scope join; this receipt alone does not claim the entire search is complete.'}
    if args.records:result['per_record_receipt']={'path':str(args.records),'sha256':digest(args.records)}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['status','records',*names,'partial_raw_short_completions','seconds']}),flush=True)

if __name__=='__main__':main()
