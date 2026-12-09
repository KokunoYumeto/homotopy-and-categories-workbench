// Independent no-fixed P5-source8-state control and9-state scope checker. Endomorphisms are
// generated from core-orbit maps, with singleton cores required to remain
// singleton; target actions are assigned in fixed order without propagation.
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
using namespace std;using F=array<int,9>;using Mat=vector<vector<int>>;using U=__uint128_t;int S,N;
void ck(bool b,const string&s){if(!b)throw runtime_error(s);}int code(const F&f){int a=0,p=1;for(int x=0;x<S;++x){a+=p*f[x];p*=S;}return a;}F product(const F&f,const F&g){F h{};for(int x=0;x<S;++x)h[x]=f[g[x]];return h;}
struct Hash{size_t operator()(const vector<int>&v)const{size_t h=0;for(int x:v)h=(h*1000003)^x;return h;}};struct Rec{int stab,reason,h1,h2,h3,seen=0;};using Records=unordered_map<vector<int>,Rec,Hash>;
struct Basis{array<U,128>a{};int rank=0;void add(U z){while(z){uint64_t h=z>>64;int p=h?127-__builtin_clzll(h):63-__builtin_clzll(uint64_t(z));if(!a[p]){a[p]=z;++rank;return;}z^=a[p];}}};
array<int,2> hom12(const Mat&M,const array<F,4>&R,const vector<F>&L){int n=5+N+S,cross=5+N;Mat T(n,vector<int>(n,-1));vector<int>s(n),t(n);s[0]=t[0]=0;s[1]=t[1]=1;for(int a=2;a<6;++a)s[a]=t[a]=0;for(int a=6;a<cross;++a)s[a]=t[a]=1;for(int a=cross;a<n;++a){s[a]=0;t[a]=1;}for(int a=0;a<n;++a){T[a][s[a]]=a;T[t[a]][a]=a;}for(int i=0;i<2;++i)for(int j=0;j<2;++j)for(int k=0;k<2;++k)for(int l=0;l<2;++l)T[2+2*i+j][2+2*k+l]=2+2*i+l;auto a=[](int x){return x?5+x:1;};for(int x=0;x<N;++x)for(int y=0;y<N;++y)T[a(x)][a(y)]=a(M[x][y]);for(int x=0;x<S;++x){for(int j=0;j<4;++j)T[cross+x][2+j]=cross+R[j][x];for(int j=1;j<N;++j)T[5+j][cross+x]=cross+L[j][x];}vector<pair<int,int>>c2;Mat ix(n,vector<int>(n,-1));Basis d2,d3;for(int a=2;a<n;++a)for(int b=2;b<n;++b)if(t[a]==s[b]){ix[a][b]=c2.size();c2.emplace_back(a,b);U v=(U(1)<<(a-2))^(U(1)<<(b-2));if(T[b][a]>=2)v^=U(1)<<(T[b][a]-2);d2.add(v);}ck(c2.size()<128,"pair bound");int h1=n-3-d2.rank;if(h1)return{h1,-1};for(auto[a,b]:c2)for(int c=2;c<n;++c)if(t[b]==s[c]){U v=(U(1)<<ix[b][c])^(U(1)<<ix[a][b]);if(T[b][a]>=2)v^=U(1)<<ix[T[b][a]][c];if(T[c][b]>=2)v^=U(1)<<ix[a][T[c][b]];d3.add(v);}return{0,int(c2.size())-d2.rank-d3.rank};}
struct Target{int index,r,c,g;Mat T;};
bool nil_corner(const Mat&T){const array<int,16>B={0,1,2,3,1,1,2,1,2,1,2,1,3,1,2,1};array<int,4>p={0,1,2,3};do{bool ok=true;for(int i=0;i<4;++i)for(int j=0;j<4;++j)ok=ok&&T[p[i]][p[j]]==p[B[4*i+j]];if(ok)return true;}while(next_permutation(p.begin()+1,p.end()));return false;}
int main(int argc,char**argv){ck(argc==6,"usage: p5_small_scope_check S N RIGHT_TSV MONOID_TSV ACTIONS.gz");S=stoi(argv[1]);N=stoi(argv[2]);ck((S==8||S==9)&&N==4,"P5 nine-state scope/control");auto started=chrono::steady_clock::now();vector<array<F,4>>rights;ifstream rf(argv[3]);string line;while(getline(rf,line)){istringstream ss(line);array<F,4>R{};for(auto&f:R)for(int x=0;x<S;++x)ck(bool(ss>>f[x])&&f[x]>=0&&f[x]<S,"right input");rights.push_back(R);}ck(rights.size()==size_t(S==8?31:62),"complete no-fixed right count");
 vector<Target>targets;ifstream mf(argv[4]);getline(mf,line);int ni=0;while(getline(mf,line)){Mat T(N,vector<int>(N));for(int x=0;x<N;++x)for(int y=0;y<N;++y)T[x][y]=line[N*x+y]-'0';for(int x=0;x<N;++x){ck(T[0][x]==x&&T[x][0]==x,"target identity");for(int y=0;y<N;++y)for(int z=0;z<N;++z)ck(T[T[x][y]][z]==T[x][T[y][z]],"target assoc");}int I=(1<<N)-1;for(int x=0;x<N;++x){int J=0;for(int a=0;a<N;++a)for(int b=0;b<N;++b)J|=1<<T[T[a][x]][b];I&=J;}set<int>rr,cc;for(int x=0;x<N;++x)if(I>>x&1){int r=0,c=0;for(int y=0;y<N;++y){r|=1<<T[x][y];c|=1<<T[y][x];}rr.insert(r);cc.insert(c);}int r=rr.size(),c=cc.size(),g=__builtin_popcount(unsigned(I))/(r*c);if(c>1)targets.push_back({ni,r,c,g,T});++ni;}ck(ni==vector<int>({0,0,0,7,35,228,2237,31559})[N],"catalog count");ck(count_if(targets.begin(),targets.end(),[](const Target&t){return nil_corner(t.T);})==1,"unique exceptional nilpotent corner");

 struct ActionReader {
  gzFile file;char buf[4096];int nr;set<int> targets;
  bool ended=false;pair<int,int> key{-1,-1},previous{-1,-1};
  vector<int> values;Rec record;uint64_t record_count=0;
  ActionReader(const char*path,int count,const vector<Target>&ts):nr(count){
   for(auto&t:ts)targets.insert(t.index);
   file=gzopen(path,"rb");ck(file,"gzip open");
   ck(gzgets(file,buf,sizeof(buf)),"header");
   ck(string(buf)=="right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n","header text");
   next();
  }
  void next(){
   if(!gzgets(file,buf,sizeof(buf))){
    int error=0;gzerror(file,&error);ck((error==Z_OK||error==Z_STREAM_END)&&gzeof(file),"gzip CRC/EOF");
    ck(gzclose(file)==Z_OK,"gzip close");file=nullptr;ended=true;return;
   }
   string line(buf);ck(!line.empty()&&line.back()=='\n',"line end");
   replace(line.begin(),line.end(),',','\t');istringstream ss(line);
   ck(bool(ss>>key.first>>key.second),"indices");
   ck(key.first>=0&&key.first<nr&&targets.count(key.second),"scope indices");
   ck(previous<=key,"ordered scope groups");previous=key;
   values.assign(N-1,0);for(int&x:values)ck(bool(ss>>x),"images");
   record=Rec{};ck(bool(ss>>record.stab>>record.reason>>record.h1>>record.h2>>record.h3),"record fields");
   string extra;ck(!(ss>>extra),"extra record field");++record_count;
  }
  bool matches(int ri,int mi)const{return !ended&&key==make_pair(ri,mi);}
  Records take(int ri,int mi){
   pair<int,int>want{ri,mi};ck(ended||key>=want,"unconsumed earlier scope");Records out;
   while(matches(ri,mi)){ck(out.emplace(values,record).second,"duplicate action orbit");next();}
   return out;
  }
 } reader(argv[5],rights.size(),targets);

 F id{};iota(id.begin(),id.begin()+S,0);uint64_t total_raw=0,total_orbits=0,total_nodes=0,wrong1=0,wrong2=0,zero=0,h3=0,scopes=0;map<string,uint64_t>gates;
 for(int ri=0;ri<int(rights.size());++ri){auto&R=rights[ri];for(int i=0;i<2;++i)for(int j=0;j<2;++j)for(int k=0;k<2;++k)for(int l=0;l<2;++l)ck(product(R[2*k+l],R[2*i+j])==R[2*i+l],"right law");set<int>core;for(auto&f:R)for(int x=0;x<S;++x)core.insert(f[x]);int fixed=0;for(int x=0;x<S;++x)if(all_of(R.begin(),R.end(),[&](auto&f){return f[x]==x;}))++fixed;ck(fixed==0,"no fixed right state");bool trivial=all_of(R.begin(),R.end(),[&](auto&f){return f==id;});vector<Target*>todo;
  for(auto&t:targets){string gate;if(trivial)gate="trivial_right_side";else if(fixed==1)gate="unique_fixed_state";else if(t.r==1&&fixed)gate="acyclic_target_fixed_right_state";else if(t.r==1&&core.size()==2&&fixed==0)gate="acyclic_target_single_double_core";else if(fixed==0&&int(core.size())==S)gate="full_regular_core_wedge";else if(fixed==0&&R[0]==R[2]&&R[1]==R[3])gate="row_independent_core";else if(!nil_corner(t.T))gate="four_corner_graph_chains";if(!gate.empty()){++gates[gate];ck(!reader.matches(ri,t.index),"pruned pair has records");}else todo.push_back(&t);}if(todo.empty())continue;
  vector<array<int,2>>vertices;for(int x:core){array<int,2>p={R[0][x],R[1][x]};if(find(vertices.begin(),vertices.end(),p)==vertices.end())vertices.push_back(p);}int d=vertices.size();array<int,9>vertex;vertex.fill(-1);for(int j=0;j<d;++j)for(int x:vertices[j])vertex[x]=j;array<array<int,2>,9>type;for(int x=0;x<S;++x)type[x]={vertex[R[0][x]],vertex[R[2][x]]};vector<int>tail;for(int x=0;x<S;++x)if(!core.count(x))tail.push_back(x);vector<F>ends;F f{};vector<int>sigma(d);
  function<void(int)>tails=[&](int k){if(k==int(tail.size())){ends.push_back(f);return;}int x=tail[k];for(int y=0;y<S;++y)if(type[y]==array<int,2>{sigma[type[x][0]],sigma[type[x][1]]}){f[x]=y;tails(k+1);}};function<void(int)>cores=[&](int k){if(k==d){for(int j=0;j<d;++j)for(int col=0;col<2;++col)f[vertices[j][col]]=vertices[sigma[j]][col];tails(0);return;}for(int j=0;j<d;++j)if(vertices[k][0]!=vertices[k][1]||vertices[j][0]==vertices[j][1]){sigma[k]=j;cores(k+1);}};cores(0);sort(ends.begin(),ends.end(),[](auto&a,auto&b){return code(a)<code(b);});map<int,int>index;for(int a=0;a<int(ends.size());++a){ck(index.emplace(code(ends[a]),a).second,"duplicate endomorphism");for(auto&g:R)ck(product(ends[a],g)==product(g,ends[a]),"commutation");}int E=ends.size(),one=index.at(code(id));Mat C;if(E<=2000){C.assign(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(code(product(ends[a],ends[b])));}
  unordered_map<uint64_t,int>product_cache;
  auto compose=[&](int a,int b){if(!C.empty())return C[a][b];uint64_t key=uint64_t(a)*E+b;auto it=product_cache.find(key);if(it!=product_cache.end())return it->second;int value=index.at(code(product(ends[a],ends[b])));if(product_cache.size()>=1048576)product_cache.clear();product_cache.emplace(key,value);return value;};vector<vector<int>>conj;
  for(auto&p:ends){set<int>image(p.begin(),p.begin()+S);if(int(image.size())!=S)continue;vector<int>q(E);for(int a=0;a<E;++a){F h{};for(int x=0;x<S;++x)h[p[x]]=p[ends[a][x]];q[a]=index.at(code(h));}conj.push_back(move(q));}
  uint64_t rowraw=0,roworbits=0;for(auto target:todo){auto&M=target->T;auto recs=reader.take(ri,target->index);uint64_t raw=0,orbits=0,weight=0,nodes=0;vector<int>v(N,-1);v[0]=one;
   function<void(int)>dfs=[&](int level){++nodes;if(level<N){int forced=-1;for(int x=0;x<level;++x)for(int y=0;y<level;++y)if(M[x][y]==level){int value=compose(v[x],v[y]);if(forced>=0&&forced!=value)return;forced=value;}for(int a=(forced<0?0:forced);a<(forced<0?E:forced+1);++a){v[level]=a;bool ok=true;for(int x=0;x<=level&&ok;++x)for(int y=0;y<=level;++y)if(M[x][y]<=level&&compose(v[x],v[y])!=v[M[x][y]]){ok=false;break;}if(ok)dfs(level+1);}return;}++raw;int stab=0;for(auto&c:conj){vector<int>w(N);for(int a=0;a<N;++a)w[a]=c[v[a]];if(w<v)return;if(w==v)++stab;}vector<int>codes;for(int a=1;a<N;++a)codes.push_back(code(ends[v[a]]));auto it=recs.find(codes);ck(it!=recs.end(),"missing action orbit");auto&r=it->second;ck(++r.seen==1&&r.stab==stab,"stabilizer/duplicate");ck(conj.size()%stab==0,"orbit division");weight+=conj.size()/stab;++orbits;vector<F>L;for(int a=0;a<N;++a)L.push_back(ends[v[a]]);auto b=hom12(M,R,L);ck(b[0]==r.h1&&b[1]==r.h2,"independent H1/H2");if(r.reason==0){ck(b[0]>0,"H1 exclusion");++wrong1;}else if(r.reason==1){ck(b[0]==0&&b[1]!=1,"H2 exclusion");++wrong2;}else{ck(b[0]==0&&b[1]==1,"retained ranks");if(r.reason==2)++zero;else{ck(r.reason==3&&r.h3>0,"other reason");++h3;}}};dfs(1);ck(raw==weight&&orbits==recs.size(),"scope counts");for(auto&kv:recs)ck(kv.second.seen==1,"extra orbit");rowraw+=raw;roworbits+=orbits;total_nodes+=nodes;++scopes;
  }total_raw+=rowraw;total_orbits+=roworbits;cerr<<"checked right "<<ri<<" E "<<E<<" raw "<<rowraw<<" orbits "<<roworbits<<'\n';
 }
 ck(reader.ended&&total_orbits==reader.record_count,"entire stream");cout<<"{\"status\":\"PASS\",\"profile\":[5,"<<N<<','<<S<<"],\"complete_ordinary_target_catalog\":"<<ni<<",\"right_normal_forms\":"<<rights.size()<<",\"enumerated_scopes\":"<<scopes<<",\"raw_actions\":"<<total_raw<<",\"state_orbits\":"<<total_orbits<<",\"independent_DFS_nodes\":"<<total_nodes<<",\"wrong_H1\":"<<wrong1<<",\"wrong_H2\":"<<wrong2<<",\"retained_zero_square\":"<<zero<<",\"retained_positive_H3\":"<<h3<<",\"analytic_scope_gates\":{";bool comma=false;for(auto&[g,n]:gates){if(comma)cout<<',';comma=true;cout<<'"'<<g<<"\":"<<n;}cout<<"},\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<"}\n";
}
