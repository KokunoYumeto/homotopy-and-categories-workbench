// Independent exact comparison of two literal certificate streams modulo
// permutations inside cross hom-sets. No producer/checker headers imported.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <zlib.h>
using namespace std;
struct Data{set<string>keys;uint64_t records=0;string source,target;};
bool line(gzFile f,string&out){out.clear();char buf[4096];while(gzgets(f,buf,sizeof(buf))){out+=buf;if(!out.empty()&&out.back()=='\n'){out.pop_back();return true;}}return !out.empty();}
Data read(const string&path){
 gzFile f=gzopen(path.c_str(),"rb");if(!f)throw runtime_error("open "+path);string row;
 if(!line(f,row)||row!="source\ttarget\tcomposition\treason\talpha\tprimitive")throw runtime_error("header");
 Data data;constexpr int n=17,k=4;
 while(line(f,row)){
  size_t x=row.find('\t'),y=row.find('\t',x+1),z=row.find('\t',y+1);
  if(x!=n||y!=2*n+1||z-y-1!=n*n)throw runtime_error("literal lengths");
  string source=row.substr(0,n),target=row.substr(x+1,n),raw=row.substr(y+1,n*n);
  if(data.records==0){data.source=source;data.target=target;}
  if(source!=data.source||target!=data.target)throw runtime_error("mixed profiles");
  array<int,n*n>T;for(int i=0;i<n*n;i++)T[i]=raw[i]=='.'?-1:raw[i]-'0';
  map<pair<char,char>,vector<int>>groups;
  for(int a=k;a<n;a++)if(source[a]!=target[a])groups[{source[a],target[a]}].push_back(a);
  vector<vector<int>>blocks;for(const auto&it:groups)blocks.push_back(it.second);
  vector<pair<int,int>>cells;
  for(int a=k;a<n;a++)for(int b=k;b<n;b++)if(source[a]==target[b]){if(T[a*n+b]<0)throw runtime_error("missing typed cell");cells.push_back({a,b});}
  array<int,n>order,inv;iota(order.begin(),order.end(),0);string least;bool first=true;
  auto rec=[&](auto&&self,size_t at)->void{
   if(at<blocks.size()){
    const auto&positions=blocks[at];vector<int>images=positions;
    do{for(size_t j=0;j<positions.size();j++)order[positions[j]]=images[j];self(self,at+1);}while(next_permutation(images.begin(),images.end()));
    return;
   }
   for(int a=0;a<n;a++)inv[order[a]]=a;
   string key;key.reserve(cells.size());
   for(auto[a,b]:cells){int v=T[order[a]*n+order[b]];if(v<0||v>=n)throw runtime_error("permuted typing");key.push_back(char(inv[v]));}
   if(first||key<least){least=move(key);first=false;}
  };rec(rec,0);data.keys.insert(least);data.records++;
 }
 int err=0;const char*msg=gzerror(f,&err);if(err!=Z_OK&&err!=Z_STREAM_END)throw runtime_error(msg);if(gzclose(f)!=Z_OK)throw runtime_error("gzip close");return data;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;
 Data a=read(argv[1]),b=read(argv[2]);if(a.source!=b.source||a.target!=b.target)throw runtime_error("different profiles");
 uint64_t missing=0,extra=0;for(const auto&x:a.keys)missing+=!b.keys.count(x);for(const auto&x:b.keys)extra+=!a.keys.count(x);
 cout<<"{\"status\":\""<<(missing||extra?"FAIL":"PASS")<<"\",\"first_literal_records\":"<<a.records<<",\"second_literal_records\":"<<b.records
 <<",\"first_exact_cross_hom_orbits\":"<<a.keys.size()<<",\"second_exact_cross_hom_orbits\":"<<b.keys.size()<<",\"missing_orbits\":"<<missing<<",\"extra_orbits\":"<<extra<<"}\n";
 return missing||extra?1:0;
}
