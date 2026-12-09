// Typed five-object adaptation by FINMON_CP2/acyclic_models; original algorithm retained.
// Adapted FINMON cup producer; namespace isolation, embedded use, fresh run.
#ifndef FINMON_CP2_ACYCLIC_CUP_PRODUCER
#define FINMON_CP2_ACYCLIC_CUP_PRODUCER
// Exact17-arrow specialization; sole algorithmic change is input-size guard.
// Generic exact verifier/producer for normalized finite-category cups over F2.
// Input: source<TAB>target<TAB>composition, identities first, '.' undefined,
// all arrow labels encoded as the single character '0'+label.
// No Python generator/checker or monoid/action routines are imported.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

namespace cup_producer {
using namespace std;
using Word=array<uint64_t,32>;
static void toggle(Word&v,int p){assert(p>=0&&p<2048);v[p/64]^=uint64_t(1)<<(p%64);}
static int pairing(const Word&a,const Word&b,int words){int z=0;for(int j=0;j<words;++j)z^=__builtin_parityll(a[j]&b[j]);return z;}
struct RowBasis {
    int n,words,rank=0;vector<Word>piv;
    explicit RowBasis(int n_):n(n_),words((n+63)/64),piv(n_){assert(words<=32);}
    bool insert(Word v){
        for(int w=words-1;w>=0;--w)while(v[w]){
            int p=64*w+63-__builtin_clzll(v[w]);
            if(!piv[p][w]){piv[p]=v;++rank;return true;}
            for(int j=0;j<=w;++j)v[j]^=piv[p][j];
        }return false;
    }
};
struct LinearSystem {
    int n,words,rank=0;bool inconsistent=false;
    vector<Word>piv;vector<unsigned char>rhs;
    explicit LinearSystem(int n_):n(n_),words((n+63)/64),piv(n_),rhs(n_){assert(words<=32);}
    void insert(Word v,int b){
        for(int w=words-1;w>=0;--w)while(v[w]){
            int p=64*w+63-__builtin_clzll(v[w]);
            if(!piv[p][w]){piv[p]=v;rhs[p]=b;++rank;return;}
            for(int j=0;j<=w;++j)v[j]^=piv[p][j];b^=rhs[p];
        }if(b)inconsistent=true;
    }
    Word solution()const{
        assert(!inconsistent);Word v{};
        for(int p=0;p<n;++p)if(piv[p][p/64]&&(pairing(piv[p],v,words)^rhs[p]))toggle(v,p);
        return v;
    }
};
static string hexword(const Word&v,int n){
    static const char*d="0123456789abcdef";string ans;
    for(int j=(n+3)/4-1;j>=0;--j){int x=(v[(4*j)/64]>>((4*j)%64))&15;if(x||!ans.empty())ans.push_back(d[x]);}
    return "0x"+(ans.empty()?string("0"):ans);
}
struct Result {
    int reason=0,components=0,h1=-1,h2=-1,h3=-1;
    int n1=0,n2=0,n3=0,n4=0,r1=0,r2=0,r3=0,r4=0;
    uint64_t triples=0,cocycle_equations=0,primitive_equations=0;
    Word u{},primitive{};
};

static Result verify_category(const vector<vector<int>>&T,const vector<int>&src,
                              const vector<int>&dst,int k){
    int n=T.size();assert(n<=32&&k>=2&&k<=n);Result out;
    vector<int>parent(k);iota(parent.begin(),parent.end(),0);
    auto root=[&](int a){while(parent[a]!=a)a=parent[a];return a;};
    for(int a=0;a<n;++a){
        assert(src[a]>=0&&src[a]<k&&dst[a]>=0&&dst[a]<k);
        if(a<k)assert(src[a]==a&&dst[a]==a);
        assert(T[a][src[a]]==a&&T[dst[a]][a]==a);
        parent[root(src[a])]=root(dst[a]);
        for(int b=0;b<n;++b){
            assert((T[a][b]>=0)==(src[a]==dst[b]));
            if(T[a][b]<0)continue;
            assert(T[a][b]<n&&src[T[a][b]]==src[b]&&dst[T[a][b]]==dst[a]);
            for(int c=0;c<n;++c)if(src[b]==dst[c]){
                assert(T[T[a][b]][c]==T[a][T[b][c]]);++out.triples;
            }
        }
    }
    for(int a=0;a<k;++a)if(root(a)==a)++out.components;
    out.r1=k-out.components;out.n1=n-k;
    if(out.components!=1){out.reason=0;return out;}
    vector<array<int,2>>c2;vector<array<int,3>>c3;
    vector<array<int,5>>bound3;vector<int>ix2(n*n,-1),ix3(n*n*n,-1);
    for(int a=k;a<n;++a)for(int b=k;b<n;++b)if(dst[a]==src[b]){
        ix2[a*n+b]=c2.size();c2.push_back({a,b});
    }
    out.n2=c2.size();RowBasis d2(out.n1);vector<Word>coboundary_columns(out.n1);
    for(int i=0;i<out.n2;++i){auto c=c2[i];Word v{};
        toggle(v,c[0]-k);toggle(v,c[1]-k);int z=T[c[1]][c[0]];assert(z>=0);
        if(z>=k)toggle(v,z-k);d2.insert(v);
        for(int j=0;j<out.n1;++j)if((v[j/64]>>(j%64))&1)toggle(coboundary_columns[j],i);
    }
    out.r2=d2.rank;out.h1=out.n1-out.r1-out.r2;
    if(out.h1){out.reason=0;return out;}
    RowBasis d3(out.n2);
    for(auto c:c2)for(int z=k;z<n;++z)if(dst[c[1]]==src[z]){
        ix3[(c[0]*n+c[1])*n+z]=c3.size();c3.push_back({c[0],c[1],z});
        array<int,5>f{};int nf=0;
        f[nf++]=ix2[c[1]*n+z];f[nf++]=ix2[c[0]*n+c[1]];
        int p=T[c[1]][c[0]];if(p>=k)f[nf++]=ix2[p*n+z];
        p=T[z][c[1]];if(p>=k)f[nf++]=ix2[c[0]*n+p];
        f[4]=nf;bound3.push_back(f);Word v{};for(int j=0;j<nf;++j)toggle(v,f[j]);d3.insert(v);
    }
    out.n3=c3.size();assert(out.n3<=2048);out.r3=d3.rank;
    out.h2=out.n2-out.r2-out.r3;
    if(out.h2!=1){out.reason=1;return out;}
    RowBasis coboundaries(out.n2);for(auto v:coboundary_columns)coboundaries.insert(v);
    bool found=false;
    for(int f=0;f<out.n2&&!found;++f)if(!d3.piv[f][f/64]){
        Word u{};toggle(u,f);
        for(int p=0;p<out.n2;++p)if(d3.piv[p][p/64]&&pairing(d3.piv[p],u,d3.words))toggle(u,p);
        if(coboundaries.insert(u)){out.u=u;found=true;}
    }assert(found);
    auto ub=[&](int i){assert(i>=0&&i<out.n2);return int((out.u[i/64]>>(i%64))&1);};
    for(auto f:bound3){int value=0;for(int j=0;j<f[4];++j)value^=ub(f[j]);assert(!value);++out.cocycle_equations;}
    LinearSystem system(out.n3);
    auto degree4=[&](auto operation){
        for(auto c:c3)for(int d=k;d<n;++d)if(dst[c[2]]==src[d]){
            array<int,5>f{};int nf=0;
            f[nf++]=ix3[(c[1]*n+c[2])*n+d];f[nf++]=ix3[(c[0]*n+c[1])*n+c[2]];
            int z=T[c[1]][c[0]];if(z>=k)f[nf++]=ix3[(z*n+c[2])*n+d];
            z=T[c[2]][c[1]];if(z>=k)f[nf++]=ix3[(c[0]*n+z)*n+d];
            z=T[d][c[2]];if(z>=k)f[nf++]=ix3[(c[0]*n+c[1])*n+z];
            int square=ub(ix2[c[0]*n+c[1]])&ub(ix2[c[2]*n+d]);
            operation(f,nf,square);
        }
    };
    degree4([&](const array<int,5>&f,int nf,int square){Word v{};for(int j=0;j<nf;++j)toggle(v,f[j]);system.insert(v,square);++out.n4;});
    out.r4=system.rank;out.h3=out.n3-out.r3-out.r4;assert(out.h3>=0);
    if(system.inconsistent){out.reason=out.h3?3:4;return out;}
    out.reason=2;out.primitive=system.solution();
    degree4([&](const array<int,5>&f,int nf,int square){int value=0;for(int j=0;j<nf;++j)value^=(out.primitive[f[j]/64]>>(f[j]%64))&1;assert(value==square);++out.primitive_equations;});
    return out;
}

}
#endif
