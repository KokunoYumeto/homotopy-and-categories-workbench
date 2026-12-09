// Fresh four/five-object19 direct-profile census; exact profile ledgers and proofs are bound by the runner.
// Canonical independent biset actions; unchanged full cross-composition DFS and literal cup certificates.
// V2: exact18/19 source/sink proper minimal-group reduction;17 validation remains unchanged.
// Bounded memoization:8MiB estimated retained lists; live callers own shared_ptr references.
// Each completed table is weighted by the product of the independent biset orbit sizes; no composition-map quotient.
// Typed DFS and literal F2 filter are the accepted D/C engine.
// Exact cross-Hom relabeling keys retain all typed nonidentity products.
#include "/workspace/scratch/6c8d362e23d7/FINMON_CP2/code/linear17_elementary_prunes.hpp"
#include "cup19_multiobject_producer.hpp"
#include <algorithm>
#include <map>
#include <memory>
#include <limits>
#include <set>
#include <stdexcept>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <unordered_set>
using namespace std;
int n,k; long long countcat=0,nodes=0,distributions=0,candidates=0,pruned_profiles=0,structural_profiles=0,symmetry_profiles=0,retract_profiles=0,retract_nodes=0,singleton_profiles=0,cofinal_profiles=0,join_profiles=0,scc_profiles=0,object_profiles=0,written=0;

unsigned long long square_zero=0,third_positive=0,surviving=0;
vector<vector<vector<int>>> catalog(9);
vector<vector<bool>> semisimple_catalog(9),h2zero_catalog(9);
vector<vector<bool>> projective_left_catalog(9),projective_right_catalog(9),nongroup_catalog(9);
int catalog_order_limit=7;
unsigned long long proved_corner_choices=0,orbit_cache_resets=0;
pair<bool,bool> trivial_projectivity(const vector<int>&T,int q){
 set<int>K;for(int a=0;a<q;a++)K.insert(a);
 for(int x=0;x<q;x++){set<int>I;for(int a=0;a<q;a++)for(int b=0;b<q;b++)I.insert(T[T[a*q+x]*q+b]);if(I.size()<K.size())K=I;}
 int e=-1;for(int a:K)if(T[a*q+a]==a){e=a;break;}if(e<0)throw runtime_error("Missing minimal idempotent");
 set<int>L,R,G;for(int a=0;a<q;a++){L.insert(T[a*q+e]);R.insert(T[e*q+a]);G.insert(T[T[e*q+a]*q+e]);}
 if(L.size()%G.size()||R.size()%G.size())throw runtime_error("Rees cardinality");
 return {L.size()==G.size(),R.size()==G.size()};
}
bool is_group_table(const vector<int>&T,int q){
 for(int a=0;a<q;a++){bool inverse=false;for(int b=0;b<q;b++)if(T[a*q+b]==0&&T[b*q+a]==0){inverse=true;break;}if(!inverse)return false;}
 return true;
}
unsigned long long semisimple_corner_choices=0;
bool semisimple(const vector<int>&T,int q){
 const int prime=32003;vector<vector<int>>g(q,vector<int>(q));vector<int>trace(q);
 for(int a=0;a<q;a++)for(int b=0;b<q;b++)trace[a]+=T[a*q+b]==b;
 for(int a=0;a<q;a++)for(int b=0;b<q;b++)g[a][b]=trace[T[a*q+b]];
 auto power=[&](int a,int k){int r=1;for(;k;k>>=1,a=int(1LL*a*a%prime))if(k&1)r=int(1LL*r*a%prime);return r;};
 for(int c=0;c<q;c++){int pivot=c;while(pivot<q&&!g[pivot][c])pivot++;if(pivot==q)return false;swap(g[pivot],g[c]);int inv=power(g[c][c],prime-2);
 for(int j=c;j<q;j++)g[c][j]=int(1LL*g[c][j]*inv%prime);
 for(int i=c+1;i<q;i++){int f=g[i][c];for(int j=c;j<q;j++)g[i][j]=int((g[i][j]-1LL*f*g[c][j]%prime+prime)%prime);}}
 return true;
}
void load_catalog(const string&dir){
 for(int q=1;q<=catalog_order_limit;q++){string file=dir+"/monoids_"+to_string(q)+"_ordinary.tsv";ifstream f(file);if(!f)throw runtime_error("Missing complete source: "+file);
 string line;getline(f,line);set<string>keys;
 while(getline(f,line)){string word=q==8?line.substr(line.rfind('\t')+1):line.substr(0,line.find('\t'));if(word.size()!=size_t(q*q))throw runtime_error("Malformed monoid table");
 keys.insert(word);string op=word;for(int i=0;i<q;i++)for(int j=0;j<q;j++)op[i*q+j]=word[j*q+i];/* Ordinary catalogs already contain both isomorphism orientations. */}
 for(const auto&w:keys){vector<int>T;for(char c:w)T.push_back(c-'0');
 for(int a=0;a<q;a++){if(T[a]!=a||T[a*q]!=a)throw runtime_error("Bad identity");for(int b=0;b<q;b++)for(int c=0;c<q;c++)if(T[T[a*q+b]*q+c]!=T[a*q+T[b*q+c]])throw runtime_error("Bad associativity");}
 catalog[q].push_back(T);semisimple_catalog[q].push_back(semisimple(T,q));h2zero_catalog[q].push_back(semisimple_catalog[q].back()||monoid_h2_f2_zero(T,q));auto pr=trivial_projectivity(T,q);projective_left_catalog[q].push_back(pr.first);projective_right_catalog[q].push_back(pr.second);nongroup_catalog[q].push_back(!is_group_table(T,q));}
 cerr<<"CATALOG order="<<q<<" literal_orientations="<<catalog[q].size()<<'\n';
 }
}

