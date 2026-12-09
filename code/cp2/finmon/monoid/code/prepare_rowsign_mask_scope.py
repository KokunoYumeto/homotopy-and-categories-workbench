#!/usr/bin/env python3
"""Exact candidate-mask optimization of the controlled fixed-order scope DFS."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
oldpath=CODE/'triangular18_rowsign_streaming_scope_check.cpp';old=oldpath.read_text();text=old;changes=[]
def rep(a,b):
 global text
 assert text.count(a)==1,(a[:120],text.count(a));text=text.replace(a,b);changes.append({'old':a,'new':b})
rep('// Separate streaming row-sign refinement of the oriented18 scope checker. Actor maps are found',
    '// Exact candidate-mask version of the controlled streaming row-sign scope checker. Actor maps are found')
needle='vector<vector<int>>conj;for(int p:autos)'
helper=r'''// Exact masks for products involving the next assigned image. These are
 // memoized equations, not a new pruning rule; clearing the cache only
 // causes exact recomputation. The outside source census is unchanged.
 using Mask=vector<uint64_t>;int words=(E+63)/64;Mask all(words,~uint64_t(0));
 if(E%64)all.back()=(uint64_t(1)<<(E%64))-1;
 unordered_map<uint64_t,Mask>relation_cache;
 size_t cache_limit=max<size_t>(1,min<size_t>(4096,(16u<<20)/(sizeof(uint64_t)*words)));
 auto relation=[&](int side,int a,int out)->const Mask&{
  ck(side>=0&&side<=2&&a>=0&&a<E&&out>=0&&out<=E,"relation-mask key");
  uint64_t key=(uint64_t(side)*E+a)*(uint64_t(E)+1)+out;
  auto it=relation_cache.find(key);if(it!=relation_cache.end())return it->second;
  Mask bits(words);
  for(int f=0;f<E;++f){int value=side==0?reverse_prod(f,a):side==1?reverse_prod(a,f):reverse_prod(f,f);
   if(value==(out==E?f:out))bits[f/64]|=uint64_t(1)<<(f%64);
  }
  if(relation_cache.size()>=cache_limit)relation_cache.clear();
  return relation_cache.emplace(key,move(bits)).first->second;
 };
 vector<vector<int>>conj;for(int p:autos)'''
rep(needle,helper)
old_dfs='''if(k<N){for(int f=0;f<E;++f){v[k]=f;bool ok=true;for(int a=0;a<=k&&ok;++a)for(int b=0;b<=k;++b)if(T[a][b]<=k&&reverse_prod(v[b],v[a])!=v[T[a][b]]){ok=false;break;}if(ok)dfs(k+1);}return;}'''
new_dfs=r'''if(k<N){
  // If two older images multiply to this element, its image is forced.
  int forced=-1;
  for(int a=0;a<k;++a)for(int b=0;b<k;++b)if(T[a][b]==k){
   int value=reverse_prod(v[b],v[a]);if(forced>=0&&forced!=value)return;forced=value;
  }
  auto scalar_ok=[&](int f){v[k]=f;for(int a=0;a<=k;++a)for(int b=0;b<=k;++b)
   if(T[a][b]<=k&&reverse_prod(v[b],v[a])!=v[T[a][b]])return false;return true;};
  if(forced>=0){if(scalar_ok(forced))dfs(k+1);return;}
  Mask possible=all;
  auto intersect=[&](const Mask&bits){bool any=false;for(int w=0;w<words;++w){possible[w]&=bits[w];any=any||possible[w]!=0;}return any;};
  int square=T[k][k];
  if(square<=k&&!intersect(relation(2,0,square==k?E:v[square])))return;
  for(int a=1;a<k;++a){
   int left=T[a][k],right=T[k][a];
   if(left<=k&&!intersect(relation(0,v[a],left==k?E:v[left])))return;
   if(right<=k&&!intersect(relation(1,v[a],right==k?E:v[right])))return;
  }
  for(int word=0;word<words;++word){uint64_t bits=possible[word];while(bits){
   int bit=__builtin_ctzll(bits);bits&=bits-1;int f=64*word+bit;
   ck(f<E&&scalar_ok(f),"exact mask/scalar compatibility");dfs(k+1);
  }}
  return;
 }'''
rep(old_dfs,new_dfs)
newpath=CODE/'triangular18_rowsign_mask_scope_check.cpp';newpath.write_text(text)
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/permutation_row_gate')
result={'status':'EXACT_SEPARATE_FIXED_ORDER_MASK_OPTIMIZATION_PENDING_CONTROL',
 'old_source':{'path':str(oldpath),'sha256':hashlib.sha256(old.encode()).hexdigest()},
 'new_source':{'path':str(newpath),'sha256':hashlib.sha256(text.encode()).hexdigest()},
 'replacements':changes,
 'scope':'Only candidate generation for the same fixed-order opposite-action DFS changes. Every chosen candidate is checked against all old scalar equations; source census, all gates, stream consumption, stabilizers and bar checks are unchanged.'}
(OUT/'mask_scope_derivation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'new_source':result['new_source'],'replacements':len(changes)}))
