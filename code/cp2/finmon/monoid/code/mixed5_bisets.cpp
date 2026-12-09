// Fresh exhaustive five-element target actions commuting with a fixed P5 act.
// No FINMON action enumerator is imported. The scalar cup producer is separately
// checked by the root literal-category checker; completeness is a separate DFS.
#include "../../code/linear17_cup_producer.hpp"
#include <zlib.h>
#include <map>
#include <set>
#include <sstream>
#include <functional>
using namespace std;
using Func=array<unsigned char,7>; using Quad=array<int,4>; using Mon=array<array<int,5>,5>;
void need(bool b,const string&s){if(!b)throw runtime_error(s);}
struct Target{int index,r,s,g;Mon T;};
int encode(const Func&f){int v=0,p=1;for(int x:f){v+=p*x;p*=7;}return v;}
Func compose(const Func&f,const Func&g){Func h;for(int x=0;x<7;++x)h[x]=f[g[x]];return h;}
void gzline(gzFile f,const string&s){need(gzwrite(f,s.data(),s.size())==int(s.size()),"gzip write");}
int main(int argc,char**argv){
 need(argc==6,"usage: mixed5_bisets RIGHT_TSV MONOID5_TSV PREFIX FIRST_RIGHT LAST_RIGHT");
 string prefix=argv[3];int first=stoi(argv[4]),last=stoi(argv[5]);
 vector<array<Func,4>>rights;ifstream in(argv[1]);need(bool(in),"right input");string line;
 while(getline(in,line)){istringstream ss(line);array<Func,4>R;for(auto&f:R)for(auto&x:f){int z;need(bool(ss>>z)&&z>=0&&z<7,"right token");x=z;}rights.push_back(R);}
 vector<Target>targets;ifstream mt(argv[2]);need(bool(mt),"monoid input");getline(mt,line);int mi=0;map<array<int,3>,int>shapes;
 while(getline(mt,line)){string w=line.substr(0,line.find('\t'));need(w.size()==25,"monoid length");Mon M;for(int i=0;i<5;++i)for(int j=0;j<5;++j)M[i][j]=w[5*i+j]-'0';
  for(int a=0;a<5;++a){need(M[0][a]==a&&M[a][0]==a,"monoid identity");for(int b=0;b<5;++b)for(int c=0;c<5;++c)need(M[M[a][b]][c]==M[a][M[b][c]],"monoid assoc");}
  int K=31;for(int x=0;x<5;++x){int I=0;for(int a=0;a<5;++a)for(int b=0;b<5;++b)I|=1<<M[M[a][x]][b];K&=I;}set<int>rr,ss;
  for(int x=0;x<5;++x)if((K>>x)&1){int R=0,S=0;for(int a=0;a<5;++a){R|=1<<M[x][a];S|=1<<M[a][x];}rr.insert(R);ss.insert(S);}
  int r=rr.size(),s=ss.size(),g=__builtin_popcount(unsigned(K))/(r*s);++shapes[{r,s,g}];
  if(s>1&&array<int,3>{r,s,g}!=array<int,3>{2,2,1})targets.push_back({mi,r,s,g,M});++mi;
 }
 need(mi==228&&targets.size()==42,"target scope counts");
 vector<Func>perms;Func p; iota(p.begin(),p.end(),0);do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 vector<Func>all(823543);for(int code=0;code<823543;++code){int z=code;for(int x=0;x<7;++x){all[code][x]=z%7;z/=7;}}
 gzFile cert=gzopen((prefix+".certificates.tsv.gz").c_str(),"wb3");need(cert,"cert gzip");gzline(cert,"source\ttarget\tcomposition\treason\talpha\tprimitive\n");
 gzFile acts=gzopen((prefix+".actions.tsv.gz").c_str(),"wb3");need(acts,"actions gzip");gzline(acts,"right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n");
 ofstream scope(prefix+".scope.jsonl"),potential(prefix+".potentials.tsv");need(bool(scope)&&bool(potential),"outputs");
 uint64_t total_raw=0,total_orbits=0,total_kept=0,total_zero=0,total_h3=0,total_potential=0,total_nodes=0;
 auto start=chrono::steady_clock::now();
 vector<int>src(17),dst(17);src[0]=dst[0]=0;src[1]=dst[1]=1;for(int a=2;a<6;++a)src[a]=dst[a]=0;for(int a=6;a<10;++a)src[a]=dst[a]=1;for(int a=10;a<17;++a){src[a]=0;dst[a]=1;}
 for(int ri=first;ri<=last;++ri){need(ri>=0&&ri<int(rights.size()),"right range");const auto&R=rights[ri];
  for(int i=0;i<2;++i)for(int j=0;j<2;++j)for(int k=0;k<2;++k)for(int l=0;l<2;++l)need(compose(R[2*k+l],R[2*i+j])==R[2*i+l],"P5 right law");
  for(int x=0;x<7;++x)need(!all_of(R.begin(),R.end(),[&](const Func&f){return f[x]==x;}),"fixed-state scope");
  vector<Func>ends;vector<int>codes,index(823543,-1);for(int code=0;code<823543;++code){const auto&f=all[code];bool ok=true;for(const auto&g:R)if(compose(f,g)!=compose(g,f)){ok=false;break;}if(ok){index[code]=ends.size();ends.push_back(f);codes.push_back(code);}}
  int E=ends.size();need(E<1000,"large centralizer deliberately delegated to analytic proof");
  vector<vector<int>>C(E,vector<int>(E));for(int a=0;a<E;++a)for(int b=0;b<E;++b){C[a][b]=index[encode(compose(ends[a],ends[b]))];need(C[a][b]>=0,"centralizer closed");}
  Func id; iota(id.begin(),id.end(),0);int one=index[encode(id)];vector<Func>autos;
  for(const auto&p:perms){bool ok=true;for(const auto&f:R)if(compose(p,f)!=compose(f,p)){ok=false;break;}if(ok)autos.push_back(p);}
  vector<vector<int>>conj;for(const auto&p:autos){vector<int>q(E);for(int a=0;a<E;++a){Func h;for(int x=0;x<7;++x)h[p[x]]=p[ends[a][x]];q[a]=index[encode(h)];need(q[a]>=0,"conjugation");}conj.push_back(move(q));}
  cerr<<"right "<<ri<<" centralizer "<<E<<" automorphisms "<<autos.size()<<'\n';
  for(const auto&target:targets){const Mon&M=target.T;uint64_t raw=0,orbits=0,weights=0,kept=0,zs=0,h3s=0,ss=0,nodes=0,wrong1=0,wrong2=0;
   array<int,5>image;image.fill(-1);image[0]=one;
   auto propagate=[&](array<int,5>&v){bool changed=true;while(changed){changed=false;for(int a=0;a<5;++a)if(v[a]>=0)for(int b=0;b<5;++b)if(v[b]>=0){int c=M[a][b],value=C[v[a]][v[b]];if(v[c]<0){v[c]=value;changed=true;}else if(v[c]!=value)return false;}}return true;};
   function<void(array<int,5>)> dfs=[&](array<int,5>v){++nodes;if(!propagate(v))return;int variable=-1,best=-1;for(int a=1;a<5;++a)if(v[a]<0){int mask=0;for(int x=0;x<5;++x)if(v[x]>=0||x==a)mask|=1<<x;bool ch=true;while(ch){ch=false;for(int x=0;x<5;++x)if(mask>>x&1)for(int y=0;y<5;++y)if(mask>>y&1){int z=M[x][y];if(!(mask>>z&1)){mask|=1<<z;ch=true;}}}int score=__builtin_popcount(unsigned(mask));if(score>best){best=score;variable=a;}}
    if(variable>=0){for(int f=0;f<E;++f){auto w=v;w[variable]=f;dfs(w);}return;}
    ++raw;Quad q={v[1],v[2],v[3],v[4]};uint64_t stab=0;for(const auto&c:conj){Quad z={c[v[1]],c[v[2]],c[v[3]],c[v[4]]};if(z<q)return;if(z==q)++stab;}need(stab&&autos.size()%stab==0,"stabilizer");weights+=autos.size()/stab;++orbits;
    vector<vector<int>>T(17,vector<int>(17,-1));for(int a=0;a<17;++a){T[a][src[a]]=a;T[dst[a]][a]=a;}
    for(int i=0;i<2;++i)for(int j=0;j<2;++j)for(int k=0;k<2;++k)for(int l=0;l<2;++l)T[2+2*i+j][2+2*k+l]=2+2*i+l;
    auto target_arrow=[](int x){return x?5+x:1;};for(int a=0;a<5;++a)for(int b=0;b<5;++b)T[target_arrow(a)][target_arrow(b)]=target_arrow(M[a][b]);
    for(int x=0;x<7;++x)for(int j=0;j<4;++j){T[10+x][2+j]=10+R[j][x];T[6+j][10+x]=10+ends[v[j+1]][x];}
    auto result=cup_producer::verify_category(T,src,dst,2);string arecord=to_string(ri)+'\t'+to_string(target.index)+'\t';for(int a=1;a<5;++a){if(a>1)arecord+=',';arecord+=to_string(codes[v[a]]);}arecord+='\t'+to_string(stab)+'\t'+to_string(result.reason)+'\t'+to_string(result.h1)+'\t'+to_string(result.h2)+'\t'+to_string(result.h3)+'\n';gzline(acts,arecord);
    if(result.reason<2){if(result.h1)++wrong1;else ++wrong2;return;}
    string s,t,table;for(int x:src)s+=char('0'+x);for(int x:dst)t+=char('0'+x);for(auto&row:T)for(int x:row)table+=x<0?'.':char('0'+x);string record=s+'\t'+t+'\t'+table+'\t'+to_string(result.reason)+'\t'+cup_producer::hexword(result.u,result.n2)+'\t'+(result.reason==2?cup_producer::hexword(result.primitive,result.n3):"-")+'\n';gzline(cert,record);++kept;
    if(result.reason==2)++zs;else if(result.reason==3)++h3s;else{++ss;potential<<record;potential.flush();}
   };dfs(image);need(raw==weights,"orbit weight equality");
   scope<<"{\"right_index\":"<<ri<<",\"monoid_index\":"<<target.index<<",\"minimal_shape\":["<<target.r<<','<<target.s<<','<<target.g<<"],\"centralizer_size\":"<<E<<",\"right_automorphisms\":"<<autos.size()<<",\"DFS_nodes\":"<<nodes<<",\"raw_actions\":"<<raw<<",\"state_orbits\":"<<orbits<<",\"orbit_weight_sum\":"<<weights<<",\"retained\":"<<kept<<",\"square_zero\":"<<zs<<",\"positive_H3\":"<<h3s<<",\"unexcluded\":"<<ss<<",\"wrong_H1\":"<<wrong1<<",\"wrong_H2\":"<<wrong2<<"}\n";scope.flush();need(bool(scope)&&bool(potential),"scope written");
   total_raw+=raw;total_orbits+=orbits;total_kept+=kept;total_zero+=zs;total_h3+=h3s;total_potential+=ss;total_nodes+=nodes;
  }
  cerr<<"completed "<<ri<<" raw "<<total_raw<<" orbits "<<total_orbits<<" retained "<<total_kept<<" potential "<<total_potential<<'\n';
 }
 need(gzclose(cert)==Z_OK&&gzclose(acts)==Z_OK,"gzclose");double secs=chrono::duration<double>(chrono::steady_clock::now()-start).count();cout<<"{\"status\":\"COMPLETE\",\"first_right\":"<<first<<",\"last_right\":"<<last<<",\"target_monoids\":"<<targets.size()<<",\"raw_actions\":"<<total_raw<<",\"state_orbits\":"<<total_orbits<<",\"retained\":"<<total_kept<<",\"square_zero\":"<<total_zero<<",\"positive_H3\":"<<total_h3<<",\"unexcluded\":"<<total_potential<<",\"DFS_nodes\":"<<total_nodes<<",\"seconds\":"<<secs<<"}\n";
}
