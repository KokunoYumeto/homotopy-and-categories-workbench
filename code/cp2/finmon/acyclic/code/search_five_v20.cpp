// FINMON_CP2, independent five-object acyclic-category search, 2026-11-25.
// Multiplication comp[a][b] means a followed by b; identities are 0,...,4.
// V20: connected generated long-product graphs with a fixed complete-map base.
// V19: every short two-cycle explicitly filled by known consecutive three-boundaries.
// V18: completed P/R simple-image forests certify explicit short-map prefix cylinders.
// V17: two binary source/sink stalks and at most five intermediate labels force a forest.
// V16: two-component known universal graphs under the proved tree-stalk hypotheses.
// V15: compatible-tree source/sink profile obstructions, A7:tree-stalk-profile.
// V14: connected known-edge universal graphs prune explicit short-map prefixes.
// V13: binary source/sink stalk obstruction after collapsing Hom(0,4).
// V12: full H2 basis and literal square primitives for the universal category.
// V11: universal short-product category, with every new prune emitted for an independent finite-nerve checker.
// V10: bounded memoization caches, and an explicit completed-prefix resume index.
// Eviction recomputes the same complete canonicalization test and never prunes.
// V9: collapse-longest-hom-set gate forces BOTH h03 and h14 >= 2.
// V8: compress the top-boundary row coordinates to internal faces only.
// V7: canonicalize successive adjacent product maps using projected stabilizers.
// V6: normalize new output labels in every nonadjacent hom-set by first use.
// Target intervals are processed by increasing length. Adjacent arrows remain labelled.
// V5: the checked objectwise binary-act-cone lemma also prunes profiles.
// V4: proved short-composite, long-composite and two-double profile gates.
// Composition-level pruning uses A7:short-composite-gates.
// V3: compressed literal table output; aborts on output errors.
// V2: top-H4 kernel pruning and proved four-double-hom rational-cup theorem.
// Relabelling normalization is exactly the proved v6/v7 first-use and prefix procedure.
// No opposition quotient or full-category isomorphism cache is used.
// Every unassigned typed composition branches over used labels and the least
// unused output label, by the proved first-use relabelling normalization.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <iomanip>
#include <string>
#include <vector>
#include <unordered_map>
#include <set>
#include <zlib.h>
#include <streambuf>
using namespace std;
using Mask=__uint128_t;
int n; unsigned long long completed_prefix=0; vector<pair<int,int>> hp;
vector<int> src,dst; vector<vector<int>> hom,domains;
vector<array<int,3>> assoc;
vector<vector<vector<int>>> simplex;
vector<int> pair_index, triple_index, full_triple_index;
unsigned long long top_pruned=0,double_profiles=0,short_profiles=0,long_profiles=0,graph_profiles=0,cup_pruned=0,binary_profiles=0,tree_profiles=0,binary_forest_profiles=0,adjacent_orbit_pruned=0;
vector<int> variables;
unsigned long long profiles=0, nodes=0, tables=0, h1pass=0,h2pass=0,retained=0;
class GzipBuffer:public streambuf{
 gzFile fp=nullptr; char bytes[65536];
 bool flush_buffer(){auto len=pptr()-pbase();if(len&&gzwrite(fp,pbase(),unsigned(len))!=len)return false;setp(bytes,bytes+sizeof(bytes));return true;}
 protected:int_type overflow(int_type c)override{if(!flush_buffer())return traits_type::eof();if(!traits_type::eq_int_type(c,traits_type::eof())){*pptr()=traits_type::to_char_type(c);pbump(1);}return traits_type::not_eof(c);}
 int sync()override{return flush_buffer()?0:-1;}
 public:void open(const string&path){fp=gzopen(path.c_str(),"wb6");if(!fp)throw runtime_error("cannot open gzip output");setp(bytes,bytes+sizeof(bytes));}
 void close(){if(fp){if(!flush_buffer())throw runtime_error("gzip write failed");int code=gzclose(fp);fp=nullptr;if(code!=Z_OK)throw runtime_error("gzip close failed");}}
 ~GzipBuffer(){if(fp){flush_buffer();gzclose(fp);}}
};
class GzipOutput:public ostream{GzipBuffer buf;public:GzipOutput():ostream(&buf){exceptions(ios::badbit|ios::failbit);}void open(const string&p){buf.open(p);}void close(){flush();buf.close();}};
GzipOutput cert,universal,partial;ofstream profilelog;
unsigned long long universal_h3=0,universal_h2=0,universal_square=0,partial03=0,partial14=0,partial_tree03=0,partial_tree14=0,partial_forest03=0,partial_forest14=0,partial_restriction03=0,partial_restriction14=0,partial_generated03=0,partial_generated14=0;
using ExactCounter=__uint128_t;
ExactCounter partial_raw=0;
string decimal_counter(ExactCounter x){if(!x)return "0";string out;while(x){out.push_back(char('0'+x%10));x/=10;}reverse(out.begin(),out.end());return out;}

