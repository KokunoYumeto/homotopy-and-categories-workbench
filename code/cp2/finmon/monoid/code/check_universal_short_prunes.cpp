// Standalone independent checker for universal-short-category prune records.
// No producer/search code or precomputed boundary data is imported.
// Components use BFS; every literal product and associative triple is checked;
// the complete normalized nerve and all d1..d4 matrices are reconstructed.
// Also checks a full H2 basis modulo coboundaries and every square primitive.
// Dependencies: C++20, zlib, OpenSSL libcrypto (only for SHA-256 receipts).
#include <algorithm>
#include <array>
#include <chrono>
#include <cctype>
#include <charconv>
#include <climits>
#include <cstdint>
#include <deque>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
#include <openssl/evp.h>
#include <zlib.h>

using std::array;using std::map;using std::string;using std::vector;
using U64=uint64_t;namespace fs=std::filesystem;
void require(bool b,const char*message){if(!b)throw std::runtime_error(message);}

// The certificate schema uses integer-valued JSON data. Unknown fields are
// retained when hashing, so the ordered receipt binds the entire record.
struct Json {
 enum Kind{Null,Bool,Integer,Real,Text,List,Object}kind=Null;
 int64_t integer=0;double real=0;string text;vector<Json>list;map<string,Json>object;
 Json()=default;explicit Json(int64_t n):kind(Integer),integer(n){}
 explicit Json(const string&s):kind(Text),text(s){}
 explicit Json(const char*s):kind(Text),text(s){}
 static Json arr(){Json j;j.kind=List;return j;}
 static Json obj(){Json j;j.kind=Object;return j;}
 static Json number(double x){Json j;j.kind=Real;j.real=x;return j;}
 const Json&at(const string&k)const{require(kind==Object,"JSON object expected");auto p=object.find(k);require(p!=object.end(),"missing JSON field");return p->second;}
 int64_t num()const{require(kind==Integer,"integer JSON value required");return integer;}
 const string&str()const{require(kind==Text,"string JSON value required");return text;}
 const vector<Json>&items()const{require(kind==List,"JSON array required");return list;}
 Json&operator[](const string&k){require(kind==Object,"JSON object construction");return object[k];}
 static void quoted(string&out,const string&s){
  out+='"';for(unsigned char c:s){switch(c){case '"':out+="\\\"";break;case '\\':out+="\\\\";break;case '\b':out+="\\b";break;case '\f':out+="\\f";break;case '\n':out+="\\n";break;case '\r':out+="\\r";break;case '\t':out+="\\t";break;default:require(c>=32&&c<128,"non-ASCII certificate string");out+=char(c);}}out+='"';
 }
 void append(string&out)const{
  switch(kind){
   case Null:out+="null";break;
   case Bool:out+=integer?"true":"false";break;
   case Integer:out+=std::to_string(integer);break;
   case Real:{std::ostringstream s;s<<std::setprecision(17)<<real;out+=s.str();break;}
   case Text:quoted(out,text);break;
   case List:out+='[';for(size_t i=0;i<list.size();++i){if(i)out+=',';list[i].append(out);}out+=']';break;
   case Object:out+='{';{bool first=true;for(auto&[k,v]:object){if(!first)out+=',';first=false;quoted(out,k);out+=':';v.append(out);}}out+='}';break;
  }
 }
 string dump()const{string out;append(out);return out;}
};
struct Parser {
 const string&s;size_t p=0;int depth=0;
 explicit Parser(const string&v):s(v){}
 void ws(){while(p<s.size()&&std::isspace(static_cast<unsigned char>(s[p])))++p;}
 char take(){require(p<s.size(),"truncated JSON");return s[p++];}
 string quoted(){
  require(take()=='"',"JSON string start");string out;
  while(true){char c=take();if(c=='"')return out;require(static_cast<unsigned char>(c)>=32,"JSON string control");
   if(c=='\\'){
    char e=take();switch(e){case '"':out+='"';break;case '\\':out+='\\';break;case '/':out+='/';break;case 'b':out+='\b';break;case 'f':out+='\f';break;case 'n':out+='\n';break;case 'r':out+='\r';break;case 't':out+='\t';break;
     case 'u':{int x=0;for(int j=0;j<4;++j){char h=take();int v=h>='0'&&h<='9'?h-'0':h>='a'&&h<='f'?h-'a'+10:h>='A'&&h<='F'?h-'A'+10:-1;require(v>=0,"JSON unicode digit");x=16*x+v;}require(x<128,"schema strings must be ASCII");out+=char(x);break;}
     default:require(false,"JSON escape");
    }
   }else{require(static_cast<unsigned char>(c)<128,"schema strings must be ASCII");out+=c;}
  }
 }
 Json value(){
  ws();require(++depth<=64,"JSON nesting limit");require(p<s.size(),"missing JSON value");char c=s[p];Json v;
  if(c=='{'){
   ++p;v=Json::obj();ws();if(p<s.size()&&s[p]=='}')++p;
   else while(true){ws();string k=quoted();ws();require(take()==':',"JSON colon");Json a=value();require(v.object.emplace(k,std::move(a)).second,"duplicate JSON field");ws();char end=take();if(end=='}')break;require(end==',',"JSON object comma");}
  }else if(c=='['){
   ++p;v=Json::arr();ws();if(p<s.size()&&s[p]==']')++p;
   else while(true){v.list.push_back(value());ws();char end=take();if(end==']')break;require(end==',',"JSON array comma");}
  }else if(c=='"')v=Json(quoted());
  else if(c=='-'||(c>='0'&&c<='9')){
   size_t start=p;if(s[p]=='-')++p;require(p<s.size()&&std::isdigit(static_cast<unsigned char>(s[p])),"JSON integer digit");
   if(s[p]=='0')++p;else while(p<s.size()&&std::isdigit(static_cast<unsigned char>(s[p])))++p;
   int64_t x=0;auto result=std::from_chars(s.data()+start,s.data()+p,x);require(result.ec==std::errc()&&result.ptr==s.data()+p,"JSON integer overflow");v=Json(x);
  }else if(s.compare(p,4,"null")==0){p+=4;v=Json();}
  else if(s.compare(p,4,"true")==0){p+=4;v.kind=Json::Bool;v.integer=1;}
  else if(s.compare(p,5,"false")==0){p+=5;v.kind=Json::Bool;v.integer=0;}
  else require(false,"JSON value token");
  --depth;return v;
 }
 Json parse(){Json v=value();ws();require(p==s.size(),"JSON trailing input");return v;}
};
Json integers(const vector<int>&v){Json j=Json::arr();for(int x:v)j.list.emplace_back(int64_t(x));return j;}
vector<int>numbers(const Json&j){vector<int>v;for(auto&a:j.items()){int64_t x=a.num();require(x>=INT_MIN&&x<=INT_MAX,"integer range");v.push_back(int(x));}return v;}