vector<vector<int>> support_automorphisms;
vector<int>s,t;vector<pair<int,int>> retract_pairs;vector<array<int,3>>triples;vector<int>cells;vector<vector<int>>allowed;
struct Table{array<signed char,512>a;Table(){a.fill(-2);}};
ofstream out;
unordered_set<string> profile_seen;
vector<pair<int,int>> arrow_blocks;
string cell_key(const Table&T,const vector<int>*order=nullptr,const vector<int>*inv=nullptr){
 string key;key.reserve(cells.size());
 for(int pos:cells){int a=pos/n,b=pos%n;int v=order?T.a[(*order)[a]*n+(*order)[b]]:T.a[pos];
  if(v<0||v>=n)throw runtime_error("Unfinished typed product");if(inv)v=(*inv)[v];key.push_back(char(v));}
 return key;
}
void emit_candidate(const Table&T){
 if(profile_seen.count(cell_key(T)))return;
 if(profile_seen.size()>500000){profile_seen.clear();++orbit_cache_resets;}
 string raw(n*n,'.');for(int i=0;i<n*n;i++)if(T.a[i]>=0)raw[i]='0'+T.a[i];
 vector<int>order(n),inv(n);iota(order.begin(),order.end(),0);
 auto mark=[&](){for(int i=0;i<n;i++)inv[order[i]]=i;profile_seen.insert(cell_key(T,&order,&inv));};
 auto recur=[&](auto&&self,int b)->void{if(b==int(arrow_blocks.size())){mark();return;}auto[l,r]=arrow_blocks[b];sort(order.begin()+l,order.begin()+r);
  do{self(self,b+1);}while(next_permutation(order.begin()+l,order.begin()+r));};recur(recur,0);
 written++;
 vector<vector<int>> literal(n,vector<int>(n));for(int a=0;a<n;a++)for(int b=0;b<n;b++)literal[a][b]=T.a[a*n+b];
 auto cert=cup_producer::verify_category(literal,s,t,k);
 if(cert.reason<2)throw runtime_error("Independent bar producer disagrees with initial filter");
 square_zero+=cert.reason==2;third_positive+=cert.reason==3;surviving+=cert.reason==4;
 for(int x:s)out<<x;out<<'\t';for(int x:t)out<<x;out<<'\t'<<raw<<'\t'<<cert.reason<<'\t'
 <<cup_producer::hexword(cert.u,cert.n2)<<'\t'
 <<(cert.reason==2?cup_producer::hexword(cert.primitive,cert.n3):"-")<<'\n';
 if(cert.reason==4)cerr<<"POTENTIAL_CP2 profile_distribution="<<distributions<<" record="<<written<<'\n';
}
bool propagate(Table &T){bool change=true;while(change){change=false;for(auto q:triples){auto[a,b,c]=q;
 int ab=T.a[a*n+b],bc=T.a[b*n+c];if(ab<0||bc<0)continue;
 int u=ab*n+c,v=a*n+bc;if(T.a[u]>=0&&T.a[v]>=0){if(T.a[u]!=T.a[v])return false;}
 else if(T.a[u]>=0){if(find(allowed[v].begin(),allowed[v].end(),T.a[u])==allowed[v].end())return false;T.a[v]=T.a[u];change=true;}
 else if(T.a[v]>=0){if(find(allowed[u].begin(),allowed[u].end(),T.a[v])==allowed[u].end())return false;T.a[u]=T.a[v];change=true;}
 }}return true;}