int bit(Mask v){return (v>>64)?127-__builtin_clzll((uint64_t)(v>>64)):63-__builtin_clzll((uint64_t)v);}
int rank2(const vector<Mask>&vs){array<Mask,128>p{};int rank=0;for(Mask v:vs)while(v){int b=bit(v);if(p[b])v^=p[b];else{p[b]=v;rank++;break;}}return rank;}
vector<Mask> boundary(const vector<int>& comp,int degree){
 vector<Mask>res;
 for(const auto& s:simplex[degree]){
  Mask v=0;
  if(degree==2){v=(Mask(1)<<(s[0]-5))^(Mask(1)<<(s[1]-5))^(Mask(1)<<(comp[s[0]*n+s[1]]-5));}
  else if(degree==3){
   int a=s[0],b=s[1],c=s[2];
   v=(Mask(1)<<pair_index[b*n+c])^(Mask(1)<<pair_index[comp[a*n+b]*n+c])^(Mask(1)<<pair_index[a*n+comp[b*n+c]])^(Mask(1)<<pair_index[a*n+b]);
  } else throw runtime_error("unexpected boundary degree");
  res.push_back(v);
 }
 return res;
}
// -1 if a length-two composition has not yet been assigned.
// Otherwise exact H4 dimension, using ker(d0) intersection ker(d4).
int top_betti(const vector<int>&comp){
 const auto&A=hom[1];const auto&B=hom[7];const auto&C=hom[13];const auto&D=hom[19];
 for(int a:A)for(int b:B)if(comp[a*n+b]<0)return -1;
 for(int b:B)for(int c:C)if(comp[b*n+c]<0)return -1;
 for(int c:C)for(int d:D)if(comp[c*n+d]<0)return -1;
 vector<Mask>columns;
 for(size_t i=1;i<A.size();i++)for(int b:B)for(int c:C)for(size_t j=1;j<D.size();j++){
  Mask v=0;
  for(int a:{A[0],A[i]})for(int d:{D[0],D[j]}){
   v^=Mask(1)<<triple_index[(comp[a*n+b]*n+c)*n+d];
   v^=Mask(1)<<triple_index[(a*n+comp[b*n+c])*n+d];
   v^=Mask(1)<<triple_index[(a*n+b)*n+comp[c*n+d]];
  }
  columns.push_back(v);
 }
 return int(columns.size())-rank2(columns);
}
void assess(const vector<int>&comp,const vector<int>&h){
 tables++;
 // Every profile has connected total-chain support, so rank(d1)=4.
 int r2=rank2(boundary(comp,2));
 if(int(simplex[1].size())-4-r2!=0)return;h1pass++;
 int r3=rank2(boundary(comp,3));
 if(int(simplex[2].size())-r2-r3!=1)return;h2pass++;
 int r4=int(simplex[4].size())-1;
 if(int(simplex[3].size())-r3-r4!=0)throw runtime_error("Euler consistency failed");
 retained++;
 cert<<"{\"profile\":[";for(int i=0;i<10;i++){if(i)cert<<',';cert<<h[i];}
 cert<<"],\"products\":[";bool first=true;
 for(int a=5;a<n;a++)for(int b=5;b<n;b++)if(dst[a]==src[b]){if(!first)cert<<',';first=false;cert<<comp[a*n+b];}
 cert<<"]}\n";
}
bool close_associativity(vector<int>&comp){
 bool changed=true;
 while(changed){changed=false;
  for(auto q:assoc){int a=q[0],b=q[1],c=q[2];int ab=comp[a*n+b],bc=comp[b*n+c];if(ab<0||bc<0)continue;
   int i=ab*n+c,j=a*n+bc;
   if(comp[i]>=0&&comp[j]>=0){if(comp[i]!=comp[j])return false;}
   else if(comp[i]>=0){comp[j]=comp[i];changed=true;}
   else if(comp[j]>=0){comp[i]=comp[j];changed=true;}
  }
 }
 return true;
}
bool short_composition_zero(const vector<int>&comp){
 const auto&A=hom[1];const auto&B=hom[7];const auto&C=hom[13];const auto&D=hom[19];
 bool collapse=true;
 for(int b:B){int v=comp[A[0]*n+b];if(v<0){collapse=false;break;}for(int a:A)if(comp[a*n+b]!=v){collapse=false;break;}}
 if(collapse)return true;
 collapse=true;
 for(int c:C){int v=comp[c*n+D[0]];if(v<0){collapse=false;break;}for(int d:D)if(comp[c*n+d]!=v){collapse=false;break;}}
 if(collapse)return true;
 for(int c:C){int v=comp[B[0]*n+c];if(v<0)continue;bool same=true;for(int b:B)if(comp[b*n+c]!=v){same=false;break;}if(same)return true;}
 for(int b:B){int v=comp[b*n+C[0]];if(v<0)continue;bool same=true;for(int c:C)if(comp[b*n+c]!=v){same=false;break;}if(same)return true;}
 return false;
}

struct PrefixOrbit { bool keep; vector<vector<int>> next; };
unordered_map<string,PrefixOrbit> cacheU,cacheV;
unordered_map<string,bool> cacheW;
vector<vector<int>> perA,perB,perC,perD;
vector<vector<int>> perms(int d){vector<vector<int>> out;vector<int> p(d);iota(p.begin(),p.end(),0);do{out.push_back(p);}while(next_permutation(p.begin(),p.end()));return out;}
string transformed_map(const string&code,int rows,int cols,const vector<int>&p,const vector<int>&q){
 array<int,256>rename;rename.fill(-1);int used=0;string out;
 for(int i:p)for(int j:q){unsigned char z=code[i*cols+j];if(rename[z]<0)rename[z]=used++;out.push_back(char(rename[z]));}
 return out;
}
PrefixOrbit prefix_orbit(const string&code,int rows,int cols,const vector<vector<int>>&left,const vector<vector<int>>&right){
 PrefixOrbit out{true,{}};
 for(const auto&q:right){bool fixes=false;
  for(const auto&p:left){string t=transformed_map(code,rows,cols,p,q);if(t<code)return {false,{}};if(t==code)fixes=true;}
  if(fixes)out.next.push_back(q);
 }
 if(out.next.empty())throw runtime_error("identity missing from projected stabilizer");
 return out;
}
bool map_code(const vector<int>&comp,int lhs,int rhs,string&code){
 const auto&A=hom[lhs];const auto&B=hom[rhs];int offset=hom[src[A[0]]*5+dst[B[0]]][0];
 for(int a:A)for(int b:B){int z=comp[a*n+b];if(z<0)return false;code.push_back(char(z-offset));}
 return true;
}
bool canonical_adjacent_prefix(const vector<int>&comp){
 // These maps store deterministic test results only. Clearing one changes
 // no DFS branch or output label; a later lookup reruns the identical test.
 if(cacheU.size()>4096)cacheU.clear();
 if(cacheV.size()>4096)cacheV.clear();
 if(cacheW.size()>4096)cacheW.clear();
 string u,v,w;if(!map_code(comp,1,7,u))return true;
 auto cu=cacheU.find(u);if(cu==cacheU.end())cu=cacheU.emplace(u,prefix_orbit(u,hom[1].size(),hom[7].size(),perA,perB)).first;
 if(!cu->second.keep)return false;
 if(!map_code(comp,7,13,v))return true;
 string uv=u+char(127)+v;auto cv=cacheV.find(uv);if(cv==cacheV.end())cv=cacheV.emplace(uv,prefix_orbit(v,hom[7].size(),hom[13].size(),cu->second.next,perC)).first;
 if(!cv->second.keep)return false;
 if(!map_code(comp,13,19,w))return true;
 string uvw=uv+char(127)+w;auto cw=cacheW.find(uvw);
 if(cw==cacheW.end())cw=cacheW.emplace(uvw,prefix_orbit(w,hom[13].size(),hom[19].size(),cv->second.next,perD).keep).first;
 return cw->second;
}
// Every known-edge graph is a subgraph of every completion's graph.
// Component counts therefore certify the entire explicitly recorded prefix cylinder.
// Singleton03, singleton14, tree03, tree14 is the fixed winner priority.
bool partial_long_graph(const vector<int>&comp,const vector<int>&h){
 const int A=h[0],B=h[4],C=h[7],D=h[9],U=h[1],V=h[5],W=h[8];
 vector<int>Q(B*C,-1);vector<bool>seenQ(V,false);int countQ=0;
 for(int b=0;b<B;b++)for(int c=0;c<C;c++){int z=comp[hom[7][b]*n+hom[13][c]];if(z>=0){z-=hom[8][0];Q[b*C+c]=z;if(!seenQ[z]){seenQ[z]=true;countQ++;}}}
 // Every missing V value leaves at least A or D isolated vertices, plus
 // the nonempty other side. Since A,D>=2, neither graph can have<=2 components.
 if(countQ<V)return false;
 vector<int>P(A*B,-1),R(C*D,-1);
 for(int a=0;a<A;a++)for(int b=0;b<B;b++){int z=comp[hom[1][a]*n+hom[7][b]];if(z>=0)P[a*B+b]=z-hom[2][0];}
 for(int c=0;c<C;c++)for(int d=0;d<D;d++){int z=comp[hom[13][c]*n+hom[19][d]];if(z>=0)R[c*D+d]=z-hom[14][0];}
 auto components=[&](int vertices,const vector<pair<int,int>>&edges){
  vector<int>parent(vertices);iota(parent.begin(),parent.end(),0);int left=vertices;
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  for(auto[x,y]:edges){x=root(x);y=root(y);if(x!=y){parent[x]=y;left--;}}return left;
 };
 vector<pair<int,int>>edges;
 for(int a=0;a<A;a++)for(int b=0;b<B;b++)for(int c=0;c<C;c++)if(P[a*B+b]>=0&&Q[b*C+c]>=0)edges.push_back({a*V+Q[b*C+c],A*V+P[a*B+b]*C+c});
 const int components03=components(A*V+U*C,edges);
 edges.clear();for(int b=0;b<B;b++)for(int c=0;c<C;c++)for(int d=0;d<D;d++)if(Q[b*C+c]>=0&&R[c*D+d]>=0)edges.push_back({b*W+R[c*D+d],B*W+Q[b*C+c]*D+d});
 const int components14=components(B*W+V*D,edges);
 string which;bool tree=false;
 if(components03==1)which="03";
 else if(components14==1)which="14";
 else if(components03==2&&(U<=2||(A<=2&&B<=3))){which="03";tree=true;}
 else if(components14==2&&(W<=2||(D<=2&&C<=3))){which="14";tree=true;}
 if(which.empty())return false;
 bool unknown=false;int prefix=0;ExactCounter raw=1;
 for(auto[data,bound]:vector<pair<const vector<int>*,int>>{{&P,U},{&Q,V},{&R,W}})for(int z:*data){
  if(z<0){unknown=true;if(raw>(~ExactCounter(0))/bound)throw runtime_error("Raw prefix count exceeds128bits");raw*=bound;}else{if(unknown)throw runtime_error("Short assignment is not a prefix");prefix++;}
 }
 if(which=="03"){partial03++;partial_tree03+=tree;}else{partial14++;partial_tree14+=tree;}
 if(partial_raw>(~ExactCounter(0))-raw)throw runtime_error("Raw prefix total exceeds128bits");partial_raw+=raw;
 auto list=[&](const vector<int>&x){partial<<'[';for(size_t i=0;i<x.size();i++){if(i)partial<<',';partial<<x[i];}partial<<']';};
 partial<<"{\"profile\":";list(h);partial<<",\"p\":";list(P);partial<<",\"q\":";list(Q);partial<<",\"r\":";list(R);
 partial<<",\"connected_graph\":\""<<which<<"\",\"vertex_counts\":["<<A*V+U*C<<','<<B*W+V*D<<"],\"prefix_length\":"<<prefix<<",\"raw_short_completions\":\""<<decimal_counter(raw)<<"\"";
 if(tree)partial<<",\"tree_stalk_gate\":true,\"component_counts\":["<<components03<<','<<components14<<']';
 partial<<"}\n";
 return true;
}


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