struct Sha {
 EVP_MD_CTX*ctx;
 Sha():ctx(EVP_MD_CTX_new()){require(ctx&&EVP_DigestInit_ex(ctx,EVP_sha256(),nullptr)==1,"SHA256 initialization");}
 Sha(const Sha&)=delete;Sha&operator=(const Sha&)=delete;
 ~Sha(){EVP_MD_CTX_free(ctx);}
 void update(const char*p,size_t n){require(EVP_DigestUpdate(ctx,p,n)==1,"SHA256 update");}
 void update(const string&s){update(s.data(),s.size());}
 string finish(){unsigned char bytes[EVP_MAX_MD_SIZE];unsigned int n=0;require(EVP_DigestFinal_ex(ctx,bytes,&n)==1&&n==32,"SHA256 finalization");static const char*hex="0123456789abcdef";string out;for(unsigned j=0;j<n;++j){out+=hex[bytes[j]>>4];out+=hex[bytes[j]&15];}return out;}
};
string sha(const string&s){Sha h;h.update(s);return h.finish();}
string file_sha(const fs::path&p){std::ifstream f(p,std::ios::binary);require(bool(f),"hash input open");Sha h;array<char,65536>buf;while(f){f.read(buf.data(),buf.size());auto n=f.gcount();if(n)h.update(buf.data(),size_t(n));}require(f.eof(),"hash input read");return h.finish();}

