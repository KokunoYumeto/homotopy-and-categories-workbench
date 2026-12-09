#!/usr/bin/env python3
"""No-import independent four/five-object19 support, orbit and gate audit.

Old vertices are moved to new vertices; positive decorations are generated
from separator subsets, and each full decoration orbit is reconstructed as
a set. Predicates are rewritten from the proved statements, including the
recursive H2 tests and the separate rational graph/pendant supplement.
No composition search is inferred from a cardinality partition.
"""
from pathlib import Path
from itertools import combinations,permutations
from collections import Counter
from math import comb
import argparse,datetime,gzip,hashlib,json,time

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/scope19')
OUTBASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/multiobject_scope_audit')
ap=argparse.ArgumentParser();ap.add_argument('--objects',type=int,choices=[4,5],required=True)
args=ap.parse_args();K=args.objects;V=tuple(range(K));PAIRS=tuple(combinations(V,2));ORDERS=tuple(permutations(V))
DATA=BASE/f'objects{K}_v1';OUTBASE.mkdir(parents=True,exist_ok=True)
OUT=OUTBASE/f'objects{K}_independent_verified.json';assert not OUT.exists()
started=time.monotonic()
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def components(vertices,adj):
    todo=set(vertices);answer=[]
    while todo:
        first=min(todo);todo.remove(first);part={first};queue=[first]
        for a in queue:
            new=sorted(todo & adj[a]);todo.difference_update(new);part.update(new);queue.extend(new)
        answer.append(tuple(sorted(part)))
    return tuple(answer)
def moved_support(edges,p,opposite):
    result=[0]*(K*K)
    for i in V:result[(K+1)*i]=1
    for a,b in edges:
        x,y=p[a],p[b]
        if opposite:x,y=y,x
        if x>=y:return None
        result[K*x+y]=1
    return tuple(result)
def supports():
    counts=Counter();labelled=0
    for mask in range(1<<len(PAIRS)):
        edges=tuple(e for i,e in enumerate(PAIRS) if mask>>i&1);edge_set=set(edges)
        adj=[set()for _ in V]
        for a,b in edges:adj[a].add(b);adj[b].add(a)
        if len(components(V,adj))!=1:continue
        if any((a,b)in edge_set and(b,c)in edge_set and(a,c)not in edge_set
               for a,b,c in permutations(V,3)):continue
        images={q for p in ORDERS for opposite in [False,True]
                if(q:=moved_support(edges,p,opposite))is not None}
        counts[min(images)]+=1;labelled+=1
    return counts,labelled
def rank(vectors):
    basis={}
    for x in vectors:
        while x:
            low=(x&-x).bit_length()-1
            if low not in basis:basis[low]=x;break
            x^=basis[low]
    return len(basis)
def metadata(flat):
    edges=tuple((a,b)for a,b in PAIRS if flat[K*a+b]);edge_set=set(edges)
    adj=[set()for _ in V]
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    positions=tuple((i,i)for i in V)+edges;index={v:i for i,v in enumerate(positions)}
    maps=set()
    for p in ORDERS:
        for opposite in [False,True]:
            if moved_support(edges,p,opposite)!=flat:continue
            destinations=[]
            for a,b in positions:
                x,y=p[a],p[b]
                if opposite:x,y=y,x
                destinations.append(index[x,y])
            maps.add(tuple(destinations))
    assert tuple(range(len(positions)))in maps
    edge_index={e:i for i,e in enumerate(edges)}
    faces=[sum(1<<edge_index[e]for e in combinations(t,2))for t in combinations(V,3)
           if all(e in edge_set for e in combinations(t,2))]
    h1=len(edges)-K+1-rank(faces)
    cuts=[];blocks={}
    for mask in range(1,(1<<K)-1):
        a=tuple(i for i in V if mask>>i&1);b=tuple(i for i in V if not(mask>>i&1))
        blocks[mask]=components(a,adj)
        if not any(x in b and y in a for x,y in edges):cuts.append((a,b))
    return edges,adj,positions,tuple(sorted(maps)),h1,cuts,blocks
def height(vertices,hom):
    distances={}
    for b in vertices:distances[b]=1+max((distances[a]for a in vertices if a<b and hom(a,b)),default=-1)
    return max(distances.values(),default=0)
