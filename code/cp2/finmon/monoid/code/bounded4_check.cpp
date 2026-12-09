// Independent scope and homology checker: work-list closure and ROW elimination.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;using Row=vector<uint64_t>;using Matrix=vector<Row>;
int n,cap;vector<vector<int>>tab,perms;vector<array<int,8>>act;vector<array<array<int,9>,9>>rawrel;vector<bool>excluded;
void require(bool b,const string&s){if(!b)throw runtime_error(s);}
vector<string>split(const string&s,char c){vector<string>v;string t;istringstream in(s);while(getline(in,t,c))v.push_back(t);return v;}
vector<int>parseints(const string&s){vector<int>v;if(s.empty())return v;for(auto&t:split(s,','))v.push_back(stoi(t));return v;}
string key(vector<int>v){sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());string s;for(int x:v)s+=char(x);return s;}
vector<int>elements(const string&s){vector<int>a;for(unsigned char x:s)a.push_back(x);return a;}
string generated(const string&s,int a){vector<int>v=elements(s);vector<bool>present(n,false);for(int x:v)present[x]=true;if(!present[a]){v.push_back(a);present[a]=true;}
 for(size_t pos=0;pos<v.size();pos++){int x=v[pos];size_t end=v.size();for(size_t j=0;j<end;j++)for(int z:{tab[x][v[j]],tab[v[j]][x]}){
  if(z<17||present[z])continue;if(excluded[z])return string(1,char(255));v.push_back(z);present[z]=true;if(int(v.size())>cap)return string(1,char(255));}}
 return key(v);
}
int relrank(const string&s){vector<vector<long long>>m(9);int cols=0;for(unsigned char a:s)for(auto&r:rawrel[a]){for(int i=0;i<9;i++)m[i].push_back((r[i]+65521)%65521);cols++;}
 int r=0;for(int j=0;j<cols&&r<9;j++){int p=r;while(p<9&&!m[p][j])p++;if(p==9)continue;swap(m[p],m[r]);long long x=m[r][j],inv=1;int power=65519;while(power){if(power&1)inv=inv*x%65521;x=x*x%65521;power>>=1;}
  for(int k=j;k<cols;k++)m[r][k]=m[r][k]*inv%65521;for(int i=r+1;i<9;i++){long long c=m[i][j];if(c)for(int k=j;k<cols;k++)m[i][k]=(m[i][k]-c*m[r][k]%65521+65521)%65521;}r++;}
 return r;
}
string canonical(const string&s){string b=s;for(auto&p:perms){vector<int>v;for(unsigned char x:s)v.push_back(p[x]);b=min(b,key(v));}return b;}
void bitflip(Row&r,int j){r[j>>6]^=uint64_t(1)<<(j&63);}
void xoradd(Row&a,const Row&b){for(size_t i=0;i<a.size();i++)a[i]^=b[i];}
int high(const Row&r){for(int i=int(r.size())-1;i>=0;i--)if(r[i])return i*64+63-countl_zero(r[i]);return -1;}
int rankrows(Matrix m,int columns){vector<int>where(columns,-1);vector<Row>piv;for(auto&r:m){int j;while((j=high(r))>=0){if(where[j]<0){where[j]=piv.size();piv.push_back(move(r));break;}xoradd(r,piv[where[j]]);}}return piv.size();}
Matrix differential(const string&s,int k){int q=s.size();vector<int>v=elements(s),pos(n,-1);for(int i=0;i<q;i++)pos[v[i]]=i;int pw=1;for(int i=0;i<k;i++)pw*=q;int rows=9*(pw/q),cols=9*pw;Matrix D(rows,Row((cols+63)/64));
 auto ind=[q](int j,const vector<int>&w,int i){int code=j;for(int x:w)code=code*q+x;return 3*code+i;};
 for(int c=0;c<cols;c++){
  int i=c%3,code=c/3;vector<int>w(k);for(int h=k-1;h>=0;h--){w[h]=code%q;code/=q;}int j=code;
  vector<int>tail(w.begin()+1,w.end()),head(w.begin(),w.end()-1);int a=v[w[0]],b=v[w[k-1]];
  for(int z=1;z<4;z++)if((act[a][j+5]==z)!=(act[a][4]==z))bitflip(D[ind(z-1,tail,i)],c);
  for(int h=0;h<k-1;h++){int z=pos[tab[v[w[h]]][v[w[h+1]]]];if(z>=0){auto u=w;u[h]=z;u.erase(u.begin()+h+1);bitflip(D[ind(j,u,i)],c);}}
  for(int z=1;z<4;z++)if((act[b][i+1]==z)!=(act[b][0]==z))bitflip(D[ind(j,head,z-1)],c);
 }
 return D;
}
bool compositezero(const Matrix&A,const Matrix&B){for(auto&r:A){Row z(B[0].size());for(size_t i=0;i<r.size();i++){auto bits=r[i];while(bits){int j=countr_zero(bits);xoradd(z,B[64*i+j]);bits&=bits-1;}}if(high(z)>=0)return false;}return true;}
int main(int argc,char**argv){try{
 require(argc==4,"usage input scope homology");auto start=chrono::steady_clock::now();ifstream in(argv[1]);int nb,np;in>>n>>nb>>np>>cap;excluded.assign(n,false);for(int i=0,x;i<nb;i++){in>>x;excluded[x]=true;}tab.assign(n,vector<int>(n));for(auto&r:tab)for(auto&x:r)in>>x;act.resize(n);for(auto&r:act)for(auto&x:r)in>>x;rawrel.resize(n);for(auto&a:rawrel)for(auto&r:a)for(auto&x:r)in>>x;perms.assign(np,vector<int>(n));for(auto&r:perms)for(auto&x:r)in>>x;require(bool(in),"input parse");
 ifstream scope(argv[2]);string line;getline(scope,line);unordered_set<string>sets;set<string>expected;map<int,int>counts,rankcounts,repcounts;int processed=0;
 while(getline(scope,line)){auto f=split(line,'\t');require(f.size()>=2,"scope row");auto v=f.size()==3?parseints(f[2]):vector<int>{};string s=key(v);require(v.size()==s.size()&&stoi(f[0])==int(v.size())&&int(v.size())<=cap,"scope size");for(int x:v)require(x>=17&&x<n&&!excluded[x],"scope element");require(sets.insert(s).second,"duplicate scope row");for(int x:v)for(int y:v)require(tab[x][y]<17||find(v.begin(),v.end(),tab[x][y])!=v.end(),"not closed");int r=relrank(s);require(r==stoi(f[1]),"rational rank mismatch");counts[v.size()]++;if(r==8){rankcounts[v.size()]++;expected.insert(canonical(s));}}
 require(sets.count(""),"missing base");
 for(auto&s:sets){if(int(s.size())==cap)continue;for(int x=17;x<n;x++)if(!excluded[x]&&s.find(char(x))==string::npos){string t=generated(s,x);if(t!=string(1,char(255)))require(sets.count(t),"missing generated closed set");}if(++processed%20000==0)cerr<<"scope checked "<<processed<<"\n";}
 ifstream hom(argv[3]);getline(hom,line);set<string>seen;int residuals=0,zero4=0,positive3=0,bad2=0;processed=0;
 while(getline(hom,line)){auto f=split(line,'\t');require(f.size()==7,"homology columns");auto s=key(parseints(f[1]));require(expected.count(s)&&seen.insert(s).second,"orbit representative mismatch");int q=s.size();require(stoi(f[0])==17+q,"order");auto ranks=parseints(f[2]),betti=parseints(f[3]);Matrix prev;vector<int>got;
  for(int k=1;k<=3;k++){auto D=differential(s,k);int cols=9;for(int j=0;j<k;j++)cols*=q;if(k>1)require(compositezero(prev,D),"nonzero differential composite");int r=rankrows(D,cols);require(r==ranks[k-1],"binary rank mismatch");auto selected=parseints(f[k+3]);require(int(selected.size())==r,"witness count");Matrix projected(D.size(),Row((r+63)/64));for(size_t row=0;row<D.size();row++)for(int j=0;j<r;j++){require(selected[j]>=0&&selected[j]<cols,"witness range");if(D[row][selected[j]/64]>>(selected[j]%64)&1)bitflip(projected[row],j);}require(rankrows(projected,r)==r,"dependent witness columns");got.push_back(r);prev=move(D);}
  require(betti==vector<int>({9-got[0],9*q-got[0]-got[1],9*q*q-got[1]-got[2]}),"Betti mismatch");if(betti[0]!=1)bad2++;else if(!betti[2])zero4++;else if(betti[1])positive3++;else residuals++;repcounts[q]++;if(++processed%500==0)cerr<<"homology checked "<<processed<<" of "<<expected.size()<<"\n";
 }
 require(seen==expected,"omitted homology orbit");cout<<"{\"status\":\"PASS\",\"closed_subsets\":"<<sets.size()<<",\"orbits\":"<<seen.size()<<",\"wrong_H2_mod2\":"<<bad2<<",\"H4_mod2_zero\":"<<zero4<<",\"H3_mod2_positive_with_H4_positive\":"<<positive3<<",\"cup_residuals\":"<<residuals<<",\"counts\":[";bool first=true;for(auto[k,c]:counts){if(!first)cout<<',';first=false;cout<<"{\"order\":"<<17+k<<",\"closed\":"<<c<<",\"rank_one\":"<<rankcounts[k]<<",\"orbits\":"<<repcounts[k]<<'}';}cout<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
 }catch(const exception&e){cerr<<"FAIL: "<<e.what()<<'\n';return 1;}}