int rank2(const vector<__uint128_t>& rows){
 array<__uint128_t,128> piv{};int rank=0;
 for(__uint128_t v:rows)while(v){int b=(v>>64)?127-__builtin_clzll((uint64_t)(v>>64)):63-__builtin_clzll((uint64_t)v);if(!piv[b]){piv[b]=v;rank++;break;}v^=piv[b];}
 return rank;
}
bool candidate(const Table &T){
 int pairix[32][32];for(auto &r:pairix)for(int &v:r)v=-1;
 vector<pair<int,int>> pairs;vector<__uint128_t> d1,d2;
 for(int a=k;a<n;a++)for(int b=k;b<n;b++)if(s[b]==t[a]){
  pairix[a][b]=pairs.size();pairs.emplace_back(a,b);
  __uint128_t row=((__uint128_t(1))<<(a-k))^((__uint128_t(1))<<(b-k));int q=T.a[b*n+a];
  if(q>=k)row^=(__uint128_t(1))<<(q-k);d1.push_back(row);
 }
 int r1=rank2(d1);if(n-2*k+1-r1!=0)return false;
 if(pairs.size()>128){cerr<<"pair bit bound exceeded\n";exit(5);}
 for(auto [a,b]:pairs)for(int c=k;c<n;c++)if(s[c]==t[b]){
  __uint128_t row=((__uint128_t(1))<<pairix[b][c])^((__uint128_t(1))<<pairix[a][b]);
  int ab=T.a[b*n+a],bc=T.a[c*n+b];
  if(ab>=k)row^=(__uint128_t(1))<<pairix[ab][c];
  if(bc>=k)row^=(__uint128_t(1))<<pairix[a][bc];d2.push_back(row);
 }
 return int(pairs.size())-r1-rank2(d2)==1;
}

