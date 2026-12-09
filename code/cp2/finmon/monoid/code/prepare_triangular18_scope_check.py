#!/usr/bin/env python3
"""Derive a separate independent, memory-bounded oriented18 scope checker.

All actor candidates are still obtained by scanning every transformation;
source and target assignments stay fixed-order without propagation. Records
are consumed exactly one source monoid at a time. Degree2 bits are256 wide.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
oldpath=C/'triangular17_full_retract_scope_check.cpp';old=oldpath.read_text();t=old;changes=[]
def rep(a,b,count=1):
 global t
 assert t.count(a)==count,(a[:120],t.count(a),count)
 t=t.replace(a,b);changes.append({'old':a,'new':b,'occurrences':count})
rep('// Independent complete seventeen-arrow triangular-biset scope checker. Actor maps are found',
    '// Independent jointly oriented18 band-source scope checker. Actor maps are found')
rep('using F=array<int,7>;using Mat=vector<vector<int>>;using U=__uint128_t;',
    'using F=array<int,8>;using Mat=vector<vector<int>>;\n'+r'''
struct U {
 array<uint64_t,4>w{};
 U(uint64_t a=0){w[0]=a;}
 U operator<<(int n)const{
  if(n<0||n>=256)throw runtime_error("wide bit index");
  U z;int q=n/64,b=n%64;
  for(int i=0;i+q<4;++i){z.w[i+q]|=w[i]<<b;if(b&&i+q+1<4)z.w[i+q+1]|=w[i]>>(64-b);}
  return z;
 }
 U&operator^=(const U&z){for(int i=0;i<4;++i)w[i]^=z.w[i];return *this;}
 friend U operator^(U a,const U&b){return a^=b;}
};
''')
rep('int M,N,S,one;','int M,N,S,one,ASize;')
rep('struct Band{int id,core,fixed;vector<int>R,ends,autos;};',
    'struct Band{int id,core,fixed;vector<int>R,ends,autos;map<string,vector<int>>domain_cache;};')
start=t.index('struct Basis{');end=t.index('\narray<int,2> hom12',start)
rep(t[start:end],r'''struct Basis{
 array<U,256>p{};int rank=0;
 void add(U v){for(int j=3;j>=0;--j)while(v.w[j]){
  int k=64*j+63-__builtin_clzll(v.w[j]);
  if(!p[k].w[j]){p[k]=v;++rank;return;}
  for(int i=0;i<=j;++i)v.w[i]^=p[k].w[i];
 }}
};''')
rep('Mat T(17,vector<int>(17,-1));vector<int>s(17),t(17);',
    'Mat T(ASize,vector<int>(ASize,-1));vector<int>s(ASize),t(ASize);')
rep('a<17','a<ASize',3)
rep('b<17','b<ASize')
rep('c<17','c<ASize')
rep('Mat ix(17,vector<int>(17,-1));','Mat ix(ASize,vector<int>(ASize,-1));')
rep('ck(pairs.size()<128,"pair bound");int h1=14-d2.rank;',
    'ck(pairs.size()<=256,"wide pair bound");int h1=ASize-3-d2.rank;')
rep('vector<int>reverse_product(size_t(E)*E);for(int a=0;a<E;++a)for(int b=0;b<E;++b)reverse_product[size_t(a)*E+b]=ix.at(cmp(ends[b],ends[a]));',
    'vector<int>reverse_product;if(E<=3000){reverse_product.resize(size_t(E)*E);for(int a=0;a<E;++a)for(int b=0;b<E;++b)reverse_product[size_t(a)*E+b]=ix.at(cmp(ends[b],ends[a]));}auto reverse_prod=[&](int a,int b){return reverse_product.empty()?ix.at(cmp(ends[b],ends[a])):reverse_product[size_t(a)*E+b];};')
rep('reverse_product[size_t(v[b])*E+v[a]]','reverse_prod(v[b],v[a])')
start=t.index('for(int a:extra)for(int f=0;f<pw[S];++f)')
end=t.index('\n uint64_t raw=',start)
rep(t[start:end],r'''for(int a:extra){
 string key;for(int k:A.K){int ka=position[A.T[k][a]],ak=position[A.T[a][k]];ck(ka>=0&&ak>=0,"band ideal");key+=char(ka+1);key+=char(ak+1);}
 auto it=B.domain_cache.find(key);
 if(it!=B.domain_cache.end()){domain[a]=it->second;continue;}
 for(int f=0;f<pw[S];++f){bool ok=true;
  for(int k:A.K){int ka=position[A.T[k][a]],ak=position[A.T[a][k]];
   if(cmp(f,v[k])!=B.R[ka]||cmp(v[k],f)!=B.R[ak]){ok=false;break;}}
  if(ok)domain[a].push_back(f);
 }
 B.domain_cache.emplace(key,domain[a]);
}''')
rep('ck(M+N+S==17&&S<=7,"profile");',
    'ASize=M+N+S;ck(M>=5&&M<=10&&N>=3&&N<=7&&S>=4&&S<=8&&(ASize==17||ASize==18),"oriented profile");')
rep('ck(sources.size()==size_t(M==6?5:M==7?43:M==8?510:8044),"source count");',
    'ck(sources.size()==size_t(M==5?1:M==6?5:M==7?43:M==8?510:M==9?8044:157131),"complete positive band-source count");for(size_t i=0;i<sources.size();++i)ck(sources[i].id==int(i),"ordered source indices");')
rep('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back({ni,r,c,g,T});',
    'if(c>1)targets.push_back({ni,r,c,g,T});')
rep('ck(int(core.size())==B.core&&fixed==B.fixed,"normal-form metadata");',
    'ck(int(core.size())==B.core&&fixed==B.fixed&&fixed==0,"no-fixed-state normal-form metadata");')
start=t.index(' auto readgz=')
end=t.index('cout<<"{\\"status\\":\\"PASS\\"',start)
oldtail=t[start:end]
newtail=r'''
 struct GzRows {
  gzFile file;char buffer[8192];vector<string>row;bool ended=false;uint64_t records=0;
  GzRows(const string&path,const string&header){file=gzopen(path.c_str(),"rb");ck(file,"gzip input");
   ck(gzgets(file,buffer,sizeof(buffer)),"header");ck(string(buffer)==header,"exact stream header");next();}
  void next(){
   if(!gzgets(file,buffer,sizeof(buffer))){int error=0;gzerror(file,&error);
    ck((error==Z_OK||error==Z_STREAM_END)&&gzeof(file),"gzip CRC/EOF");
    ck(gzclose(file)==Z_OK,"gzip close");file=nullptr;ended=true;row.clear();return;}
   string text(buffer);ck(!text.empty()&&text.back()=='\n',"complete record line");text.pop_back();
   row=fields(text);ck(row.size()==8,"record field count");++records;
  }
 } rr(prefix+".right_actions.tsv.gz","right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate\n"),
   lr(prefix+".left_actions.tsv.gz","right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code\n");
 uint64_t next_right=0,left_consumed=0;
 for(auto&A:sources){
  uint64_t first=next_right;right_records.clear();right_index.clear();
  ck(rr.ended||stoi(rr.row[1])>=A.id,"right source order");
  while(!rr.ended&&stoi(rr.row[1])==A.id){const auto&z=rr.row;
   ck(stoull(z[0])==next_right++,"right IDs contiguous");Right r;r.source=stoi(z[1]);r.band=stoi(z[2]);
   for(auto&q:fields(z[3],',')){int f=stoi(q);ck(f>=0&&f<pw[S],"right function code");r.maps.push_back(f);}
   ck(r.maps.size()==size_t(M),"right maps count");r.bandaut=stoi(z[4]);r.raut=stoi(z[5]);r.weight=stoi(z[6]);r.gate=z[7];
   ck(right_index[{r.source,r.band}].emplace(r.maps,right_records.size()).second,"duplicate right orbit");
   right_records.push_back(move(r));rr.next();
  }
  while(!lr.ended&&stoull(lr.row[0])<next_right){const auto&z=lr.row;uint64_t rid=stoull(z[0]);
   ck(rid>=first,"earlier left scope repeated");int target=stoi(z[1]);ck(target>=0&&target<ni,"left target index");
   vector<int>maps;for(auto&q:fields(z[2],',')){int f=stoi(q);ck(f>=0&&f<pw[S],"left function code");maps.push_back(f);}
   ck(maps.size()==size_t(N-1),"left maps count");Rec r{stoi(z[3]),stoi(z[4]),stoi(z[5]),stoi(z[6]),stoi(z[7]),0};
   ck(right_records[rid-first].left[target].emplace(maps,r).second,"duplicate left orbit");++left_consumed;lr.next();
  }
  for(auto&B:bands[{A.r,A.c}]){vector<Target*>todo;
   for(auto&t:targets){string gate;bool row_independent=M==5&&A.r==2&&A.c==2&&B.R[0]==B.R[2]&&B.R[1]==B.R[3];
    if(row_independent)gate="row_independent_P5";
    if(gate.empty())todo.push_back(&t);else ++gates[gate];
   }
   check_right(A,B,todo);
  }
  for(auto&r:right_records){ck(r.seen==1,"unvisited right record");
   for(auto&[target,records]:r.left)for(auto&kv:records)ck(kv.second.seen==1,"unvisited left record");}
  cerr<<"verified source "<<A.id+1<<'/'<<sources.size()<<" right "<<rorbits_total<<" bisets "<<lorbits_total<<'\n';
 }
 ck(rr.ended&&lr.ended,"unconsumed stream suffix");
 ck(rorbits_total==next_right&&next_right==rr.records&&lorbits_total==left_consumed&&left_consumed==lr.records,"full exact stream counts");
 '''
rep(oldtail,newtail)
rep('\\"status\\":\\"PASS\\",\\"profile\\"',
    '\\"status\\":\\"PASS\\",\\"scope_mode\\":\\"positive_band_source_no_global_fixed_state\\",\\"profile\\"')
new=C/'triangular18_oriented_scope_check.cpp';new.write_text(t)
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
(out/'scope_checker_source_derivation.json').write_text(json.dumps({
 'status':'SEPARATE_INDEPENDENT_SCOPE_DERIVATION','old_path':str(oldpath),
 'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_path':str(new),
 'new_sha256':hashlib.sha256(t.encode()).hexdigest(),'changes':changes,
 'scope_note':'All transformations and fixed-order assignments; per-source exact stream loading;256-bit normalized degree2 boundaries. A completed restricted scope still requires the full ordered-profile join.'},indent=2)+'\n')
print(json.dumps({'status':'INDEPENDENT_ORIENTED_SCOPE_SOURCE_READY','sha256':hashlib.sha256(t.encode()).hexdigest()}))
