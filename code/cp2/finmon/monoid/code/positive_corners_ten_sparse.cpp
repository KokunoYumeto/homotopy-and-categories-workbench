// Fresh positive-H2-only Rees-coordinate census through order ten.
// Propagate only triples of nonidentity outside labels: every equation
// involving the band follows from the exact actor-composition domains.
// Full-triple propagation remains available in positive_corners_ten_fast.cpp.
// Exact 100-bit outside-product orbit cache avoids repeated canonicalization.
// The uncached independently runnable producer remains positive_corners_ten.cpp.
// Exact actor-tensor ranks prune whole zero-H2 actor families before products.
// Ordinary canonicalization still tries EVERY row, column and outside permutation.
// Fresh finite monoid source cover from explicitly normalized minimal ideals.
// This program does not import the FINMON producer or use its table lists.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <unordered_set>
using namespace std;
using Mask=uint16_t;
struct Actor{vector<int>row,col;};
int n,r,c,q;uint64_t actor_multisets=0,positive_actor_multisets=0,closed_multisets=0,nodes=0,leaves=0;int family_b2=0;vector<Actor>all,actors;map<string,int>catalog;
vector<vector<int>> permutations(int z){vector<vector<int>>v;vector<int>p(z);iota(p.begin(),p.end(),0);do{v.push_back(p);}while(next_permutation(p.begin(),p.end()));return v;}
vector<vector<int>>rp,cp,op;
using Wide=unsigned __int128;
struct WideHash{size_t operator()(Wide x)const{return size_t(uint64_t(x)^((uint64_t(x>>64)+0x9e3779b97f4a7c15ULL)*0xbf58476d1ce4e5b9ULL));}};
unordered_set<Wide,WideHash>family_seen;
vector<vector<int>>family_perms;
uint64_t canonicalizations=0,cache_hits=0;
Wide outside_word(const vector<int>&t){Wide z=0;for(int a=1+r*c;a<n;++a)for(int b=1+r*c;b<n;++b)z=(z<<4)|unsigned(t[a*n+b]);return z;}
void prepare_family_perms(){
 family_seen.clear();family_perms.clear();
 for(const auto&rr:rp)for(const auto&cc:cp)for(const auto&oo:op){
  vector<int>p(n);p[0]=0;for(int i=0;i<r;++i)for(int j=0;j<c;++j)p[1+i*c+j]=1+rr[i]*c+cc[j];
  for(int a=0;a<q-1;++a)p[1+r*c+a]=1+r*c+oo[a];
  bool good=true;for(int a=1+r*c;a<n&&good;++a){
   for(int i=0;i<r;++i)if(actors[p[a]].row[rr[i]]!=rr[actors[a].row[i]])good=false;
   for(int j=0;j<c;++j)if(actors[p[a]].col[cc[j]]!=cc[actors[a].col[j]])good=false;
  }
  if(good)family_perms.push_back(move(p));
 }
 if(family_perms.empty())throw runtime_error("missing identity family permutation");
}
bool new_family_orbit(const vector<int>&t){
 Wide z=outside_word(t);if(family_seen.count(z)){++cache_hits;return false;}
 vector<int>u(n*n);
 for(const auto&p:family_perms){
  for(int a=1+r*c;a<n;++a)for(int b=1+r*c;b<n;++b)u[p[a]*n+p[b]]=p[t[a*n+b]];
  family_seen.insert(outside_word(u));
 }
 ++canonicalizations;return true;
}

