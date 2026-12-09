// Independent complete order-nine minimal-band source check.
// Enumerates actor multisets, then assigns outside products in REVERSE order,
// checking only fully assigned associativity equations (no domain propagation).
// Uses exact augmentation tensors, not the producer's modular bar matrices.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;const int n=9;
void ck(bool x,const string&s){if(!x)throw runtime_error(s);}
struct Actor{vector<int>r,c;};int R,C,K,Q;vector<Actor>all;vector<vector<int>>rp,cp,ep;map<string,int>catalog;set<string>seen;uint64_t families=0,closed=0,nodes=0,leaves=0,assoc_checks=0;vector<int>table0;vector<Actor>actors;
vector<vector<int>>perms(int n){vector<vector<int>>z;vector<int>x(n);iota(x.begin(),x.end(),0);do{z.push_back(x);}while(next_permutation(x.begin(),x.end()));return z;}
vector<vector<int>>maps(int n){vector<vector<int>>z;vector<int>x(n);function<void(int)>f=[&](int i){if(i==n){z.push_back(x);return;}for(int j=0;j<n;++j){x[i]=j;f(i+1);}};f(0);return z;}
Actor mul(const Actor&a,const Actor&b){Actor z;for(int i=0;i<R;++i)z.r.push_back(a.r[b.r[i]]);for(int j=0;j<C;++j)z.c.push_back(b.c[a.c[j]]);return z;}
bool eq(const Actor&a,const Actor&b){return a.r==b.r&&a.c==b.c;}
string canonical(const vector<int>&T){string best(81,char(127));for(auto&r:rp)for(auto&c:cp)for(auto&e:ep){array<int,9>rename{};for(int i=0;i<R;++i)for(int j=0;j<C;++j)rename[1+i*C+j]=1+r[i]*C+c[j];for(int a=0;a<Q-1;++a)rename[1+K+a]=1+K+e[a];string word(81,' ');for(int a=0;a<9;++a)for(int b=0;b<9;++b)word[9*rename[a]+rename[b]]='0'+rename[T[9*a+b]];best=min(best,word);}return best;}
int tensor(const string&word){int d=(R-1)*(C-1);ck(d<=3,"tensor dimension");auto t=[&](int a,int b){return word[9*a+b]-'0';};vector<vector<long long>>basis;for(int m=0;m<9;++m)for(int i=1;i<R;++i)for(int j=1;j<C;++j){vector<long long>v(d);int row_i=(t(m,1+i*C)-1)/C,row_0=(t(m,1)-1)/C;int col_j=(t(1+j,m)-1)%C,col_0=(t(1,m)-1)%C;if(col_j)v[(i-1)*(C-1)+col_j-1]++;if(col_0)v[(i-1)*(C-1)+col_0-1]--;if(row_i)v[(row_i-1)*(C-1)+j-1]--;if(row_0)v[(row_0-1)*(C-1)+j-1]++;for(auto&b:basis){int p=0;while(p<d&&!b[p])++p;if(v[p]){long long a=v[p],bb=b[p];for(int k=0;k<d;++k)v[k]=bb*v[k]-a*b[k];long long g=0;for(auto x:v)g=gcd(g,abs(x));if(g)for(auto&x:v)x/=g;}}int p=0;while(p<d&&!v[p])++p;if(p<d){if(v[p]<0)for(auto&x:v)x=-x;basis.push_back(v);sort(basis.begin(),basis.end(),[&](auto&a,auto&b){int p=0,q=0;while(p<d&&!a[p])++p;while(q<d&&!b[q])++q;return p<q;});}}return d-basis.size();}
void family(const vector<int>&choice){++families;actors.clear();Actor id;id.r.resize(R);id.c.resize(C);iota(id.r.begin(),id.r.end(),0);iota(id.c.begin(),id.c.end(),0);actors.push_back(id);for(int i=0;i<R;++i)for(int j=0;j<C;++j)actors.push_back({vector<int>(R,i),vector<int>(C,j)});for(int x:choice)actors.push_back(all[x]);vector<int>T(81,-1);vector<vector<int>>domains;vector<int>cells;
 for(int a=0;a<9;++a)for(int b=0;b<9;++b){if(!a)T[b]=b;else if(!b)T[9*a]=a;else if(a<=K&&b<=K)T[9*a+b]=1+((a-1)/C)*C+(b-1)%C;else if(a<=K)T[9*a+b]=1+((a-1)/C)*C+actors[b].c[(a-1)%C];else if(b<=K)T[9*a+b]=1+actors[a].r[(b-1)/C]*C+(b-1)%C;}
 for(int a=8;a>K;--a)for(int b=8;b>K;--b){auto z=mul(actors[a],actors[b]);vector<int>domain;for(int x=8;x>=0;--x)if(eq(z,actors[x]))domain.push_back(x);if(domain.empty())return;cells.push_back(9*a+b);domains.push_back(domain);}++closed;
 function<void(int)>dfs=[&](int depth){++nodes;if(depth==int(cells.size())){++leaves;auto key=canonical(T);ck(catalog.count(key),"missing source table");seen.insert(key);return;}int at=cells[depth];for(int value:domains[depth]){T[at]=value;bool valid=true;for(int a=0;a<9&&valid;++a)for(int b=0;b<9&&valid;++b){int ab=T[9*a+b];if(ab<0)continue;for(int c=0;c<9;++c){int bc=T[9*b+c];if(bc<0)continue;int x=T[9*ab+c],y=T[9*a+bc];if(x>=0&&y>=0){++assoc_checks;if(x!=y){valid=false;break;}}}}if(valid)dfs(depth+1);}T[at]=-1;};dfs(0);}