def reasons(matrix,meta):
    edges,adj,positions,maps,h1,cuts,blocks=meta
    if h1:return ['support_fundamental_group_surjection']
    hom=lambda a,b:matrix[K*a+b]
    corner=tuple(hom(i,i)for i in V)
    if all(c==1 for c in corner):return ['acyclic_dimension_or_exact_five_object_arrow_minimum32']
    found=set();parallel=tuple(e for e in edges if hom(*e)>=2)
    if not parallel:found.add('singleton_support_on_at_most_five_vertices')
    if max(corner)<=2 and height(V,hom)<=3:found.add('semisimple_height_at_most_three')
    if sum(hom(*e)-1 for e in edges)<=2 and max(corner)<=4:found.add('CP2:A-high-two-parallel')
    zero_corners=all(corner[a]<=4 or any(hom(a,b)==1 or hom(b,a)==1 for b in adj[a])for a in V)
    serial=any(b==c or hom(b,c)for a,b in parallel for c,d in parallel)
    if zero_corners and not serial:found.add('CP2:A-high-parallel-cut')
    h2_cache={0:True}
    def h2zero(vertices):
        mask=sum(1<<i for i in vertices)
        if mask in h2_cache:return h2_cache[mask]
        assert len(vertices)<=4
        answer=True
        for comp in blocks[mask]:
            if len(comp)==1:good=corner[comp[0]]<=4
            else:
                small=sum(hom(a,b)for a in comp for b in comp)<=2*len(comp)+1
                single=all(hom(a,b)<=1 for a in comp for b in comp if a!=b)
                semi=max(corner[a]for a in comp)<=2 and height(comp,hom)<=1
                contractible=any(all(hom(a,b)==1 for b in comp)or all(hom(b,a)==1 for b in comp)for a in comp)
                good=small or single or semi or contractible
                if not good:
                    for a in comp:
                        incoming=[b for b in comp if b!=a and hom(b,a)]
                        outgoing=[b for b in comp if b!=a and hom(a,b)]
                        comma=any(len(neighbors)==1 and value(a,neighbors[0])==1 and corner[neighbors[0]]==1
                                  for neighbors,value in [(incoming,lambda a,b:hom(b,a)),(outgoing,hom)])
                        neighbors=incoming+outgoing
                        pendant=len(neighbors)==1 and hom(a,neighbors[0])+hom(neighbors[0],a)==1 and corner[neighbors[0]]<=4
                        if (comma or pendant)and h2zero(tuple(b for b in comp if b!=a)):good=True;break
            if not good:answer=False;break
        h2_cache[mask]=answer;return answer
    for lower,upper in cuts:
        if all(hom(a,b)==1 for a in lower for b in upper):found.add('full_singleton_join')
        az,bz=h2zero(lower),h2zero(upper)
        if az and bz:found.add('CP2:A-two-block_recursive_H2')
        for block,extreme,sink,zero in [(lower,upper,True,az),(upper,lower,False,bz)]:
            if len(extreme)!=1:continue
            a=extreme[0];stalks=[hom(b,a)if sink else hom(a,b)for b in block]
            name='sink'if sink else'source'
            if corner[a]<=4 and all(x in(1,2)for x in stalks):found.add('CP2:A-high-small-binary_'+name)
            if zero and 1 in stalks:found.add('CP2:A-fixed-arrow_'+name+'_recursive_H2')
    for a in V:
        incoming=[b for b in V if b!=a and hom(b,a)];outgoing=[b for b in V if b!=a and hom(a,b)]
        if any(len(n)==1 and f(a,n[0])==1 and corner[n[0]]==1
               for n,f in [(incoming,lambda a,b:hom(b,a)),(outgoing,hom)]):found.add('actual_singleton_comma_below19')
        neighbors=incoming+outgoing
        if (not incoming or not outgoing)and neighbors and corner[a]>1 and all(hom(a,b)+hom(b,a)==1 for b in neighbors):
            found.add('actual_trivial_extreme_corner_below19')
        if len(neighbors)==1:
            b=neighbors[0];stalk=hom(a,b)+hom(b,a)
            if corner[a]==corner[b]==1 and stalk>=2:found.add('CP2:A-trivial-pendant-parallel-circle')
            if corner[a]==1 and stalk==1:
                others=[x for x in V if x not in(a,b)]
                same_direction=any((hom(x,b)if outgoing else hom(b,x))==1 for x in others)
                if same_direction:found.add('actual_singleton_pendant_fold_below19')
    if len(edges)==K-1:
        if any(corner[a]<=11 and all(corner[b]<=4 and(corner[b]<=2 or all(hom(b,x)+hom(x,b)<=2 for x in V if x!=b))
                                     for b in V if b!=a)for a in V):found.add('CP2:A-tree-small-binary-corners')
        if max(corner)<=11 and sum(c>2 for c in corner)<=1:found.add('CP2:A-tree-one-large-corner-eleven')
        if all(corner[a]<=5 for a in V if len(adj[a])>1):
            good=True
            for a,b in edges:
                lo,hi=sorted((corner[a],corner[b]));s=hom(a,b)
                good&=s<=2 or hi<=4 or lo+hi+s<=11 or(lo<=2 and hi<=11)or(lo,hi)==(3,5)
            if good:found.add('tree_edges_with_H3_zero_intersections')
        if any(len(adj[a])==K-1 and corner[a]<=11 and all(corner[b]<=2 for b in V if b!=a)for a in V):
            found.add('star_to_bounded_eleven_act')
    return sorted(found)

