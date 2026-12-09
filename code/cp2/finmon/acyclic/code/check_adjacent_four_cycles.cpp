// Independent direct fourth-boundary enumeration, with no associativity code.
// Input: one ten-entry hom profile per line (plain whitespace-separated ints).
// Enumerates all three adjacent product maps, excludes explicit zero-product
// maps, then computes the FULL fourth boundary (no reduced top-cycle formula).
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Word=__uint128_t;
void ensure(bool v,const string&s){if(!v)throw runtime_error(s);}
int lead(Word v){uint64_t hi=v>>64;return hi?127-__builtin_clzll(hi):63-__builtin_clzll(uint64_t(v));}
int rank_of(const vector<Word>&columns){array<Word,128>pivot{};int rank=0;for(Word v:columns)while(v){int p=lead(v);if(pivot[p])v^=pivot[p];else{pivot[p]=v;rank++;break;}}return rank;}
vector<vector<int>> maps(int domain,int range){vector<vector<int>>out(1);for(int i=0;i<domain;i++){vector<vector<int>>next;for(const auto&v:out)for(int j=0;j<range;j++){auto w=v;w.push_back(j);next.push_back(move(w));}out=move(next);}return out;}
int main(int argc,char**argv){
 ensure(argc==2,"usage: check_adjacent_four_cycles PROFILES.txt");ifstream in(argv[1]);ensure(bool(in),"profile input");string line;int profiles=0;uint64_t total=0,cupzero=0,rankone=0;
 cout<<"{\"status\":\"COMPLETE\",\"profiles\":[";
 while(getline(in,line)){if(line.empty())continue;istringstream s(line);array<int,10>h{};for(int&i:h)ensure(bool(s>>i)&&i>0,"profile entry");int extra;ensure(!(s>>extra),"extra profile entry");
  int A=h[0],B=h[4],C=h[7],D=h[9],P=h[1],Q=h[5],R=h[8];
  int offset0=0,offset1=B*C*D,offset2=offset1+P*C*D,offset3=offset2+A*Q*D,offset4=offset3+A*B*R;
  ensure(offset4+A*B*C<=128,"fourth-boundary row capacity");
  auto U=maps(A*B,P),V=maps(B*C,Q),W=maps(C*D,R);map<int,uint64_t>hist;uint64_t all=0,discard=0;
  for(const auto&u:U)for(const auto&v:V)for(const auto&w:W){
   all++;bool zero=true;for(int b=0;b<B;b++)for(int a=1;a<A;a++)if(u[a*B+b]!=u[b])zero=false;
   bool last=true;for(int c=0;c<C;c++)for(int d=1;d<D;d++)if(w[c*D+d]!=w[c*D])last=false;zero|=last;
   for(int c=0;c<C;c++){bool same=true;for(int b=1;b<B;b++)if(v[b*C+c]!=v[c])same=false;zero|=same;}
   for(int b=0;b<B;b++){bool same=true;for(int c=1;c<C;c++)if(v[b*C+c]!=v[b*C])same=false;zero|=same;}
   if(zero){discard++;continue;}
   vector<Word>columns;columns.reserve(A*B*C*D);
   for(int a=0;a<A;a++)for(int b=0;b<B;b++)for(int c=0;c<C;c++)for(int d=0;d<D;d++){
    Word col=(Word(1)<<(offset0+(b*C+c)*D+d))
            ^(Word(1)<<(offset1+(u[a*B+b]*C+c)*D+d))
            ^(Word(1)<<(offset2+(a*Q+v[b*C+c])*D+d))
            ^(Word(1)<<(offset3+(a*B+b)*R+w[c*D+d]))
            ^(Word(1)<<(offset4+(a*B+b)*C+c));columns.push_back(col);
   }
   hist[A*B*C*D-rank_of(columns)]++;
  }
  total+=all;cupzero+=discard;rankone+=hist[1];if(profiles++)cout<<',';cout<<"{\"profile\":[";for(int i=0;i<10;i++){if(i)cout<<',';cout<<h[i];}cout<<"],\"all_adjacent_maps\":"<<all<<",\"explicit_zero_product\":"<<discard<<",\"H4_histogram\":{";bool first=true;for(auto [b,count]:hist){if(!first)cout<<',';first=false;cout<<'\"'<<b<<"\":"<<count;}cout<<"}}";
 }
 cout<<"],\"profile_count\":"<<profiles<<",\"all_adjacent_maps\":"<<total<<",\"explicit_zero_product\":"<<cupzero<<",\"rank_one_maps\":"<<rankone<<"}\n";
}
