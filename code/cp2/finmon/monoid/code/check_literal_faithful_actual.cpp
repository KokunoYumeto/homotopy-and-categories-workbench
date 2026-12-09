// Independent literal checker for two-object tables through18 arrows, up to256 normalized pairs.
// Allocation-free checks and exact word-parallel degree-four equations, from the
// root project checker. Every literal equation and homology condition is retained.
// No producer data structures or action enumeration code are imported.
// Independent check of literal finite-category and cup certificates.
// No code is imported from the search engine or its cup producer.
// Chronological chains [a,b,...] have composite b after a = T[b*n+a].
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <zlib.h>
using U128=__uint128_t;
void check(bool b,const char*msg){if(!b)throw std::runtime_error(msg);}
int leading(U128 x){uint64_t hi=x>>64;return hi?127-__builtin_clzll(hi):63-__builtin_clzll(uint64_t(x));}
struct Span {
    std::array<U128,128> p{};int rank=0;
    bool add(U128 v){while(v){int i=leading(v);if(!p[i]){p[i]=v;++rank;return true;}v^=p[i];}return false;}
    bool contains(U128 v)const{while(v){int i=leading(v);if(!p[i])return false;v^=p[i];}return true;}
};

using WideWord=std::array<uint64_t,4>;
void flip(WideWord&v,int i){check(i>=0&&i<256,"wide cochain bit");v[i/64]^=uint64_t(1)<<(i%64);}
int dot(const WideWord&a,const WideWord&b){int x=0;for(int i=0;i<4;++i)x^=__builtin_parityll(a[i]&b[i]);return x;}
struct WideSpan {
 std::array<WideWord,256>p{};int rank=0;
 bool add(WideWord v){for(int w=3;w>=0;--w)while(v[w]){
  int i=64*w+63-__builtin_clzll(v[w]);
  if(!p[i][w]){p[i]=v;++rank;return true;}
  for(int j=0;j<=w;++j)v[j]^=p[i][j];
 }return false;}
 bool contains(WideWord v)const{for(int w=3;w>=0;--w)while(v[w]){
  int i=64*w+63-__builtin_clzll(v[w]);if(!p[i][w])return false;
  for(int j=0;j<=w;++j)v[j]^=p[i][j];
 }return true;}
};
struct LargeSpan {
    int rank=0,words;std::vector<std::vector<uint64_t>> p;
    explicit LargeSpan(int n):words((n+63)/64),p(n){}
    void add(std::vector<uint64_t> row){
        for(int w=words-1;w>=0;--w)while(row[w]){
            int b=64*w+63-__builtin_clzll(row[w]);
            if(p[b].empty()){p[b]=std::move(row);++rank;return;}
            for(int i=0;i<=w;++i)row[i]^=p[b][i];
        }
    }
};
std::vector<uint64_t> decode(const std::string&s,int n){
    check(s.size()>=3&&s.substr(0,2)=="0x","hex prefix");
    std::vector<uint64_t> v((n+63)/64,0);int bit=0;
    for(size_t i=s.size();i-->2;){
        char c=s[i];int x=c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1;check(x>=0,"hex digit");
        for(int j=0;j<4;++j,++bit)if((x>>j)&1){check(bit<n,"hex overflow");v[bit/64]|=1ull<<(bit%64);}
    }
    return v;
}
int get(const std::vector<uint64_t>&v,int i){check(i>=0&&size_t(i/64)<v.size(),"cochain index");return (v[i/64]>>(i%64))&1;}
std::vector<std::string> fields(const std::string&line){std::vector<std::string> a;std::stringstream in(line);std::string s;while(std::getline(in,s,'\t'))a.push_back(s);return a;}

