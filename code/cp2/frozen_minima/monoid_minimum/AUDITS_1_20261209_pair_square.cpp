#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
struct Row { vector<uint64_t> one,two; Row(int w=0):one(w),two(w){} };
int val(const Row&r,int k){return int((r.one[k/64]>>(k%64))&1)+2*int((r.two[k/64]>>(k%64))&1);}
void setval(Row&r,int k,int v){uint64_t b=uint64_t(1)<<(k%64);r.one[k/64]&=~b;r.two[k/64]&=~b;if(v==1)r.one[k/64]|=b;else if(v==2)r.two[k/64]|=b;}
void addval(Row&r,int k,int v){setval(r,k,(val(r,k)+v)%3);}
void addrow(Row&r,const Row&s,int factor){
 for(size_t i=0;i<r.one.size();i++){
  uint64_t a=r.one[i],b=r.two[i],c=factor==1?s.one[i]:s.two[i],d=factor==1?s.two[i]:s.one[i];
  r.one[i]=(a&~(c|d))|(c&~(a|b))|(b&d);r.two[i]=(b&~(c|d))|(d&~(a|b))|(a&c);
 }
}
int leading(const Row&r){for(size_t i=0;i<r.one.size();i++){uint64_t z=r.one[i]|r.two[i];if(z)return 64*i+__builtin_ctzll(z);}return -1;}
struct Data{
 int index,p,q,n,a,b,d;vector<vector<int>>table,A,B,f,g,h;vector<int>pos;
 void read(istream&in){in>>index>>p>>q>>n;a=p-1;b=q-1;d=a*b;
  table.assign(n,vector<int>(n));for(auto&r:table)for(int&v:r)in>>v;
  pos.resize(n);for(int&v:pos)in>>v;
  A.assign(n,vector<int>(a*a));B.assign(n,vector<int>(b*b));f.assign(n,vector<int>(b));g.assign(n,vector<int>(a));h.assign(n,vector<int>(d));
  for(int i=0;i<n;i++){for(int&v:A[i])in>>v;for(int&v:B[i])in>>v;for(int&v:f[i])in>>v;for(int&v:g[i])in>>v;for(int&v:h[i])in>>v;}
 }
};
struct Solver{
 Data&D;vector<int>labels,slot;int vars,words,rank=0;uint64_t equations=0;vector<Row>basis;vector<char>has;
 Solver(Data&data,const vector<int>&chosen):D(data),labels(chosen),slot(data.n,-1){for(size_t i=0;i<labels.size();i++)slot[labels[i]]=i;vars=labels.size()*D.d;words=(vars+1+63)/64;basis.assign(vars,Row(words));has.assign(vars,0);}
 bool insert(Row row){
  while(true){int k=leading(row);if(k<0)return true;if(k==vars)return false;assert(k<vars);
   if(has[k])addrow(row,basis[k],3-val(row,k));
   else{if(val(row,k)==2)swap(row.one,row.two);basis[k]=move(row);has[k]=1;rank++;return true;}
  }
 }
 bool run(){
  for(int m:labels)for(int n:labels){int prod=D.table[m][n];int ps=slot[prod];assert(ps>=0||D.pos[prod]<0);
   for(int r=0;r<D.b;r++)for(int c=0;c<D.a;c++){
    Row row(words);
    for(int s=0;s<D.b;s++)if(D.B[m][r*D.b+s])addval(row,slot[n]*D.d+s*D.a+c,D.B[m][r*D.b+s]);
    for(int t=0;t<D.a;t++)if(D.A[n][t*D.a+c])addval(row,slot[m]*D.d+r*D.a+t,D.A[n][t*D.a+c]);
    if(ps>=0)addval(row,ps*D.d+r*D.a+c,2);
    int rhs=(D.f[m][r]*D.g[n][c]+(ps<0?D.h[prod][r*D.a+c]:0))%3;
    setval(row,vars,rhs);equations++;if(!insert(move(row)))return false;
   }
  }
  return true;
 }
 vector<int> primitive(){vector<int>x(vars);for(int k=vars-1;k>=0;k--)if(has[k]){int v=val(basis[k],vars);for(int j=k+1;j<vars;j++)v=(v+3-val(basis[k],j)*x[j]%3)%3;x[k]=v;}return x;}
};
#ifndef PAIR_SQUARE_LIBRARY
int main(int argc,char**argv){assert(argc==3);ifstream in(argv[1]);ofstream out(argv[2]);assert(in&&out);int count;in>>count;for(int i=0;i<count;i++){
 Data D;D.read(in);vector<int>chosen;for(int j=0;j<D.n;j++)if(D.pos[j]>=0)chosen.push_back(j);
 Solver S(D,chosen);bool exact=S.run();out<<"{\"ambient_index\":"<<D.index<<",\"size\":"<<D.n<<",\"square_exact\":"<<(exact?"true":"false")<<",\"linear_rank\":"<<S.rank<<",\"equations_processed\":"<<S.equations;
 if(exact){auto v=S.primitive();out<<",\"primitive\":[";for(size_t j=0;j<v.size();j++){if(j)out<<",";out<<v[j];}out<<"]";}out<<"}\n";out.flush();cerr<<D.index<<" "<<D.n<<" "<<exact<<" "<<S.rank<<"\n";
}}
#endif
