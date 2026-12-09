#!/usr/bin/env python3
"""Derive a separate low-memory scope checker with the reviewed row-sign gate.

Frozen producer, original checker and all existing streams remain unchanged.
Right actions are still exhausted independently. Left records are consumed
one (right action,target) group at a time; the new analytic subset is counted
separately and is never relabelled as a completed finite enumeration.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];CODE=ROOT/'monoid/code'
oldpath=CODE/'triangular18_oriented_scope_check.cpp';old=oldpath.read_text();text=old;changes=[]
def rep(a,b):
 global text
 assert text.count(a)==1,(a[:120],text.count(a));text=text.replace(a,b);changes.append({'old':a,'new':b})
rep('// Independent jointly oriented18 band-source scope checker. Actor maps are found',
    '// Separate streaming row-sign refinement of the oriented18 scope checker. Actor maps are found')
rep('struct Right{int source,band,bandaut,raut,weight,seen=0;',
    'struct Right{int source,band,bandaut,raut,weight,seen=0,stream_id=-1;bool deferred=false;vector<int>checked_autos;')
rep('struct Source{int id,r,c;Mat T;vector<int>K;};',
    'struct Source{int id,r,c;Mat T;vector<int>K;bool row_sign_projective=false;};')
marker='struct Basis{'
helper=r'''// This predicate checks the literal sufficient witness, including its signed
// idempotent equations. It does not import the producer or source classifier.
bool row_sign_witness(const Source&A){
 if(A.r!=2||A.c!=2)return false;
 vector<int>T,chi(M);set<int>K(A.K.begin(),A.K.end());
 for(int a=0;a<M;++a)if(!K.count(a)){
  int first=-1,second=-1;
  for(int k=0;k<2;++k){
   if(A.T[a][A.K[0]]==A.K[2*k]&&A.T[a][A.K[1]]==A.K[2*k+1])first=k;
   if(A.T[a][A.K[2]]==A.K[2*k]&&A.T[a][A.K[3]]==A.K[2*k+1])second=k;
  }
  ck(first>=0&&second>=0,"literal row transformation");
  if(first==second)return false;
  T.push_back(a);chi[a]=first==0?1:-1;
 }
 for(int a:T)for(int b:T)ck(!K.count(A.T[a][b])&&chi[A.T[a][b]]==chi[a]*chi[b],"outside submonoid and character");
 for(int e:T)if(A.T[e][e]==e){
  set<int>G,Te;for(int a:T){G.insert(A.T[A.T[e][a]][e]);Te.insert(A.T[a][e]);}
  if(G!=Te)continue;
  bool group=true;for(int g:G){
   if(A.T[e][g]!=g||A.T[g][e]!=g)group=false;
   bool inverse=false;for(int h:G){if(A.T[g][h]==e&&A.T[h][g]==e)inverse=true;if(!G.count(A.T[g][h]))group=false;}
   if(!inverse)group=false;
  }
  if(!group)continue;
  ck(chi[e]==1,"idempotent sign");vector<int>num(M);for(int g:G)num[g]=chi[g];
  for(int a:T){vector<int>prod(M);for(int g:G)prod[A.T[a][g]]+=chi[g];
   for(int j=0;j<M;++j)ck(prod[j]==chi[a]*num[j],"signed projective eigenvector");}
  vector<int>square(M);for(int g:G)for(int h:G)square[A.T[g][h]]+=chi[g]*chi[h];
  for(int j=0;j<M;++j)ck(square[j]==int(G.size())*num[j],"signed projective idempotent");
  int aug=0;for(int a:T)aug+=chi[a]*num[a];ck(aug==int(G.size()),"character normalization");
  return true;
 }
 return false;
}
function<Records(int,int,bool,int)> take_left_scope;
uint64_t omitted_left_records=0,omitted_left_scopes=0,omitted_reported_weights=0;
map<int,uint64_t>omitted_reasons;vector<int>row_sign_sources;
'''
rep(marker,helper+marker)
rep('auto&records=rec.left[target->id];',
    'Records records=take_left_scope(rec.stream_id,target->id,false,int(autos.size()));')
rep('ck(rec.gate=="enumerate","known analytic gate");check_left(rec,A,ends,autos,todo);',
    'ck(rec.gate=="enumerate","known analytic gate");rec.deferred=true;rec.checked_autos=autos;')
rep('sources.push_back(move(A));',
    'A.row_sign_projective=row_sign_witness(A);if(A.row_sign_projective)row_sign_sources.push_back(A.id);sources.push_back(move(A));')
rep('uint64_t next_right=0,left_consumed=0;',r'''uint64_t next_right=0,left_consumed=0;
 take_left_scope=[&](int rid,int target,bool omit,int aut){
  auto wanted=make_pair(rid,target);
  ck(lr.ended||make_pair(stoi(lr.row[0]),stoi(lr.row[1]))>=wanted,"unconsumed earlier left scope");
  Records records;
  while(!lr.ended&&make_pair(stoi(lr.row[0]),stoi(lr.row[1]))==wanted){
   const auto&z=lr.row;vector<int>maps;
   for(auto&q:fields(z[2],',')){int f=stoi(q);ck(f>=0&&f<pw[S],"left function code");maps.push_back(f);}
   ck(maps.size()==size_t(N-1),"left maps count");
   Rec r{stoi(z[3]),stoi(z[4]),stoi(z[5]),stoi(z[6]),stoi(z[7]),0};
   ck(r.reason>=-1&&r.reason<=3,"left reason range");
   if(omit){ck(r.stab>0&&aut%r.stab==0,"omitted reported orbit weight");
    ++omitted_left_records;++omitted_reasons[r.reason];omitted_reported_weights+=aut/r.stab;
   }else ck(records.emplace(maps,r).second,"duplicate left orbit");
   ++left_consumed;lr.next();
  }
  return records;
 };''')
rep('Right r;r.source=stoi(z[1]);r.band=stoi(z[2]);',
    'Right r;r.stream_id=stoi(z[0]);r.source=stoi(z[1]);r.band=stoi(z[2]);')
begin=text.index('  while(!lr.ended&&stoull(lr.row[0])<next_right){')
end=text.index('  for(auto&B:bands[{A.r,A.c}])',begin)
rep(text[begin:end],'  // Left records remain in the gzip reader until the independently checked right census is complete.\n')
oldblock='''  for(auto&r:right_records){ck(r.seen==1,"unvisited right record");
   for(auto&[target,records]:r.left)for(auto&kv:records)ck(kv.second.seen==1,"unvisited left record");}'''
newblock=r'''  // Consume the original right IDs in their stream order. At most one
  // opposite-action group is held in memory at any time.
  for(auto&r:right_records){ck(r.seen==1,"unvisited right record");
   ck(lr.ended||stoi(lr.row[0])>=r.stream_id,"left right-ID order");
   if(r.deferred){
    auto&all_bands=bands[{A.r,A.c}];auto bit=find_if(all_bands.begin(),all_bands.end(),[&](const Band&B){return B.id==r.band;});
    ck(bit!=all_bands.end(),"right band lookup");auto&B=*bit;
    vector<Target*>todo;for(auto&t:targets)todo.push_back(&t);
    bool row_independent=A.row_sign_projective&&r.maps[A.K[0]]==r.maps[A.K[2]]&&r.maps[A.K[1]]==r.maps[A.K[3]];
    if(row_independent){
     ++gates["row_independent_projective_source_right_orbits"];
     gates["row_independent_projective_source_target_scopes"]+=todo.size();
     for(auto*t:todo){take_left_scope(r.stream_id,t->id,true,int(r.checked_autos.size()));++omitted_left_scopes;}
    }else{
     vector<int>ends;for(int f:B.ends){bool ok=true;for(int g:r.maps)if(!comm(f,g)){ok=false;break;}if(ok)ends.push_back(f);}
     check_left(r,A,ends,r.checked_autos,todo);
    }
   }
   ck(lr.ended||stoi(lr.row[0])>r.stream_id,"extra or analytically gated left record");
  }'''
rep(oldblock,newblock)
rep('lorbits_total==left_consumed&&left_consumed==lr.records',
    'lorbits_total+omitted_left_records==left_consumed&&left_consumed==lr.records')
rep('\\\"method\\\":\\\"all transformations and fixed-order source/target assignments\\\"',
    '\\\"method\\\":\\\"independent right census; one-group streaming left census; separately proved row-sign omissions\\\"')
rep('<<",\\\"independent_right_DFS_nodes\\\":"<<rnodes_total',
    '<<",\\\"analytically_omitted_left_records\\\":"<<omitted_left_records<<",\\\"analytically_omitted_left_scopes\\\":"<<omitted_left_scopes<<",\\\"omitted_reported_raw_weights\\\":"<<omitted_reported_weights<<",\\\"full_left_stream_records\\\":"<<left_consumed<<",\\\"independent_right_DFS_nodes\\\":"<<rnodes_total')
rep('cout<<"},\\\"seconds\\\":"',
    'cout<<"},\\\"analytically_omitted_reasons\\\":{";comma=false;for(auto&[reason,n]:omitted_reasons){if(comma)cout<<\',\';comma=true;cout<<\'"\'<<reason<<"\\\":"<<n;}cout<<"},\\\"row_sign_projective_source_indices\\\":[";for(size_t i=0;i<row_sign_sources.size();++i){if(i)cout<<\',\';cout<<row_sign_sources[i];}cout<<"],\\\"seconds\\\":"')
newpath=CODE/'triangular18_rowsign_streaming_scope_check.cpp';newpath.write_text(text)
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/permutation_row_gate');OUT.mkdir(parents=True,exist_ok=True)
proof=ROOT/'monoid/sections_row_independent_permutation_sources.tex'
result={'status':'DERIVED_SEPARATE_STREAMING_ROW_SIGN_SCOPE_CHECKER_PENDING_CONTROLS',
 'old_source':{'path':str(oldpath),'sha256':hashlib.sha256(old.encode()).hexdigest()},
 'new_source':{'path':str(newpath),'sha256':hashlib.sha256(text.encode()).hexdigest()},
 'exact_replacements':changes,'proof':{'path':str(proof),'sha256':hashlib.sha256(proof.read_bytes()).hexdigest()},
 'scope_note':'Independent right scope is unchanged. Every original left record is consumed; the newly proved row-independent subset is explicitly counted and is not included in finite left-census totals. Original streams and old checker remain unchanged.'}
(OUT/'streaming_scope_derivation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'replacements':len(changes),'new_source':result['new_source']}))
