// Exact candidate-mask version of the controlled streaming row-sign scope checker. Actor maps are found
// by scanning ALL S^S transformations; source and target images are assigned
// in fixed order with no product propagation. Automorphisms are tested over
// every state permutation. The cup producer is not imported.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
#include <zlib.h>
using namespace std;using F=array<unsigned char,8>;using Mat=vector<vector<int>>;

struct U {
 array<uint64_t,4>w{};
 U(uint64_t a=0){w[0]=a;}
 U operator<<(int n)const{
  if(n<0||n>=256)throw runtime_error("wide bit index");
  U z;int q=n/64,b=n%64;
  for(int i=0;i+q<4;++i){z.w[i+q]|=w[i]<<b;if(b&&i+q+1<4)z.w[i+q+1]|=w[i]>>(64-b);}
  return z;
 }
 U&operator^=(const U&z){for(int i=0;i<4;++i)w[i]^=z.w[i];return *this;}
 friend U operator^(U a,const U&b){return a^=b;}
};

int M,N,S,one,ASize;vector<int>pw;
struct DecodedMap{
 int code;
 int operator[](int coordinate)const{
  if(coordinate>=S)return 0;
  return S==8?((code>>(3*coordinate))&7):(code/pw[coordinate])%S;
 }
};
struct DecodedMaps{DecodedMap operator[](int code)const{return {code};}};
DecodedMaps fn;vector<int>perms;
void ck(bool b,const string&s){if(!b)throw runtime_error(s);}int enc(const F&f){int z=0;for(int x=0;x<S;++x)z+=pw[x]*f[x];return z;}int cmp(int f,int g){int z=0;for(int x=0;x<S;++x)z+=pw[x]*fn[f][fn[g][x]];return z;}bool comm(int f,int g){for(int x=0;x<S;++x)if(fn[f][fn[g][x]]!=fn[g][fn[f][x]])return false;return true;}int rename(int f,int p){F h{};for(int x=0;x<S;++x)h[fn[p][x]]=fn[p][fn[f][x]];return enc(h);}vector<string>fields(string s,char sep='\t'){stringstream in(s);string x;vector<string>a;while(getline(in,x,sep))a.push_back(x);return a;}
struct Hash{size_t operator()(const vector<int>&v)const{size_t z=0;for(int x:v)z=(z*1000003)^x;return z;}};struct Rec{int stab,reason,h1,h2,h3,seen=0;};using Records=unordered_map<vector<int>,Rec,Hash>;
struct Right{int source,band,bandaut,raut,weight,seen=0,stream_id=-1;bool deferred=false;vector<int>checked_autos;vector<int>maps;string gate;map<int,Records>left;};vector<Right>right_records;map<pair<int,int>,unordered_map<vector<int>,int,Hash>>right_index;
struct Source{int id,r,c;Mat T;vector<int>K;bool row_sign_projective=false;};struct Target{int id,r,c,g;Mat T;};struct Band{int id,core,fixed;vector<int>R,ends,autos;map<string,vector<int>>domain_cache;};

bool nil_corner(const Mat&T){if(N!=4)return false;const array<int,16>B={0,1,2,3,1,1,2,1,2,1,2,1,3,1,2,1};array<int,4>p={0,1,2,3};do{bool ok=true;for(int i=0;i<4;++i)for(int j=0;j<4;++j)if(T[p[i]][p[j]]!=p[B[4*i+j]])ok=false;if(ok)return true;}while(next_permutation(p.begin()+1,p.end()));return false;}
int extreme_source(const Source&A){for(int e=1;e<M;++e)if(A.T[e][e]==e){set<int>Me,eMe;for(int a=0;a<M;++a){Me.insert(A.T[a][e]);eMe.insert(A.T[A.T[e][a]][e]);}if(Me==eMe)return e;}return -1;}
pair<int,int>idempotent_pair(const Source&A){
 vector<int>idem;for(int a=0;a<M;++a)if(A.T[a][a]==a)idem.push_back(a);
 for(int a:idem)for(int e:idem)if(a!=e&&A.T[a][e]==e&&A.T[e][a]==e){
  auto related=[&](int u,int v){return u==v||((u==a||u==e)&&(v==a||v==e));};bool ok=true;
  for(int x=0;x<M;++x){
   if(!related(A.T[a][x],A.T[e][x])||!related(A.T[x][a],A.T[x][e]))ok=false;
   vector<int>difference(M);++difference[A.T[a][x]];--difference[A.T[e][x]];--difference[A.T[x][a]];++difference[A.T[x][e]];
   if(any_of(difference.begin(),difference.end(),[](int coefficient){return coefficient!=0;}))ok=false;
  }
  if(ok)return {a,e};
 }
 return {-1,-1};
}