struct RestrictionWitness{vector<Mask>cycles,fillings;array<int,4>dimensions{};int known=0;};
unordered_map<string,vector<Mask>>restriction_cycle_cache;
set<string>restriction_failed_source_cache;
string restriction_code(const vector<int>&values){string out;for(int z:values)out.push_back(char(z+1));return out;}
string restriction_hex(Mask value){string out;do{out.push_back("0123456789abcdef"[int(value&15)]);value>>=4;}while(value);reverse(out.begin(),out.end());return "0x"+out;}
vector<Mask>restriction_kernel(int X,int Y,int J,const vector<int>&P){
 if(X+Y+J>128||X*Y>128)throw runtime_error("Restriction kernel capacity exceeded");
 array<Mask,128>basis{},combination{};vector<Mask>cycles;
 for(int x=0;x<X;x++)for(int y=0;y<Y;y++){
  int j=x*Y+y;if(P[j]<0)throw runtime_error("Incomplete restriction base map");
  Mask value=(Mask(1)<<x)^(Mask(1)<<(X+y))^(Mask(1)<<(X+Y+P[j])),combo=Mask(1)<<j;
  while(value){int p=bit(value);if(!basis[p]){basis[p]=value;combination[p]=combo;break;}value^=basis[p];combo^=combination[p];}
  if(!value)cycles.push_back(combo);
 }
 return cycles;
}
bool restriction_fill(int X,int Y,int Z,int J,int K,const vector<int>&L,const vector<int>&R,bool left,RestrictionWitness&out){
 int f2=X*Y+X*K+J*Z+Y*Z,f3=X*Y*Z;
 if(f2>128||f3>128)throw runtime_error("Restriction filling capacity exceeded");
 if(left){
  string key=restriction_code(L);auto found=restriction_cycle_cache.find(key);
  if(found==restriction_cycle_cache.end())found=restriction_cycle_cache.emplace(key,restriction_kernel(X,Y,J,L)).first;
  out.cycles=found->second;
 }else out.cycles=restriction_kernel(Y,Z,K,R);
 out.dimensions={left?X+Y+J:Y+Z+K,left?X*Y:Y*Z,f2,f3};
 array<Mask,128>basis{},combination{};
 for(int x=0;x<X;x++)for(int y=0;y<Y;y++)for(int z=0;z<Z;z++)if(L[x*Y+y]>=0&&R[y*Z+z]>=0){
  out.known++;int j=(x*Y+y)*Z+z;
  Mask value=(Mask(1)<<(x*Y+y))^(Mask(1)<<(X*Y+x*K+R[y*Z+z]))
    ^(Mask(1)<<(X*Y+X*K+L[x*Y+y]*Z+z))^(Mask(1)<<(X*Y+X*K+J*Z+y*Z+z));
  Mask combo=Mask(1)<<j;
  while(value){int p=bit(value);if(!basis[p]){basis[p]=value;combination[p]=combo;break;}value^=basis[p];combo^=combination[p];}
 }
 int shift=left?0:X*Y+X*K+J*Z;
 for(Mask cycle:out.cycles){
  Mask value=cycle<<shift,fill=0;
  while(value){int p=bit(value);if(!basis[p])return false;value^=basis[p];fill^=combination[p];}
  out.fillings.push_back(fill);
 }
 return true;
}
// Only failed source(P,Q) tests and complete P kernel bases are memoized.
// Neither depends on R or on longer compositions. Eviction only recomputes.
bool short_restriction(const vector<int>&comp,const vector<int>&h){
 if(restriction_cycle_cache.size()>4096)restriction_cycle_cache.clear();
 if(restriction_failed_source_cache.size()>4096)restriction_failed_source_cache.clear();
 const int A=h[0],U=h[1],B=h[4],V=h[5],C=h[7],W=h[8],D=h[9];
 vector<int>P(A*B,-1),Q(B*C,-1),R(C*D,-1);bool completeP=true,completeR=true;
 for(int a=0;a<A;a++)for(int b=0;b<B;b++){int z=comp[hom[1][a]*n+hom[7][b]];if(z<0)completeP=false;else P[a*B+b]=z-hom[2][0];}
 for(int b=0;b<B;b++)for(int c=0;c<C;c++){int z=comp[hom[7][b]*n+hom[13][c]];if(z>=0)Q[b*C+c]=z-hom[8][0];}
 for(int c=0;c<C;c++)for(int d=0;d<D;d++){int z=comp[hom[13][c]*n+hom[19][d]];if(z<0)completeR=false;else R[c*D+d]=z-hom[14][0];}
 string which,side;RestrictionWitness witness;
 if(completeP){
  string key=restriction_code(P)+char(127)+restriction_code(Q);
  if(!restriction_failed_source_cache.count(key)){
   if(restriction_fill(A,B,C,U,V,P,Q,true,witness)){which="03";side="012";}
   else restriction_failed_source_cache.insert(key);
  }
 }
 if(which.empty()&&completeR){
  witness=RestrictionWitness{};
  if(restriction_fill(B,C,D,V,W,Q,R,false,witness)){which="14";side="234";}
 }
 if(which.empty())return false;
 bool unknown=false;int prefix=0;ExactCounter raw=1;
 for(auto[data,bound]:vector<pair<const vector<int>*,int>>{{&P,U},{&Q,V},{&R,W}})for(int z:*data){
  if(z<0){unknown=true;if(raw>(~ExactCounter(0))/bound)throw runtime_error("Raw restriction prefix count exceeds128bits");raw*=bound;}else{if(unknown)throw runtime_error("Restriction short assignment is not a prefix");prefix++;}
 }
 if(which=="03"){partial03++;partial_restriction03++;}else{partial14++;partial_restriction14++;}
 if(partial_raw>(~ExactCounter(0))-raw)throw runtime_error("Raw prefix total exceeds128bits");partial_raw+=raw;
 auto list=[&](const vector<int>&x){partial<<'[';for(size_t i=0;i<x.size();i++){if(i)partial<<',';partial<<x[i];}partial<<']';};
 partial<<"{\"profile\":";list(h);partial<<",\"p\":";list(P);partial<<",\"q\":";list(Q);partial<<",\"r\":";list(R);
 partial<<",\"connected_graph\":\""<<which<<"\",\"vertex_counts\":["<<A*V+U*C<<','<<B*W+V*D<<"],\"prefix_length\":"<<prefix<<",\"raw_short_completions\":\""<<decimal_counter(raw)<<"\"";
 partial<<",\"short_restriction_gate\":true,\"restriction_side\":\""<<side<<"\",\"chain_dimensions\":[";
 for(int i=0;i<4;i++){if(i)partial<<',';partial<<witness.dimensions[i];}
 partial<<"],\"known_triples\":"<<witness.known<<",\"cycle_basis_and_fillings\":[";
 for(size_t j=0;j<witness.cycles.size();j++){if(j)partial<<',';partial<<"{\"cycle\":\""<<restriction_hex(witness.cycles[j])<<"\",\"filling\":\""<<restriction_hex(witness.fillings[j])<<"\"}";}
 partial<<"]}\n";return true;
}

