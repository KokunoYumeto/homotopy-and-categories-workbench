// Compact independent positive-source scope checker through order ten.
// Preserves the earlier fixed-reverse DFS while using byte tables and sorted
// exact completion words instead of memory-heavy table vectors and hash sets.
// Fixed REVERSE product assignments; no domain propagation and no producer imports.
// Each expected literal completion is constructed from the reported ordinary
// class by every band-preserving relabelling. Exact 100-bit words have no collisions.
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
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using Wide=unsigned __int128;
struct WHash {
 size_t operator()(Wide x) const {
  return size_t(uint64_t(x)^((uint64_t(x>>64)+0x9e3779b97f4a7c15ULL)*0x94d049bb133111ebULL));
 }
};
void ck(bool b,const string&s){if(!b)throw runtime_error(s);}
struct Actor{vector<int>row,col;};
struct Record{int table,rp,cp;array<uint16_t,5>transformed{};};
int n,R,C,K,Q,actor_col_count;
vector<Actor> all;
vector<vector<int>> row_perms,col_perms,out_perms;vector<string>tables;
vector<int> declared_b2;
map<vector<int>,vector<Record>> index_by_family;
vector<bool> reached;
uint64_t families=0,positive_families=0,closed_families=0,nodes=0,leaves=0;
uint64_t literal_equations=0,known_outside_equations=0,expected_words=0;

