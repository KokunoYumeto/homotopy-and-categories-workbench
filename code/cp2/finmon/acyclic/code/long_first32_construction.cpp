// Construction probe only. No exhaustive-category or lower-bound claim.
// Binary 03 and14 long composites determine four-bit signatures for Q.
// Every emitted candidate is a full literal category for separate checking.
#include "acyclic_cup_producer_v2.hpp"
#include <filesystem>
#include <fstream>
#include <random>
#include <set>
using namespace std;
namespace fs=std::filesystem;
using Pattern=array<int,8>;
Pattern first_names(Pattern a){array<int,3>rename{-1,-1,-1};int next=0;for(auto&v:a){if(rename[v]<0)rename[v]=next++;v=rename[v];}return a;}
vector<Pattern> patterns(){
 set<Pattern>out;
 for(int code=0;code<6561;code++){
  Pattern a;int z=code,edges=0;for(int&i:a){i=z%3;z/=3;}
  for(int b=0;b<4;b++){int x=min(a[b],a[4+b]),y=max(a[b],a[4+b]);if(x!=y)edges|=1<<(x==0?y-1:2);}
  if(edges!=7)continue;
  Pattern best;best.fill(9);array<int,4>perm{0,1,2,3};
  do{for(int flip=0;flip<2;flip++){Pattern q;for(int i=0;i<2;i++)for(int b=0;b<4;b++)q[i*4+b]=a[(i^flip)*4+perm[b]];best=min(best,first_names(q));}}while(next_permutation(perm.begin(),perm.end()));
  out.insert(best);
 }
 return vector<Pattern>(out.begin(),out.end());
}
vector<int> incidence_kernel(const Pattern&p){
 array<int,3>basis{},combo{};vector<int>out;
 for(int b=0;b<4;b++){int v=(1<<p[b])^(1<<p[4+b]),c=1<<b;
  while(v){int j=31-__builtin_clz(unsigned(v));if(!basis[j]){basis[j]=v;combo[j]=c;break;}v^=basis[j];c^=combo[j];}
  if(!v)out.push_back(c);
 }
 assert(out.size()==2);return out;
}
int rank4(const vector<int>&columns){array<int,4>basis{};int rank=0;for(int v:columns)while(v){int j=31-__builtin_clz(unsigned(v));if(!basis[j]){basis[j]=v;rank++;break;}v^=basis[j];}return rank;}
int main(int argc,char**argv){
 if(argc!=4)return 2;fs::path out=argv[1];uint64_t limit=stoull(argv[2]),seed=stoull(argv[3]);
 assert(!fs::exists(out));fs::create_directories(out);mt19937_64 rng(seed);auto shapes=patterns();
 vector<vector<int>>kernels;for(auto&p:shapes)kernels.push_back(incidence_kernel(p));
 vector<int>profile{2,3,2,1,4,4,2,4,3,2},src{0,1,2,3,4},dst=src;array<int,25>start{},size{};
 int at=0;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){start[i*5+j]=src.size();size[i*5+j]=profile[at++];for(int z=0;z<size[i*5+j];z++){src.push_back(i);dst.push_back(j);}}
 assert(src.size()==32);uint64_t signature4=0,top1=0,checked=0,h2one=0,zero=0,positive=0,duplicate=0;
 set<vector<int>>seen;auto begun=chrono::steady_clock::now();uint64_t trial=0;
 ofstream progress(out/"progress.jsonl"),small(out/"first_square_zero_examples.jsonl");
 for(;trial<limit;trial++){
  int pi=rng()%shapes.size(),ri=rng()%shapes.size();const auto&P=shapes[pi];const auto&Rshape=shapes[ri];
  array<int,8>R;for(int c=0;c<4;c++)for(int d=0;d<2;d++)R[c*2+d]=Rshape[d*4+c];
  int G=int(rng()&2047)<<1,H=int(rng()&2047)<<1;
  array<int,16>Q;array<int,16>rename;rename.fill(-1);array<int,4>signature{};int count=0;
  bool too_many=false;
  for(int b=0;b<4&&!too_many;b++)for(int c=0;c<4;c++){
   int sig=((G>>(c*3+P[b]))&1)|(((G>>(c*3+P[4+b]))&1)<<1)
          |(((H>>(b*3+R[c*2]))&1)<<2)|(((H>>(b*3+R[c*2+1]))&1)<<3);
   if(rename[sig]<0){if(count==4){too_many=true;break;}rename[sig]=count;signature[count++]=sig;}
   Q[b*4+c]=rename[sig];
  }
  if(too_many||count!=4)continue;signature4++;
  vector<int>columns;
  for(int x:kernels[pi])for(int y:kernels[ri]){int v=0;for(int b=0;b<4;b++)if(x>>b&1)for(int c=0;c<4;c++)if(y>>c&1)v^=1<<Q[b*4+c];columns.push_back(v);}
  if(rank4(columns)!=3)continue;top1++;
  vector<vector<int>>T(32,vector<int>(32,-1));vector<int>products;
  for(int a=0;a<32;a++)for(int b=0;b<32;b++)if(dst[a]==src[b]){
   int value=-1;
   if(a<5)value=b;else if(b<5)value=a;
   else{
    int i=src[a],j=dst[a],k=dst[b],x=a-start[i*5+j],y=b-start[j*5+k],local=0;
    if(i==0&&j==1&&k==2)local=P[x*4+y];
    else if(i==1&&j==2&&k==3)local=Q[x*4+y];
    else if(i==2&&j==3&&k==4)local=R[x*2+y];
    else if(i==0&&j==2&&k==3)local=(G>>(y*3+x))&1;
    else if(i==1&&j==2&&k==4)local=(H>>(x*3+y))&1;
    else if(i==0&&j==1&&k==3)local=(signature[y]>>x)&1;
    else if(i==1&&j==3&&k==4)local=(signature[x]>>(2+y))&1;
    else assert(i==0&&k==4);
    value=start[i*5+k]+local;products.push_back(value);
   }
   T[b][a]=value;
  }
  assert(products.size()==89);
  if(!seen.insert(products).second){duplicate++;continue;}
  auto result=cup_producer::verify_category(T,src,dst,5);checked++;
  if(result.h2!=1)continue;h2one++;
  assert(result.n4-result.r4==1&&result.h3==0);
  if(result.reason==2){zero++;if(zero<=100){small<<"{\"profile\":[2,3,2,1,4,4,2,4,3,2],\"products\":[";for(size_t j=0;j<products.size();j++){if(j)small<<',';small<<products[j];}small<<"]}\n";small.flush();}}
  else{
   assert(result.reason==4);positive++;fs::path path=out/("candidate_"+to_string(positive)+".json");ofstream f(path);
   f<<"{\"arrows\":32,\"table\":{\"profile\":[2,3,2,1,4,4,2,4,3,2],\"products\":[";
   for(size_t j=0;j<products.size();j++){if(j)f<<',';f<<products[j];}
   f<<"]},\"construction\":{\"P_shape\":"<<pi<<",\"R_shape\":"<<ri<<",\"G\":"<<G<<",\"H\":"<<H<<",\"trial\":"<<trial<<",\"seed\":"<<seed<<"},\"scope\":\"Mod2 candidate only; independent integral primitive-square and fundamental-group checks required.\"}\n";f.close();
   cout<<"{\"status\":\"MOD2_CANDIDATE_REQUIRES_INTEGRAL_CHECK\",\"path\":\""<<path.string()<<"\",\"trial\":"<<trial<<"}\n"<<flush;
   if(positive>=8)break;
  }
  if(checked%1000==0){progress<<"{\"trial\":"<<trial<<",\"checked\":"<<checked<<",\"H2_one\":"<<h2one<<",\"positive\":"<<positive<<"}\n";progress.flush();}
 }
 ofstream final(out/"summary.json");final<<"{\"status\":\"CONSTRUCTION_PROBE_FINISHED_NO_EXCLUSION_CLAIM\",\"trials\":"<<trial<<",\"shape_count\":"<<shapes.size()<<",\"four_signatures\":"<<signature4<<",\"top_H4_one\":"<<top1<<",\"literal_checked\":"<<checked<<",\"H2_one\":"<<h2one<<",\"square_zero\":"<<zero<<",\"mod2_candidates\":"<<positive<<",\"duplicates\":"<<duplicate<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begun).count()<<"}\n";final.close();
 cout<<"{\"status\":\"CONSTRUCTION_PROBE_FINISHED_NO_EXCLUSION_CLAIM\",\"mod2_candidates\":"<<positive<<",\"literal_checked\":"<<checked<<"}\n"<<flush;
}