unsigned long long action_weight=1,normalized_tables=0,biset_arrays=0;
// Separate action-orbit enumeration, independent of the old typed-table DFS.
struct TransformSpace {
 int d,total,id;vector<vector<int>>maps,perms;vector<int>power;
 explicit TransformSpace(int dd):d(dd){
  if(d<1||d>7)throw runtime_error("State bound for explicit transformations");
  power.resize(d);total=1;for(int i=0;i<d;i++){power[i]=total;total*=d;}
  maps.resize(total,vector<int>(d));for(int c=0;c<total;c++){int x=c;for(int i=0;i<d;i++){maps[c][i]=x%d;x/=d;}}
  id=0;for(int i=0;i<d;i++)id+=i*power[i];
  vector<int>p(d);iota(p.begin(),p.end(),0);do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 }
 int comp(int a,int b)const{int c=0;for(int i=0;i<d;i++)c+=maps[a][maps[b][i]]*power[i];return c;}
 int conj(int a,int p)const{int c=0;for(int i=0;i<d;i++)c+=perms[p][maps[a][i]]*power[perms[p][i]];return c;}
};
map<int,shared_ptr<TransformSpace>>space_cache;
TransformSpace& sp(int d){if(!space_cache.count(d))space_cache[d]=make_shared<TransformSpace>(d);return *space_cache[d];}
struct HomAction{vector<int>a,aut;};
vector<HomAction> hom_actions(const vector<int>&M,int q,int d,bool opposite,const vector<int>&allowed_maps,const vector<int>&initial_aut){
 auto&F=sp(d);vector<HomAction>ans;vector<int>initial(q,-1);initial[0]=F.id;
 auto propagate_action=[&](vector<int>&a){
  bool change=true;while(change){change=false;for(int i=0;i<q;i++)if(a[i]>=0)for(int j=0;j<q;j++)if(a[j]>=0){
   int z=opposite?M[j*q+i]:M[i*q+j];int c=F.comp(a[i],a[j]);
   if(a[z]<0){a[z]=c;change=true;}else if(a[z]!=c)return false;
  }}return true;
 };
 auto rec=[&](auto&&self,const vector<int>&a,const vector<int>&H)->void{
  int at=-1;for(int i=1;i<q;i++)if(a[i]<0){at=i;break;}
  if(at<0){ans.push_back({a,H});return;}
  for(int f:allowed_maps){vector<int>b=a;b[at]=f;if(!propagate_action(b))continue;
   bool canonical=true;for(int p:H)if(F.conj(f,p)<f){canonical=false;break;}if(!canonical)continue;
   vector<int>K;for(int p:H)if(F.conj(f,p)==f)K.push_back(p);
   self(self,b,K);
  }
 };rec(rec,initial,initial_aut);return ans;
}
struct Biset{vector<int>left,right,aut;unsigned long long orbit;};
map<string,shared_ptr<vector<Biset>>>biset_cache;
size_t biset_cache_bytes=0;
constexpr size_t BISETS_CACHE_LIMIT=8u*1024u*1024u;
shared_ptr<vector<Biset>> bisets(const vector<int>&L,int l,const vector<int>&R,int r,int d){
 string key=to_string(d)+":"+to_string(l)+":"+to_string(r)+":";
 for(int x:L)key.push_back(char('0'+x));key+='|';for(int x:R)key.push_back(char('0'+x));
 auto it=biset_cache.find(key);if(it!=biset_cache.end())return it->second;
 auto&F=sp(d);vector<int>all(F.total),H(F.perms.size());iota(all.begin(),all.end(),0);iota(H.begin(),H.end(),0);
 auto ans=make_shared<vector<Biset>>();
 for(const auto&A:hom_actions(L,l,d,false,all,H)){
  vector<int>C;for(int f:all){bool yes=true;for(int a:A.a)if(F.comp(f,a)!=F.comp(a,f)){yes=false;break;}if(yes)C.push_back(f);}
  for(const auto&B:hom_actions(R,r,d,true,C,A.aut)){
   if(B.aut.empty()||F.perms.size()%B.aut.size())throw runtime_error("Bad action stabilizer");
   ans->push_back({A.a,B.a,B.aut,F.perms.size()/B.aut.size()});
  }
 }
 size_t cost=sizeof(*ans)+key.size();
 for(const auto&B:*ans)cost+=sizeof(B)+sizeof(int)*(B.left.capacity()+B.right.capacity()+B.aut.capacity());
 if(cost<=BISETS_CACHE_LIMIT){
  if(biset_cache_bytes>BISETS_CACHE_LIMIT-cost){biset_cache.clear();biset_cache_bytes=0;}
  biset_cache[key]=ans;biset_cache_bytes+=cost;
 }
 return ans;
}

