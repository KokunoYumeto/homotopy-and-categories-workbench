// FINMON_CP2, independent five-object acyclic-category search, 2026-11-25.
// Multiplication comp[a][b] means a followed by b; identities are 0,...,4.
// No isomorphism, opposition, or cache pruning is used.
// Every unassigned typed composition is branched over its complete hom-set.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Mask=__uint128_t;
int n; vector<pair<int,int>> hp;
vector<int> src,dst; vector<vector<int>> hom,domains;
vector<array<int,3>> assoc;
vector<vector<vector<int>>> simplex;
vector<vector<int>> index2;
vector<int> variables;
unsigned long long profiles=0, nodes=0, tables=0, h1pass=0,h2pass=0,retained=0;
ofstream cert,profilelog;
int bit(Mask v){return (v>>64)?127-__builtin_clzll((uint64_t)(v>>64)):63-__builtin_clzll((uint64_t)v);}
int rank2(const vector<Mask>&vs){array<Mask,128>p{};int rank=0;for(Mask v:vs)while(v){int b=bit(v);if(p[b])v^=p[b];else{p[b]=v;rank++;break;}}return rank;}
int sxindex(const vector<vector<int>>&list,const vector<int>&w){auto it=lower_bound(list.begin(),list.end(),w);if(it==list.end()||*it!=w)throw runtime_error("missing face");return int(it-list.begin());}
vector<Mask> boundary(const vector<int>& comp,int degree){
 const auto&low=simplex[degree-1]; vector<Mask>res;
 for(const auto& s:simplex[degree]){
  Mask row=0;
  for(int face=0;face<=degree;face++){
   vector<int>w;
   if(face==0)w.assign(s.begin()+1,s.end());
   else if(face==degree)w.assign(s.begin(),s.end()-1);
   else {w=s;w[face-1]=comp[s[face-1]*n+s[face]];w.erase(w.begin()+face);}
   int j=sxindex(low,w);row^=Mask(1)<<j;
  }
  res.push_back(row);
 }
 return res;
}
void assess(const vector<int>&comp,const vector<int>&h){
 tables++;
 // Every profile has connected total-chain support, so rank(d1)=4.
 int r2=rank2(boundary(comp,2));
 if(int(simplex[1].size())-4-r2!=0)return;h1pass++;
 int r3=rank2(boundary(comp,3));
 if(int(simplex[2].size())-r2-r3!=1)return;h2pass++;
 int r4=rank2(boundary(comp,4));
 if(int(simplex[3].size())-r3-r4!=0||int(simplex[4].size())-r4!=1)return;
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
void dfs(vector<int>comp,const vector<int>&h){
 nodes++;if(!close_associativity(comp))return;
 int v=-1;for(int at:variables)if(comp[at]<0&&(v<0||domains[at].size()<domains[v].size()))v=at;
 if(v<0){assess(comp,h);return;}
 for(int val:domains[v]){auto next=comp;next[v]=val;dfs(move(next),h);}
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
 for(int i=1;i<5;i++)if(f[i]>128)throw runtime_error("128-bit capacity exceeded; no truncation performed");
 profiles++;
 auto before=array<unsigned long long,5>{nodes,tables,h1pass,h2pass,retained};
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
 dfs(comp,h);
 profilelog<<"{\"profile\":[";for(int i=0;i<10;i++){if(i)profilelog<<',';profilelog<<h[i];}
 profilelog<<"],\"f_vector\":[";for(int i=0;i<5;i++){if(i)profilelog<<',';profilelog<<f[i];}
 profilelog<<"],\"nodes\":"<<nodes-before[0]<<",\"tables\":"<<tables-before[1]<<",\"h1pass\":"<<h1pass-before[2]<<",\"h2pass\":"<<h2pass-before[3]<<",\"retained\":"<<retained-before[4]<<"}\n";profilelog.flush();cert.flush();
}
void compositions(int at,int rem,vector<int>&h){
 int lower=(hp[at].second==hp[at].first+1)?2:1;
 if(at==9){if(rem>=lower){h[at]=rem;run_profile(h);}return;}
 int tail=0;for(int j=at+1;j<10;j++)tail+=(hp[j].second==hp[j].first+1)?2:1;
 for(int v=lower;v<=rem-tail;v++){h[at]=v;compositions(at+1,rem-v,h);}
}
int main(int argc,char**argv){if(argc!=3)return 2;n=stoi(argv[1]);if(n<19||n>40)return 2;
 auto start=chrono::steady_clock::now();string stem=argv[2];cert.open(stem+".tables.jsonl");profilelog.open(stem+".profiles.jsonl");
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)hp.push_back({i,j});vector<int>h(10);compositions(0,n-5,h);
 double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<"{\"status\":\"COMPLETE\",\"arrows\":"<<n<<",\"profiles\":"<<profiles<<",\"nodes\":"<<nodes<<",\"labelled_associative_tables\":"<<tables<<",\"h1pass\":"<<h1pass<<",\"h2pass\":"<<h2pass<<",\"retained\":"<<retained<<",\"seconds\":"<<sec<<"}\n";
}