struct GeneratedGraphs{array<int,2>vertices{-1,-1},counts{-1,-1};};
GeneratedGraphs generated_graph_data(const vector<int>&P,const vector<int>&Q,const vector<int>&R,const vector<int>&h){
 const int A=h[0],U=h[1],B=h[4],V=h[5],C=h[7],W=h[8],D=h[9];
 GeneratedGraphs out;vector<unsigned char>usedQ(V,0);for(int v:Q)if(v>=0)usedQ[v]=1;
 auto count_active=[&](vector<int>&parent,const vector<unsigned char>&active,int which){
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  vector<unsigned char>seen(parent.size(),0);out.vertices[which]=0;out.counts[which]=0;
  for(size_t i=0;i<active.size();i++)if(active[i]){out.vertices[which]++;int r=root(int(i));if(!seen[r]){seen[r]=1;out.counts[which]++;}}
 };
 if(find(P.begin(),P.end(),-1)==P.end()){
  int N=A*V+U*C;vector<int>parent(N);iota(parent.begin(),parent.end(),0);vector<unsigned char>active(N,0),usedP(U,0);
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  for(int u:P)usedP[u]=1;
  for(int u=0;u<U;u++)if(usedP[u])for(int c=0;c<C;c++)active[A*V+u*C+c]=1;
  for(int a=0;a<A;a++)for(int v=0;v<V;v++)if(usedQ[v])active[a*V+v]=1;
  for(int a=0;a<A;a++)for(int b=0;b<B;b++)for(int c=0;c<C;c++)if(Q[b*C+c]>=0){
   int x=a*V+Q[b*C+c],y=A*V+P[a*B+b]*C+c;
   if(!active[x]||!active[y])throw runtime_error("Generated03 edge outside declared vertex set");
   parent[root(x)]=root(y);
  }
  count_active(parent,active,0);
 }
 if(find(R.begin(),R.end(),-1)==R.end()){
  int N=B*W+V*D;vector<int>parent(N);iota(parent.begin(),parent.end(),0);vector<unsigned char>active(N,0),usedR(W,0);
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  for(int w:R)usedR[w]=1;
  for(int b=0;b<B;b++)for(int w=0;w<W;w++)if(usedR[w])active[b*W+w]=1;
  for(int v=0;v<V;v++)if(usedQ[v])for(int d=0;d<D;d++)active[B*W+v*D+d]=1;
  for(int b=0;b<B;b++)for(int c=0;c<C;c++)for(int d=0;d<D;d++)if(Q[b*C+c]>=0){
   int x=b*W+R[c*D+d],y=B*W+Q[b*C+c]*D+d;
   if(!active[x]||!active[y])throw runtime_error("Generated14 edge outside declared vertex set");
   parent[root(x)]=root(y);
  }
  count_active(parent,active,1);
 }
 return out;
}
bool generated_long_graph(const vector<int>&comp,const vector<int>&h){
 const int A=h[0],U=h[1],B=h[4],V=h[5],C=h[7],W=h[8],D=h[9];
 vector<int>P(A*B,-1),Q(B*C,-1),R(C*D,-1);
 for(int a=0;a<A;a++)for(int b=0;b<B;b++){int z=comp[hom[1][a]*n+hom[7][b]];if(z>=0)P[a*B+b]=z-hom[2][0];}
 for(int b=0;b<B;b++)for(int c=0;c<C;c++){int z=comp[hom[7][b]*n+hom[13][c]];if(z>=0)Q[b*C+c]=z-hom[8][0];}
 for(int c=0;c<C;c++)for(int d=0;d<D;d++){int z=comp[hom[13][c]*n+hom[19][d]];if(z>=0)R[c*D+d]=z-hom[14][0];}
 auto graphs=generated_graph_data(P,Q,R,h);string which;
 if(graphs.counts[0]==1)which="03";else if(graphs.counts[1]==1)which="14";else return false;
 bool unknown=false;int prefix=0;ExactCounter raw=1;
 for(auto[data,bound]:vector<pair<const vector<int>*,int>>{{&P,U},{&Q,V},{&R,W}})for(int z:*data){
  if(z<0){unknown=true;if(raw>(~ExactCounter(0))/bound)throw runtime_error("Raw generated prefix count exceeds128bits");raw*=bound;}
  else{if(unknown)throw runtime_error("Generated short assignment is not a prefix");prefix++;}
 }
 if(which=="03"){partial03++;partial_generated03++;}else{partial14++;partial_generated14++;}
 if(partial_raw>(~ExactCounter(0))-raw)throw runtime_error("Raw prefix total exceeds128bits");partial_raw+=raw;
 auto list=[&](const vector<int>&x){partial<<'[';for(size_t i=0;i<x.size();i++){if(i)partial<<',';partial<<x[i];}partial<<']';};
 partial<<"{\"profile\":";list(h);partial<<",\"p\":";list(P);partial<<",\"q\":";list(Q);partial<<",\"r\":";list(R);
 partial<<",\"connected_graph\":\""<<which<<"\",\"vertex_counts\":["<<A*V+U*C<<','<<B*W+V*D<<"],\"prefix_length\":"<<prefix<<",\"raw_short_completions\":\""<<decimal_counter(raw)<<"\"";
 partial<<",\"generated_long_gate\":true,\"generated_vertex_counts\":["<<graphs.vertices[0]<<','<<graphs.vertices[1]<<"],\"generated_component_counts\":["<<graphs.counts[0]<<','<<graphs.counts[1]<<"]}\n";
 return true;
}