vector<vector<int>> perms(int size){
 vector<vector<int>>ans;vector<int>p(size);iota(p.begin(),p.end(),0);
 do{ans.push_back(p);}while(next_permutation(p.begin(),p.end()));return ans;
}
vector<vector<int>> maps(int size){
 vector<vector<int>>ans;vector<int>p(size);
 function<void(int)>walk=[&](int a){if(a==size){ans.push_back(p);return;}
  for(int x=0;x<size;++x){p[a]=x;walk(a+1);}};
 walk(0);return ans;
}
int actor_id(const Actor&a){
 int x=0,y=0;for(int z:a.row)x=R*x+z;for(int z:a.col)y=C*y+z;
 return x*actor_col_count+y;
}
int literal_value(const vector<int>&t,int k){return t[k];}
int literal_value(const string&t,int k){return t[k]-'0';}
template<class Table> Actor actor_from_table(const Table&t,int a){
 Actor z;for(int i=0;i<R;++i)z.row.push_back((literal_value(t,n*a+1+i*C)-1)/C);
 for(int j=0;j<C;++j)z.col.push_back((literal_value(t,n*(1+j)+a)-1)%C);
 for(int x:z.row)ck(0<=x&&x<R,"row actor range");
 for(int x:z.col)ck(0<=x&&x<C,"column actor range");
 return z;
}
Actor multiply(const Actor&a,const Actor&b){
 Actor z;for(int x:b.row)z.row.push_back(a.row[x]);
 for(int x:a.col)z.col.push_back(b.col[x]);return z;
}
bool equal(const Actor&a,const Actor&b){return a.row==b.row&&a.col==b.col;}
int rational_tensor(const vector<Actor>&actors){
 int d=(R-1)*(C-1);vector<vector<long long>>pivot(d);
 for(const auto&a:actors)for(int i=1;i<R;++i)for(int j=1;j<C;++j){
  vector<long long>v(d);
  for(int h=1;h<C;++h)v[(i-1)*(C-1)+h-1]+=(a.col[j]==h)-(a.col[0]==h);
  for(int h=1;h<R;++h)v[(h-1)*(C-1)+j-1]-=(a.row[i]==h)-(a.row[0]==h);
  for(int k=0;k<d;++k)if(v[k]){
   if(pivot[k].empty()){
    long long g=0;for(long long x:v)g=gcd(g,abs(x));for(auto&x:v)x/=g;
    if(v[k]<0)for(auto&x:v)x=-x;pivot[k]=v;break;
   }
   long long a0=v[k],b0=pivot[k][k];
   for(int h=0;h<d;++h){__int128 x=(__int128)b0*v[h]-(__int128)a0*pivot[k][h];
    ck(x<(__int128(1)<<60)&&x>-(__int128(1)<<60),"exact rank bound");v[h]=static_cast<long long>(x);}
   long long g=0;for(long long x:v)g=gcd(g,abs(x));if(g)for(auto&x:v)x/=g;
  }
 }
 int rank=0;for(const auto&p:pivot)rank+=!p.empty();return d-rank;
}
Wide outside_word(const vector<int>&t){
 Wide z=0;for(int a=K+1;a<n;++a)for(int b=K+1;b<n;++b)z=(z<<4)|unsigned(t[n*a+b]);return z;
}
void verify_input(const vector<int>&t,int b2){
 for(int a=0;a<n;++a){ck(t[a]==a&&t[n*a]==a,"identity");
  for(int b=0;b<n;++b){ck(0<=t[n*a+b]&&t[n*a+b]<n,"closure");
   for(int c=0;c<n;++c){++literal_equations;ck(t[n*t[n*a+b]+c]==t[n*a+t[n*b+c]],"input associativity");}}}
 vector<Actor>act;for(int a=0;a<n;++a)act.push_back(actor_from_table(t,a));
 for(int i=0;i<R;++i)for(int j=0;j<C;++j)for(int k=0;k<R;++k)for(int l=0;l<C;++l)
  ck(t[n*(1+i*C+j)+1+k*C+l]==1+i*C+l,"minimal rectangular band");
 for(int x=1;x<=K;++x)for(int a=0;a<n;++a)
  ck(t[n*x+a]>=1&&t[n*x+a]<=K&&t[n*a+x]>=1&&t[n*a+x]<=K,"proper ideal closure");
 // A nonempty rectangular band ideal is itself simple, and every nonempty
 // ideal intersects it by multiplication. Thus the literal ideal is minimal.
 ck(b2>0&&rational_tensor(act)==b2,"exact positive rational tensor");
}
void prepare_index(){
 for(int ti=0;ti<int(tables.size());++ti){
  vector<Actor>act;for(int a=K+1;a<n;++a)act.push_back(actor_from_table(tables[ti],a));
  for(int ri=0;ri<int(row_perms.size());++ri)for(int ci=0;ci<int(col_perms.size());++ci){
   const auto&rp=row_perms[ri];const auto&cp=col_perms[ci];vector<int>images;
   for(const auto&a:act){Actor z;z.row.resize(R);z.col.resize(C);
    for(int i=0;i<R;++i)z.row[rp[i]]=rp[a.row[i]];
    for(int j=0;j<C;++j)z.col[cp[j]]=cp[a.col[j]];
    images.push_back(actor_id(z));}
   auto key=images;sort(key.begin(),key.end());Record rec{ti,ri,ci,{}};for(int j=0;j<Q-1;++j)rec.transformed[j]=images[j];index_by_family[key].push_back(rec);
  }
 }
}
void family(const vector<int>&choice){
 ++families;vector<Actor>actors;
 Actor identity;identity.row.resize(R);identity.col.resize(C);
 iota(identity.row.begin(),identity.row.end(),0);iota(identity.col.begin(),identity.col.end(),0);
 actors.push_back(identity);
 for(int i=0;i<R;++i)for(int j=0;j<C;++j)actors.push_back({vector<int>(R,i),vector<int>(C,j)});
 for(int x:choice)actors.push_back(all[x]);
 int b2=rational_tensor(actors);
 auto records=index_by_family.find(choice);
 if(!b2){ck(records==index_by_family.end(),"zero-H2 family contains reported positive table");return;}
 ++positive_families;
 vector<int>t(n*n,-1),cells;vector<vector<int>>domains;
 for(int a=0;a<n;++a)for(int b=0;b<n;++b){
  if(!a)t[b]=b;else if(!b)t[n*a]=a;
  else if(a<=K&&b<=K)t[n*a+b]=1+((a-1)/C)*C+(b-1)%C;
  else if(a<=K)t[n*a+b]=1+((a-1)/C)*C+actors[b].col[(a-1)%C];
  else if(b<=K)t[n*a+b]=1+actors[a].row[(b-1)/C]*C+(b-1)%C;
 }
 for(int a=n-1;a>K;--a)for(int b=n-1;b>K;--b){
  auto composite=multiply(actors[a],actors[b]);vector<int>domain;
  for(int x=n-1;x>=0;--x)if(equal(composite,actors[x]))domain.push_back(x);
  if(domain.empty()){ck(records==index_by_family.end(),"unclosed family has a reported table");return;}
  cells.push_back(n*a+b);domains.push_back(domain);
 }
 ++closed_families;
 vector<pair<Wide,int>> expected;
 if(records!=index_by_family.end())for(const auto&rec:records->second){
  const auto&rp=row_perms[rec.rp];const auto&cp=col_perms[rec.cp];
  for(const auto&op:out_perms){
   bool ok=true;for(int i=0;i<Q-1;++i)if(rec.transformed[i]!=choice[op[i]]){ok=false;break;}
   if(!ok)continue;
   vector<int>p(n),u(n*n);
   for(int i=0;i<R;++i)for(int j=0;j<C;++j)p[1+i*C+j]=1+rp[i]*C+cp[j];
   for(int i=0;i<Q-1;++i)p[K+1+i]=K+1+op[i];
   const auto&base=tables[rec.table];
   for(int a=K+1;a<n;++a)for(int b=K+1;b<n;++b)u[n*p[a]+p[b]]=p[literal_value(base,n*a+b)];
   Wide key=outside_word(u);expected.emplace_back(key,rec.table);
  }
 }
 sort(expected.begin(),expected.end());size_t unique=0;
 for(size_t j=0;j<expected.size();++j){
  if(unique&&expected[j].first==expected[unique-1].first){ck(expected[j].second==expected[unique-1].second,"reported ordinary classes overlap");}
  else expected[unique++]=expected[j];
 }
 expected.resize(unique);expected.shrink_to_fit();expected_words+=expected.size();
 vector<bool>seen(expected.size(),false);uint64_t before=leaves,seen_count=0;
 function<void(int)>dfs=[&](int depth){
  ++nodes;
  if(depth==int(cells.size())){
   ++leaves;Wide key=outside_word(t);auto it=lower_bound(expected.begin(),expected.end(),make_pair(key,-1));
   ck(it!=expected.end()&&it->first==key,"independent search found an omitted literal table");
   size_t j=it-expected.begin();ck(!seen[j],"literal DFS duplicate");seen[j]=true;++seen_count;reached[it->second]=true;return;
  }
  int at=cells[depth];
  for(int value:domains[depth]){
   t[at]=value;bool valid=true;
   // All band/identity equations follow from the exact fixed actor products.
   // Check every fully specified outside triple; do not propagate unknown cells.
   for(int a=K+1;a<n&&valid;++a)for(int b=K+1;b<n&&valid;++b){
    int ab=t[n*a+b];if(ab<0)continue;
    for(int c=K+1;c<n;++c){int bc=t[n*b+c];if(bc<0)continue;
     int x=t[n*ab+c],y=t[n*a+bc];
     if(x>=0&&y>=0){++known_outside_equations;if(x!=y){valid=false;break;}}}
   }
   if(valid)dfs(depth+1);
  }
  t[at]=-1;
 };dfs(0);
 ck(leaves-before==expected.size()&&seen_count==expected.size(),"complete literal family set");
 if(closed_families%25==0)cerr<<"families "<<families<<" closed "<<closed_families
  <<" nodes "<<nodes<<" leaves "<<leaves<<"\n";
}
int main(int argc,char**argv){
 ck(argc==5,"usage: check_positive_ten ROWS COLS ORDER POSITIVE.tsv");
 R=stoi(argv[1]);C=stoi(argv[2]);n=stoi(argv[3]);K=R*C;Q=n-K;
 ck(R>=2&&C>=2&&Q>=1&&n<=10&&(Q-1)*(Q-1)<=32,"scope");
 auto start=chrono::steady_clock::now();
 auto row_maps=maps(R),col_maps=maps(C);actor_col_count=col_maps.size();
 for(const auto&r:row_maps)for(const auto&c:col_maps)all.push_back({r,c});
 row_perms=perms(R);col_perms=perms(C);out_perms=perms(Q-1);
 ifstream input(argv[4]);ck(bool(input),"input file");string line,previous_word;
 while(getline(input,line)){
  stringstream in(line);int nn,rr,cc,b2;string word;in>>nn>>rr>>cc>>b2>>word;
  ck(nn==n&&rr==R&&cc==C&&word.size()==size_t(n*n),"input metadata");
  ck(previous_word.empty()||previous_word<word,"strict literal catalog order");previous_word=word;
  vector<int>t;for(char ch:word)t.push_back(ch-'0');verify_input(t,b2);
  tables.push_back(move(word));declared_b2.push_back(b2);
 }
 ck(input.eof(),"complete input EOF");reached.resize(tables.size());prepare_index();
 vector<int>choice;
 function<void(int)>choose=[&](int lower){
  if(int(choice.size())==Q-1){family(choice);return;}
  for(int a=lower;a<int(all.size());++a){choice.push_back(a);choose(a);choice.pop_back();}
 };choose(0);
 ck(all_of(reached.begin(),reached.end(),[](bool b){return b;}),"every ordinary class reached");
 cout<<"{\"status\":\"PASS_COMPLETE_POSITIVE_BAND_SCOPE\",\"order\":"<<n
  <<",\"rows\":"<<R<<",\"columns\":"<<C<<",\"ordinary_positive_classes\":"<<tables.size()
  <<",\"all_actor_multisets\":"<<families<<",\"positive_actor_multisets\":"<<positive_families
  <<",\"positive_closed_multisets\":"<<closed_families<<",\"independent_DFS_nodes\":"<<nodes
  <<",\"literal_positive_leaves\":"<<leaves<<",\"expected_literal_words\":"<<expected_words
  <<",\"input_full_associativity_equations\":"<<literal_equations
  <<",\"known_outside_associativity_equations\":"<<known_outside_equations
  <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
