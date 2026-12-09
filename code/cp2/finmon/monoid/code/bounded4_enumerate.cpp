// Fresh bounded closure and exact binary Tor enumeration. No inherited code.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
using Bits=array<uint64_t,6>;
int N,cap;vector<vector<int>> T,syms;vector<array<int,8>> actors;
vector<array<array<int,9>,9>> rels;vector<bool> bad;
int val(unsigned char c){return int(c);}
void sortset(string&S){sort(S.begin(),S.end(),[](char a,char b){return (unsigned char)a<(unsigned char)b;});}
string closure(string S,int x){
 S.push_back(char(x));sortset(S);S.erase(unique(S.begin(),S.end()),S.end());
 bool changed=true;
 while(changed){
  changed=false;string U=S;
  for(unsigned char a:S)for(unsigned char b:S){int z=T[a][b];if(z<17)continue;if(bad[z])return string(1,char(255));
   if(U.find(char(z))==string::npos){U.push_back(char(z));changed=true;if(int(U.size())>cap)return string(1,char(255));}}
  S=U;sortset(S);
 }
 return S;
}
int relation_rank(const string&S){
 constexpr int P=65521;array<array<int,9>,9> piv{};array<bool,9> seen{};int rank=0;
 auto power=[](int a,int n){long long z=1;while(n){if(n&1)z=z*a%65521;a=(long long)a*a%65521;n>>=1;}return int(z);};
 for(unsigned char a:S)for(auto row:rels[a]){
  for(auto&x:row)x=(x%P+P)%P;
  for(int j=0;j<9;j++)if(row[j]){
   if(!seen[j]){int iv=power(row[j],P-2);for(int k=j;k<9;k++)row[k]=(long long)row[k]*iv%P;piv[j]=row;seen[j]=true;rank++;break;}
   int c=row[j];for(int k=j;k<9;k++)row[k]=(row[k]-(long long)c*piv[j][k]%P+P)%P;
  }
 }
 return rank;
}
string canon(const string&S){string best=S;for(auto&p:syms){string U;for(unsigned char a:S)U.push_back(char(p[a]));sortset(U);best=min(best,U);}return best;}
void toggle(Bits&v,int i){v[i/64]^=uint64_t(1)<<(i%64);}
void add(Bits&a,const Bits&b){for(int k=0;k<6;k++)a[k]^=b[k];}
bool zero(const Bits&a){for(auto x:a)if(x)return false;return true;}
int leading(const Bits&a){for(int k=5;k>=0;k--)if(a[k])return 64*k+63-countl_zero(a[k]);return -1;}
int rank_columns(const vector<Bits>&cols,int rows,vector<int>&ind){vector<Bits> basis(rows);int rank=0;for(int j=0;j<int(cols.size());j++){Bits b=cols[j];int p;while((p=leading(b))>=0){if(zero(basis[p])){basis[p]=b;ind.push_back(j);rank++;break;}add(b,basis[p]);}}return rank;}
vector<Bits> boundary(const string&S,int degree){
 int q=S.size(),power=1;for(int i=0;i<degree;i++)power*=q;vector<Bits>D(9*power);
 vector<int>pos(N,-1);for(int j=0;j<q;j++)pos[val(S[j])]=j;
 auto ix=[q](int j,const vector<int>&w,int i){int v=0;for(int x:w)v=v*q+x;int p=1;for(size_t z=0;z<w.size();z++)p*=q;return (j*p+v)*3+i;};
 for(int j=0;j<3;j++)for(int word=0;word<power;word++)for(int i=0;i<3;i++){
  vector<int>w(degree);int z=word;for(int k=degree-1;k>=0;k--){w[k]=z%q;z/=q;}
  int col=ix(j,w,i);int first=val(S[w.front()]),last=val(S[w.back()]);
  vector<int>tail(w.begin()+1,w.end()),head(w.begin(),w.end()-1);
  int a=actors[first][4+j+1],b=actors[first][4];if(a)toggle(D[col],ix(a-1,tail,i));if(b)toggle(D[col],ix(b-1,tail,i));
  for(int k=0;k<degree-1;k++){int m=T[val(S[w[k]])][val(S[w[k+1]])];if(pos[m]>=0){vector<int>v;for(int l=0;l<degree;l++){if(l==k){v.push_back(pos[m]);l++;}else v.push_back(w[l]);}toggle(D[col],ix(j,v,i));}}
  a=actors[last][i+1];b=actors[last][0];if(a)toggle(D[col],ix(j,head,a-1));if(b)toggle(D[col],ix(j,head,b-1));
 }
 return D;
}
int main(int argc,char**argv){
 if(argc!=4){cerr<<"input.txt scope.tsv homology.tsv\n";return 2;}auto started=chrono::steady_clock::now();ifstream in(argv[1]);int nb,ns;in>>N>>nb>>ns>>cap;bad.assign(N,false);for(int i=0,x;i<nb;i++){in>>x;bad[x]=true;}
 T.assign(N,vector<int>(N));for(auto&r:T)for(auto&x:r)in>>x;actors.resize(N);for(auto&r:actors)for(auto&x:r)in>>x;
 rels.resize(N);for(auto&a:rels)for(auto&r:a)for(auto&x:r)in>>x;syms.assign(ns,vector<int>(N));for(auto&r:syms)for(auto&x:r)in>>x;
 if(!in){cerr<<"bad input\n";return 3;}vector<string>queue={""};unordered_set<string>seen;seen.insert("");
 for(size_t at=0;at<queue.size();at++){
  const string S=queue[at];if(int(S.size())==cap)continue;
  for(int x=17;x<N;x++)if(!bad[x]&&S.find(char(x))==string::npos){string U=closure(S,x);if(U!=string(1,char(255))&&seen.insert(U).second)queue.push_back(U);}
  if(at%10000==0)cerr<<"closure "<<at<<" discovered "<<queue.size()<<"\n";
 }
 sort(queue.begin(),queue.end(),[](const string&a,const string&b){return a.size()!=b.size()?a.size()<b.size():a<b;});ofstream scope(argv[2]);scope<<"optional\trational_relation_rank\tactors\n";set<string>reps;map<int,int>closedcounts,rankcounts,repcounts;
 for(const auto&S:queue){int rank=relation_rank(S);scope<<S.size()<<'\t'<<rank<<'\t';bool first=true;for(unsigned char x:S){if(!first)scope<<',';scope<<int(x);first=false;}scope<<'\n';closedcounts[S.size()]++;if(rank==8){rankcounts[S.size()]++;reps.insert(canon(S));}}
 scope.close();ofstream hom(argv[3]);hom<<"order\tactors\tranks\tbetti_2_3_4\tpivot_columns_1\tpivot_columns_2\tpivot_columns_3\n";int at=0;
 for(const auto&S:reps){int q=S.size();vector<Bits>previous;vector<int>ranks;vector<vector<int>>piv;
  for(int degree=1;degree<=3;degree++){
   auto D=boundary(S,degree);int rows=9;for(int j=1;j<degree;j++)rows*=q;
   if(degree>1)for(const Bits&c:D){Bits v{};for(int w=0;w<6;w++){uint64_t b=c[w];while(b){int k=countr_zero(b);add(v,previous[w*64+k]);b&=b-1;}}if(!zero(v)){cerr<<"nonzero composite\n";return 4;}}
   vector<int>ind;int rank=rank_columns(D,rows,ind);ranks.push_back(rank);piv.push_back(ind);previous=move(D);
  }
  hom<<17+q<<'\t';bool first=true;for(unsigned char x:S){if(!first)hom<<',';hom<<int(x);first=false;}hom<<'\t'<<ranks[0]<<','<<ranks[1]<<','<<ranks[2]<<'\t'<<9-ranks[0]<<','<<9*q-ranks[0]-ranks[1]<<','<<9*q*q-ranks[1]-ranks[2];
  for(auto&ps:piv){hom<<'\t';for(size_t j=0;j<ps.size();j++){if(j)hom<<',';hom<<ps[j];}}hom<<'\n';repcounts[q]++;at++;if(at%500==0)cerr<<"homology "<<at<<" of "<<reps.size()<<"\n";
 }
 for(auto[k,v]:closedcounts)cerr<<"COUNT order "<<17+k<<" closed "<<v<<" rank_one "<<rankcounts[k]<<" orbits "<<repcounts[k]<<"\n";
 cerr<<"COMPLETE seconds "<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<"\n";
}
