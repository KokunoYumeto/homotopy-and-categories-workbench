#!/usr/bin/env python3
"""Separate source9/10 C2 biset engines; preserve every completed17 source."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2')
records=[]
def derive(name,new,extra,checker=False):
 oldpath=C/name;old=oldpath.read_text();text=old;changes=[]
 def rep(a,b,count=None):
  nonlocal text
  n=text.count(a);assert n>0 and (count is None or n==count),(name,a[:100],n,count)
  text=text.replace(a,b);changes.append({'old':a,'new':b,'occurrences':n})
 rep('int S,N;Mat SOURCE;','int S,N,M;Mat SOURCE;')
 rep('auto&M=target->T','auto&OPPOSITE=target->T')
 rep('M[','OPPOSITE[')
 guard='ck' if checker else 'need'
 rep(f'{guard}(((S==4&&N==4)||(S==5&&N==3)),"'+('profile' if checker else 'scope')+'");',
     f'{guard}(S>=4&&S<=6&&N>=3&&N<=5,"source9/10 state and target scope");')
 rep(f'{guard}(sw.size()==81,"source table word");',
     f'M=sw.size()==81?9:sw.size()==100?10:0;{guard}(M!=0&&M+N+S>=17&&M+N+S<=18,"source order and arrow budget");')
 rep('SOURCE=Mat(9,vector<int>(9))','SOURCE=Mat(M,vector<int>(M))')
 rep('a<9','a<M');rep('b<9','b<M');rep('c<9','c<M')
 rep('SOURCE[a][b]=sw[9*a+b]','SOURCE[a][b]=sw[M*a+b]')
 rep('vector<array<F,8>>rights','vector<vector<F>>rights')
 rep('array<F,8>R{}','vector<F>R(M-1)')
 rep('rights.push_back(R);',f'string extra;{guard}(!(ss>>extra),"extra right-input field");rights.push_back(R);')
 rep('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back','if(c>1)targets.push_back')
 rep('9+N+S,cross=9+N','M+N+S,cross=M+N')
 rep('a<10','a<M+1');rep('a=10;a<cross','a=M+1;a<cross')
 rep('return x?9+x:1','return x?M+x:1')
 rep('for(int j=0;j<8;++j)T','for(int j=0;j<M-1;++j)T')
 rep('T[9+a][cross+x]','T[M+a][cross+x]') if not checker else rep('T[9+j][cross+x]','T[M+j][cross+x]')
 rep('++fixed;bool trivial=',f'++fixed;{guard}(fixed==0,"jointly oriented no-fixed source act");bool trivial=') if checker else rep('for(auto&f:R)for(int x=0;x<S;++x)core.insert(f[x]);bool trivial=',f'for(auto&f:R)for(int x=0;x<S;++x)core.insert(f[x]);{guard}(fixed==0,"jointly oriented no-fixed source act");bool trivial=')
 rep('\\\"profile\\\":[9,\\\"' if False else '\\"profile\\":[9,"<<N', '\\"profile\\":["<<M<<\',\'<<N')
 if not checker:
  rep('#include "../../code/linear17_cup_producer.hpp"','#include "../../converse/scope18/cup18_producer.hpp"')
  rep('nonprojective_targets_excluding_double_P5','nonprojective_targets')
  rep('// Complete literal C2-Rees-nine source acts and all opposite corner actions.',
      '// Complete jointly oriented C2-Rees source9/10 acts and all required opposite actions.')
 else:
  rep('const Mat&M','const Mat&OPPOSITE')
  rep('hom12(M,R,L)','hom12(OPPOSITE,R,L)')
  rep('const array<F,8>&R','const vector<F>&R')
  rep('// Independent C2-Rees-nine biset scope: all transformations, fixed-order target assignments.',
      '// Independent jointly oriented C2 source9/10 scope: all transformations, fixed-order targets.')
  wide=(C/'triangular18_oriented_scope_check.cpp').read_text()
  u=wide[wide.index('struct U {'):wide.index('\nint M,N,S,one,ASize;')]
  rep('using U=__uint128_t;','')
  rep('void ck(bool b,const string&s)',u+'\nvoid ck(bool b,const string&s)')
  begin=text.index('struct Basis{');end=text.index('\narray<int,2> hom12',begin)
  oldbasis=text[begin:end]
  basis=wide[wide.index('struct Basis{'):wide.index('\narray<int,2> hom12',wide.index('struct Basis{'))]
  # Use the independently reviewed complete256-bit pivot routine verbatim,
  # within this newly authored generalized checker.
  rep(oldbasis,basis.rstrip())
  rep('ck(c2.size()<128,"pair bound")','ck(c2.size()<=256,"wide pair bound")')
  rep('ck(gzeof(gz)&&gzclose(gz)==Z_OK,"gzip end");',
      'int gzip_error=0;gzerror(gz,&gzip_error);ck((gzip_error==Z_OK||gzip_error==Z_STREAM_END)&&gzeof(gz),"gzip CRC/end");ck(gzclose(gz)==Z_OK,"gzip close");')
 for a,b in extra:rep(a,b)
 path=C/new;path.write_text(text)
 records.append({'old_path':str(oldpath),'old_sha256':hashlib.sha256(old.encode()).hexdigest(),
  'new_path':str(path),'new_sha256':hashlib.sha256(text.encode()).hexdigest(),'changes':changes})

derive('rees_c2_bisets.cpp','c2_oriented18_bisets.cpp',[])
derive('rees_c2_biset_check.cpp','c2_oriented18_scope_check.cpp',[],True)

oldpath=C/'join_rees_c2_streams.py';old=oldpath.read_text();text=old;changes=[]
def rep(a,b):
 global text
 n=text.count(a);assert n>0,(a,n);text=text.replace(a,b);changes.append({'old':a,'new':b,'occurrences':n})
rep('import argparse,gzip,hashlib,json,time','import argparse,gzip,hashlib,json,time,math')
rep('M=9;K=M+N;size=K+S;assert size==17',
 'word=a.source_word.read_text().strip();M=math.isqrt(len(word));assert M in [9,10] and len(word)==M*M;K=M+N;size=K+S;assert size in [17,18]')
rep('word[9*i:9*(i+1)]','word[M*i:M*(i+1)]')
rep('range(9)','range(M)');rep('8*S','(M-1)*S');rep('range(8)','range(M-1)')
rep('[0]*8','[0]*(M-1)');rep('list(range(2,10))','list(range(2,M+1))');rep('list(range(10,9+N))','list(range(M+1,M+N))');rep('range(1,9)','range(1,M)')
rep("'profile':[9,N,S]","'profile':[M,N,S]")
rep("'seconds':time.monotonic()-start}","'seconds':time.monotonic()-start,'inputs':{k:{'path':str(v),'sha256':hashlib.sha256(v.read_bytes()).hexdigest()} for k,v in {'source_word':a.source_word,'right_input':a.right_input,'target_catalog':a.target_catalog,'actions':Path(str(a.prefix)+'.actions.tsv.gz'),'certificates':Path(str(a.prefix)+'.certificates.tsv.gz')}.items()}}")
path=C/'join_c2_oriented18_streams.py';path.write_text(text)
records.append({'old_path':str(oldpath),'old_sha256':hashlib.sha256(old.encode()).hexdigest(),
 'new_path':str(path),'new_sha256':hashlib.sha256(text.encode()).hexdigest(),'changes':changes})
result={'status':'SEPARATE_C2_SOURCE9_10_ORIENTED18_ENGINE_DERIVATIONS','derivations':records,
 'scope_note':'Complete independently certified full source acts are inputs. All nonprojective-right target tables through5, includingP5, are searched. No analytic action omission beyond the already chosen no-fixed orientation is made.'}
(OUT/'engine_source_derivations.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'sources':len(records)}))