// Exact finite cochain calculation for the universal category only.
// Word order is lexicographic arrow-tuple order in each normalized degree.
using UniversalRow=array<uint64_t,4>;
using UniversalCochain=array<uint64_t,8>;
struct SquareWitness {UniversalCochain alpha;UniversalRow primitive;};
template<size_t K>int word_top(const array<uint64_t,K>&x){
 for(int j=int(K)-1;j>=0;j--)if(x[j])return 64*j+63-__builtin_clzll(x[j]);return -1;
}
template<size_t K>void word_xor(array<uint64_t,K>&x,const array<uint64_t,K>&y){for(size_t j=0;j<K;j++)x[j]^=y[j];}
template<size_t K>bool word_dot(const array<uint64_t,K>&x,const array<uint64_t,K>&y){unsigned p=0;for(size_t j=0;j<K;j++)p^=__builtin_parityll(x[j]&y[j]);return p;}
template<size_t K>string word_hex(const array<uint64_t,K>&x){
 ostringstream out;out<<"0x"<<hex;int j=int(K)-1;while(j>0&&!x[j])j--;out<<x[j];
 for(j--;j>=0;j--)out<<setw(16)<<setfill('0')<<x[j];return out.str();
}
bool universal_squares_zero(const vector<int>&comp,const vector<UniversalRow>&rows,
 const vector<pair<int,int>>&pairs,const vector<int>&T,const vector<int>&pi,int N,
 const vector<int>&rename,int expected_b2,vector<SquareWitness>&witness){
 int f2=pairs.size(),f3=simplex[3].size(),f4=simplex[4].size();
 if(f2>512||f3>256||f4>256)throw runtime_error("Universal cochain capacity exceeded");
 // Eliminate the full d4 columns, recording their original-column combinations.
 array<UniversalRow,256>d4basis{},d4comb{};array<bool,256>d4used{};
 UniversalRow cycle{};int dependencies=0;
 vector<pair<int,int>>cup_pairs;
 for(int j=0;j<f4;j++){
  const auto&w=simplex[4][j];int a=w[0],b=w[1],c=w[2],d=w[3];UniversalRow value{},comb{};comb[j/64]|=uint64_t(1)<<(j%64);
  auto face=[&](int x,int y,int z){int row=full_triple_index[(x*n+y)*n+z];if(row<0)throw runtime_error("Full d4 face missing");value[row/64]^=uint64_t(1)<<(row%64);};
  face(b,c,d);face(comp[a*n+b],c,d);face(a,comp[b*n+c],d);face(a,b,comp[c*n+d]);face(a,b,c);
  int left=pi[rename[a]*N+rename[b]],right=pi[rename[c]*N+rename[d]];
  if(left<0||right<0)throw runtime_error("Cup pair missing");cup_pairs.push_back({left,right});
  while(true){int p=word_top(value);if(p<0){cycle=comb;dependencies++;break;}
   if(!d4used[p]){d4used[p]=true;d4basis[p]=value;d4comb[p]=comb;break;}
   word_xor(value,d4basis[p]);word_xor(comb,d4comb[p]);
  }
 }
 if(dependencies!=1||word_top(cycle)<0)throw runtime_error("Independent universal top-kernel disagreement");
 // A row of delta2 is a column of d3.  Retain a complete triangular equation basis.
 vector<UniversalCochain>equation(f2);vector<bool>eq_used(f2,false);
 for(int j=0;j<f3;j++){
  UniversalCochain v{};for(int r=0;r<f2;r++)if((rows[r][j/64]>>(j%64))&1)v[r/64]|=uint64_t(1)<<(r%64);
  while(true){int p=word_top(v);if(p<0)break;if(!eq_used[p]){eq_used[p]=true;equation[p]=v;break;}word_xor(v,equation[p]);}
 }
 // Initialize the quotient-span with every literal coboundary delta1(edge).
 vector<UniversalCochain>span(f2);vector<bool>span_used(f2,false);
 auto insert=[&](UniversalCochain value){
  while(true){int p=word_top(value);if(p<0)return false;if(!span_used[p]){span_used[p]=true;span[p]=value;return true;}word_xor(value,span[p]);}
 };
 int coboundary_rank=0;
 for(int edge=5;edge<N;edge++){
  UniversalCochain value{};
  for(int j=0;j<f2;j++){auto[a,b]=pairs[j];if((a==edge)^(b==edge)^(T[a*N+b]==edge))value[j/64]^=uint64_t(1)<<(j%64);}
  coboundary_rank+=insert(value);
 }
 if(coboundary_rank!=N-9)throw runtime_error("Universal H1 rank disagreement");
 int basis_count=0;
 for(int free=0;free<f2;free++)if(!eq_used[free]){
  UniversalCochain alpha{};alpha[free/64]|=uint64_t(1)<<(free%64);
  for(int p=0;p<f2;p++)if(eq_used[p]&&word_dot(equation[p],alpha))alpha[p/64]^=uint64_t(1)<<(p%64);
  if(!insert(alpha))continue;basis_count++;
  UniversalRow square{};
  for(int j=0;j<f4;j++){auto[x,y]=cup_pairs[j];if(((alpha[x/64]>>(x%64))&(alpha[y/64]>>(y%64)))&1)square[j/64]|=uint64_t(1)<<(j%64);}
  if(word_dot(square,cycle))return false;
  UniversalRow primitive{};
  for(int p=0;p<f3;p++)if(d4used[p]&&(word_dot(d4comb[p],square)^word_dot(d4basis[p],primitive)))primitive[p/64]^=uint64_t(1)<<(p%64);
  // Literal primitive equations, independent of the triangular back substitution.
  for(int j=0;j<f4;j++){
   const auto&w=simplex[4][j];int a=w[0],b=w[1],c=w[2],d=w[3];bool value=false;
   auto at=[&](int x,int y,int z){int k=full_triple_index[(x*n+y)*n+z];return (primitive[k/64]>>(k%64))&1;};
   value=at(b,c,d)^at(comp[a*n+b],c,d)^at(a,comp[b*n+c],d)^at(a,b,comp[c*n+d])^at(a,b,c);
   if(value!=bool((square[j/64]>>(j%64))&1))throw runtime_error("Universal square primitive failed");
  }
  witness.push_back({alpha,primitive});
 }
 if(basis_count!=expected_b2)throw runtime_error("Universal H2 basis dimension disagreement");
 return true;
}