int outside_involution(const Source&A){
 if(M!=6||A.r!=2||A.c!=2)return -1;
 for(int a=1;a<M;++a)if(find(A.K.begin(),A.K.end(),a)==A.K.end()&&A.T[a][a]==0)return a;
 return -1;
}
int nil_actor(const Mat&T){int answer=-1;for(int a=1;a<N;++a)if(T[a][a]!=a){ck(answer<0,"unique nil actor");answer=a;}ck(answer>=0,"nil actor exists");return answer;}
vector<int>proof_flags;
string source_gate(const Source&A,int graph){
 if(graph&&(N==3||S<=4))return "projective_or_local_graph_whole_source_classes";
 if(extreme_source(A)>=0)return "semicentral_retract_whole_source_classes";
 if(idempotent_pair(A).first>=0)return "integral_idempotent_pair_whole_source_classes";
 if((proof_flags[A.id]&2)&&(N==3||S<=4))return "stable_syzygy_graph_whole_source_classes";
 if((proof_flags[A.id]&4)&&N==3)return "triangular_family_graph_whole_source_classes";
 if(N==3&&A.c==2&&M==A.r*A.c+1)return "two_column_pure_band_graph_whole_source_classes";
 return "";
}
string target_gate(const Source&A,const Band&B,const Target&t,int graph){
 bool row_independent=A.r==2&&A.c==2&&B.R[0]==B.R[2]&&B.R[1]==B.R[3];
 if(M==5&&row_independent)return "row_independent_P5";
 if(outside_involution(A)>=0&&row_independent)return "row_independent_six_involution_source";
 if(N==3&&A.r==2&&M==A.r*A.c+1){bool equal=true;for(int j=0;j<A.c;++j)for(int x=0;x<S;++x)if(fn[B.R[j]][x]!=fn[B.R[A.c+j]][x])equal=false;if(equal)return "row_independent_pure_two_row_band_target_scopes";}
 if(N==4&&nil_corner(t.T)&&S<=4)return "nilpotent_four_corner_small_states";
 if(N==4&&graph&&!nil_corner(t.T))return "projective_or_local_graph_target_scopes";
 return "";
}
// This predicate checks the literal sufficient witness, including its signed
// idempotent equations. It does not import the producer or source classifier.
bool row_sign_witness(const Source&A){
 if(A.r!=2||A.c!=2)return false;
 vector<int>T,chi(M);set<int>K(A.K.begin(),A.K.end());
 for(int a=0;a<M;++a)if(!K.count(a)){
  int first=-1,second=-1;
  for(int k=0;k<2;++k){
   if(A.T[a][A.K[0]]==A.K[2*k]&&A.T[a][A.K[1]]==A.K[2*k+1])first=k;
   if(A.T[a][A.K[2]]==A.K[2*k]&&A.T[a][A.K[3]]==A.K[2*k+1])second=k;
  }
  ck(first>=0&&second>=0,"literal row transformation");
  if(first==second)return false;
  T.push_back(a);chi[a]=first==0?1:-1;
 }
 for(int a:T)for(int b:T)ck(!K.count(A.T[a][b])&&chi[A.T[a][b]]==chi[a]*chi[b],"outside submonoid and character");
 for(int e:T)if(A.T[e][e]==e){
  set<int>G,Te;for(int a:T){G.insert(A.T[A.T[e][a]][e]);Te.insert(A.T[a][e]);}
  if(G!=Te)continue;
  bool group=true;for(int g:G){
   if(A.T[e][g]!=g||A.T[g][e]!=g)group=false;
   bool inverse=false;for(int h:G){if(A.T[g][h]==e&&A.T[h][g]==e)inverse=true;if(!G.count(A.T[g][h]))group=false;}
   if(!inverse)group=false;
  }
  if(!group)continue;
  ck(chi[e]==1,"idempotent sign");vector<int>num(M);for(int g:G)num[g]=chi[g];
  for(int a:T){vector<int>prod(M);for(int g:G)prod[A.T[a][g]]+=chi[g];
   for(int j=0;j<M;++j)ck(prod[j]==chi[a]*num[j],"signed projective eigenvector");}
  vector<int>square(M);for(int g:G)for(int h:G)square[A.T[g][h]]+=chi[g]*chi[h];
  for(int j=0;j<M;++j)ck(square[j]==int(G.size())*num[j],"signed projective idempotent");
  int aug=0;for(int a:T)aug+=chi[a]*num[a];ck(aug==int(G.size()),"character normalization");
  return true;
 }
 return false;
}
function<Records(int,int,bool,int)> take_left_scope;
uint64_t omitted_left_records=0,omitted_left_scopes=0,omitted_reported_weights=0;
map<int,uint64_t>omitted_reasons;vector<int>row_sign_sources;
struct Basis{
 array<U,256>p{};int rank=0;
 void add(U v){for(int j=3;j>=0;--j)while(v.w[j]){
  int k=64*j+63-__builtin_clzll(v.w[j]);
  if(!p[k].w[j]){p[k]=v;++rank;return;}
  for(int i=0;i<=j;++i)v.w[i]^=p[k].w[i];
 }}
};
array<int,2> hom12(const Mat&A,const Mat&B,const vector<int>&R,const vector<int>&L){int cross=M+N;Mat T(ASize,vector<int>(ASize,-1));vector<int>s(ASize),t(ASize);s[0]=t[0]=0;s[1]=t[1]=1;for(int a=2;a<=M;++a)s[a]=t[a]=0;for(int a=M+1;a<cross;++a)s[a]=t[a]=1;for(int a=cross;a<ASize;++a){s[a]=0;t[a]=1;}for(int a=0;a<ASize;++a){T[a][s[a]]=a;T[t[a]][a]=a;}auto ma=[](int a){return a?a+1:0;};auto na=[](int a){return a?M+a:1;};for(int a=0;a<M;++a)for(int b=0;b<M;++b)T[ma(a)][ma(b)]=ma(A[a][b]);for(int a=0;a<N;++a)for(int b=0;b<N;++b)T[na(a)][na(b)]=na(B[a][b]);for(int x=0;x<S;++x){for(int a=1;a<M;++a)T[cross+x][ma(a)]=cross+fn[R[a]][x];for(int a=1;a<N;++a)T[na(a)][cross+x]=cross+fn[L[a]][x];}vector<pair<int,int>>pairs;Mat ix(ASize,vector<int>(ASize,-1));Basis d2,d3;for(int a=2;a<ASize;++a)for(int b=2;b<ASize;++b)if(t[a]==s[b]){ix[a][b]=pairs.size();pairs.emplace_back(a,b);U z=(U(1)<<(a-2))^(U(1)<<(b-2));if(T[b][a]>=2)z^=U(1)<<(T[b][a]-2);d2.add(z);}ck(pairs.size()<=256,"wide pair bound");int h1=ASize-3-d2.rank;if(h1)return{h1,-1};for(auto[a,b]:pairs)for(int c=2;c<ASize;++c)if(t[b]==s[c]){U z=(U(1)<<ix[b][c])^(U(1)<<ix[a][b]);if(T[b][a]>=2)z^=U(1)<<ix[T[b][a]][c];if(T[c][b]>=2)z^=U(1)<<ix[a][T[c][b]];d3.add(z);}return{0,int(pairs.size())-d2.rank-d3.rank};}
uint64_t rraw_total=0,rorbits_total=0,lraw_total=0,lorbits_total=0,rnodes_total=0,lnodes_total=0,wrong1=0,wrong2=0,zero=0,h3=0,survive=0,lscopes=0,left_retracts=0;map<string,uint64_t>gates;
void check_left(Right&rec,const Source&A,const vector<int>&ends,const vector<int>&autos,const vector<Target*>&todo){int E=ends.size();map<int,int>ix;for(int a=0;a<E;++a)ix[ends[a]]=a;int identity=ix.at(one);vector<int>reverse_product;if(E<=3000){reverse_product.resize(size_t(E)*E);for(int a=0;a<E;++a)for(int b=0;b<E;++b)reverse_product[size_t(a)*E+b]=ix.at(cmp(ends[b],ends[a]));}auto reverse_prod=[&](int a,int b){return reverse_product.empty()?ix.at(cmp(ends[b],ends[a])):reverse_product[size_t(a)*E+b];};// Exact masks for products involving the next assigned image. These are
 // memoized equations, not a new pruning rule; clearing the cache only
 // causes exact recomputation. The outside source census is unchanged.
 using Mask=vector<uint64_t>;int words=(E+63)/64;Mask all(words,~uint64_t(0));
 if(E%64)all.back()=(uint64_t(1)<<(E%64))-1;
 unordered_map<uint64_t,Mask>relation_cache;
 size_t cache_limit=max<size_t>(1,min<size_t>(4096,(16u<<20)/(sizeof(uint64_t)*words)));
 auto relation=[&](int side,int a,int out)->const Mask&{
  ck(side>=0&&side<=2&&a>=0&&a<E&&out>=0&&out<=E,"relation-mask key");
  uint64_t key=(uint64_t(side)*E+a)*(uint64_t(E)+1)+out;
  auto it=relation_cache.find(key);if(it!=relation_cache.end())return it->second;
  Mask bits(words);
  for(int f=0;f<E;++f){int value=side==0?reverse_prod(f,a):side==1?reverse_prod(a,f):reverse_prod(f,f);
   if(value==(out==E?f:out))bits[f/64]|=uint64_t(1)<<(f%64);
  }
  if(relation_cache.size()>=cache_limit)relation_cache.clear();
  return relation_cache.emplace(key,move(bits)).first->second;
 };
 vector<vector<int>>conj;for(int p:autos){vector<int>q(E);for(int a=0;a<E;++a)q[a]=ix.at(rename(ends[a],p));conj.push_back(move(q));}
 for(auto target:todo){auto&T=target->T;int nonidempotent=nil_corner(T)?nil_actor(T):-1;if(nonidempotent>=0)ck(M<=11&&S>4,"H-zero action restriction scope");Records records=take_left_scope(rec.stream_id,target->id,false,int(autos.size()));vector<int>v(N,-1);v[0]=identity;uint64_t raw=0,orbits=0,weight=0,nodes=0;
 function<void(int)>dfs=[&](int k){++nodes;if(nonidempotent>=0&&nonidempotent<k&&reverse_prod(v[nonidempotent],v[nonidempotent])==v[nonidempotent])return;if(k<N){
  // If two older images multiply to this element, its image is forced.
  int forced=-1;
  for(int a=0;a<k;++a)for(int b=0;b<k;++b)if(T[a][b]==k){
   int value=reverse_prod(v[b],v[a]);if(forced>=0&&forced!=value)return;forced=value;
  }
  auto scalar_ok=[&](int f){v[k]=f;for(int a=0;a<=k;++a)for(int b=0;b<=k;++b)
   if(T[a][b]<=k&&reverse_prod(v[b],v[a])!=v[T[a][b]])return false;return true;};
  if(forced>=0){if(scalar_ok(forced))dfs(k+1);return;}
  Mask possible=all;
  auto intersect=[&](const Mask&bits){bool any=false;for(int w=0;w<words;++w){possible[w]&=bits[w];any=any||possible[w]!=0;}return any;};
  int square=T[k][k];
  if(square<=k&&!intersect(relation(2,0,square==k?E:v[square])))return;
  for(int a=1;a<k;++a){
   int left=T[a][k],right=T[k][a];
   if(left<=k&&!intersect(relation(0,v[a],left==k?E:v[left])))return;
   if(right<=k&&!intersect(relation(1,v[a],right==k?E:v[right])))return;
  }
  for(int word=0;word<words;++word){uint64_t bits=possible[word];while(bits){
   int bit=__builtin_ctzll(bits);bits&=bits-1;int f=64*word+bit;
   ck(f<E&&scalar_ok(f),"exact mask/scalar compatibility");dfs(k+1);
  }}
  return;
 }++raw;int stab=0;for(auto&c:conj){vector<int>w(N);for(int a=0;a<N;++a)w[a]=c[v[a]];if(w<v)return;if(w==v)++stab;}vector<int>codes;for(int a=1;a<N;++a)codes.push_back(ends[v[a]]);auto it=records.find(codes);ck(it!=records.end(),"missing left-action orbit");auto&r=it->second;ck(++r.seen==1&&r.stab==stab,"left stabilizer/uniqueness");ck(stab&&conj.size()%stab==0,"left orbit size");weight+=conj.size()/stab;++orbits;vector<int>L;for(int a=0;a<N;++a)L.push_back(ends[v[a]]);if(r.reason==-1){int f=r.h3;ck(f>=0&&f<pw[S]&&f!=one&&cmp(f,f)==f,"proper idempotent witness");ck(r.h1==-1&&r.h2==-1,"retract fields");for(int g:rec.maps)ck(comm(f,g),"retract right equivariance");for(int g:L)ck(comm(f,g),"retract left equivariance");++left_retracts;return;}auto b=hom12(A.T,T,rec.maps,L);ck(b[0]==r.h1&&b[1]==r.h2,"independent H1/H2 filter");if(r.reason==0){ck(b[0]>0,"wrong H1 reason");++wrong1;}else if(r.reason==1){ck(b[0]==0&&b[1]!=1,"wrong H2 reason");++wrong2;}else{ck(b[0]==0&&b[1]==1,"retained ranks");if(r.reason==2)++zero;else if(r.reason==3){ck(r.h3>0,"positive H3 exclusion");++h3;}else{ck(r.reason==4,"actual collage square frontier");++survive;}}};dfs(1);ck(raw==weight&&orbits==records.size(),"left weights/exhaustion");for(auto&kv:records)ck(kv.second.seen==1,"unvisited left record");lraw_total+=raw;lorbits_total+=orbits;lnodes_total+=nodes;++lscopes;
 }for(auto&[target,records]:rec.left)for(auto&kv:records)ck(kv.second.seen==1,"extra left target scope");}
