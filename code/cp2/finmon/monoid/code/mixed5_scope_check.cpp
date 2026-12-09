// Independent completeness and homology-filter checker for mixed order-five
// bisets. Enumerates endomorphisms from the proved core-orbit normal form,
// then assigns the four monoid maps in fixed lexicographic order. No propagation
// search, cup producer, or action-enumeration module is imported.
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
using namespace std;using F=array<int,7>;using A=array<int,4>;using M=array<array<int,5>,5>;using U=__uint128_t;
void check(bool b,const string&s){if(!b)throw runtime_error(s);}int code(const F&f){int x=0,p=1;for(int z:f){x+=p*z;p*=7;}return x;}F mul(const F&f,const F&g){F h;for(int x=0;x<7;++x)h[x]=f[g[x]];return h;}
struct Hash{size_t operator()(const A&a)const{size_t z=0;for(int x:a)z=(z*1000003)^x;return z;}};
struct Record{int stab,reason,h1,h2,h3,seen=0;};using Records=unordered_map<A,Record,Hash>;
struct Basis{array<U,128>v{};int rank=0;void add(U x){while(x){uint64_t hi=x>>64;int p=hi?127-__builtin_clzll(hi):63-__builtin_clzll(uint64_t(x));if(!v[p]){v[p]=x;++rank;return;}x^=v[p];}}};
array<int,2> betti12(const M&N,const array<F,4>&R,const array<F,4>&L){
 int T[17][17];fill(&T[0][0],&T[0][0]+289,-1);int src[17]={0,1,0,0,0,0,1,1,1,1,0,0,0,0,0,0,0},dst[17]={0,1,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1};
 for(int a=0;a<17;++a){T[a][src[a]]=a;T[dst[a]][a]=a;}
 for(int i=0;i<2;++i)for(int j=0;j<2;++j)for(int k=0;k<2;++k)for(int l=0;l<2;++l)T[2+2*i+j][2+2*k+l]=2+2*i+l;
 auto b=[](int x){return x?x+5:1;};for(int x=0;x<5;++x)for(int y=0;y<5;++y)T[b(x)][b(y)]=b(N[x][y]);
 for(int a=0;a<4;++a)for(int x=0;x<7;++x){T[10+x][2+a]=10+R[a][x];T[6+a][10+x]=10+L[a][x];}
 vector<pair<int,int>>pairs;int ix[17][17];fill(&ix[0][0],&ix[0][0]+289,-1);Basis d2;
 for(int a=2;a<17;++a)for(int b=2;b<17;++b)if(dst[a]==src[b]){ix[a][b]=pairs.size();pairs.emplace_back(a,b);U v=(U(1)<<(a-2))^(U(1)<<(b-2));if(T[b][a]>=2)v^=U(1)<<(T[b][a]-2);d2.add(v);}
 check(pairs.size()<128,"pair bound");int h1=14-d2.rank;if(h1)return{h1,-1};Basis d3;
 for(auto[a,b]:pairs)for(int c=2;c<17;++c)if(dst[b]==src[c]){U v=(U(1)<<ix[b][c])^(U(1)<<ix[a][b]);if(T[b][a]>=2)v^=U(1)<<ix[T[b][a]][c];if(T[c][b]>=2)v^=U(1)<<ix[a][T[c][b]];d3.add(v);}
 return{0,int(pairs.size())-d2.rank-d3.rank};
}
int main(int argc,char**argv){
 check(argc==4,"usage: mixed5_scope_check RIGHT_TSV MONOID_TSV ACTIONS.gz");auto started=chrono::steady_clock::now();
 vector<array<F,4>>rights;ifstream rf(argv[1]);string line;while(getline(rf,line)){istringstream ss(line);array<F,4>R;for(auto&f:R)for(int&x:f)check(bool(ss>>x)&&x>=0&&x<7,"right data");rights.push_back(R);}check(rights.size()==383,"right scope");
 vector<int>nofixed;for(int ri=0;ri<383;++ri){bool fixed=false;for(int x=0;x<7;++x)if(all_of(rights[ri].begin(),rights[ri].end(),[&](const F&f){return f[x]==x;}))fixed=true;if(!fixed)nofixed.push_back(ri);for(int i=0;i<2;++i)for(int j=0;j<2;++j)for(int k=0;k<2;++k)for(int l=0;l<2;++l)check(mul(rights[ri][2*k+l],rights[ri][2*i+j])==rights[ri][2*i+l],"right law");}
 check(nofixed==vector<int>({0,1,2,3,4,5,6,7,8,9,10,11,12}),"fixed-state prune partition");
 vector<M>monoids;vector<int>targets;map<array<int,3>,int>shapes;ifstream mf(argv[2]);getline(mf,line);
 while(getline(mf,line)){string w=line.substr(0,25);M T;for(int a=0;a<5;++a)for(int b=0;b<5;++b)T[a][b]=w[5*a+b]-'0';for(int a=0;a<5;++a){check(T[0][a]==a&&T[a][0]==a,"identity");for(int b=0;b<5;++b)for(int c=0;c<5;++c)check(T[T[a][b]][c]==T[a][T[b][c]],"associativity");}int K=31;for(int x=0;x<5;++x){int q=0;for(int a=0;a<5;++a)for(int b=0;b<5;++b)q|=1<<T[T[a][x]][b];K&=q;}set<int>rows,cols;for(int x=0;x<5;++x)if(K>>x&1){int a=0,b=0;for(int y=0;y<5;++y){a|=1<<T[x][y];b|=1<<T[y][x];}rows.insert(a);cols.insert(b);}array<int,3>shape={int(rows.size()),int(cols.size()),__builtin_popcount(unsigned(K))/int(rows.size()*cols.size())};++shapes[shape];if(shape[1]>1&&shape!=array<int,3>{2,2,1})targets.push_back(monoids.size());monoids.push_back(T);}
 check(monoids.size()==228&&targets.size()==42,"target partition");
 map<pair<int,int>,Records>records;gzFile gz=gzopen(argv[3],"rb");check(gz,"gzip open");char buf[4096];check(gzgets(gz,buf,sizeof(buf)),"header");check(string(buf)=="right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n","header text");uint64_t record_count=0;
 while(gzgets(gz,buf,sizeof(buf))){string l(buf);check(l.back()=='\n',"line ending");replace(l.begin(),l.end(),',','\t');istringstream ss(l);int ri,ni;A a;Record r;check(bool(ss>>ri>>ni>>a[0]>>a[1]>>a[2]>>a[3]>>r.stab>>r.reason>>r.h1>>r.h2>>r.h3),"record tokens");check(ri>=1&&ri<=12&&find(targets.begin(),targets.end(),ni)!=targets.end(),"record scope");check(records[{ri,ni}].emplace(a,r).second,"duplicate action orbit");++record_count;}check(gzeof(gz)&&gzclose(gz)==Z_OK,"gzip end");
 F identity;iota(identity.begin(),identity.end(),0);vector<F>perms;F p=identity;do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 uint64_t total_raw=0,total_orbits=0,total_nodes=0,wrong1=0,wrong2=0,zero=0,h3=0;vector<int>end_sizes,aut_sizes;
 for(int ri=1;ri<=12;++ri){auto&R=rights[ri];set<int>core;for(auto&f:R)core.insert(f.begin(),f.end());vector<array<int,2>>vertices;for(int x:core){array<int,2>a={R[0][x],R[1][x]};if(find(vertices.begin(),vertices.end(),a)==vertices.end())vertices.push_back(a);}int d=vertices.size();check(int(core.size())==2*d,"core doubles");array<int,7>vx;vx.fill(-1);for(int t=0;t<d;++t)for(int j=0;j<2;++j){check(vx[vertices[t][j]]==-1,"disjoint core");vx[vertices[t][j]]=t;}array<array<int,2>,7>type;for(int x=0;x<7;++x)type[x]={vx[R[0][x]],vx[R[2][x]]};vector<int>transient;for(int x=0;x<7;++x)if(!core.count(x))transient.push_back(x);
  vector<F>ends;F f;vector<int>sigma(d);function<void(int)>fill_tail=[&](int k){if(k==int(transient.size())){ends.push_back(f);return;}int x=transient[k];for(int y=0;y<7;++y)if(type[y]==array<int,2>{sigma[type[x][0]],sigma[type[x][1]]}){f[x]=y;fill_tail(k+1);}};function<void(int)>vertex_map=[&](int k){if(k==d){for(int t=0;t<d;++t)for(int j=0;j<2;++j)f[vertices[t][j]]=vertices[sigma[t]][j];fill_tail(0);return;}for(int t=0;t<d;++t){sigma[k]=t;vertex_map(k+1);}};vertex_map(0);
  sort(ends.begin(),ends.end(),[](const F&a,const F&b){return code(a)<code(b);});map<int,int>index;for(int a=0;a<int(ends.size());++a){check(index.emplace(code(ends[a]),a).second,"duplicate endomorphism");for(auto&g:R)check(mul(ends[a],g)==mul(g,ends[a]),"endomorphism law");}int E=ends.size(),one=index.at(code(identity));end_sizes.push_back(E);
  vector<vector<int>>C(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[a][b]=index.at(code(mul(ends[a],ends[b])));vector<vector<int>>conj;
  for(auto&p:perms){bool ok=true;for(auto&g:R)if(mul(p,g)!=mul(g,p)){ok=false;break;}if(!ok)continue;vector<int>q(E);for(int a=0;a<E;++a){F h;for(int x=0;x<7;++x)h[p[x]]=p[ends[a][x]];q[a]=index.at(code(h));}conj.push_back(move(q));}aut_sizes.push_back(conj.size());
  uint64_t row_raw=0,row_orbits=0;
  for(int ni:targets){auto&N=monoids[ni];auto&recs=records[{ri,ni}];array<int,5>v;v.fill(-1);v[0]=one;uint64_t raw=0,orbits=0,weight=0,nodes=0;
   function<void(int)>dfs=[&](int level){++nodes;if(level<5){for(int x=0;x<E;++x){v[level]=x;bool ok=true;for(int a=0;a<=level&&ok;++a)for(int b=0;b<=level;++b)if(N[a][b]<=level&&C[v[a]][v[b]]!=v[N[a][b]]){ok=false;break;}if(ok)dfs(level+1);}return;}
    ++raw;A q={v[1],v[2],v[3],v[4]};int stab=0;for(auto&c:conj){A z={c[v[1]],c[v[2]],c[v[3]],c[v[4]]};if(z<q)return;if(z==q)++stab;}A codes={code(ends[v[1]]),code(ends[v[2]]),code(ends[v[3]]),code(ends[v[4]])};auto it=recs.find(codes);check(it!=recs.end(),"complete orbit absent from producer stream");auto&rec=it->second;check(++rec.seen==1&&rec.stab==stab,"orbit uniqueness/stabilizer");check(conj.size()%stab==0,"orbit divisor");weight+=conj.size()/stab;++orbits;
    array<F,4>L={ends[v[1]],ends[v[2]],ends[v[3]],ends[v[4]]};auto b=betti12(N,R,L);check(b[0]==rec.h1&&b[1]==rec.h2,"independent degree1/2 Betti");if(rec.reason==0){check(b[0]>0,"reason0");++wrong1;}else if(rec.reason==1){check(b[0]==0&&b[1]!=1,"reason1");++wrong2;}else{check(b[0]==0&&b[1]==1,"retained homology");if(rec.reason==2)++zero;else{check(rec.reason==3&&rec.h3>0,"remaining reason must positive H3");++h3;}}
   };dfs(1);check(raw==weight&&orbits==recs.size(),"complete counts/orbit weights");for(auto&kv:recs)check(kv.second.seen==1,"extra producer orbit");row_raw+=raw;row_orbits+=orbits;total_nodes+=nodes;
  }total_raw+=row_raw;total_orbits+=row_orbits;cerr<<"checked right "<<ri<<" endomorphisms "<<E<<" raw "<<row_raw<<" orbits "<<row_orbits<<'\n';
 }
 check(total_orbits==record_count,"all records checked");double seconds=chrono::duration<double>(chrono::steady_clock::now()-started).count();cout<<"{\"status\":\"PASS\",\"enumeration\":\"independent normal-form endomorphisms and fixed-order assignment\",\"right_normal_forms\":383,\"no_fixed_state_right_forms\":13,\"exceptional_analytic_right_forms\":1,\"enumerated_right_forms\":12,\"ordinary_target_monoids\":228,\"residual_target_monoids\":42,\"scopes\":504,\"raw_actions\":"<<total_raw<<",\"state_orbits\":"<<total_orbits<<",\"independent_DFS_nodes\":"<<total_nodes<<",\"wrong_H1\":"<<wrong1<<",\"wrong_H2\":"<<wrong2<<",\"retained_zero_square\":"<<zero<<",\"retained_positive_H3\":"<<h3<<",\"seconds\":"<<seconds<<"}\n";
}