def graph_supplement(matrix):
    hom=lambda a,b:matrix[K*a+b];corner=lambda a:hom(a,a)
    def direct(vertices):
        edges=[(a,b)for a,b in combinations(vertices,2)if hom(a,b)]
        if all(corner(a)<=2 for a in vertices)and height(vertices,hom)<=3:
            return {'gate':'semisimple_height_three','vertices':list(vertices)}
        for a in vertices:
            other=tuple(b for b in vertices if b!=a)
            inc=[b for b in other if hom(b,a)];out=[b for b in other if hom(a,b)]
            if other and inc+out and(not inc or not out)and corner(a)<=8 and all(corner(b)<=2 for b in other)and height(other,hom)<=1:
                return {'gate':'semisimple_height_one_block_eight','vertices':list(vertices),'corner':a,
                        'opposite_block':list(other),'direction':'source'if not inc else'sink'}
        for a in vertices:
            other=tuple(b for b in vertices if b!=a)
            if other and corner(a)<=8 and all(corner(b)<=3 and hom(a,b)+hom(b,a)>0 for b in other)and all(not hom(b,c)and not hom(c,b)for b,c in combinations(other,2)):
                return {'gate':'star_eight_three_leaves','vertices':list(vertices),'center':a,'leaves':list(other)}
        if len(vertices)>=2 and len(edges)==len(vertices)-1:
            degrees={a:sum(a in e for e in edges)for a in vertices}
            if all(corner(a)<=5 for a in vertices if degrees[a]>1):
                witnesses=[]
                for a,b in edges:
                    lo,hi=sorted((corner(a),corner(b)));s=hom(a,b);why=[]
                    for truth,name in [(s<=2,'at_most_two_cross'),(hi<=4,'both_H2_zero'),
                        (lo+hi+s<=11,'total_at_most_eleven'),(lo<=2 and hi<=11,'projective_endpoint_eleven_act'),
                        ((lo,hi)==(3,5),'P5_small_graph'),(lo<=3 and hi<=8,'eight_three_graph')]:
                        if truth:why.append(name)
                    if not why:break
                    witnesses.append({'edge':[a,b],'conditions':why})
                if len(witnesses)==len(edges):return {'gate':'tree_edges_with_eight_three','vertices':list(vertices),'edge_witnesses':witnesses}
        for a in vertices:
            other=tuple(b for b in vertices if b!=a);neighbors=[b for b in other if hom(a,b)or hom(b,a)]
            if len(neighbors)==1 and corner(a)<=11 and corner(neighbors[0])<=2 and all(corner(b)<=2 for b in other)and height(other,hom)<=3:
                return {'gate':'pendant_eleven_semisimple_deletion','vertices':list(vertices),'pendant':a,'neighbor':neighbors[0],'deletion':list(other)}
        return None
    cache={}
    def visit(vertices):
        if vertices in cache:return cache[vertices]
        witness=direct(vertices)
        if witness:answer={'rational_pendant_deletions':[],'final':witness}
        else:
            answer=None
            for a in vertices:
                other=tuple(b for b in vertices if b!=a);neighbors=[b for b in other if hom(a,b)or hom(b,a)]
                if len(neighbors)!=1:continue
                b=neighbors[0]
                if hom(a,b)+hom(b,a)!=1 or corner(b)>4:continue
                next_witness=visit(other)
                if next_witness:
                    answer={'rational_pendant_deletions':[{'pendant':a,'neighbor':b,'retained':list(other)}]+next_witness['rational_pendant_deletions'],
                            'final':next_witness['final']};break
        cache[vertices]=answer;return answer
    return visit(V)

