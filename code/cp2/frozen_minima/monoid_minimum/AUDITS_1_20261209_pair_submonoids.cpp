#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
static constexpr int MAXN=160, MAXD=16;
struct Basis { int rank=0; array<array<int,MAXD>,MAXD> b{}; };
struct Census {
 int index,p,q,d,n,cap; vector<vector<int>> mul; vector<vector<array<int,MAXD>>> rel;
 uint64_t visited=0, attempted=0, oversized=0, noncanonical=0, accepted=0;
 array<uint64_t,24> sizes{}, eligible{}; ostream& out;
 Census(ostream& output):out(output){}
 void addrow(Basis& B,array<int,MAXD> row) {
  for(int i=0;i<d;i++) if(row[i]) {
   if(B.b[i][i]) {int f=row[i]; for(int j=i;j<d;j++) row[j]=(row[j]+3-f*B.b[i][j]%3)%3;}
   else {int f=row[i];for(int j=i;j<d;j++)row[j]=row[j]*f%3;B.b[i]=row;B.rank++;return;}
  }
 }
 void visit(const vector<int>& S, const bitset<MAXN>& mask,int start,const Basis& basis) {
  visited++;int size=p*q+1+S.size();sizes[size]++;
  assert(basis.rank<d);
  if(basis.rank==d-1) {
   accepted++;eligible[size]++;out<<"{\"ambient_index\":"<<index<<",\"size\":"<<size<<",\"nonideal_indices\":[";
   for(size_t i=0;i<S.size();i++){if(i)out<<",";out<<S[i];}out<<"]}\n";
  }
  if((int)S.size()==cap)return;
  for(int g=start;g<n;g++) if(!mask[g]) {
   attempted++;auto T=S;auto bits=mask;T.push_back(g);bits.set(g);bool good=true;
   for(size_t cur=S.size();cur<T.size()&&good;cur++) {
    int u=T[cur];
    for(size_t k=0;k<T.size()&&good;k++) {
     int v=T[k];int prods[2]={mul[u][v],mul[v][u]};
     for(int w:prods)if(w>=0&&!bits[w]) {
      if(w<g){noncanonical++;good=false;break;}
      if((int)T.size()==cap){oversized++;good=false;break;}
      T.push_back(w);bits.set(w);
     }
    }
   }
   if(!good)continue;
   Basis next=basis;
   for(size_t k=S.size();k<T.size();k++)for(auto row:rel[T[k]])addrow(next,row);
   visit(T,bits,g+1,next);
  }
 }
 void run(istream& in) {
  in>>index>>p>>q>>d>>n;cap=23-p*q-1;assert(n<MAXN&&d<MAXD&&cap>=0);
  mul.assign(n,vector<int>(n));for(auto&row:mul)for(int&v:row)in>>v;
  rel.resize(n);for(auto&rows:rel){int len;in>>len;for(int k=0;k<len;k++){array<int,MAXD>r{};for(int j=0;j<d;j++)in>>r[j];rows.push_back(r);}}
  visit({},bitset<MAXN>(),0,Basis());
  cerr<<"{\"ambient_index\":"<<index<<",\"visited\":"<<visited<<",\"attempted\":"<<attempted<<",\"oversized\":"<<oversized<<",\"noncanonical\":"<<noncanonical<<",\"H2_dimension_one\":"<<accepted<<",\"counts_by_size\":{";
  bool first=true;for(int i=0;i<24;i++)if(sizes[i]){if(!first)cerr<<",";first=false;cerr<<"\""<<i<<"\":"<<sizes[i];}cerr<<"},\"eligible_by_size\":{";
  first=true;for(int i=0;i<24;i++)if(eligible[i]){if(!first)cerr<<",";first=false;cerr<<"\""<<i<<"\":"<<eligible[i];}cerr<<"}}\n";
 }
};
int main(int argc,char**argv){assert(argc==3);ifstream in(argv[1]);ofstream out(argv[2]);assert(in&&out);int count;in>>count;for(int i=0;i<count;i++){Census C(out);C.run(in);out.flush();}}
