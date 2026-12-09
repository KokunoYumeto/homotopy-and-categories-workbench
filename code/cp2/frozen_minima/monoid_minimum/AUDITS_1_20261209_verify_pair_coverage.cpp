#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
struct Ambient{
 int index,p,q,d,n,cap;vector<vector<int>>mul;vector<vector<vector<int>>>rows;unordered_set<string>expected;
 void read(istream&in){in>>index>>p>>q>>d>>n;cap=23-p*q-1;mul.assign(n,vector<int>(n));for(auto&r:mul)for(int&v:r)in>>v;rows.resize(n);for(auto&rs:rows){int k;in>>k;rs.assign(k,vector<int>(d));for(auto&r:rs)for(int&v:r)in>>v;}}
 int rank(const string&S){vector<vector<int>>basis(d,vector<int>(d));int rk=0;for(unsigned char a:S)for(auto row:rows[a])for(int col=0;col<d;col++)if(row[col]){
  if(basis[col][col]){int q=row[col];for(int j=col;j<d;j++)row[j]=(row[j]+3-q*basis[col][j]%3)%3;}
  else{int q=row[col];for(int j=col;j<d;j++)row[j]=row[j]*q%3;basis[col]=row;rk++;break;}
 }return rk;}
 bool closure(const string&S,int g,string&out){
  array<bool,160>present{};vector<int>v;for(unsigned char c:S){present[c]=true;v.push_back(c);}if(!present[g]){present[g]=true;v.push_back(g);}if((int)v.size()>cap)return false;
  // Deliberately different from the generation traversal: repeatedly scan all
  // products, with no lectic-order pruning, until the set is closed.
  bool changed=true;while(changed){changed=false;size_t end=v.size();for(size_t i=0;i<end;i++)for(size_t j=0;j<end;j++){
    int w=mul[v[i]][v[j]];if(w>=0&&!present[w]){if((int)v.size()==cap)return false;present[w]=true;v.push_back(w);changed=true;}
  }}
  sort(v.begin(),v.end());out.clear();for(int x:v)out.push_back(char(x));return true;
 }
 void verify(ostream&out){
  unordered_set<string>visited;vector<string>queue(1);visited.insert("");uint64_t accepted=0;array<uint64_t,24>sizes{};
  for(size_t at=0;at<queue.size();at++){
   string S=queue[at];sizes[p*q+1+S.size()]++;int rk=rank(S);assert(rk<d);
   bool eligible=rk==d-1;auto it=expected.find(S);if(eligible){assert(it!=expected.end());accepted++;expected.erase(it);}else assert(it==expected.end());
   if((int)S.size()==cap)continue;
   for(int g=0;g<n;g++)if(S.find(char(g))==string::npos){string T;if(closure(S,g,T)&&visited.insert(T).second)queue.push_back(move(T));}
  }
  assert(expected.empty());out<<"{\"ambient_index\":"<<index<<",\"breadth_first_closed_sets\":"<<queue.size()<<",\"H2_dimension_one\":"<<accepted<<",\"counts_by_size\":{";bool first=true;for(int i=0;i<24;i++)if(sizes[i]){if(!first)out<<",";first=false;out<<"\""<<i<<"\":"<<sizes[i];}out<<"}}\n";out.flush();cerr<<index<<" "<<queue.size()<<" "<<accepted<<"\n";
 }
};
int main(int argc,char**argv){assert(argc==4||argc==5);ifstream in(argv[1]),cases(argv[2]);ofstream out(argv[3]);int count;in>>count;vector<Ambient>A(count);for(auto&a:A)a.read(in);int len;cases>>len;bool drop=argc==5;
 for(int j=0;j<len;j++){int record,index,k;cases>>record>>index>>k;vector<int>v(k);for(int&x:v)cases>>x;sort(v.begin(),v.end());string key;for(int x:v)key.push_back(char(x));if(drop&&j==0)continue;assert(A[index].expected.insert(key).second);}
 for(auto&a:A)a.verify(out);
}
