#!/usr/bin/env python3
"""Derive new mixed-five18 engines; keep all earlier files immutable."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
records=[]
def derive(old,new,pairs):
 t=(C/old).read_text();h=hashlib.sha256(t.encode()).hexdigest()
 for a,b in pairs:
  assert t.count(a)==1,(old,a[:100],t.count(a));t=t.replace(a,b)
 (C/new).write_text(t)
 records.append({'from':str((C/old).relative_to(ROOT)),'from_sha256':h,
  'to':str((C/new).relative_to(ROOT)),'to_sha256':hashlib.sha256(t.encode()).hexdigest(),
  'replacements':[{'old':a,'new':b} for a,b in pairs]})
gate='else if(t.r==1&&core.size()==2&&fixed==0)gate="acyclic_target_single_double_core";'
newgate=gate+'else if(fixed==0&&int(core.size())==S)gate="full_regular_core_wedge";'
derive('p5_seventeen_targets.cpp','p5_mixed_eighteen.cpp',[
 ('// Fresh complete P5-source biset scopes at total17, with explicitly recorded',
  '// Fresh mixed-five P5-source scopes on7 or8 states, with explicitly recorded'),
 ('#include "../../code/linear17_cup_producer.hpp"','#include "../../converse/scope18/cup18_producer.hpp"'),
 ('need(S>=4&&S<=8&&N>=3&&N<=7&&5+N+S==17,"scope");','need((S==7||S==8)&&N==5,"mixed-five scope");'),
 (gate,newgate)])

# The independent search remains fixed-order with no propagation. Its input
# records are streamed one (right act,target monoid) scope at a time.
old=(C/'p5_seventeen_scope_check.cpp').read_text()
begin=old.index(' map<pair<int,int>,Records>records;')
end=old.index('\n F id{};',begin)
oldreader=old[begin:end]
reader=r'''
 struct ActionReader {
  gzFile file;char buf[4096];int nr;set<int> targets;
  bool ended=false;pair<int,int> key{-1,-1},previous{-1,-1};
  vector<int> values;Rec record;uint64_t record_count=0;
  ActionReader(const char*path,int count,const vector<Target>&ts):nr(count){
   for(auto&t:ts)targets.insert(t.index);
   file=gzopen(path,"rb");ck(file,"gzip open");
   ck(gzgets(file,buf,sizeof(buf)),"header");
   ck(string(buf)=="right_index\tmonoid_index\timages_codes\tstabilizer\treason\tH1\tH2\tH3\n","header text");
   next();
  }
  void next(){
   if(!gzgets(file,buf,sizeof(buf))){
    int error=0;gzerror(file,&error);ck((error==Z_OK||error==Z_STREAM_END)&&gzeof(file),"gzip CRC/EOF");
    ck(gzclose(file)==Z_OK,"gzip close");file=nullptr;ended=true;return;
   }
   string line(buf);ck(!line.empty()&&line.back()=='\n',"line end");
   replace(line.begin(),line.end(),',','\t');istringstream ss(line);
   ck(bool(ss>>key.first>>key.second),"indices");
   ck(key.first>=0&&key.first<nr&&targets.count(key.second),"scope indices");
   ck(previous<=key,"ordered scope groups");previous=key;
   values.assign(N-1,0);for(int&x:values)ck(bool(ss>>x),"images");
   record=Rec{};ck(bool(ss>>record.stab>>record.reason>>record.h1>>record.h2>>record.h3),"record fields");
   string extra;ck(!(ss>>extra),"extra record field");++record_count;
  }
  bool matches(int ri,int mi)const{return !ended&&key==make_pair(ri,mi);}
  Records take(int ri,int mi){
   pair<int,int>want{ri,mi};ck(ended||key>=want,"unconsumed earlier scope");Records out;
   while(matches(ri,mi)){ck(out.emplace(values,record).second,"duplicate action orbit");next();}
   return out;
  }
 } reader(argv[5],rights.size(),targets);
'''
derive('p5_seventeen_scope_check.cpp','p5_mixed_eighteen_check.cpp',[
 ('// Independent P5-source seventeen-arrow scope checker. Endomorphisms are',
  '// Independent mixed-five7/8-state scope checker. Endomorphisms are'),
 ('ck(S+N+5==17,"profile");','ck((S==7||S==8)&&N==5,"mixed-five profile");'),
 (oldreader,reader),
 (gate,newgate),
 ('ck(records[{ri,t.index}].empty(),"pruned pair has records");','ck(!reader.matches(ri,t.index),"pruned pair has records");'),
 ('auto&recs=records[{ri,target->index}];','auto recs=reader.take(ri,target->index);'),
 ('ck(total_orbits==record_count,"entire stream");','ck(reader.ended&&total_orbits==reader.record_count,"entire stream");')])
(ROOT/'monoid/certificates/p5_mixed18_engine_derivation.json').write_text(json.dumps({
 'status':'SEPARATE_SOURCE_DERIVATION_ONLY','changes':records,
 'scope':'All42 non-P5, nonprojective-right five-element target monoids; seven-state control and eight-state new scope.'},indent=2)+'\n')
print(json.dumps({'status':'SEPARATE_MIXED_SOURCES_READY','files':len(records)}))