int main(int argc,char**argv){
    if(argc!=2){std::cerr<<"usage: check_linear17 CERTIFICATES.tsv.gz\n";return 2;}
    gzFile file=gzopen(argv[1],"rb");check(file!=nullptr,"gzip open");
    std::array<char,16384> buffer{};check(gzgets(file,buffer.data(),buffer.size())!=nullptr,"header");
    check(std::string(buffer.data())=="source\ttarget\tcomposition\treason\talpha\tprimitive\n","header format");
    uint64_t records=0,associativity=0,cocycle_checks=0,primitive_checks=0,zero=0,positive3=0,survivors=0;
    while(gzgets(file,buffer.data(),buffer.size())){
        std::string line(buffer.data());check(!line.empty()&&line.back()=='\n',"truncated/oversize record");line.pop_back();
        auto f=fields(line);check(f.size()==6,"field count");
        int n=f[0].size(),k=2;check(n>=11&&n<=19&&f[1].size()==size_t(n)&&f[2].size()==size_t(n*n),"table dimensions");
        std::vector<int> s(n),t(n),T(n*n),par(k);std::iota(par.begin(),par.end(),0);
        auto find=[&](int a){while(par[a]!=a)a=par[a];return a;};
        for(int a=0;a<n;++a){s[a]=f[0][a]-'0';t[a]=f[1][a]-'0';check(s[a]>=0&&s[a]<k&&t[a]>=0&&t[a]<k,"objects");if(a<k)check(s[a]==a&&t[a]==a,"identities first");par[find(s[a])]=find(t[a]);}
        for(int p=0;p<n*n;++p)T[p]=f[2][p]=='.'?-1:f[2][p]-'0';
        for(int a=0;a<n;++a)for(int b=0;b<n;++b){
            int c=T[a*n+b];check((c>=0)==(s[a]==t[b]),"typed domain");
            if(c>=0)check(c<n&&s[c]==s[b]&&t[c]==t[a],"typed output");
        }
        for(int a=0;a<n;++a){
            check(T[a*n+s[a]]==a&&T[t[a]*n+a]==a,"identity laws");
            for(int b=0;b<n;++b)if(s[a]==t[b])for(int c=0;c<n;++c)if(s[b]==t[c]){
                check(T[T[a*n+b]*n+c]==T[a*n+T[b*n+c]],"associativity");++associativity;
            }
        }
        check(find(0)==find(1),"connectedness");
        std::vector<std::array<int,2>> pairs;std::vector<std::array<int,3>> triples;
        std::vector<int> ix2(n*n,-1),ix3(n*n*n,-1);
        for(int a=k;a<n;++a)for(int b=k;b<n;++b)if(t[a]==s[b]){ix2[a*n+b]=pairs.size();pairs.push_back({a,b});}
        check(pairs.size()<=256,"wide pair bound");
        Span d2;WideSpan d3,delta1;std::vector<WideWord> coboundaries(n-k);
        for(size_t j=0;j<pairs.size();++j){auto [a,b]=pairs[j];int c=T[b*n+a];U128 v=(U128(1)<<(a-k))^(U128(1)<<(b-k));if(c>=k)v^=U128(1)<<(c-k);d2.add(v);
            for(int i=0;i<n-k;++i)if((v>>i)&1)flip(coboundaries[i],j);
        }
        for(auto v:coboundaries)delta1.add(v);
        check(n-2*k+1-d2.rank==0,"H1=0");
        auto alpha=decode(f[4],pairs.size());
        WideWord alpha_word{};check(alpha.size()<=4,"wide alpha capacity");for(size_t i=0;i<alpha.size();++i)alpha_word[i]=alpha[i];
        for(auto [a,b]:pairs)for(int c=k;c<n;++c)if(t[b]==s[c]){
            int ab=T[b*n+a],bc=T[c*n+b];WideWord boundary{};flip(boundary,ix2[b*n+c]);flip(boundary,ix2[a*n+b]);
            if(ab>=k)flip(boundary,ix2[ab*n+c]);if(bc>=k)flip(boundary,ix2[a*n+bc]);
            d3.add(boundary);check(dot(boundary,alpha_word)==0,"alpha cocycle");++cocycle_checks;
            ix3[(a*n+b)*n+c]=triples.size();triples.push_back({a,b,c});
        }
        check(int(pairs.size())-d2.rank-d3.rank==1,"H2=1");
        check(!delta1.contains(alpha_word),"nonboundary generator");
        int reason=std::stoi(f[3]);check(reason==2||reason==3||reason==4,"actual collage reason");
        std::vector<uint64_t> primitive;
        if(reason==2)primitive=decode(f[5],triples.size());else check(f[5]=="-","no primitive");
        LargeSpan d4(triples.size()),augmented(triples.size()+1);
        if(reason==2){
            // W[a,b] is the full third-argument mask of w(a,b,-).
            // Pullback along d -> cd is computed by disjoint inverse fibers.
            // Thus the single word equality below is exactly every scalar
            // normalized bar equation delta(w)(a,b,c,d)=u(a,b)u(c,d).
            std::vector<uint32_t> W(n*n,0),Urow(n,0),domain(n,0),fiber(n*n,0);
            for(size_t j=0;j<pairs.size();++j){auto [a,b]=pairs[j];if(get(alpha,j))Urow[a]|=uint32_t(1)<<b;}
            for(size_t j=0;j<triples.size();++j){auto [a,b,c]=triples[j];if(get(primitive,j))W[a*n+b]|=uint32_t(1)<<c;}
            for(int c=k;c<n;++c)for(int d=k;d<n;++d)if(t[c]==s[d]){
                domain[c]|=uint32_t(1)<<d;
                int cd=T[d*n+c];if(cd>=k)fiber[c*n+cd]|=uint32_t(1)<<d;
            }
            for(auto [a,b,c]:triples){
                int ab=T[b*n+a],bc=T[c*n+b];
                uint32_t v=W[b*n+c];
                if(ab>=k){check(ix2[ab*n+c]>=0,"first inner face pair");v^=W[ab*n+c];}
                if(bc>=k){check(ix2[a*n+bc]>=0,"second inner face pair");v^=W[a*n+bc];}
                uint32_t z=W[a*n+b];
                if((z>>c)&1)v^=domain[c];
                while(z){int j=__builtin_ctz(z);z&=z-1;v^=fiber[c*n+j];}
                uint32_t rhs=get(alpha,ix2[a*n+b])?Urow[c]:0;
                check(v==rhs,"all literal square equations in word");
                primitive_checks+=__builtin_popcount(domain[c]);
            }
        }else{
        for(auto [a,b,c]:triples)for(int d=k;d<n;++d)if(t[c]==s[d]){
            std::array<int,5> face{};int nf=2;face[0]=ix3[(b*n+c)*n+d];face[1]=ix3[(a*n+b)*n+c];
            int ab=T[b*n+a],bc=T[c*n+b],cd=T[d*n+c];
            if(ab>=k)face[nf++]=ix3[(ab*n+c)*n+d];
            if(bc>=k)face[nf++]=ix3[(a*n+bc)*n+d];
            if(cd>=k)face[nf++]=ix3[(a*n+b)*n+cd];
            for(int z=0;z<nf;++z)check(face[z]>=0&&size_t(face[z])<triples.size(),"boundary face");
            if(reason==2){int v=0;for(int z=0;z<nf;++z)v^=get(primitive,face[z]);check(v==(get(alpha,ix2[a*n+b])&get(alpha,ix2[c*n+d])),"literal square primitive");++primitive_checks;}
            else{std::vector<uint64_t> row(augmented.words,0);for(int z=0;z<nf;++z)row[face[z]/64]^=1ull<<(face[z]%64);auto coefficients=row;coefficients.resize(d4.words);d4.add(std::move(coefficients));if(get(alpha,ix2[a*n+b])&get(alpha,ix2[c*n+d]))row[triples.size()/64]^=1ull<<(triples.size()%64);augmented.add(std::move(row));}
        }
        }
        if(reason==2)++zero;
        else if(reason==3){check(int(triples.size())-d3.rank-d4.rank>0,"positive actual H3");++positive3;}else{check(augmented.rank==d4.rank+1,"nonzero square augmented rank");++survivors;}
        ++records;
    }
    int error=0;gzerror(file,&error);check(error==Z_OK||error==Z_STREAM_END,"gzip CRC/end error");check(gzeof(file),"gzip EOF");check(gzclose(file)==Z_OK,"gzip close");
    std::cout<<"{\"status\":\"PASS\",\"records\":"<<records<<",\"square_zero\":"<<zero
             <<",\"positive_H3\":"<<positive3<<",\"unexcluded_records\":"<<survivors
             <<",\"associativity_equations\":"<<associativity<<",\"cocycle_equations\":"<<cocycle_checks
             <<",\"primitive_equations\":"<<primitive_checks<<"}\n";
}
