#!/usr/bin/env python3
"""Separate256-pair literal checker; frozen17 and P5-only18 checkers unchanged."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
oldpath=C/'check_literal_bisets_word.cpp';old=oldpath.read_text();t=old;changes=[]
def rep(a,b):
 global t
 assert t.count(a)==1,(a[:100],t.count(a));t=t.replace(a,b);changes.append({'old':a,'new':b})
rep('// Independent literal checker for arbitrary two-object tables, 11..17 arrows.',
    '// Independent literal checker for two-object tables through18 arrows, up to256 normalized pairs.')
rep('struct LargeSpan {',r'''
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
struct LargeSpan {''')
rep('n>=11&&n<=17&&','n>=11&&n<=18&&')
rep('check(pairs.size()<=128,"pair bound");','check(pairs.size()<=256,"wide pair bound");')
rep('Span d2,d3,delta1;std::vector<U128> coboundaries(n-k,0);',
    'Span d2;WideSpan d3,delta1;std::vector<WideWord> coboundaries(n-k);')
rep('if((v>>i)&1)coboundaries[i]^=U128(1)<<j;',
    'if((v>>i)&1)flip(coboundaries[i],j);')
rep('for(U128 v:coboundaries)delta1.add(v);','for(auto v:coboundaries)delta1.add(v);')
rep('U128 alpha_word=alpha.empty()?0:alpha[0];if(alpha.size()>1)alpha_word|=U128(alpha[1])<<64;',
    'WideWord alpha_word{};check(alpha.size()<=4,"wide alpha capacity");for(size_t i=0;i<alpha.size();++i)alpha_word[i]=alpha[i];')
rep('int ab=T[b*n+a],bc=T[c*n+b];U128 boundary=(U128(1)<<ix2[b*n+c])^(U128(1)<<ix2[a*n+b]);\n            if(ab>=k)boundary^=U128(1)<<ix2[ab*n+c];if(bc>=k)boundary^=U128(1)<<ix2[a*n+bc];',
    'int ab=T[b*n+a],bc=T[c*n+b];WideWord boundary{};flip(boundary,ix2[b*n+c]);flip(boundary,ix2[a*n+b]);\n            if(ab>=k)flip(boundary,ix2[ab*n+c]);if(bc>=k)flip(boundary,ix2[a*n+bc]);')
rep('check((__builtin_parityll(uint64_t(boundary&alpha_word))^__builtin_parityll(uint64_t((boundary&alpha_word)>>64)))==0,"alpha cocycle");',
    'check(dot(boundary,alpha_word)==0,"alpha cocycle");')
new=C/'check_literal_bisets18_wide.cpp';new.write_text(t)
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
(out/'literal_checker_source_derivation.json').write_text(json.dumps({
 'status':'SEPARATE_WIDE_LITERAL_SOURCE_DERIVATION','old_path':str(oldpath),
 'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_path':str(new),
 'new_sha256':hashlib.sha256(t.encode()).hexdigest(),'changes':changes,
 'scope_note':'Literal equations unchanged; normalized2-cochains widened to256 bits. Degree4 word equations still cover every final arrow with n<=18.'},indent=2)+'\n')
print(json.dumps({'status':'WIDE_LITERAL_SOURCE_READY','sha256':hashlib.sha256(t.encode()).hexdigest()}))