summary=json.loads((DATA/'scope_summary.json').read_text())
bindings=json.loads((DATA/'proof_bindings.json').read_text())
assert summary['objects']==K and summary['arrows']==19
assert info(ROOT/'acyclic/code/multiobject19_scope.py')['sha256']==summary['source_sha256']==bindings['source']['sha256']
assert info(DATA/'proof_bindings.json')['sha256']==summary['proof_bindings_sha256']
for ref in bindings['dependencies']:assert info(ref['path'])==ref
assert info(DATA/'all_profiles.jsonl.gz')['sha256']==summary['full_profile_stream_sha256']
assert info(DATA/'residual_profiles.tsv')['sha256']==summary['residual_ledger_sha256']
classes,labelled_supports=supports();assert len(classes)==summary['support_orbits_with_opposition']
assert labelled_supports==summary['topologically_labeled_connected_supports']
support_reports=[];incidence=Counter();residuals=[];total=proved=labelled=representative=0
ordered=hashlib.sha256()
with gzip.open(DATA/'all_profiles.jsonl.gz','rt')as stream:
    for si,(flat,multiplicity)in enumerate(sorted(classes.items())):
        meta=metadata(flat);edges,adj,positions,maps,h1,cuts,blocks=meta
        size=len(positions);count=covered=weight_sum=0
        for separators in combinations(range(1,19),size-1):
            ends=(0,)+separators+(19,);values=tuple(ends[i+1]-ends[i]for i in range(size))
            orbit=set()
            for destinations in maps:
                image=[0]*size
                for old,new in enumerate(destinations):image[new]=values[old]
                orbit.add(tuple(image))
            if values!=min(orbit):continue
            matrix=[0]*(K*K)
            for(a,b),value in zip(positions,values):matrix[K*a+b]=value
            why=reasons(matrix,meta)
            expected={'hom_matrix':matrix,'support_index':si,
                      'support_automorphism_orbit_weight':len(orbit),'proof_reasons':why}
            raw=next(stream);actual=json.loads(raw);assert actual==expected,(expected,actual)
            ordered.update((json.dumps(expected,sort_keys=True,separators=(',',':'))+'\n').encode())
            weight_sum+=len(orbit);count+=1;covered+=bool(why);incidence.update(why)
            if not why:residuals.append(tuple(matrix))
        expected_weight=comb(18,size-1);assert weight_sum==expected_weight
        report={'support_index':si,'hom_support':list(flat),'topological_labelings_and_opposite_supports':multiplicity,
                'automorphisms_and_anti_automorphisms':len(maps),'edges':len(edges),'support_H1_F2':h1,
                'labelled_decorations':expected_weight,'canonical_decorations':count,'proved_profiles':covered,
                'residual_profiles':count-covered,'orbit_weight_sum':weight_sum}
        assert report==summary['support_records'][si],(report,summary['support_records'][si])
        support_reports.append(report);total+=count;proved+=covered;labelled+=multiplicity*expected_weight;representative+=expected_weight
        print(json.dumps({'objects':K,'checked_support':si,'canonical_profiles':total,'seconds':round(time.monotonic()-started,3)}),flush=True)
    assert next(stream,None)is None