void dfs(Table T){nodes++;if(!propagate(T))return;
 for(auto [a,b]:retract_pairs)if(T.a[b*n+a]==s[a]){retract_nodes++;return;}
 int at=-1;
 for(int a:cells)if(T.a[a]==-1&&(at<0||allowed[a].size()<allowed[at].size()))at=a;
 if(at<0){
  if(action_weight>static_cast<unsigned long long>(numeric_limits<long long>::max()-countcat))throw runtime_error("Weighted count overflow");
  countcat+=action_weight;normalized_tables++;if(!candidate(T))return;
  if(action_weight>static_cast<unsigned long long>(numeric_limits<long long>::max()-candidates))throw runtime_error("Weighted candidate overflow");
  candidates+=action_weight;emit_candidate(T);return;}
 for(int v:allowed[at]){Table U=T;U.a[at]=v;dfs(U);}}
void assignment(){
 int hom[10][10]{};
 for(int a=0;a<n;a++)hom[s[a]][t[a]]++;
 profile_seen.clear();arrow_blocks.clear();biset_cache.clear();biset_cache_bytes=0;
 for(int l=k;l<n;){int r=l+1;while(r<n&&s[r]==s[l]&&t[r]==t[l])r++;if(s[l]!=t[l])arrow_blocks.emplace_back(l,r);l=r;}
 distributions++;Table T;cells.clear();triples.clear();retract_pairs.clear();allowed.assign(n*n,{});
 for(int a=k;a<n;a++)if(s[a]!=t[a])for(int b=k;b<n;b++)if(s[b]==t[a]&&t[b]==s[a])retract_pairs.emplace_back(a,b);
 for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(s[a]==t[b]){
  int v=a*n+b;T.a[v]=-1;for(int c=0;c<n;c++)if(s[c]==s[b]&&t[c]==t[a])allowed[v].push_back(c);
  if(allowed[v].empty())throw runtime_error("Input profile has an empty typed product domain");
  if(a>=k&&b>=k)cells.push_back(v);
 }
 for(int a=0;a<n;a++){T.a[a*n+s[a]]=a;T.a[t[a]*n+a]=a;}
 for(int a=k;a<n;a++)for(int b=k;b<n;b++)if(s[a]==t[b])for(int c=k;c<n;c++)if(s[b]==t[c])triples.push_back({a,b,c});
 cerr<<"PROFILE";for(int i=0;i<k;i++)for(int j=0;j<k;j++)cerr<<' '<<hom[i][j];cerr<<" START nodes="<<nodes<<" tables="<<countcat<<'\n';
 vector<vector<int>>corners(k);for(int a=0;a<n;a++)if(s[a]==t[a])corners[s[a]].push_back(a);
 bool large=false;for(auto&v:corners)large|=v.size()>8;
 if(large)throw runtime_error("Large corner was not separated in the profile ledger");
 #ifdef FINMON_PROFILE_SCOUT
 return;
 #endif
 bool acyclic=true;for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)if(hom[i][j]&&hom[j][i])acyclic=false;
 vector<int> depth(k,0);for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)if(hom[i][j])depth[j]=max(depth[j],depth[i]+1);
 int strict_height=*max_element(depth.begin(),depth.end());
 vector<bool> chosen_h2zero(k),chosen_semi(k),chosen_left(k),chosen_right(k),chosen_nongroup(k);
 vector<bool> source_object(k,true),sink_object(k,true);
 for(int i=0;i<k;i++)for(int j=0;j<k;j++)if(i!=j&&hom[i][j]){sink_object[i]=false;source_object[j]=false;}
 vector<vector<int>> chosen_monoid(k);
 struct Edge{int source,target;vector<int> ids;};vector<Edge>edges;
 for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)if(hom[i][j]){
  Edge e{i,j,{}};for(int a=0;a<n;a++)if(s[a]==i&&t[a]==j)e.ids.push_back(a);edges.push_back(e);
 }
 auto choose_actions=[&](const Table& Q){
  vector<shared_ptr<vector<Biset>>> choices;
  for(const auto&e:edges)choices.push_back(bisets(chosen_monoid[e.target],corners[e.target].size(),chosen_monoid[e.source],corners[e.source].size(),e.ids.size()));
  auto rec=[&](auto&&self,int at,Table V,unsigned long long weight)->void{
   if(at==int(edges.size())){biset_arrays++;action_weight=weight;dfs(V);return;}
   const auto&e=edges[at];auto&F=sp(e.ids.size());
   for(const auto&B:*choices[at]){Table W=V;
    for(size_t m=0;m<corners[e.target].size();m++)for(size_t j=0;j<e.ids.size();j++)W.a[corners[e.target][m]*n+e.ids[j]]=e.ids[F.maps[B.left[m]][j]];
    for(size_t m=0;m<corners[e.source].size();m++)for(size_t j=0;j<e.ids.size();j++)W.a[e.ids[j]*n+corners[e.source][m]]=e.ids[F.maps[B.right[m]][j]];
    if(B.orbit&&weight>numeric_limits<unsigned long long>::max()/B.orbit)throw runtime_error("Biset weight overflow");
    self(self,at+1,W,weight*B.orbit);
   }
  };rec(rec,0,Q,1);
 };
 auto choose=[&](auto&&self,int at,Table U,bool allsemi)->void{
  if(at==k){
   // Only the separately proved actual extreme minimal-group cut is added.
   // The completed global18 exclusion validates this cut at nineteen;
   // the original eighteen control uses global17, and seventeen stays unchanged.
   if(n==18||n==19){bool reduce=false;for(int i=0;i<k;i++)if(chosen_nongroup[i]&&((source_object[i]&&chosen_left[i])||(sink_object[i]&&chosen_right[i])))reduce=true;
    if(reduce){proved_corner_choices++;return;}}
   // All other inherited projective/act-cone table cuts remain disabled.
   if((allsemi&&acyclic&&strict_height<=3)||zero_two_block_products(k,hom,chosen_h2zero,chosen_semi)){semisimple_corner_choices++;return;}choose_actions(U);return;}
  const auto&ids=corners[at];int q=ids.size();
  for(size_t z=0;z<catalog[q].size();z++){Table V=U;const auto&M=catalog[q][z];chosen_monoid[at]=M;
   for(int a=0;a<q;a++)for(int b=0;b<q;b++)V.a[ids[a]*n+ids[b]]=ids[M[a*q+b]];
   chosen_h2zero[at]=h2zero_catalog[q][z];chosen_semi[at]=semisimple_catalog[q][z];chosen_left[at]=projective_left_catalog[q][z];chosen_right[at]=projective_right_catalog[q][z];chosen_nongroup[at]=nongroup_catalog[q][z];self(self,at+1,V,allsemi&&semisimple_catalog[q][z]);}
 };choose(choose,0,T,true);out.flush();
 cerr<<"PROFILE DONE nodes="<<nodes<<" tables="<<countcat<<" candidates="<<candidates<<" written="<<written<<'\n';
}