void check_right(const Source&A,Band&B,const vector<Target*>&todo){auto&lookup=right_index[{A.id,B.id}];if(todo.empty()){ck(lookup.empty(),"analytically omitted band has right records");return;}if(B.ends.empty()){for(int f=0;f<pw[S];++f){bool ok=true;for(int g:B.R)if(!comm(f,g)){ok=false;break;}if(ok)B.ends.push_back(f);}for(int p:perms){bool ok=true;for(int g:B.R)if(!comm(p,g)){ok=false;break;}if(ok)B.autos.push_back(p);}}
 vector<int>v(M,-1),position(M,-1),extra;v[0]=one;for(int a=0;a<int(A.K.size());++a){v[A.K[a]]=B.R[a];position[A.K[a]]=a;}for(int a=1;a<M;++a)if(v[a]<0)extra.push_back(a);vector<vector<int>>domain(M);for(int a:extra){
 string key;for(int k:A.K){int ka=position[A.T[k][a]],ak=position[A.T[a][k]];ck(ka>=0&&ak>=0,"band ideal");key+=char(ka+1);key+=char(ak+1);}
 auto it=B.domain_cache.find(key);
 if(it!=B.domain_cache.end()){domain[a]=it->second;continue;}
 for(int f=0;f<pw[S];++f){bool ok=true;
  for(int k:A.K){int ka=position[A.T[k][a]],ak=position[A.T[a][k]];
   if(cmp(f,v[k])!=B.R[ka]||cmp(v[k],f)!=B.R[ak]){ok=false;break;}}
  if(ok)domain[a].push_back(f);
 }
 B.domain_cache.emplace(key,domain[a]);
}
 uint64_t raw=0,orbits=0,weight=0,nodes=0;function<void(int)>dfs=[&](int depth){++nodes;if(depth<int(extra.size())){int x=extra[depth];for(int f:domain[x]){v[x]=f;bool ok=true;for(int a=0;a<M&&ok;++a)if(v[a]>=0)for(int b=0;b<M;++b)if(v[b]>=0&&v[A.T[a][b]]>=0&&cmp(v[b],v[a])!=v[A.T[a][b]]){ok=false;break;}if(ok)dfs(depth+1);}v[x]=-1;return;}++raw;vector<int>autos;for(int p:B.autos){vector<int>w(M);for(int a=0;a<M;++a)w[a]=rename(v[a],p);if(w<v)return;if(w==v)autos.push_back(p);}auto it=lookup.find(v);ck(it!=lookup.end(),"missing right-action orbit");auto&rec=right_records[it->second];ck(++rec.seen==1&&rec.bandaut==int(B.autos.size())&&rec.raut==int(autos.size()),"right stabilizer/uniqueness");ck(!autos.empty()&&B.autos.size()%autos.size()==0,"right orbit division");int wt=B.autos.size()/autos.size();ck(rec.weight==wt,"right orbit weight record");weight+=wt;++orbits;set<int>image(v.begin(),v.end());if(rec.gate=="two_constants"){ck(image.size()==3&&image.count(one),"two-constant image size");for(int f:image)if(f!=one)for(int x=1;x<S;++x)ck(fn[f][x]==fn[f][0],"constant image map");ck(rec.left.empty(),"two-constant gate has left records");++gates["two_constant_image_right_orbits"];gates["two_constant_image_target_scopes"]+=todo.size();return;}if(rec.gate.rfind("central_retract:",0)==0){int f=stoi(rec.gate.substr(16));ck(image.count(f)&&f!=one&&cmp(f,f)==f,"central actor retract witness");for(int g:v)ck(comm(f,g),"central actor commutation");ck(rec.left.empty(),"central actor gate has left records");++gates["central_right_retract_orbits"];gates["central_right_retract_target_scopes"]+=todo.size();return;}vector<int>ends;for(int f:B.ends){bool ok=true;for(int a:extra)if(!comm(f,v[a])){ok=false;break;}if(ok)ends.push_back(f);}if(rec.gate.rfind("centralizer_retract:",0)==0){int f=stoi(rec.gate.substr(20));ck(f>=0&&f<pw[S]&&f!=one&&cmp(f,f)==f&&find(ends.begin(),ends.end(),f)!=ends.end(),"centralizer proper idempotent");for(int g:ends)ck(comm(f,g),"full centralizer commutation");ck(rec.left.empty(),"centralizer gate has left records");++gates["centralizer_retract_right_orbits"];gates["centralizer_retract_target_scopes"]+=todo.size();return;}ck(rec.gate=="enumerate","known analytic gate");rec.deferred=true;rec.checked_autos=autos;
 };dfs(0);ck(raw==weight&&orbits==lookup.size(),"right weights/exhaustion");rraw_total+=raw;rorbits_total+=orbits;rnodes_total+=nodes;}
