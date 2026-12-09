#!/usr/bin/env python3
"""Freeze a separate complete-short-map forest extension of the v17 producer."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18')
PARENT=OWN/'code/search_five_v17.cpp'
DEST=OWN/'code/search_five_v18.cpp'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(PARENT)=='2b1f41e966cf6fc851b0610dfaa2fcc69c5acd1a0f796e9c8f2b90f79b5db8be'
source=PARENT.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before))
 source=source.replace(before,after)
 changes.append({'before':before,'after':after})

replace('// V17: two binary source/sink stalks and at most five intermediate labels force a forest.',
        '// V18: completed P/R simple-image forests certify explicit short-map prefix cylinders.\n// V17: two binary source/sink stalks and at most five intermediate labels force a forest.')
replace('partial_tree03=0,partial_tree14=0;',
        'partial_tree03=0,partial_tree14=0,partial_forest03=0,partial_forest14=0;')
new_function=r'''
// This gate is called only after all four older universal-graph winners fail.
// A partially known image graph is never sufficient: P or R must be complete.
bool short_map_forest(const vector<int>&comp,const vector<int>&h){
 const int A=h[0],U=h[1],L=h[2],B=h[4],V=h[5],H=h[6],C=h[7],W=h[8],D=h[9];
 if(!((A<=2&&L<=2)||(D<=2&&H<=2)))return false;
 vector<int>P(A*B,-1),Q(B*C,-1),R(C*D,-1);
 bool completeP=true,completeR=true;
 for(int a=0;a<A;a++)for(int b=0;b<B;b++){int z=comp[hom[1][a]*n+hom[7][b]];if(z<0)completeP=false;else P[a*B+b]=z-hom[2][0];}
 for(int b=0;b<B;b++)for(int c=0;c<C;c++){int z=comp[hom[7][b]*n+hom[13][c]];if(z>=0)Q[b*C+c]=z-hom[8][0];}
 for(int c=0;c<C;c++)for(int d=0;d<D;d++){int z=comp[hom[13][c]*n+hom[19][d]];if(z<0)completeR=false;else R[c*D+d]=z-hom[14][0];}
 int vertices=0,edge_count=0,component_count=0;string which;
 auto forest=[&](int count,const set<pair<int,int>>&edges){
  vector<int>parent(count);iota(parent.begin(),parent.end(),0);int left=count;
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  for(auto[x,y]:edges){if(x<0||y<0||x>=count||y>=count||x==y)throw runtime_error("Invalid simple-forest edge");x=root(x);y=root(y);if(x==y)return false;parent[x]=y;left--;}
  vertices=count;edge_count=edges.size();component_count=left;return true;
 };
 if(A<=2&&L<=2&&completeP){
  set<pair<int,int>>edges;
  if(A==2)for(int b=0;b<B;b++){int x=P[b],y=P[B+b];if(x!=y)edges.insert(minmax(x,y));}
  if(forest(U,edges))which="03";
 }
 if(which.empty()&&D<=2&&H<=2&&completeR){
  set<pair<int,int>>edges;
  if(D==2)for(int c=0;c<C;c++){int x=R[c*D],y=R[c*D+1];if(x!=y)edges.insert(minmax(x,y));}
  if(forest(W,edges))which="14";
 }
 if(which.empty())return false;
 bool unknown=false;int prefix=0;ExactCounter raw=1;
 for(auto[data,bound]:vector<pair<const vector<int>*,int>>{{&P,U},{&Q,V},{&R,W}})for(int z:*data){
  if(z<0){unknown=true;if(raw>(~ExactCounter(0))/bound)throw runtime_error("Raw forest prefix count exceeds128bits");raw*=bound;}else{if(unknown)throw runtime_error("Forest short assignment is not a prefix");prefix++;}
 }
 if(which=="03"){partial03++;partial_forest03++;}else{partial14++;partial_forest14++;}
 if(partial_raw>(~ExactCounter(0))-raw)throw runtime_error("Raw prefix total exceeds128bits");partial_raw+=raw;
 auto list=[&](const vector<int>&x){partial<<'[';for(size_t i=0;i<x.size();i++){if(i)partial<<',';partial<<x[i];}partial<<']';};
 partial<<"{\"profile\":";list(h);partial<<",\"p\":";list(P);partial<<",\"q\":";list(Q);partial<<",\"r\":";list(R);
 partial<<",\"connected_graph\":\""<<which<<"\",\"vertex_counts\":["<<A*V+U*C<<','<<B*W+V*D<<"],\"prefix_length\":"<<prefix<<",\"raw_short_completions\":\""<<decimal_counter(raw)<<"\"";
 partial<<",\"short_forest_gate\":true,\"forest_vertices\":"<<vertices<<",\"forest_edges\":"<<edge_count<<",\"forest_components\":"<<component_count<<"}\n";
 return true;
}

'''
marker='// Exact finite cochain calculation for the universal category only.'
replace(marker,new_function+marker)
replace('  if(partial_long_graph(comp,h))return;',
        '  if(partial_long_graph(comp,h))return;\n  if(short_map_forest(comp,h))return;')
replace('array<unsigned long long,15>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14}',
        'array<unsigned long long,17>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14,partial_forest03,partial_forest14}')
replace(r'<<partial_tree14-before[14]<<",\"partial_raw_short_completions\":\""',
        r'<<partial_tree14-before[14]<<",\"short_forest03_pruned\":"<<partial_forest03-before[15]<<",\"short_forest14_pruned\":"<<partial_forest14-before[16]<<",\"partial_raw_short_completions\":\""')
replace(r'<<partial_tree14<<",\"partial_raw_short_completions\":\""',
        r'<<partial_tree14<<",\"short_forest03_pruned\":"<<partial_forest03<<",\"short_forest14_pruned\":"<<partial_forest14<<",\"partial_raw_short_completions\":\""')
assert not DEST.exists()
DEST.write_text(source)
WORK.mkdir(parents=True,exist_ok=True)
proofs=[OWN/'notes/universal_short_all_fields.tex',OWN/'notes/tree_stalk_gates.tex',
        OWN/'notes/partial_long_graphs.tex',OWN/'notes/two_binary_stalks_five_labels.tex',
        OWN/'notes/short_map_forest.tex']
manifest={'status':'FROZEN_V18_COMPLETE_SHORT_FOREST_DERIVATIVE',
          'utc':datetime.now(timezone.utc).isoformat(),
          'source':str(DEST),'source_sha256':sha(DEST),
          'parent_source':bind(PARENT),'derivation_source':bind(Path(__file__)),
          'proofs':[bind(p) for p in proofs],
          'schema':bind(OWN/'notes/partial_short_forest_schema_v18.md'),
          'changes':changes,
          'scope':'Only the proved complete-P/R forest prefix gate and its counters are added. All four older prefix winners retain priority and literal output bytes; all existing enumeration, profile, full-nerve and square calculations remain unchanged.'}
target=WORK/'source_manifest.json';assert not target.exists()
target.write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'status':manifest['status'],'source_sha256':sha(DEST),'manifest_sha256':sha(target)}))
