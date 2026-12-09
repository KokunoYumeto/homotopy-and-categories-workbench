// Order-nine extension of the independently authored root Rees-coordinate producer.
// The exact same finite actor scope argument applies; masks hold all nine labels.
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
using namespace std;
using Mask=uint16_t;
struct Actor{vector<int>row,col;};
const int prime=65521;
int power(int a,int e){long long b=a,z=1;while(e){if(e&1)z=z*b%prime;b=b*b%prime;e>>=1;}return z;}
int rank_mod(vector<vector<int>> a,int columns){int r=0;for(int j=0;j<columns&&r<(int)a.size();++j){int q=r;while(q<(int)a.size()&&!a[q][j])++q;if(q==(int)a.size())continue;swap(a[q],a[r]);int v=power(a[r][j],prime-2);for(int k=j;k<columns;++k)a[r][k]=(long long)a[r][k]*v%prime;for(int i=r+1;i<(int)a.size();++i)if(a[i][j]){int b=a[i][j];for(int k=j;k<columns;++k){a[i][k]=(a[i][k]-(long long)b*a[r][k])%prime;if(a[i][k]<0)a[i][k]+=prime;}}++r;}return r;}
int h2(const vector<int>&t,int n){int d=n-1;vector<vector<int>>d2,d3;for(int a=1;a<n;++a)for(int b=1;b<n;++b){vector<int>v(d);v[a-1]++;v[b-1]++;int ab=t[a*n+b];if(ab)v[ab-1]--;for(int &x:v)if(x<0)x+=prime;d2.push_back(v);for(int c=1;c<n;++c){vector<int>w(d*d);auto add=[&](int x,int y,int k){if(x&&y)w[(x-1)*d+y-1]+=k;};add(b,c,1);add(ab,c,-1);add(a,t[b*n+c],1);add(a,b,-1);for(int &x:w){x%=prime;if(x<0)x+=prime;}d3.push_back(w);}}return d*d-rank_mod(d2,d)-rank_mod(d3,d*d);}
int n,r,c,q;uint64_t actor_multisets=0,closed_multisets=0,nodes=0,leaves=0;vector<Actor>all,actors;map<string,vector<int>>catalog;
vector<vector<int>> permutations(int z){vector<vector<int>>v;vector<int>p(z);iota(p.begin(),p.end(),0);do{v.push_back(p);}while(next_permutation(p.begin(),p.end()));return v;}
vector<vector<int>>rp,cp,op;
string canonical(const vector<int>&t){string best(n*n,char(127));for(auto&a:rp)for(auto&b:cp)for(auto&o:op){vector<int>p(n);p[0]=0;for(int i=0;i<r;++i)for(int j=0;j<c;++j)p[1+i*c+j]=1+a[i]*c+b[j];for(int z=0;z<q-1;++z)p[1+r*c+z]=1+r*c+o[z];string s(n*n,' ');for(int i=0;i<n;++i)for(int j=0;j<n;++j)s[p[i]*n+p[j]]='0'+p[t[i*n+j]];best=min(best,s);}return best;}
bool one(Mask x){return x&&!(x&(x-1));}int value(Mask x){return __builtin_ctz((unsigned)x);}
bool propagate(vector<Mask>&d){bool changed=true;while(changed){changed=false;for(int a=0;a<n;++a)for(int b=0;b<n;++b){Mask ab=d[a*n+b];if(!ab)return false;if(!one(ab))continue;int x=value(ab);for(int z=0;z<n;++z){Mask bz=d[b*n+z];if(!bz)return false;if(!one(bz))continue;int y=value(bz),u=x*n+z,v=a*n+y;Mask meet=d[u]&d[v];if(!meet)return false;if(d[u]!=meet){d[u]=meet;changed=true;}if(d[v]!=meet){d[v]=meet;changed=true;}}}}return true;}
void search(vector<Mask>d){++nodes;if(!propagate(d))return;int at=-1;for(int i=0;i<n*n;++i)if(!one(d[i])){at=i;break;}if(at<0){++leaves;vector<int>t(n*n);for(int i=0;i<n*n;++i)t[i]=value(d[i]);string key=canonical(t);catalog.emplace(key,t);return;}Mask choices=d[at];for(int x=0;x<n;++x)if(choices&(Mask(1)<<x)){auto e=d;e[at]=Mask(1)<<x;search(move(e));}}
Actor product(const Actor&a,const Actor&b){Actor z;for(int x:b.row)z.row.push_back(a.row[x]);for(int x:a.col)z.col.push_back(b.col[x]);return z;}
bool equal(const Actor&a,const Actor&b){return a.row==b.row&&a.col==b.col;}
void family(const vector<int>&choice){++actor_multisets;actors.clear();Actor id;id.row.resize(r);id.col.resize(c);iota(id.row.begin(),id.row.end(),0);iota(id.col.begin(),id.col.end(),0);actors.push_back(id);for(int i=0;i<r;++i)for(int j=0;j<c;++j)actors.push_back({vector<int>(r,i),vector<int>(c,j)});for(int x:choice)actors.push_back(all[x]);vector<Mask>d(n*n);for(int a=0;a<n;++a)for(int b=0;b<n;++b){if(a==0)d[b]=Mask(1)<<b;else if(b==0)d[a*n]=Mask(1)<<a;else if(a<=r*c&&b<=r*c){int i=(a-1)/c,j=(b-1)%c;d[a*n+b]=Mask(1)<<(1+i*c+j);}else if(a<=r*c){int i=(a-1)/c,j=(a-1)%c;d[a*n+b]=Mask(1)<<(1+i*c+actors[b].col[j]);}else if(b<=r*c){int i=(b-1)/c,j=(b-1)%c;d[a*n+b]=Mask(1)<<(1+actors[a].row[i]*c+j);}else{Actor z=product(actors[a],actors[b]);for(int v=0;v<n;++v)if(equal(z,actors[v]))d[a*n+b]|=Mask(1)<<v;if(!d[a*n+b])return;}}++closed_multisets;search(move(d));}
void choose(vector<int>&v,int lower){if((int)v.size()==q-1){family(v);return;}for(int x=lower;x<(int)all.size();++x){v.push_back(x);choose(v,x);v.pop_back();}}
void transforms(int size,vector<int>&v,vector<vector<int>>&out){if((int)v.size()==size){out.push_back(v);return;}for(int i=0;i<size;++i){v.push_back(i);transforms(size,v,out);v.pop_back();}}
int main(int argc,char**argv){if(argc!=5){cerr<<"usage: positive_corners ROWS COLS ORDER OUTPUT_PREFIX\n";return 2;}r=stoi(argv[1]);c=stoi(argv[2]);n=stoi(argv[3]);q=n-r*c;if(r<2||c<2||q<1||n>9)throw runtime_error("scope");auto start=chrono::steady_clock::now();vector<vector<int>>rr,cc;vector<int>v;transforms(r,v,rr);transforms(c,v,cc);for(auto&a:rr)for(auto&b:cc)all.push_back({a,b});rp=permutations(r);cp=permutations(c);op=permutations(q-1);choose(v,0);string prefix=argv[4];ofstream tables(prefix+".all.tsv"),positive(prefix+".positive.tsv");int positives=0;for(auto&[key,t0]:catalog){vector<int>t;for(char z:key)t.push_back(z-'0');int b2=h2(t,n);tables<<n<<'\t'<<r<<'\t'<<c<<'\t'<<b2<<'\t'<<key<<'\n';if(b2){++positives;positive<<n<<'\t'<<r<<'\t'<<c<<'\t'<<b2<<'\t'<<key<<'\n';}}if(!tables||!positive)throw runtime_error("output write");double seconds=chrono::duration<double>(chrono::steady_clock::now()-start).count();cout<<"{\"status\":\"COMPLETE\",\"order\":"<<n<<",\"rows\":"<<r<<",\"columns\":"<<c<<",\"actors\":"<<all.size()<<",\"actor_multisets\":"<<actor_multisets<<",\"closed_multisets\":"<<closed_multisets<<",\"nodes\":"<<nodes<<",\"labelled_leaves\":"<<leaves<<",\"ordinary_classes\":"<<catalog.size()<<",\"positive_H2_mod_65521\":"<<positives<<",\"seconds\":"<<seconds<<"}\n";}