struct Matrix {
 int rows=0,cols=0,words=0;vector<U64>a;
 Matrix()=default;
 Matrix(int r,int c):rows(r),cols(c),words((r+63)/64),a(size_t(words)*c,0){}
 U64*column(int j){return a.data()+size_t(j)*words;}
 const U64*column(int j)const{return a.data()+size_t(j)*words;}
 void flip(int c,int r){require(c>=0&&c<cols&&r>=0&&r<rows,"boundary index");column(c)[r/64]^=U64(1)<<(r%64);}
};
struct BinarySpan {
 int dimension,words,count=0;vector<U64>basis,work;vector<unsigned char>used;
 explicit BinarySpan(int n):dimension(n),words((n+63)/64),basis(size_t(n)*words,0),work(words),used(n,0){}
 bool add(const U64*p){
  std::copy(p,p+words,work.begin());
  for(int w=words-1;w>=0;--w)while(work[w]){
   int bit=64*w+63-__builtin_clzll(work[w]);require(bit<dimension,"binary vector overflow");
   U64*b=basis.data()+size_t(bit)*words;
   if(!used[bit]){used[bit]=1;std::copy(work.begin(),work.end(),b);++count;return true;}
   for(int z=0;z<=w;++z)work[z]^=b[z];
  }
  return false;
 }
};
int rank(const Matrix&m){BinarySpan span(m.rows);for(int c=0;c<m.cols;++c)span.add(m.column(c));return span.count;}
int pairing(const vector<U64>&a,const U64*b){int z=0;for(size_t j=0;j<a.size();++j)z^=__builtin_parityll(a[j]&b[j]);return z;}
vector<U64>cochain(const string&s,int n){
 require(s.size()>2&&s[0]=='0'&&s[1]=='x',"hex cochain prefix");vector<U64>out((n+63)/64,0);size_t bit=0;
 for(size_t i=s.size();i-->2;){char c=s[i];int v=c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1;require(v>=0,"hex cochain digit");for(int j=0;j<4;++j,++bit)if(v>>j&1){require(bit<size_t(n),"cochain out-of-range bit");out[bit/64]|=U64(1)<<(bit%64);}}
 return out;
}
bool bit(const vector<U64>&a,int i){require(i>=0&&size_t(i/64)<a.size(),"cochain bit index");return a[i/64]>>(i%64)&1;}

std::pair<vector<int>,int> components(int n,const vector<std::pair<int,int>>&edges){
 vector<vector<int>>graph(n);for(auto[u,v]:edges){require(u>=0&&u<n&&v>=0&&v<n,"component edge range");graph[u].push_back(v);graph[v].push_back(u);}
 vector<int>labels(n,-1);int count=0;std::deque<int>queue;
 for(int start=0;start<n;++start)if(labels[start]<0){labels[start]=count;queue.push_back(start);while(!queue.empty()){int v=queue.front();queue.pop_front();for(int w:graph[v])if(labels[w]<0){labels[w]=count;queue.push_back(w);}}++count;}
 return{std::move(labels),count};
}
using Chain=array<int,4>;
Chain empty_chain(){return Chain{-1,-1,-1,-1};}
void append_integer(string&s,int x){char buffer[32];auto p=std::to_chars(buffer,buffer+32,x);require(p.ec==std::errc(),"integer serialization");s.append(buffer,p.ptr);}
void append_array(string&s,const vector<int>&a,bool spaces=false){s+='[';for(size_t i=0;i<a.size();++i){if(i)s+=spaces?", ":",";append_integer(s,a[i]);}s+=']';}
string pretty_array(const vector<int>&a){string s;append_array(s,a,true);return s;}