// The universal category has the same short arrows, two component-set
// long hom-sets, and one extreme arrow. All rows below are literal d3 rows.
bool universal_obstruction(const vector<int>&comp,const vector<int>&h){
 const int A=h[0],B=h[4],C=h[7],D=h[9],U=h[1],V=h[5],W=h[8];
 vector<int>P(A*B),Q(B*C),R(C*D);
 for(int a=0;a<A;a++)for(int b=0;b<B;b++)P[a*B+b]=comp[hom[1][a]*n+hom[7][b]]-hom[2][0];
 for(int b=0;b<B;b++)for(int c=0;c<C;c++)Q[b*C+c]=comp[hom[7][b]*n+hom[13][c]]-hom[8][0];
 for(int c=0;c<C;c++)for(int d=0;d<D;d++)R[c*D+d]=comp[hom[13][c]*n+hom[19][d]]-hom[14][0];
 auto components=[&](int size,const vector<pair<int,int>>&edges){
  vector<int>par(size);iota(par.begin(),par.end(),0);
  auto root=[&](int x){while(par[x]!=x){par[x]=par[par[x]];x=par[x];}return x;};
  for(auto[x,y]:edges){x=root(x);y=root(y);if(x!=y)par[max(x,y)]=min(x,y);}
  vector<int>names(size,-1),out(size);int used=0;
  for(int x=0;x<size;x++){int q=root(x);if(names[q]<0)names[q]=used++;out[x]=names[q];}
  return pair<vector<int>,int>(out,used);
 };
 vector<pair<int,int>>eL,eK;
 for(int a=0;a<A;a++)for(int b=0;b<B;b++)for(int c=0;c<C;c++)eL.push_back({a*V+Q[b*C+c],A*V+P[a*B+b]*C+c});
 for(int b=0;b<B;b++)for(int c=0;c<C;c++)for(int d=0;d<D;d++)eK.push_back({b*W+R[c*D+d],B*W+Q[b*C+c]*D+d});
 auto [lmap,L]=components(A*V+U*C,eL);auto[kmap,K]=components(B*W+V*D,eK);
 vector<int>fh={A,U,L,1,B,V,K,C,W,D},fs,ft;vector<vector<int>>H(25);
 for(int i=0;i<5;i++){fs.push_back(i);ft.push_back(i);H[i*5+i].push_back(i);}
 for(int j=0;j<10;j++)for(int q=0;q<fh[j];q++){int id=fs.size();fs.push_back(hp[j].first);ft.push_back(hp[j].second);H[hp[j].first*5+hp[j].second].push_back(id);}
 int N=fs.size();vector<int>T(N*N,-2),pi(N*N,-1);vector<pair<int,int>>pairs;
 for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(ft[a]==fs[b]){
  if(a<5){T[a*N+b]=b;continue;}if(b<5){T[a*N+b]=a;continue;}
  int i=fs[a],j=ft[a],k=ft[b],x=a-H[i*5+j][0],y=b-H[j*5+k][0],z=-1;
  if(i==0&&k==4)z=H[4][0];
  else if(i==0&&k==2)z=H[2][P[x*B+y]];
  else if(i==1&&k==3)z=H[8][Q[x*C+y]];
  else if(i==2&&k==4)z=H[14][R[x*D+y]];
  else if(i==0&&k==3)z=H[3][lmap[j==1?x*V+y:A*V+x*C+y]];
  else if(i==1&&k==4)z=H[9][kmap[j==2?x*W+y:B*W+x*D+y]];
  if(z<0)throw runtime_error("Unspecified universal composition");T[a*N+b]=z;pi[a*N+b]=pairs.size();pairs.push_back({a,b});
 }
 int f3=simplex[3].size(),f4=simplex[4].size();if(f3>256)throw runtime_error("Universal d3 row-capacity exceeded");
 using Row=array<uint64_t,4>;vector<Row>rows(pairs.size(),Row{});vector<int>rename(n,-1);
 for(int a=5;a<n;a++)if(dst[a]-src[a]<=2)rename[a]=H[src[a]*5+dst[a]][a-hom[src[a]*5+dst[a]][0]];
 auto flip=[&](int a,int b,int col){int row=pi[a*N+b];if(row<0)throw runtime_error("Universal face typing");rows[row][col/64]^=uint64_t(1)<<(col%64);};
 for(int col=0;col<f3;col++){
  const auto&word=simplex[3][col];int a=rename[word[0]],b=rename[word[1]],c=rename[word[2]];
  if(a<0||b<0||c<0)throw runtime_error("Long arrow in a three-simplex");
  flip(b,c,col);flip(T[a*N+b],c,col);flip(a,T[b*N+c],col);flip(a,b,col);
 }
 array<Row,256>pivot{};array<bool,256>used{};int rank=0;
 for(Row value:rows)while(true){int block=3;while(block>=0&&!value[block])block--;if(block<0)break;int p=64*block+63-__builtin_clzll(value[block]);
  if(!used[p]){used[p]=true;pivot[p]=value;rank++;break;}for(int j=0;j<4;j++)value[j]^=pivot[p][j];
 }
 int b2=int(pairs.size())-(N-9)-rank,b3=f3-rank-(f4-1);
 if(b2<0||b3<0)throw runtime_error("Universal Betti consistency");
 string reason;vector<SquareWitness>witness;
 if(b3>0){universal_h3++;reason="H3_positive";}
 else if(b2==0){universal_h2++;reason="H2_zero";}
 else {if(!universal_squares_zero(comp,rows,pairs,T,pi,N,rename,b2,witness))return false;universal_square++;reason="all_squares_zero";}
 auto list=[&](const vector<int>&x){universal<<'[';for(size_t i=0;i<x.size();i++){if(i)universal<<',';universal<<x[i];}universal<<']';};
 universal<<"{\"profile\":";list(h);universal<<",\"p\":";list(P);universal<<",\"q\":";list(Q);universal<<",\"r\":";list(R);
 universal<<",\"f_vector\":[5,"<<N-5<<','<<pairs.size()<<','<<f3<<','<<f4<<"],\"b2\":"<<b2<<",\"b3\":"<<b3<<",\"reason\":\""<<reason<<"\"";
 if(reason=="all_squares_zero"){
  universal<<",\"square_certificate\":{\"kind\":\"H2_basis_and_square_primitives_F2\",\"cochains\":[";
  for(size_t j=0;j<witness.size();j++){if(j)universal<<',';universal<<"{\"alpha\":\""<<word_hex(witness[j].alpha)<<"\",\"square_primitive\":\""<<word_hex(witness[j].primitive)<<"\"}";}
  universal<<"]}";
 }
 universal<<"}\n";
 return true;
}
void dfs(vector<int>comp,const vector<int>&h,bool top_checked=false){
 nodes++;if(!close_associativity(comp))return;
 if(!top_checked){
  if(short_composition_zero(comp)){cup_pruned++;return;}
  if(!canonical_adjacent_prefix(comp)){adjacent_orbit_pruned++;return;}
  if(partial_long_graph(comp,h))return;
  if(short_map_forest(comp,h))return;
  if(short_restriction(comp,h))return;
  if(generated_long_graph(comp,h))return;
  int top=top_betti(comp);if(top>=0){if(top!=1){top_pruned++;return;}if(universal_obstruction(comp,h))return;top_checked=true;}
 }
 int v=-1;for(int at:variables)if(comp[at]<0){
  int len=dst[at%n]-src[at/n];int oldlen=v<0?100:dst[v%n]-src[v/n];
  int target=src[at/n]*5+dst[at%n],oldtarget=v<0?100:src[v/n]*5+dst[v%n];
  if(v<0||len<oldlen||(len==oldlen&&target<oldtarget))v=at;
 }
 if(v<0){assess(comp,h);return;}
 vector<bool> used(n,false);
 int source=src[v/n],target=dst[v%n];
 for(int a=5;a<n;a++)for(int b=5;b<n;b++)if(src[a]==source&&dst[b]==target&&dst[a]==src[b]&&comp[a*n+b]>=0)used[comp[a*n+b]]=true;
 int fresh=-1;for(int val:domains[v])if(!used[val]){fresh=val;break;}
 for(int val:domains[v])if(used[val]||val==fresh){auto next=comp;next[v]=val;dfs(move(next),h,top_checked);}
}
void run_profile(const vector<int>&h){
 vector<vector<int>>g(5,vector<int>(5));for(int z=0;z<10;z++)g[hp[z].first][hp[z].second]=h[z];
 int f[5]={5,0,0,0,0};
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){
  f[1]+=g[i][j];
  for(int k=j+1;k<5;k++){f[2]+=g[i][j]*g[j][k];
   for(int l=k+1;l<5;l++){f[3]+=g[i][j]*g[j][k]*g[k][l];
    for(int m=l+1;m<5;m++)f[4]+=g[i][j]*g[j][k]*g[k][l]*g[l][m];
   }
  }
 }
 if(f[0]-f[1]+f[2]-f[3]+f[4]!=3)return;
 
 profiles++;
 if(profiles<=completed_prefix)return;
 auto before=array<unsigned long long,21>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14,partial_forest03,partial_forest14,partial_restriction03,partial_restriction14,partial_generated03,partial_generated14};
 ExactCounter before_raw=partial_raw;
 bool doubles=(h[0]==2&&h[4]==2&&h[7]==2&&h[9]==2);
 if(doubles)double_profiles++;
 bool short_skip=(h[1]==1||h[5]==1||h[8]==1);
 bool long_skip=(h[2]==1||h[6]==1);
 bool graph_skip=(h[0]==2&&h[4]==2&&(h[7]<4||h[5]<4))||(h[7]==2&&h[9]==2&&(h[4]<4||h[5]<4));
 short_profiles+=short_skip;long_profiles+=long_skip;graph_profiles+=graph_skip;
 bool binary_skip=(h[0]<=2&&h[1]<=2&&h[2]<=2)||(h[6]<=2&&h[8]<=2&&h[9]<=2);
 binary_profiles+=binary_skip;
 bool tree_skip=(h[1]<=2&&h[2]<=2)||(h[0]<=2&&h[2]<=2&&h[4]<=3)
               ||(h[8]<=2&&h[6]<=2)||(h[9]<=2&&h[6]<=2&&h[7]<=3);
 tree_profiles+=tree_skip;
 bool binary_forest_skip=(h[0]==2&&h[1]==2&&h[5]<=5)||(h[9]==2&&h[8]==2&&h[5]<=5);
 binary_forest_profiles+=binary_forest_skip;
 bool skip=doubles||short_skip||long_skip||graph_skip||binary_skip||tree_skip||binary_forest_skip;
 int internal_rows=h[1]*h[7]*h[9]+h[0]*h[5]*h[9]+h[0]*h[4]*h[8];
 if(!skip&&(f[1]>128||f[2]>128||internal_rows>128))throw runtime_error("128-bit row capacity exceeded; no truncation performed");
 src.clear();dst.clear();hom.assign(25,{});
 for(int i=0;i<5;i++){src.push_back(i);dst.push_back(i);hom[i*5+i].push_back(i);}
 for(int z=0;z<10;z++)for(int j=0;j<h[z];j++){int id=src.size();src.push_back(hp[z].first);dst.push_back(hp[z].second);hom[hp[z].first*5+hp[z].second].push_back(id);}
 vector<int>comp(n*n,-2);domains.assign(n*n,{});variables.clear();assoc.clear();
 for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(dst[a]==src[b]){
  auto&dom=domains[a*n+b];dom=hom[src[a]*5+dst[b]];
  if(a<5)comp[a*n+b]=b;else if(b<5)comp[a*n+b]=a;
  else if(dom.size()==1)comp[a*n+b]=dom[0];else{comp[a*n+b]=-1;variables.push_back(a*n+b);}
 }
 for(int a=5;a<n;a++)for(int b=5;b<n;b++)if(dst[a]==src[b])for(int c=5;c<n;c++)if(dst[b]==src[c])assoc.push_back({a,b,c});
 simplex.assign(5,{});for(int a=5;a<n;a++)simplex[1].push_back({a});
 for(int d=2;d<=4;d++)for(const auto&s:simplex[d-1])for(int b=5;b<n;b++)if(dst[s.back()]==src[b]){auto v=s;v.push_back(b);simplex[d].push_back(move(v));}
 for(int d=1;d<=4;d++)sort(simplex[d].begin(),simplex[d].end());
 pair_index.assign(n*n,-1);triple_index.assign(n*n*n,-1);full_triple_index.assign(n*n*n,-1);
 for(size_t j=0;j<simplex[3].size();j++){auto&q=simplex[3][j];full_triple_index[(q[0]*n+q[1])*n+q[2]]=j;}
 for(size_t j=0;j<simplex[2].size();j++){auto&q=simplex[2][j];pair_index[q[0]*n+q[1]]=j;}
 int internal_index=0;for(const auto&q:simplex[3])if(src[q.front()]==0&&dst[q.back()]==4)triple_index[(q[0]*n+q[1])*n+q[2]]=internal_index++;
 if(internal_index!=internal_rows)throw runtime_error("internal top-face count mismatch");
 cacheU.clear();cacheV.clear();cacheW.clear();restriction_cycle_cache.clear();restriction_failed_source_cache.clear();
 if(!skip){perA=perms(h[0]);perB=perms(h[4]);perC=perms(h[7]);perD=perms(h[9]);dfs(comp,h);}
 profilelog<<"{\"profile\":[";for(int i=0;i<10;i++){if(i)profilelog<<',';profilelog<<h[i];}
 profilelog<<"],\"f_vector\":[";for(int i=0;i<5;i++){if(i)profilelog<<',';profilelog<<f[i];}
 profilelog<<"],\"nodes\":"<<nodes-before[0]<<",\"tables\":"<<tables-before[1]<<",\"h1pass\":"<<h1pass-before[2]<<",\"h2pass\":"<<h2pass-before[3]<<",\"retained\":"<<retained-before[4]<<",\"top_pruned_branches\":"<<top_pruned-before[5]<<",\"cup_pruned_branches\":"<<cup_pruned-before[6]<<",\"adjacent_orbit_pruned_branches\":"<<adjacent_orbit_pruned-before[7]<<",\"universal_H3_pruned\":"<<universal_h3-before[8]<<",\"universal_H2zero_pruned\":"<<universal_h2-before[9]<<",\"universal_square_pruned\":"<<universal_square-before[10]<<",\"partial_long03_pruned\":"<<partial03-before[11]<<",\"partial_long14_pruned\":"<<partial14-before[12]<<",\"tree_stalk03_pruned\":"<<partial_tree03-before[13]<<",\"tree_stalk14_pruned\":"<<partial_tree14-before[14]<<",\"short_forest03_pruned\":"<<partial_forest03-before[15]<<",\"short_forest14_pruned\":"<<partial_forest14-before[16]<<",\"short_restriction03_pruned\":"<<partial_restriction03-before[17]<<",\"short_restriction14_pruned\":"<<partial_restriction14-before[18]<<",\"generated_long03_pruned\":"<<partial_generated03-before[19]<<",\"generated_long14_pruned\":"<<partial_generated14-before[20]<<",\"partial_raw_short_completions\":\""<<decimal_counter(partial_raw-before_raw)<<"\",\"tree_act_skip\":"<<(tree_skip?"true":"false")<<",\"binary_forest_skip\":"<<(binary_forest_skip?"true":"false")<<",\"binary_act_skip\":"<<(binary_skip?"true":"false")<<",\"short_composite_skip\":"<<(short_skip?"true":"false")<<",\"long_composite_skip\":"<<(long_skip?"true":"false")<<",\"two_double_graph_skip\":"<<(graph_skip?"true":"false")<<",\"four_double_skip\":"<<(doubles?"true":"false")<<"}\n";profilelog.flush();cert.flush();
}
void compositions(int at,int rem,vector<int>&h){
 int lower=(hp[at].second==hp[at].first+1)?2:1;
 if(at==9){if(rem>=lower){h[at]=rem;run_profile(h);}return;}
 int tail=0;for(int j=at+1;j<10;j++)tail+=(hp[j].second==hp[j].first+1)?2:1;
 for(int v=lower;v<=rem-tail;v++){h[at]=v;compositions(at+1,rem-v,h);}
}
int main(int argc,char**argv){if(argc!=3&&argc!=4)return 2;n=stoi(argv[1]);if(n<19||n>40)return 2;if(argc==4)completed_prefix=stoull(argv[3]);
 auto start=chrono::steady_clock::now();string stem=argv[2];cert.open(stem+".tables.jsonl.gz");universal.open(stem+".universal_prunes.jsonl.gz");partial.open(stem+".partial_long_prunes.jsonl.gz");profilelog.open(stem+".profiles.jsonl");
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)hp.push_back({i,j});vector<int>h(10);compositions(0,n-5,h);
 cert.close();universal.close();partial.close();profilelog.close();
 double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<"{\"status\":\""<<(completed_prefix?"COMPLETE_PROFILE_SUFFIX":"COMPLETE")<<"\",\"skipped_profiles\":"<<completed_prefix<<",\"arrows\":"<<n<<",\"profiles\":"<<profiles<<",\"nodes\":"<<nodes<<",\"normalized_associative_tables\":"<<tables<<",\"h1pass\":"<<h1pass<<",\"h2pass\":"<<h2pass<<",\"retained\":"<<retained<<",\"top_pruned_branches\":"<<top_pruned<<",\"four_double_profiles\":"<<double_profiles<<",\"tree_act_profiles\":"<<tree_profiles<<",\"binary_forest_profiles\":"<<binary_forest_profiles<<",\"binary_act_profiles\":"<<binary_profiles<<",\"short_composite_profiles\":"<<short_profiles<<",\"long_composite_profiles\":"<<long_profiles<<",\"two_double_graph_profiles\":"<<graph_profiles<<",\"cup_pruned_branches\":"<<cup_pruned<<",\"adjacent_orbit_pruned_branches\":"<<adjacent_orbit_pruned<<",\"universal_H3_pruned\":"<<universal_h3<<",\"universal_H2zero_pruned\":"<<universal_h2<<",\"universal_square_pruned\":"<<universal_square<<",\"partial_long03_pruned\":"<<partial03<<",\"partial_long14_pruned\":"<<partial14<<",\"tree_stalk03_pruned\":"<<partial_tree03<<",\"tree_stalk14_pruned\":"<<partial_tree14<<",\"short_forest03_pruned\":"<<partial_forest03<<",\"short_forest14_pruned\":"<<partial_forest14<<",\"short_restriction03_pruned\":"<<partial_restriction03<<",\"short_restriction14_pruned\":"<<partial_restriction14<<",\"generated_long03_pruned\":"<<partial_generated03<<",\"generated_long14_pruned\":"<<partial_generated14<<",\"partial_raw_short_completions\":\""<<decimal_counter(partial_raw)<<"\",\"seconds\":"<<sec<<"}\n";
}