int main(int argc,char**argv){
 if(argc!=8){cerr<<"usage: output.tsv catalog_dir profiles.tsv first last arrows objects\n";return 2;}
 n=stoi(argv[6]);k=stoi(argv[7]);
 if(!((n==17&&k==4)||((n==18||n==19)&&(k==4||k==5))))throw runtime_error("Only four17 or four/five18 validation, or four/five19 scope");
 ifstream input(argv[3]);if(!input)throw runtime_error("Missing profile ledger");
 vector<vector<int>> rows;vector<int> h(k*k);set<vector<int>> seen;
 while(input>>h[0]){
  for(int j=1;j<k*k;j++)if(!(input>>h[j]))throw runtime_error("Truncated profile");
  if(!seen.insert(h).second)throw runtime_error("Repeated profile");
  if(accumulate(h.begin(),h.end(),0)!=n)throw runtime_error("Wrong arrow count");
  for(int i=0;i<k;i++)for(int j=0;j<k;j++){
   if(h[k*i+j]<0||(i>j&&h[k*i+j]))throw runtime_error("Not acyclic upper triangular");
   if(i==j&&(h[(k+1)*i]<1||h[(k+1)*i]>7))throw runtime_error("Corner scope");
   for(int z=0;z<k;z++)if(h[k*i+j]&&h[k*j+z]&&!h[k*i+z])throw runtime_error("Not transitive");
  }
  int bound=0;for(int j=0;j<k;j++){int in=-1,out=-1;for(int i=0;i<k;i++)in+=h[k*i+j],out+=h[k*j+i];bound+=in*out;}
  if(bound>128)throw runtime_error("Pair bit capacity");
  int triple_bound=0;for(int a=0;a<k;a++)for(int b=0;b<k;b++)for(int c=0;c<k;c++)for(int d=0;d<k;d++)
   triple_bound+=(h[k*a+b]-(a==b))*(h[k*b+c]-(b==c))*(h[k*c+d]-(c==d));
  if(triple_bound>2048)throw runtime_error("Triple bit capacity");
  for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)if(h[k*i+j]>7)throw runtime_error("Stalk transformation capacity");
  rows.push_back(h);
 }
 if(!input.eof())throw runtime_error("Malformed profile tail");
 int first=stoi(argv[4]),last=stoi(argv[5]);if(first<0||first>last||last>int(rows.size()))throw runtime_error("Profile interval");
 catalog_order_limit=1;for(int z=first;z<last;z++)for(int i=0;i<k;i++)catalog_order_limit=max(catalog_order_limit,rows[z][(k+1)*i]);
 load_catalog(argv[2]);s.resize(n);t.resize(n);for(int i=0;i<k;i++)s[i]=t[i]=i;
 out.exceptions(ios::failbit|ios::badbit);out.open(argv[1]);out<<"source\ttarget\tcomposition\treason\talpha\tprimitive\n";
 for(int z=first;z<last;z++){
  const auto&x=rows[z];int at=k;
  for(int i=0;i<k;i++)for(int j=0;j<k;j++)for(int a=(i==j);a<x[k*i+j];a++){s[at]=i;t[at]=j;at++;}
  if(at!=n)throw runtime_error("Arrow count");cerr<<"SELECTED_PROFILE index="<<z<<'\n';assignment();
 }
 out.flush();out.close();
 cerr<<(first==0&&last==int(rows.size())?"COMPLETE_ALL_PROFILES":"COMPLETE_PROFILE_RANGE")
 <<" first="<<first<<" last="<<last<<" source_profiles="<<rows.size()<<" arrows="<<n<<" objects="<<k
 <<" normalized_associative_tables="<<normalized_tables<<" biset_arrays="<<biset_arrays<<" corner_representative_tables="<<countcat<<" distributions="<<distributions<<" nodes="<<nodes
 <<" H1zero_H2one_candidates="<<candidates<<" retract_nodes="<<retract_nodes
 <<" semisimple_or_zero_block_choices="<<semisimple_corner_choices<<" proved_corner_choices="<<proved_corner_choices
 <<" square_zero="<<square_zero<<" third_positive="<<third_positive<<" surviving="<<surviving<<" orbit_cache_resets="<<orbit_cache_resets<<" hom_orbit_candidates_written="<<written<<'\n';
}