int main(int argc,char**argv){ck(argc==4,"usage: check_positive_nine R C FAMILY_PREFIX");R=stoi(argv[1]);C=stoi(argv[2]);K=R*C;Q=9-K;ck(R>=2&&C>=2&&Q>=1,"shape");auto started=chrono::steady_clock::now();string prefix=argv[3],line;ifstream in(prefix+".all.tsv");ck(bool(in),"all-table input");int positive=0;set<string>declared_positive;while(getline(in,line)){stringstream s(line);int n,r,c,b;string word;s>>n>>r>>c>>b>>word;ck(n==9&&r==R&&c==C&&word.size()==81,"metadata");vector<int>T;for(char ch:word)T.push_back(ch-'0');for(int a=0;a<9;++a){ck(T[a]==a&&T[9*a]==a,"identity");for(int b=0;b<9;++b)for(int c=0;c<9;++c)ck(T[9*T[9*a+b]+c]==T[9*a+T[9*b+c]],"literal associativity");}ck(tensor(word)==b,"exact tensor/bar H2");ck(catalog.emplace(word,b).second,"duplicate table");if(b)++positive;}
 ifstream pos(prefix+".positive.tsv");ck(bool(pos),"positive input");while(getline(pos,line)){stringstream s(line);int n,r,c,b;string word;s>>n>>r>>c>>b>>word;ck(catalog.count(word)&&catalog[word]==b&&b>0,"positive membership");ck(declared_positive.insert(word).second,"positive duplicate");}ck(int(declared_positive.size())==positive,"positive stream complete");
 for(auto&r:maps(R))for(auto&c:maps(C))all.push_back({r,c});rp=perms(R);cp=perms(C);ep=perms(Q-1);vector<int>choice;function<void(int)>choose=[&](int lower){if(int(choice.size())==Q-1){family(choice);return;}for(int i=lower;i<int(all.size());++i){choice.push_back(i);choose(i);choice.pop_back();}};choose(0);ck(seen.size()==catalog.size(),"all source representatives reached");
 cout<<"{\"status\":\"PASS\",\"order\":9,\"rows\":"<<R<<",\"columns\":"<<C<<",\"ordinary_classes\":"<<catalog.size()<<",\"exact_positive_H2_Q\":"<<positive<<",\"actor_multisets\":"<<families<<",\"closed_multisets\":"<<closed<<",\"independent_nodes\":"<<nodes<<",\"labelled_leaves\":"<<leaves<<",\"fully_known_associativity_checks\":"<<assoc_checks<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<",\"method\":\"reverse fixed-order assignments without propagation; exact augmentation tensors; every canonical orbit reached\"}\n";
}