assert (total,proved,len(residuals))==((106561,102241,4320)if K==4 else(445562,444413,1149))
assert dict(incidence)==summary['proof_reason_incidence']
assert labelled==summary['topologically_labeled_decorations']and representative==summary['support_representative_labelled_decorations']
ledger=[tuple(map(int,line.split()))for line in(DATA/'residual_profiles.tsv').read_text().splitlines()]
assert residuals==ledger
hist=Counter(max(row[(K+1)*i]for i in V)for row in residuals)
assert {str(k):v for k,v in hist.items()}==summary['residual_corner_max_histogram']
supp_path=ROOT/'acyclic/outputs/nineteen_graph_scope_supplement.json';supp=json.loads(supp_path.read_text())
assert supp['status']=='COMPLETE_LITERAL_GRAPH_BLOCK_SCOPE_SUPPLEMENT_REQUIRES_INDEPENDENT_ADOPTION'
for ref in [supp['source'],supp['proof']]+supp['dependencies']:assert info(ref['path'])==ref
sc=next(x for x in supp['object_scopes']if x['objects']==K)
assert sc['previous_scope']==info(DATA/'scope_summary.json')and sc['original_ledger']==info(DATA/'residual_profiles.tsv')
selected=[];remaining=[];gate_counts=Counter()
for i,matrix in enumerate(residuals):
    witness=graph_supplement(matrix)
    assert sc['predicate_records'][i]=={'original_index':i,'selected':bool(witness),'witness':witness}
    if witness:selected.append(i);gate_counts[witness['final']['gate']]+=1
    else:remaining.append(i)
assert selected==sc['selected_indices']and remaining==sc['remaining_indices']and dict(gate_counts)==sc['gate_counts']
assert len(selected)==sc['removed_profiles']and len(remaining)==sc['remaining_profiles']
assert (len(selected),len(remaining))==((648,3672)if K==4 else(205,944))
assert info(sc['new_ledger']['path'])==sc['new_ledger']
new_ledger=[tuple(map(int,line.split()))for line in Path(sc['new_ledger']['path']).read_text().splitlines()]
assert new_ledger==[residuals[i]for i in remaining]
new_hist=Counter(max(row[(K+1)*i]for i in V)for row in new_ledger)
assert max(new_hist)==sc['remaining_max_corner']==7
assert sc['complete_canonical_profiles']==total and sc['complete_proved_profiles']==proved+len(selected)
result={'status':'PASS_INDEPENDENT_COMPLETE_NINETEEN_PROFILE_SCOPE_AND_GRAPH_SUPPLEMENT',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'objects':K,'arrows':19,
        'program':info(Path(__file__)),'producer':info(ROOT/'acyclic/code/multiobject19_scope.py'),
        'input_summary':info(DATA/'scope_summary.json'),'input_stream':info(DATA/'all_profiles.jsonl.gz'),
        'original_ledger':info(DATA/'residual_profiles.tsv'),'proof_bindings':info(DATA/'proof_bindings.json'),
        'dependencies':bindings['dependencies'],'graph_supplement':info(supp_path),
        'graph_supplement_dependencies':[supp['source'],supp['proof']]+supp['dependencies'],
        'new_ledger':info(sc['new_ledger']['path']),'labelled_supports':labelled_supports,
        'support_orbits':len(classes),'topologically_labelled_profiles':labelled,
        'canonical_profiles':total,'original_proved_profiles':proved,'original_residual_profiles':len(residuals),
        'graph_supplement_removed_profiles':len(selected),'proved_profiles':proved+len(selected),
        'residual_profiles':len(remaining),'maximum_residual_corner':7,'residual_corner_histogram':dict(new_hist),
        'original_reason_incidence':dict(incidence),'graph_supplement_gate_counts':dict(gate_counts),
        'support_records':support_reports,'ordered_reconstructed_record_sha256':ordered.hexdigest(),
        'seconds':time.monotonic()-started,
        'scope':'All connected acyclic supports, all positive19-arrow decorations modulo object permutations and opposition, every original proof reason, and every graph-supplement witness independently reconstructed. The remaining composition searches are explicitly pending.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':info(OUT),'objects':K,'canonical_profiles':total,'residual_profiles':len(remaining)}),flush=True)