int main(int argc,char**argv){ck(argc==9,"usage: triangular_scope_check M N S SOURCES.tsv BAND_DIR TARGET.tsv PREFIX GRAPH_FLAGS.tsv");M=stoi(argv[1]);N=stoi(argv[2]);S=stoi(argv[3]);ASize=M+N+S;ck(M==11&&N==3&&(S==4||S==5)&&(ASize==18||ASize==19),"equal-order faithful actual collage profile");auto start=chrono::steady_clock::now();string prefix=argv[7],line;pw={1};for(int x=0;x<S;++x)pw.push_back(pw.back()*S);F id{};iota(id.begin(),id.begin()+S,0);one=enc(id);F perm=id;do{perms.push_back(enc(perm));}while(next_permutation(perm.begin(),perm.begin()+S));
 vector<Source>sources;ifstream si(argv[4]);while(getline(si,line)){auto z=fields(line);ck(z.size()==8,"source record");Source A;A.id=stoi(z[0]);ck(stoi(z[1])==M,"source order");A.r=stoi(z[2]);A.c=stoi(z[3]);A.T=Mat(M,vector<int>(M));for(int a=0;a<M;++a)for(int b=0;b<M;++b)A.T[a][b]=z[4][M*a+b]-'0';for(char x:z[5])A.K.push_back(x-'0');for(int a=0;a<M;++a){ck(A.T[0][a]==a&&A.T[a][0]==a,"source identity");for(int b=0;b<M;++b)for(int c=0;c<M;++c)ck(A.T[A.T[a][b]][c]==A.T[a][A.T[b][c]],"source associativity");}set<int>K;for(int x=0;x<M;++x)K.insert(x);for(int x=0;x<M;++x){set<int>I;for(int a=0;a<M;++a)for(int b=0;b<M;++b)I.insert(A.T[A.T[a][x]][b]);for(auto it=K.begin();it!=K.end();)if(!I.count(*it))it=K.erase(it);else ++it;}ck(K==set<int>(A.K.begin(),A.K.end()),"source minimal ideal");for(int i=0;i<A.r;++i)for(int j=0;j<A.c;++j)for(int k=0;k<A.r;++k)for(int l=0;l<A.c;++l)ck(A.T[A.K[i*A.c+j]][A.K[k*A.c+l]]==A.K[i*A.c+l],"source rectangular coordinates");A.row_sign_projective=row_sign_witness(A);if(A.row_sign_projective)row_sign_sources.push_back(A.id);sources.push_back(move(A));}ck(sources.size()==50,"exact fifty faithful eleven-element sources");for(auto&A:sources)ck(A.r==3&&A.c==2,"exact three-by-two band shape");for(size_t i=0;i<sources.size();++i)ck(sources[i].id==int(i),"ordered source indices");
 vector<Target>targets;ifstream ti(argv[6]);getline(ti,line);int ni=0;while(getline(ti,line)){Mat T(N,vector<int>(N));for(int a=0;a<N;++a)for(int b=0;b<N;++b)T[a][b]=line[N*a+b]-'0';for(int a=0;a<N;++a){ck(T[0][a]==a&&T[a][0]==a,"target identity");for(int b=0;b<N;++b)for(int c=0;c<N;++c)ck(T[T[a][b]][c]==T[a][T[b][c]],"target associativity");}int K=(1<<N)-1;for(int x=0;x<N;++x){int J=0;for(int a=0;a<N;++a)for(int b=0;b<N;++b)J|=1<<T[T[a][x]][b];K&=J;}set<int>rr,cc;for(int x=0;x<N;++x)if(K>>x&1){int r=0,c=0;for(int y=0;y<N;++y){r|=1<<T[x][y];c|=1<<T[y][x];}rr.insert(r);cc.insert(c);}int r=rr.size(),c=cc.size(),g=__builtin_popcount(unsigned(K))/(r*c);if(c>1)targets.push_back({ni,r,c,g,T});++ni;}ck(ni==vector<int>({0,0,0,7,35,228,2237,31559})[N],"target count");
 vector<int>graph_flags(sources.size());proof_flags.assign(sources.size(),0);{ifstream gf(argv[8]);ck(bool(gf),"proof-source flag file");string gl;ck(bool(getline(gf,gl))&&gl=="source_index\tproof_mask","proof-source flag header");for(size_t i=0;i<sources.size();++i){ck(bool(getline(gf,gl)),"complete source flag row");istringstream in(gl);int index,mask;string extra;ck(bool(in>>index>>mask)&&!(in>>extra)&&index==int(i)&&sources[i].id==index&&mask==0,"exact zero external proof flags");if(mask)ck(sources[i].r==2&&sources[i].c==2,"proof-source minimal shape");if(mask&4)ck(M==7,"triangular-family order");graph_flags[i]=mask&1;proof_flags[i]=mask;}ck(!getline(gf,gl),"source flag suffix");}ck((N==3&&targets.size()==1&&targets[0].r==1&&targets[0].c==2&&targets[0].g==1)||(N==4&&(S==4||M==6)&&targets.size()==6&&count_if(targets.begin(),targets.end(),[](const Target&t){return nil_corner(t.T);})==1),"reviewed small-corner scope");
  map<pair<int,int>,vector<Band>>bands;for(auto&A:sources)if(!bands.count({A.r,A.c})){ifstream bi(string(argv[5])+"/band_r"+to_string(A.r)+"_c"+to_string(A.c)+"_s"+to_string(S)+".tsv");ck(bool(bi),"normal-form input");vector<Band>rows;while(getline(bi,line)){istringstream in(line);Band B;ck(bool(in>>B.id>>B.core>>B.fixed),"band header");for(int a=0;a<A.r*A.c;++a){F f{};for(int x=0;x<S;++x){int y;ck(bool(in>>y)&&y>=0&&y<S,"band map");f[x]=static_cast<unsigned char>(y);}B.R.push_back(enc(f));}for(int i=0;i<A.r;++i)for(int j=0;j<A.c;++j)for(int k=0;k<A.r;++k)for(int l=0;l<A.c;++l)ck(cmp(B.R[k*A.c+l],B.R[i*A.c+j])==B.R[i*A.c+l],"band right law");set<int>core;int fixed=0;for(int f:B.R)for(int x=0;x<S;++x)core.insert(fn[f][x]);for(int x=0;x<S;++x)if(all_of(B.R.begin(),B.R.end(),[&](int f){return fn[f][x]==x;}))++fixed;ck(int(core.size())==B.core&&fixed==B.fixed&&fixed==0,"no-fixed-state normal-form metadata");rows.push_back(move(B));}bands[{A.r,A.c}]=move(rows);}

 struct GzRows {
  gzFile file;char buffer[8192];vector<string>row;bool ended=false;uint64_t records=0;
  GzRows(const string&path,const string&header){file=gzopen(path.c_str(),"rb");ck(file,"gzip input");
   ck(gzgets(file,buffer,sizeof(buffer)),"header");ck(string(buffer)==header,"exact stream header");next();}
  void next(){
   if(!gzgets(file,buffer,sizeof(buffer))){int error=0;gzerror(file,&error);
    ck((error==Z_OK||error==Z_STREAM_END)&&gzeof(file),"gzip CRC/EOF");
    ck(gzclose(file)==Z_OK,"gzip close");file=nullptr;ended=true;row.clear();return;}
   string text(buffer);ck(!text.empty()&&text.back()=='\n',"complete record line");text.pop_back();
   row=fields(text);ck(row.size()==8,"record field count");++records;
  }
 } rr(prefix+".right_actions.tsv.gz","right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate\n"),
   lr(prefix+".left_actions.tsv.gz","right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code\n");
 uint64_t next_right=0,left_consumed=0;
 take_left_scope=[&](int rid,int target,bool omit,int aut){
  auto wanted=make_pair(rid,target);
  ck(lr.ended||make_pair(stoi(lr.row[0]),stoi(lr.row[1]))>=wanted,"unconsumed earlier left scope");
  Records records;
  while(!lr.ended&&make_pair(stoi(lr.row[0]),stoi(lr.row[1]))==wanted){
   const auto&z=lr.row;vector<int>maps;
   for(auto&q:fields(z[2],',')){int f=stoi(q);ck(f>=0&&f<pw[S],"left function code");maps.push_back(f);}
   ck(maps.size()==size_t(N-1),"left maps count");
   Rec r{stoi(z[3]),stoi(z[4]),stoi(z[5]),stoi(z[6]),stoi(z[7]),0};
   ck(r.reason>=-1&&r.reason<=4,"left reason range including frontier");
   if(omit){ck(r.stab>0&&aut%r.stab==0,"omitted reported orbit weight");
    ++omitted_left_records;++omitted_reasons[r.reason];omitted_reported_weights+=aut/r.stab;
   }else ck(records.emplace(maps,r).second,"duplicate left orbit");
   ++left_consumed;lr.next();
  }
  return records;
 };
 for(auto&A:sources){
  string whole=source_gate(A,graph_flags[A.id]);if(!whole.empty()){ck(rr.ended||stoi(rr.row[1])>A.id,"omitted source has right records");++gates[whole];continue;}
  uint64_t first=next_right;right_records.clear();right_index.clear();
  ck(rr.ended||stoi(rr.row[1])>=A.id,"right source order");
  while(!rr.ended&&stoi(rr.row[1])==A.id){const auto&z=rr.row;
   ck(stoull(z[0])==next_right++,"right IDs contiguous");Right r;r.stream_id=stoi(z[0]);r.source=stoi(z[1]);r.band=stoi(z[2]);
   for(auto&q:fields(z[3],',')){int f=stoi(q);ck(f>=0&&f<pw[S],"right function code");r.maps.push_back(f);}
   ck(r.maps.size()==size_t(M),"right maps count");r.bandaut=stoi(z[4]);r.raut=stoi(z[5]);r.weight=stoi(z[6]);r.gate=z[7];
   ck(right_index[{r.source,r.band}].emplace(r.maps,right_records.size()).second,"duplicate right orbit");
   right_records.push_back(move(r));rr.next();
  }
  // Left records remain in the gzip reader until the independently checked right census is complete.
  for(auto&B:bands[{A.r,A.c}]){vector<Target*>todo;
   for(auto&t:targets){string gate=target_gate(A,B,t,graph_flags[A.id]);
    if(gate.empty())todo.push_back(&t);else ++gates[gate];
   }
   check_right(A,B,todo);
  }
  // Consume the original right IDs in their stream order. At most one
  // opposite-action group is held in memory at any time.
  for(auto&r:right_records){ck(r.seen==1,"unvisited right record");
   ck(lr.ended||stoi(lr.row[0])>=r.stream_id,"left right-ID order");
   if(r.deferred){
    auto&all_bands=bands[{A.r,A.c}];auto bit=find_if(all_bands.begin(),all_bands.end(),[&](const Band&B){return B.id==r.band;});
    ck(bit!=all_bands.end(),"right band lookup");auto&B=*bit;
    vector<Target*>todo;for(auto&t:targets)if(target_gate(A,B,t,graph_flags[A.id]).empty())todo.push_back(&t);
    bool row_independent=A.row_sign_projective&&r.maps[A.K[0]]==r.maps[A.K[2]]&&r.maps[A.K[1]]==r.maps[A.K[3]];
    if(row_independent){
     ++gates["row_independent_projective_source_right_orbits"];
     gates["row_independent_projective_source_target_scopes"]+=todo.size();
     for(auto*t:todo){take_left_scope(r.stream_id,t->id,true,int(r.checked_autos.size()));++omitted_left_scopes;}
    }else{
     vector<int>ends;for(int f:B.ends){bool ok=true;for(int g:r.maps)if(!comm(f,g)){ok=false;break;}if(ok)ends.push_back(f);}
     check_left(r,A,ends,r.checked_autos,todo);
    }
   }
   ck(lr.ended||stoi(lr.row[0])>r.stream_id,"extra or analytically gated left record");
  }
  cerr<<"verified source "<<A.id+1<<'/'<<sources.size()<<" right "<<rorbits_total<<" bisets "<<lorbits_total<<'\n';
 }
 ck(rr.ended&&lr.ended,"unconsumed stream suffix");ck(omitted_left_records==0&&omitted_left_scopes==0,"source and band gates subsume the row-sign subset");
 ck(rorbits_total==next_right&&next_right==rr.records&&lorbits_total+omitted_left_records==left_consumed&&left_consumed==lr.records,"full exact stream counts");
 cout<<"{\"status\":\"PASS\",\"scope_mode\":\"equal_order_faithful_eleven_actual_CP2_scope\",\"profile\":["<<M<<','<<N<<','<<S<<"],\"method\":\"independent right census; one-group streaming left census; separately proved row-sign omissions\",\"raw_right_actions_over_band_forms\":"<<rraw_total<<",\"right_action_state_orbits\":"<<rorbits_total<<",\"left_action_scopes\":"<<lscopes<<",\"raw_left_actions\":"<<lraw_total<<",\"biset_state_orbits\":"<<lorbits_total<<",\"wrong_H1\":"<<wrong1<<",\"wrong_H2\":"<<wrong2<<",\"square_zero\":"<<zero<<",\"positive_H3\":"<<h3<<",\"unexcluded\":"<<survive<<",\"proper_biset_retracts\":"<<left_retracts<<",\"analytically_omitted_left_records\":"<<omitted_left_records<<",\"analytically_omitted_left_scopes\":"<<omitted_left_scopes<<",\"omitted_reported_raw_weights\":"<<omitted_reported_weights<<",\"full_left_stream_records\":"<<left_consumed<<",\"independent_right_DFS_nodes\":"<<rnodes_total<<",\"independent_left_DFS_nodes\":"<<lnodes_total<<",\"analytic_scope_gates\":{";bool comma=false;for(auto&[g,n]:gates){if(comma)cout<<',';comma=true;cout<<'"'<<g<<"\":"<<n;}cout<<"},\"analytically_omitted_reasons\":{";comma=false;for(auto&[reason,n]:omitted_reasons){if(comma)cout<<',';comma=true;cout<<'"'<<reason<<"\":"<<n;}cout<<"},\"row_sign_projective_source_indices\":[";for(size_t i=0;i<row_sign_sources.size();++i){if(i)cout<<',';cout<<row_sign_sources[i];}cout<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