struct Checked {
 Json actual;vector<int>f,ranks,betti;map<string,U64>equations;string literal_hash;
};
Checked check_record(const Json&record,int expected_arrows){
 auto profile=numbers(record.at("profile"));require(profile.size()==10,"ten-entry ambient profile");
 for(int x:profile)require(x>0,"positive full support");
 int64_t ambient=5;for(int x:profile)ambient+=x;
 if(expected_arrows>=0)require(ambient==expected_arrows,"ambient arrow budget");
 require(ambient<100000,"profile exceeds checker resource range");
 int A=profile[0],U=profile[1],B=profile[4],V=profile[5],C=profile[7],W=profile[8],D=profile[9];
 auto P=numbers(record.at("p")),Q=numbers(record.at("q")),R=numbers(record.at("r"));
 require(int64_t(A)*B==int64_t(P.size())&&int64_t(B)*C==int64_t(Q.size())&&int64_t(C)*D==int64_t(R.size()),"short-product dimensions");
 for(int x:P)require(x>=0&&x<U,"P output");for(int x:Q)require(x>=0&&x<V,"Q output");for(int x:R)require(x>=0&&x<W,"R output");
 require(int64_t(A)*V+int64_t(U)*C<INT_MAX&&int64_t(B)*W+int64_t(V)*D<INT_MAX,"component vertex bound");
 vector<std::pair<int,int>>edgesX,edgesY;
 for(int a=0;a<A;++a)for(int b=0;b<B;++b)for(int c=0;c<C;++c)edgesX.emplace_back(a*V+Q[b*C+c],A*V+P[a*B+b]*C+c);
 for(int b=0;b<B;++b)for(int c=0;c<C;++c)for(int d=0;d<D;++d)edgesY.emplace_back(b*W+R[c*D+d],B*W+Q[b*C+c]*D+d);
 auto[X,nX]=components(A*V+U*C,edgesX);auto[Y,nY]=components(B*W+V*D,edgesY);
 vector<int>shape{A,U,nX,1,B,V,nY,C,W,D};vector<int>source{0,1,2,3,4},target=source,local(5,0);array<vector<int>,25>hom;
 int position=0;
 for(int i=0;i<5;++i)for(int j=i+1;j<5;++j){int count=shape[position++];for(int k=0;k<count;++k){hom[i*5+j].push_back(source.size());source.push_back(i);target.push_back(j);local.push_back(k);}}
 int n=source.size();require(n<=65535,"literal category size resource bound");vector<int>T(size_t(n)*n,-1);
 auto product=[&](int a,int b)->int&{require(a>=0&&a<n&&b>=0&&b<n,"product argument range");return T[size_t(a)*n+b];};
 for(int a=0;a<n;++a){product(source[a],a)=a;product(a,target[a])=a;}
 for(int i=0;i<5;++i)for(int j=i+1;j<5;++j)for(int k=j+1;k<5;++k)for(int a:hom[i*5+j])for(int b:hom[j*5+k]){
  int x=local[a],y=local[b],z=-1;
  if(i==0&&j==1&&k==2)z=P[x*B+y];
  else if(i==1&&j==2&&k==3)z=Q[x*C+y];
  else if(i==2&&j==3&&k==4)z=R[x*D+y];
  else if(i==0&&j==1&&k==3)z=X[x*V+y];
  else if(i==0&&j==2&&k==3)z=X[A*V+x*C+y];
  else if(i==1&&j==2&&k==4)z=Y[x*W+y];
  else if(i==1&&j==3&&k==4)z=Y[B*W+x*D+y];
  else{require(i==0&&k==4,"unclassified literal product");z=0;}
  require(z>=0&&z<int(hom[i*5+k].size()),"literal composite range");product(a,b)=hom[i*5+k][z];
 }
 array<vector<int>,5>out_all,out;
 for(int a=0;a<n;++a){out_all[source[a]].push_back(a);if(a>=5)out[source[a]].push_back(a);}
 for(int a=0;a<n;++a){
  require(product(source[a],a)==a&&product(a,target[a])==a,"literal identity law");
  for(int b=0;b<n;++b){int c=product(a,b);require((c>=0)==(target[a]==source[b]),"typed product domain");if(c>=0)require(source[c]==source[a]&&target[c]==target[b],"typed product output");}
 }
 U64 associativity=0;
 for(int a=0;a<n;++a)for(int b:out_all[target[a]])for(int c:out_all[target[b]]){require(product(product(a,b),c)==product(a,product(b,c)),"literal associativity");++associativity;}
 array<vector<Chain>,5>chains;
 for(int v=0;v<5;++v){Chain q=empty_chain();q[0]=v;chains[0].push_back(q);}
 for(int a=5;a<n;++a){Chain q=empty_chain();q[0]=a;chains[1].push_back(q);}
 for(int d=2;d<=4;++d)for(auto q:chains[d-1])for(int a:out[target[q[d-2]]]){q[d-1]=a;chains[d].push_back(q);}
 vector<int>f;for(int d=0;d<=4;++d){require(std::is_sorted(chains[d].begin(),chains[d].end()),"lexicographic chain order");require(chains[d].size()<size_t(INT_MAX),"chain count range");f.push_back(chains[d].size());}
 for(auto&q:chains[4])require(out[target[q[3]]].empty(),"no degree-five simplex");
 vector<int>ix2(size_t(n)*n,-1);for(int j=0;j<f[2];++j)ix2[size_t(chains[2][j][0])*n+chains[2][j][1]]=j;
 auto index=[&](int degree,const Chain&q){
  if(degree==1){require(q[0]>=5&&q[0]<n,"one-chain index");return q[0]-5;}
  if(degree==2){int j=ix2[size_t(q[0])*n+q[1]];require(j>=0,"two-chain index");return j;}
  auto p=std::lower_bound(chains[degree].begin(),chains[degree].end(),q);require(p!=chains[degree].end()&&*p==q,"three-chain face index");return int(p-chains[degree].begin());
 };
 array<Matrix,5>boundary;
 for(int d=1;d<=4;++d){
  boundary[d]=Matrix(f[d-1],f[d]);
  for(int column=0;column<f[d];++column){auto q=chains[d][column];
   if(d==1){boundary[d].flip(column,source[q[0]]);boundary[d].flip(column,target[q[0]]);continue;}
   Chain first=empty_chain(),last=empty_chain();for(int j=0;j<d-1;++j){first[j]=q[j+1];last[j]=q[j];}
   boundary[d].flip(column,index(d-1,first));boundary[d].flip(column,index(d-1,last));
   for(int j=0;j<d-1;++j){Chain face=empty_chain();int composite=product(q[j],q[j+1]);require(composite>=5,"normalized inner face");for(int h=0;h<j;++h)face[h]=q[h];face[j]=composite;for(int h=j+1;h<d-1;++h)face[h]=q[h+1];boundary[d].flip(column,index(d-1,face));}
  }
 }
 U64 boundary_squares=0;
 for(int d=2;d<=4;++d){
  vector<U64>check(boundary[d-1].words,0);
  for(int column=0;column<f[d];++column){std::fill(check.begin(),check.end(),0);const U64*p=boundary[d].column(column);
   for(int w=0;w<boundary[d].words;++w){U64 bits=p[w];while(bits){int j=64*w+__builtin_ctzll(bits);bits&=bits-1;require(j<boundary[d-1].cols,"boundary composition row");const U64*other=boundary[d-1].column(j);for(size_t k=0;k<check.size();++k)check[k]^=other[k];}}
   require(std::all_of(check.begin(),check.end(),[](U64 x){return x==0;}),"boundary squared");++boundary_squares;
  }
 }
 vector<int>ranks{0};for(int d=1;d<=4;++d)ranks.push_back(rank(boundary[d]));ranks.push_back(0);vector<int>betti;
 for(int d=0;d<=4;++d){int b=f[d]-ranks[d]-ranks[d+1];require(b>=0,"negative Betti number");betti.push_back(b);}
 require(numbers(record.at("f_vector"))==f,"recorded nerve f-vector");require(record.at("b2").num()==betti[2]&&record.at("b3").num()==betti[3],"recorded Betti numbers");require(betti[0]==1&&betti[1]==0&&betti[4]==1,"source top-homology condition");
 const string&reason=record.at("reason").str();
 require((betti[3]>0&&reason=="H3_positive")||(betti[3]==0&&betti[2]==0&&reason=="H2_zero")||(betti[3]==0&&betti[2]>0&&reason=="all_squares_zero"),"pruning predicate and priority");
 Json actual=Json::obj();actual["actual_hom_profile"]=integers(shape);actual["f_vector"]=integers(f);actual["boundary_ranks"]=integers(vector<int>(ranks.begin()+1,ranks.begin()+5));actual["betti"]=integers(betti);
 actual["associativity_equations"]=Json(int64_t(associativity));actual["boundary_square_equations"]=Json(int64_t(boundary_squares));map<string,U64>equations{{"associativity_equations",associativity},{"boundary_square_equations",boundary_squares}};
 if(reason=="all_squares_zero"){
  const Json&certificate=record.at("square_certificate");require(certificate.at("kind").str()=="H2_basis_and_square_primitives_F2","square certificate kind");const auto&basis=certificate.at("cochains").items();require(int(basis.size())==betti[2],"complete H2 basis length");
  Matrix coboundaries(f[2],f[1]);
  for(int c=0;c<f[2];++c){const U64*p=boundary[2].column(c);for(int w=0;w<boundary[2].words;++w){U64 x=p[w];while(x){int j=64*w+__builtin_ctzll(x);x&=x-1;coboundaries.flip(j,c);}}}
  BinarySpan span(f[2]);for(int j=0;j<f[1];++j)span.add(coboundaries.column(j));require(span.count==ranks[2],"coboundary transpose rank");int base_rank=span.count;
  U64 cocycles=0,primitives=0;
  for(const auto&item:basis){auto alpha=cochain(item.at("alpha").str(),f[2]);auto primitive=cochain(item.at("square_primitive").str(),f[3]);
   for(int j=0;j<f[3];++j){require(pairing(alpha,boundary[3].column(j))==0,"basis element cocycle");++cocycles;}
   for(int j=0;j<f[4];++j){const auto&q=chains[4][j];int left=ix2[size_t(q[0])*n+q[1]],right=ix2[size_t(q[2])*n+q[3]];require(left>=0&&right>=0,"Alexander-Whitney pair indices");int cup=bit(alpha,left)&&bit(alpha,right);require(pairing(primitive,boundary[4].column(j))==cup,"square primitive equation");++primitives;}
   require(span.add(alpha.data()),"H2 basis independent modulo coboundaries");
  }
  require(span.count==base_rank+betti[2],"complete H2 quotient basis rank");Json checks=Json::obj();checks["square_basis_classes"]=Json(int64_t(betti[2]));checks["cocycle_equations"]=Json(int64_t(cocycles));checks["primitive_equations"]=Json(int64_t(primitives));checks["basis_rank_checks"]=Json(int64_t(1));actual["square_certificate_checks"]=checks;
  equations["square_basis_classes"]=betti[2];equations["cocycle_equations"]=cocycles;equations["primitive_equations"]=primitives;equations["basis_rank_checks"]=1;
 }
 // This field order intentionally agrees with the independently authored
 // Python literal-category serialization, allowing exact digest comparisons.
 string literal="{\"source\":";append_array(literal,source);literal+=",\"target\":";append_array(literal,target);literal+=",\"chronological_table\":[";
 for(int a=0;a<n;++a){if(a)literal+=',';literal+='[';for(int b=0;b<n;++b){if(b)literal+=',';append_integer(literal,product(a,b));}literal+=']';}literal+="]}";string literal_hash=sha(literal);actual["literal_category_sha256"]=Json(literal_hash);
 return{std::move(actual),std::move(f),vector<int>(ranks.begin()+1,ranks.begin()+5),std::move(betti),std::move(equations),std::move(literal_hash)};
}