string canonical(const vector<int>&t){string best(n*n,char(127));for(auto&a:rp)for(auto&b:cp)for(auto&o:op){vector<int>p(n);p[0]=0;for(int i=0;i<r;++i)for(int j=0;j<c;++j)p[1+i*c+j]=1+a[i]*c+b[j];for(int z=0;z<q-1;++z)p[1+r*c+z]=1+r*c+o[z];string s(n*n,' ');for(int i=0;i<n;++i)for(int j=0;j<n;++j)s[p[i]*n+p[j]]='0'+p[t[i*n+j]];best=min(best,s);}return best;}
bool one(Mask x){return x&&!(x&(x-1));}int value(Mask x){return __builtin_ctz((unsigned)x);}
bool propagate(vector<Mask>&d){bool changed=true;while(changed){changed=false;for(int a=1+r*c;a<n;++a)for(int b=1+r*c;b<n;++b){Mask ab=d[a*n+b];if(!ab)return false;if(!one(ab))continue;int x=value(ab);for(int z=1+r*c;z<n;++z){Mask bz=d[b*n+z];if(!bz)return false;if(!one(bz))continue;int y=value(bz),u=x*n+z,v=a*n+y;Mask meet=d[u]&d[v];if(!meet)return false;if(d[u]!=meet){d[u]=meet;changed=true;}if(d[v]!=meet){d[v]=meet;changed=true;}}}}return true;}
void search(vector<Mask>d){++nodes;if(!propagate(d))return;int at=-1;for(int i=0;i<n*n;++i)if(!one(d[i])){at=i;break;}if(at<0){++leaves;vector<int>t(n*n);for(int i=0;i<n*n;++i)t[i]=value(d[i]);if(!new_family_orbit(t))return;string key=canonical(t);auto old=catalog.emplace(key,family_b2);if(!old.second&&old.first->second!=family_b2)throw runtime_error("canonical homology mismatch");return;}Mask choices=d[at];for(int x=0;x<n;++x)if(choices&(Mask(1)<<x)){auto e=d;e[at]=Mask(1)<<x;search(move(e));}}
Actor product(const Actor&a,const Actor&b){Actor z;for(int x:b.row)z.row.push_back(a.row[x]);for(int x:a.col)z.col.push_back(b.col[x]);return z;}
bool equal(const Actor&a,const Actor&b){return a.row==b.row&&a.col==b.col;}
int positive_tensor_dimension(){
 const int d=(r-1)*(c-1);if(d>4)throw runtime_error("tensor dimension scope");
 vector<vector<long long>> basis;
 for(const Actor&a:actors)for(int i=1;i<r;++i)for(int j=1;j<c;++j){
  vector<long long>v(d);
  if(a.col[j])++v[(i-1)*(c-1)+a.col[j]-1];
  if(a.col[0])--v[(i-1)*(c-1)+a.col[0]-1];
  if(a.row[i])--v[(a.row[i]-1)*(c-1)+j-1];
  if(a.row[0])++v[(a.row[0]-1)*(c-1)+j-1];
  for(const auto&b:basis){int p=0;while(p<d&&!b[p])++p;
   if(v[p]){auto x=v[p],y=b[p];for(int k=0;k<d;++k)v[k]=y*v[k]-x*b[k];long long g=0;for(auto z:v)g=gcd(g,abs(z));if(g)for(auto&z:v)z/=g;}}
  int p=0;while(p<d&&!v[p])++p;if(p<d){if(v[p]<0)for(auto&z:v)z=-z;basis.push_back(v);
   sort(basis.begin(),basis.end(),[&](const auto&a,const auto&b){int x=0,y=0;while(x<d&&!a[x])++x;while(y<d&&!b[y])++y;return x<y;});
   if(int(basis.size())==d)return 0;}
 }
 return d-int(basis.size());
}
void family(const vector<int>&choice){++actor_multisets;actors.clear();Actor id;id.row.resize(r);id.col.resize(c);iota(id.row.begin(),id.row.end(),0);iota(id.col.begin(),id.col.end(),0);actors.push_back(id);for(int i=0;i<r;++i)for(int j=0;j<c;++j)actors.push_back({vector<int>(r,i),vector<int>(c,j)});for(int x:choice)actors.push_back(all[x]);family_b2=positive_tensor_dimension();if(!family_b2)return;++positive_actor_multisets;vector<Mask>d(n*n);for(int a=0;a<n;++a)for(int b=0;b<n;++b){if(a==0)d[b]=Mask(1)<<b;else if(b==0)d[a*n]=Mask(1)<<a;else if(a<=r*c&&b<=r*c){int i=(a-1)/c,j=(b-1)%c;d[a*n+b]=Mask(1)<<(1+i*c+j);}else if(a<=r*c){int i=(a-1)/c,j=(a-1)%c;d[a*n+b]=Mask(1)<<(1+i*c+actors[b].col[j]);}else if(b<=r*c){int i=(b-1)/c,j=(b-1)%c;d[a*n+b]=Mask(1)<<(1+actors[a].row[i]*c+j);}else{Actor z=product(actors[a],actors[b]);for(int v=0;v<n;++v)if(equal(z,actors[v]))d[a*n+b]|=Mask(1)<<v;if(!d[a*n+b])return;}}++closed_multisets;prepare_family_perms();search(move(d));if(closed_multisets%25==0)cerr<<"actor_multisets "<<actor_multisets<<" positive_families "<<positive_actor_multisets<<" closed_families "<<closed_multisets<<" leaves "<<leaves<<" classes "<<catalog.size()<<"\n";}
void choose(vector<int>&v,int lower){if((int)v.size()==q-1){family(v);return;}for(int x=lower;x<(int)all.size();++x){v.push_back(x);choose(v,x);v.pop_back();}}
void transforms(int size,vector<int>&v,vector<vector<int>>&out){if((int)v.size()==size){out.push_back(v);return;}for(int i=0;i<size;++i){v.push_back(i);transforms(size,v,out);v.pop_back();}}
int main(int argc,char**argv){
 if(argc!=5){cerr<<"usage: positive_corners_ten ROWS COLS ORDER OUTPUT_PREFIX\n";return 2;}
 r=stoi(argv[1]);c=stoi(argv[2]);n=stoi(argv[3]);q=n-r*c;
 if(r<2||c<2||q<1||n>10)throw runtime_error("scope");
 auto start=chrono::steady_clock::now();vector<vector<int>>rr,cc;vector<int>v;
 transforms(r,v,rr);transforms(c,v,cc);for(auto&a:rr)for(auto&b:cc)all.push_back({a,b});
 rp=permutations(r);cp=permutations(c);op=permutations(q-1);choose(v,0);
 string prefix=argv[4];ofstream positive(prefix+".positive.tsv");
 for(auto&[key,b2]:catalog)positive<<n<<'\t'<<r<<'\t'<<c<<'\t'<<b2<<'\t'<<key<<'\n';
 if(!positive)throw runtime_error("output write");positive.close();
 double seconds=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<"{\"status\":\"COMPLETE_POSITIVE_SOURCE_PRODUCER\",\"order\":"<<n<<",\"rows\":"<<r<<",\"columns\":"<<c<<",\"actors\":"<<all.size()<<",\"all_actor_multisets\":"<<actor_multisets<<",\"exact_positive_actor_multisets\":"<<positive_actor_multisets<<",\"positive_closed_multisets\":"<<closed_multisets<<",\"nodes\":"<<nodes<<",\"labelled_positive_leaves\":"<<leaves<<",\"ordinary_positive_classes\":"<<catalog.size()<<",\"canonicalizations\":"<<canonicalizations<<",\"exact_cache_hits\":"<<cache_hits<<",\"seconds\":"<<seconds<<"}\n";
}
