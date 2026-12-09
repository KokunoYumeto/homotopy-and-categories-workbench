// Independent jointly oriented C2 source9/10 scope: all transformations, fixed-order targets.
// Independent P5-source seventeen-arrow scope checker. Endomorphisms are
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
using namespace std;using F=array<int,8>;using Mat=vector<vector<int>>;int S,N,M;Mat SOURCE;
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

void ck(bool b,const string&s){if(!b)throw runtime_error(s);}int code(const F&f){int a=0,p=1;for(int x=0;x<S;++x){a+=p*f[x];p*=S;}return a;}F product(const F&f,const F&g){F h{};for(int x=0;x<S;++x)h[x]=f[g[x]];return h;}
struct Hash{size_t operator()(const vector<int>&v)const{size_t h=0;for(int x:v)h=(h*1000003)^x;return h;}};struct Rec{int stab,reason,h1,h2,h3,seen=0;};using Records=unordered_map<vector<int>,Rec,Hash>;
struct Basis{
 array<U,256>p{};int rank=0;
 void add(U v){for(int j=3;j>=0;--j)while(v.w[j]){
  int k=64*j+63-__builtin_clzll(v.w[j]);
  if(!p[k].w[j]){p[k]=v;++rank;return;}
  for(int i=0;i<=j;++i)v.w[i]^=p[k].w[i];
 }}
};
array<int,2> hom12(const Mat&OPPOSITE,const vector<F>&R,const vector<F>&L){int n=M+N+S,cross=M+N;Mat T(n,vector<int>(n,-1));vector<int>s(n),t(n);s[0]=t[0]=0;s[1]=t[1]=1;for(int a=2;a<M+1;++a)s[a]=t[a]=0;for(int a=M+1;a<cross;++a)s[a]=t[a]=1;for(int a=cross;a<n;++a){s[a]=0;t[a]=1;}for(int a=0;a<n;++a){T[a][s[a]]=a;T[t[a]][a]=a;}auto source_label=[](int a){return a?a+1:0;};for(int a=0;a<M;++a)for(int b=0;b<M;++b)T[source_label(a)][source_label(b)]=source_label(SOURCE[a][b]);auto a=[](int x){return x?M+x:1;};for(int x=0;x<N;++x)for(int y=0;y<N;++y)T[a(x)][a(y)]=a(OPPOSITE[x][y]);for(int x=0;x<S;++x){for(int j=0;j<M-1;++j)T[cross+x][2+j]=cross+R[j][x];for(int j=1;j<N;++j)T[M+j][cross+x]=cross+L[j][x];}vector<pair<int,int>>c2;Mat ix(n,vector<int>(n,-1));Basis d2,d3;for(int a=2;a<n;++a)for(int b=2;b<n;++b)if(t[a]==s[b]){ix[a][b]=c2.size();c2.emplace_back(a,b);U v=(U(1)<<(a-2))^(U(1)<<(b-2));if(T[b][a]>=2)v^=U(1)<<(T[b][a]-2);d2.add(v);}ck(c2.size()<=256,"wide pair bound");int h1=n-3-d2.rank;if(h1)return{h1,-1};for(auto[a,b]:c2)for(int c=2;c<n;++c)if(t[b]==s[c]){U v=(U(1)<<ix[b][c])^(U(1)<<ix[a][b]);if(T[b][a]>=2)v^=U(1)<<ix[T[b][a]][c];if(T[c][b]>=2)v^=U(1)<<ix[a][T[c][b]];d3.add(v);}return{0,int(c2.size())-d2.rank-d3.rank};}
struct Target{int index,r,c,g;Mat T;};
int main(int argc,char**argv){ck(argc==7,"usage: rees_c2_biset_check S N RIGHT_TSV TARGET_TSV SOURCE_WORD_FILE ACTIONS.gz");S=stoi(argv[1]);N=stoi(argv[2]);ck(S>=4&&S<=6&&N>=3&&N<=5,"source9/10 state and target scope");auto started=chrono::steady_clock::now();ifstream sf(argv[5]);ck(bool(sf),"source table file");string sw;sf>>sw;M=sw.size()==81?9:sw.size()==100?10:0;ck(M!=0&&M+N+S>=17&&M+N+S<=18,"source order and arrow budget");SOURCE=Mat(M,vector<int>(M));for(int a=0;a<M;++a)for(int b=0;b<M;++b)SOURCE[a][b]=sw[M*a+b]-'0';for(int a=0;a<M;++a){ck(SOURCE[0][a]==a&&SOURCE[a][0]==a,"source identity");for(int b=0;b<M;++b)for(int c=0;c<M;++c)ck(SOURCE[SOURCE[a][b]][c]==SOURCE[a][SOURCE[b][c]],"source associativity");}vector<vector<F>>rights;ifstream rf(argv[3]);string line;while(getline(rf,line)){istringstream ss(line);vector<F>R(M-1);for(auto&f:R)for(int x=0;x<S;++x)ck(bool(ss>>f[x])&&f[x]>=0&&f[x]<S,"right input");string extra;ck(!(ss>>extra),"extra right-input field");rights.push_back(R);}ck(!rights.empty(),"nonempty complete right catalog");
 vector<Target>targets;ifstream mf(argv[4]);getline(mf,line);int ni=0;while(getline(mf,line)){Mat T(N,vector<int>(N));for(int x=0;x<N;++x)for(int y=0;y<N;++y)T[x][y]=line[N*x+y]-'0';for(int x=0;x<N;++x){ck(T[0][x]==x&&T[x][0]==x,"target identity");for(int y=0;y<N;++y)for(int z=0;z<N;++z)ck(T[T[x][y]][z]==T[x][T[y][z]],"target assoc");}int I=(1<<N)-1;for(int x=0;x<N;++x){int J=0;for(int a=0;a<N;++a)for(int b=0;b<N;++b)J|=1<<T[T[a][x]][b];I&=J;}set<int>rr,cc;for(int x=0;x<N;++x)if(I>>x&1){int r=0,c=0;for(int y=0;y<N;++y){r|=1<<T[x][y];c|=1<<T[y][x];}rr.insert(r);cc.insert(c);}int r=rr.size(),c=cc.size(),g=__builtin_popcount(unsigned(I))/(r*c);if(c>1)targets.push_back({ni,r,c,g,T});++ni;}ck(ni==vector<int>({0,0,0,7,35,228,2237,31559})[N],"catalog count");
 map<pair<int,int>,Records>records;gzFile gz=gzopen(argv[6],"rb");ck(gz,"gzip open");char buf[4096];ck(gzgets(gz,buf,sizeof(buf)),"header");ck(string(buf)=="right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n","header text");uint64_t record_count=0;while(gzgets(gz,buf,sizeof(buf))){string l(buf);ck(l.back()=='\n',"line end");replace(l.begin(),l.end(),',','\t');istringstream ss(l);int ri,mi;vector<int>v(N-1);Rec r;ck(bool(ss>>ri>>mi),"indices");for(int&x:v)ck(bool(ss>>x),"images");ck(bool(ss>>r.stab>>r.reason>>r.h1>>r.h2>>r.h3),"record data");ck(ri>=0&&ri<int(rights.size()),"right index");ck(any_of(targets.begin(),targets.end(),[&](auto&t){return t.index==mi;}),"target index");ck(records[{ri,mi}].emplace(v,r).second,"duplicate record");++record_count;}int gzip_error=0;gzerror(gz,&gzip_error);ck((gzip_error==Z_OK||gzip_error==Z_STREAM_END)&&gzeof(gz),"gzip CRC/end");ck(gzclose(gz)==Z_OK,"gzip close");
 F id{};iota(id.begin(),id.begin()+S,0);uint64_t total_raw=0,total_orbits=0,total_nodes=0,wrong1=0,wrong2=0,zero=0,h3=0,scopes=0;map<string,uint64_t>gates;
 for(int ri=0;ri<int(rights.size());++ri){auto&R=rights[ri];auto action=[&](int a)->F{return a?R[a-1]:id;};for(int a=0;a<M;++a)for(int b=0;b<M;++b)ck(product(action(b),action(a))==action(SOURCE[a][b]),"right source law");set<int>core;for(auto&f:R)for(int x=0;x<S;++x)core.insert(f[x]);int fixed=0;for(int x=0;x<S;++x)if(all_of(R.begin(),R.end(),[&](auto&f){return f[x]==x;}))++fixed;ck(fixed==0,"jointly oriented no-fixed source act");bool trivial=all_of(R.begin(),R.end(),[&](auto&f){return f==id;});vector<Target*>todo;
  for(auto&t:targets){string gate;if(trivial)gate="trivial_right_side";else if(fixed==1)gate="unique_fixed_state";else if(t.r==1&&fixed)gate="acyclic_target_fixed_right_state";if(!gate.empty()){++gates[gate];ck(records[{ri,t.index}].empty(),"pruned pair has records");}else todo.push_back(&t);}if(todo.empty())continue;
  vector<F>ends;int allmaps=1;for(int x=0;x<S;++x)allmaps*=S;for(int z=0;z<allmaps;++z){int v=z;F f{};for(int x=0;x<S;++x){f[x]=v%S;v/=S;}bool ok=true;for(auto&g:R)if(product(f,g)!=product(g,f)){ok=false;break;}if(ok)ends.push_back(f);}sort(ends.begin(),ends.end(),[](auto&a,auto&b){return code(a)<code(b);});map<int,int>index;for(int a=0;a<int(ends.size());++a){ck(index.emplace(code(ends[a]),a).second,"duplicate endomorphism");for(auto&g:R)ck(product(ends[a],g)==product(g,ends[a]),"commutation");}int E=ends.size(),one=index.at(code(id));Mat C(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(code(product(ends[a],ends[b])));vector<vector<int>>conj;
  for(auto&p:ends){set<int>image(p.begin(),p.begin()+S);if(int(image.size())!=S)continue;vector<int>q(E);for(int a=0;a<E;++a){F h{};for(int x=0;x<S;++x)h[p[x]]=p[ends[a][x]];q[a]=index.at(code(h));}conj.push_back(move(q));}
  uint64_t rowraw=0,roworbits=0;for(auto target:todo){auto&OPPOSITE=target->T;auto&recs=records[{ri,target->index}];uint64_t raw=0,orbits=0,weight=0,nodes=0;vector<int>v(N,-1);v[0]=one;
   function<void(int)>dfs=[&](int level){++nodes;if(level<N){for(int a=0;a<E;++a){v[level]=a;bool ok=true;for(int x=0;x<=level&&ok;++x)for(int y=0;y<=level;++y)if(OPPOSITE[x][y]<=level&&C[v[x]][v[y]]!=v[OPPOSITE[x][y]]){ok=false;break;}if(ok)dfs(level+1);}return;}++raw;int stab=0;for(auto&c:conj){vector<int>w(N);for(int a=0;a<N;++a)w[a]=c[v[a]];if(w<v)return;if(w==v)++stab;}vector<int>codes;for(int a=1;a<N;++a)codes.push_back(code(ends[v[a]]));auto it=recs.find(codes);ck(it!=recs.end(),"missing action orbit");auto&r=it->second;ck(++r.seen==1&&r.stab==stab,"stabilizer/duplicate");ck(conj.size()%stab==0,"orbit division");weight+=conj.size()/stab;++orbits;vector<F>L;for(int a=0;a<N;++a)L.push_back(ends[v[a]]);auto b=hom12(OPPOSITE,R,L);ck(b[0]==r.h1&&b[1]==r.h2,"independent H1/H2");if(r.reason==0){ck(b[0]>0,"H1 exclusion");++wrong1;}else if(r.reason==1){ck(b[0]==0&&b[1]!=1,"H2 exclusion");++wrong2;}else{ck(b[0]==0&&b[1]==1,"retained ranks");if(r.reason==2)++zero;else{ck(r.reason==3&&r.h3>0,"other reason");++h3;}}};dfs(1);ck(raw==weight&&orbits==recs.size(),"scope counts");for(auto&kv:recs)ck(kv.second.seen==1,"extra orbit");rowraw+=raw;roworbits+=orbits;total_nodes+=nodes;++scopes;
  }total_raw+=rowraw;total_orbits+=roworbits;cerr<<"checked right "<<ri<<" E "<<E<<" raw "<<rowraw<<" orbits "<<roworbits<<'\n';
 }
 ck(total_orbits==record_count,"entire stream");cout<<"{\"status\":\"PASS\",\"profile\":["<<M<<','<<N<<','<<S<<"],\"complete_ordinary_target_catalog\":"<<ni<<",\"right_normal_forms\":"<<rights.size()<<",\"enumerated_scopes\":"<<scopes<<",\"raw_actions\":"<<total_raw<<",\"state_orbits\":"<<total_orbits<<",\"independent_DFS_nodes\":"<<total_nodes<<",\"wrong_H1\":"<<wrong1<<",\"wrong_H2\":"<<wrong2<<",\"retained_zero_square\":"<<zero<<",\"retained_positive_H3\":"<<h3<<",\"analytic_scope_gates\":{";bool comma=false;for(auto&[g,n]:gates){if(comma)cout<<',';comma=true;cout<<'"'<<g<<"\":"<<n;}cout<<"},\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<"}\n";
}