int main(int argc,char**argv){
 try{
  vector<fs::path>sources;fs::path output,details;int expected=-1;
  for(int i=1;i<argc;++i){string x=argv[i];if(x=="--out"||x=="--records"||x=="--expected-arrows"){require(i+1<argc,"missing option argument");string value=argv[++i];if(x=="--out")output=value;else if(x=="--records")details=value;else expected=std::stoi(value);}else{require(!x.empty()&&x[0]!='-',"unknown option");sources.emplace_back(x);}}
  require(!sources.empty()&&!output.empty(),"usage: check_universal_short_prunes SOURCES... --out RESULT.json [--expected-arrows N] [--records DETAIL.tsv.gz]");
  auto start=std::chrono::steady_clock::now();U64 total=0;map<string,U64>reasons,equations;map<vector<int>,U64>profiles;Json inputs=Json::arr();Sha ordered;
  gzFile detail=nullptr;
  if(!details.empty()){if(!details.parent_path().empty())fs::create_directories(details.parent_path());detail=gzopen(details.c_str(),"wb");require(detail,"detail output open");const char*header="source_index\tline\tf_vector\tboundary_ranks\tbetti\tliteral_sha256\treason\n";require(gzputs(detail,header)>0,"detail header write");}
  for(size_t source_index=0;source_index<sources.size();++source_index){
   const auto&path=sources[source_index];gzFile file=gzopen(path.c_str(),"rb");require(file,"prune input open");array<char,65536>buffer{};string pending;U64 count=0;
   while(gzgets(file,buffer.data(),buffer.size())){
    pending+=buffer.data();require(pending.size()<=16777216,"record resource limit");if(pending.empty()||pending.back()!='\n')continue;
    Json record=Parser(pending).parse();Checked actual=check_record(record,expected);pending.clear();++count;++total;
    string reason=record.at("reason").str();++reasons[reason];++profiles[numbers(record.at("profile"))];for(auto&[key,n]:actual.equations)equations[key]+=n;
    Json joined=Json::obj();joined["source_index"]=Json(int64_t(source_index));joined["line"]=Json(int64_t(count));joined["short_record"]=record;joined["independent"]=actual.actual;string serialized=joined.dump();serialized+='\n';ordered.update(serialized);
    if(detail){string line=std::to_string(source_index)+'\t'+std::to_string(count)+'\t'+pretty_array(actual.f)+'\t'+pretty_array(actual.ranks)+'\t'+pretty_array(actual.betti)+'\t'+actual.literal_hash+'\t'+reason+'\n';require(gzwrite(detail,line.data(),line.size())==int(line.size()),"detail record write");}
    if(count%100000==0)std::cerr<<"verified "<<path.filename().string()<<' '<<count<<" records\n";
   }
   require(pending.empty(),"unterminated final record");int error=0;gzerror(file,&error);require((error==Z_OK||error==Z_STREAM_END)&&gzeof(file),"gzip CRC or EOF");require(gzclose(file)==Z_OK,"gzip input close");Json input=Json::obj();input["path"]=Json(path.string());input["sha256"]=Json(file_sha(path));input["records"]=Json(int64_t(count));inputs.list.push_back(std::move(input));
  }
  if(detail)require(gzclose(detail)==Z_OK,"detail gzip close");
  Json result=Json::obj();result["status"]=Json("PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE");result["records"]=Json(int64_t(total));Json why=Json::obj(),eq=Json::obj(),counts=Json::arr();
  for(auto&[key,n]:reasons)why[key]=Json(int64_t(n));for(auto&[key,n]:equations)eq[key]=Json(int64_t(n));for(auto&[profile,n]:profiles){Json row=Json::obj();row["profile"]=integers(profile);row["records"]=Json(int64_t(n));counts.list.push_back(std::move(row));}
  result["reasons"]=std::move(why);result["profile_counts"]=std::move(counts);result["equations"]=std::move(eq);result["inputs"]=std::move(inputs);result["ordered_record_and_literal_comparison_sha256"]=Json(ordered.finish());result["checker_sha256"]=Json(file_sha(fs::path(__FILE__)));result["seconds"]=Json::number(std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
  result["scope_note"]=Json("Certifies each supplied prune and its exact recorded predicate. Completeness of PQR enumeration is a separate scope obligation.");result["implementation"]=Json("Standalone C++ BFS, literal typed category, full normalized nerve, all boundary squares/ranks, complete H2 basis and square primitives; no producer imports.");
  if(!details.empty()){Json detail_info=Json::obj();detail_info["path"]=Json(details.string());detail_info["sha256"]=Json(file_sha(details));result["per_record_receipt"]=std::move(detail_info);}
  if(!output.parent_path().empty())fs::create_directories(output.parent_path());std::ofstream out(output);require(bool(out),"receipt output open");out<<result.dump()<<'\n';out.close();require(bool(out),"receipt write");std::cout<<"{\"status\":\"PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE\",\"records\":"<<total<<",\"seconds\":"<<result.at("seconds").real<<"}\n";
  return 0;
 }catch(const std::exception&e){std::cerr<<"FAILED: "<<e.what()<<'\n';return 1;}
}
