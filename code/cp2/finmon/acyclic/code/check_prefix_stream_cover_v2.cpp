// Independent exact ordered prefix-cylinder joins for closed certificate streams.
// Uses only the separately authored checker's strict JSON, gzip and SHA utilities.
// No producer/search source or scope predicate is imported.
#define main unused_universal_checker_entry_for_prefix_joins
#include "../../monoid/code/check_universal_short_prunes.cpp"
#undef main
#include <optional>

using Key=std::pair<vector<int>,vector<int>>;
bool prefix_of(const Key&a,const Key&b){
 return a.first==b.first&&a.second.size()<=b.second.size()
     &&std::equal(a.second.begin(),a.second.end(),b.second.begin());
}
Key key_of(const Json&r,bool partial,bool table=false){
 vector<int>h=numbers(r.at("profile")),flat;
 require(h.size()==10,"ten-entry hom profile");
 if(!table){
  for(const char*name:{"p","q","r"}){auto x=numbers(r.at(name));flat.insert(flat.end(),x.begin(),x.end());}
 }else{
  vector<int>s{0,1,2,3,4},t=s;vector<vector<int>>hom(25);int at=0;
  for(int i=0;i<5;++i)for(int j=i+1;j<5;++j){
   require(h[at]>0,"positive hom sizes");
   for(int z=0;z<h[at];++z){hom[5*i+j].push_back(s.size());s.push_back(i);t.push_back(j);}++at;
  }
  auto entries=numbers(r.at("products"));size_t used=0,n=s.size();vector<int>T(n*n,-1);
  for(size_t a=5;a<n;++a)for(size_t b=5;b<n;++b)if(t[a]==s[b]){
   require(used<entries.size(),"truncated literal product list");int c=entries[used++];
   auto&target=hom[5*s[a]+t[b]];
   require(std::find(target.begin(),target.end(),c)!=target.end(),"typed literal product");T[a*n+b]=c;
  }
  require(used==entries.size(),"extra literal products");
  for(int i=0;i<3;++i)for(int a:hom[5*i+i+1])for(int b:hom[5*(i+1)+i+2])
   flat.push_back(T[a*n+b]-hom[5*i+i+2].front());
 }
 if(partial){
  auto k=r.at("prefix_length").num();require(k>=0&&uint64_t(k)<=flat.size(),"prefix length");
  for(size_t j=0;j<flat.size();++j)require(j<size_t(k)?flat[j]>=0:flat[j]==-1,"one nonnegative prefix and global unknown suffix");
  flat.resize(k);
 }else for(int v:flat)require(v>=0,"complete nonnegative short maps");
 return{std::move(h),std::move(flat)};
}

// Canonical stream-key parser. The separately bound record checkers validate
// the complete JSON schema and graph/nerve predicate. Here every delimiter,
// value and declared prefix length is still consumed; no substring search is
// used. Only the leading profile/P/Q/R arrays and top-level field names are
// allocated. Unknown duplicate nested keys are delegated to that full checker.
struct KeyTextReader {
 const string&s;size_t at=0;
 explicit KeyTextReader(const string&line):s(line){}
 char take(){require(at<s.size(),"truncated key JSON");return s[at++];}
 void token(const char*w){size_t n=std::char_traits<char>::length(w);require(s.compare(at,n,w)==0,"canonical key field order/delimiter");at+=n;}
 int64_t integer(){
  size_t start=at;if(at<s.size()&&s[at]=='-')++at;
  require(at<s.size()&&s[at]>='0'&&s[at]<='9',"key JSON integer");
  if(s[at]=='0')++at;else while(at<s.size()&&s[at]>='0'&&s[at]<='9')++at;
  int64_t x=0;auto result=std::from_chars(s.data()+start,s.data()+at,x);
  require(result.ec==std::errc()&&result.ptr==s.data()+at,"key JSON integer overflow");return x;
 }
 string quoted(bool keep){
  require(take()=='"',"key JSON quote");string out;
  while(true){char c=take();if(c=='"')return out;require(static_cast<unsigned char>(c)>=32&&static_cast<unsigned char>(c)<128,"key JSON string character");
   if(c=='\\'){
    char e=take();switch(e){
     case '"':c='"';break;case '\\':c='\\';break;case '/':c='/';break;case 'b':c='\b';break;case 'f':c='\f';break;case 'n':c='\n';break;case 'r':c='\r';break;case 't':c='\t';break;
     case 'u':{int x=0;for(int j=0;j<4;++j){char h=take();int v=h>='0'&&h<='9'?h-'0':h>='a'&&h<='f'?h-'a'+10:h>='A'&&h<='F'?h-'A'+10:-1;require(v>=0,"key JSON unicode");x=16*x+v;}require(x<128,"key JSON ASCII schema");c=char(x);break;}
     default:require(false,"key JSON escape");
    }
   }
   if(keep)out+=c;
  }
 }
 vector<int>array(){
  require(take()=='[',"key array start");vector<int>v;
  if(at<s.size()&&s[at]==']'){++at;return v;}
  while(true){auto x=integer();require(x>=INT_MIN&&x<=INT_MAX,"key array integer range");v.push_back(int(x));char c=take();if(c==']')return v;require(c==',',"key array delimiter");}
 }
 void value(int depth=0){
  require(depth<=64&&at<s.size(),"key JSON depth/value");char c=s[at];
  if(c=='"'){quoted(false);return;}
  if(c=='-'||(c>='0'&&c<='9')){integer();return;}
  if(c=='t'){token("true");return;}if(c=='f'){token("false");return;}if(c=='n'){token("null");return;}
  if(c=='['){++at;if(at<s.size()&&s[at]==']'){++at;return;}while(true){value(depth+1);char end=take();if(end==']')return;require(end==',',"key JSON list delimiter");}}
  if(c=='{'){++at;if(at<s.size()&&s[at]=='}'){++at;return;}while(true){quoted(false);require(take()==':',"key JSON member colon");value(depth+1);char end=take();if(end=='}')return;require(end==',',"key JSON object delimiter");}}
  require(false,"key JSON value token");
 }
 Key read(bool partial){
  token("{\"profile\":");vector<int>h=array();require(h.size()==10,"ten-entry hom profile");vector<int>flat;
  for(const char*name:{",\"p\":",",\"q\":",",\"r\":"}){token(name);auto x=array();flat.insert(flat.end(),x.begin(),x.end());}
  bool declared=false;int64_t length=-1;
  while(true){char c=take();if(c=='}')break;require(c==',',"canonical top-level field separator");string field=quoted(true);require(take()==':',"canonical top-level field colon");
   require(field!="profile"&&field!="p"&&field!="q"&&field!="r","duplicate leading key field");
   if(field=="prefix_length"){require(!declared,"duplicate prefix length");declared=true;length=integer();}else value();
  }
  require(take()=='\n'&&at==s.size(),"canonical record newline/end");
  if(partial){require(declared&&length>=0&&uint64_t(length)<=flat.size(),"declared prefix length");for(size_t i=0;i<flat.size();++i)require(i<size_t(length)?flat[i]>=0:flat[i]==-1,"key prefix/global unknown suffix");flat.resize(length);}
  else{require(!declared,"full record has no partial prefix length");for(int x:flat)require(x>=0,"complete nonnegative key");}
  return{std::move(h),std::move(flat)};
 }
};
Key raw_key(const string&raw,bool partial,bool table=false){
 return table?key_of(Parser(raw).parse(),partial,true):KeyTextReader(raw).read(partial);
}

class Lines {
 gzFile input=nullptr;array<char,65536>buffer{};
public:
 explicit Lines(const fs::path&p){input=gzopen(p.c_str(),"rb");require(input,"gzip input open");}
 Lines(const Lines&)=delete;Lines&operator=(const Lines&)=delete;
 ~Lines(){if(input)gzclose(input);}
 std::optional<string> next(){
  if(!input)return std::nullopt;string line;
  while(gzgets(input,buffer.data(),buffer.size())){
   line+=buffer.data();require(line.size()<=16777216,"record capacity");
   if(!line.empty()&&line.back()=='\n')return line;
  }
  require(line.empty(),"unterminated record");int error=0;gzerror(input,&error);
  require((error==Z_OK||error==Z_STREAM_END)&&gzeof(input),"gzip CRC/end");
  int rc=gzclose(input);input=nullptr;require(rc==Z_OK,"gzip close");return std::nullopt;
 }
};
struct Item{Key key;string raw;};
class PrefixCursor {
 Lines input;std::optional<Key>last;
public:
 std::optional<Item>current,previous;U64 records=0;map<vector<int>,U64>by;
 explicit PrefixCursor(const fs::path&p):input(p){advance();}
 void advance(){
  if(current)previous=std::move(current);
  auto raw=input.next();if(!raw){current.reset();return;}
  Key k=raw_key(*raw,true);
  if(last){require(*last<k,"strict global prefix order");require(!prefix_of(*last,k),"prefix-free cylinders");}
  last=k;++records;++by[k.first];current=Item{std::move(k),std::move(*raw)};
 }
 const Item*covering(const Key&k){
  while(current&&current->key<=k)advance();
  return previous&&prefix_of(previous->key,k)?&*previous:nullptr;
 }
 void finish(){while(current)advance();}
};
Json profile_counts(const map<vector<int>,U64>&by){
 Json rows=Json::arr();for(auto&[h,n]:by){Json row=Json::obj();row["profile"]=integers(h);row["records"]=Json(int64_t(n));rows.list.push_back(std::move(row));}return rows;
}
struct FullCounts{U64 old=0,covered=0,identical=0,prefixes=0;map<std::pair<vector<int>,string>,U64>by;};
FullCounts compare_full(const fs::path&prefix,const fs::path&before,const fs::path&after,bool table){
 PrefixCursor cursor(prefix);Lines a(before),b(after);std::optional<Key>last;FullCounts total;
 while(auto raw=a.next()){
  Key k=raw_key(*raw,false,table);
  if(last)require(table?*last<=k:*last<k,"old full-record order");last=k;++total.old;
  if(cursor.covering(k)){++total.covered;++total.by[{k.first,"covered"}];}
  else{auto next=b.next();require(next&&*next==*raw,"exact remaining full-record bytes");++total.identical;++total.by[{k.first,"identical_remaining"}];}
 }
 require(!b.next(),"unaccounted new full record");cursor.finish();total.prefixes=cursor.records;return total;
}
Json full_counts(const FullCounts&x){Json r=Json::obj();r["old"]=Json(int64_t(x.old));r["covered"]=Json(int64_t(x.covered));r["identical_remaining"]=Json(int64_t(x.identical));return r;}
Json full_details(const FullCounts&x){
 Json rows=Json::arr();for(auto&[key,count]:x.by){Json row=Json::obj();row["profile"]=integers(key.first);row["kind"]=Json(key.second);row["records"]=Json(int64_t(count));rows.list.push_back(std::move(row));}return rows;
}
void write_receipt(const fs::path&out,Json&result){
 require(!fs::exists(out),"receipt already exists");
 result["checker_source_sha256"]=Json(file_sha(__FILE__));
 fs::path support=fs::path(__FILE__).parent_path()/"../../monoid/code/check_universal_short_prunes.cpp";
 result["independent_infrastructure_sha256"]=Json(file_sha(support));
 std::ofstream f(out);require(bool(f),"receipt output open");f<<result.dump()<<'\n';f.close();require(bool(f),"receipt output close");
}
int main(int argc,char**argv){
 try{
  require(argc>=2,"mode required");string mode=argv[1];Json result=Json::obj(),inputs=Json::arr();
  auto input=[&](const fs::path&p){Json r=Json::obj();r["path"]=Json(p.string());r["sha256"]=Json(file_sha(p));inputs.list.push_back(std::move(r));};
  if(mode=="regression"){
   require(argc==9,"regression OLD_PREFIX NEW_PREFIX OLD_FULL NEW_FULL OLD_TABLE NEW_TABLE OUT");
   PrefixCursor cursor(argv[3]);Lines before(argv[2]);std::optional<Key>last;
   U64 old=0,equal=0,ancestor=0;map<vector<int>,U64>by;
   while(auto raw=before.next()){
    Key k=raw_key(*raw,true);if(last)require(*last<k,"strict old prefix order");last=k;
    const Item*match=cursor.covering(k);require(match,"old partial cylinder must be covered");
    if(match->key==k){require(match->raw==*raw,"equal prefix exact original bytes");++equal;}else ++ancestor;
    ++old;++by[k.first];
   }
   cursor.finish();U64 new_count=cursor.records;
   FullCounts universal=compare_full(argv[3],argv[4],argv[5],false);
   FullCounts tables=compare_full(argv[3],argv[6],argv[7],true);
   require(universal.prefixes==new_count&&tables.prefixes==new_count,"identical prefix stream cardinality across passes");
   result["status"]=Json("PASS_FAST_EXACT_PARTIAL_CYLINDER_AND_FULL_RECORD_REGRESSION");
   result["old_partial_prefixes"]=Json(int64_t(old));result["identical_partial_prefixes"]=Json(int64_t(equal));
   result["old_partial_prefixes_inside_strict_new_ancestor"]=Json(int64_t(ancestor));result["new_partial_prefixes"]=Json(int64_t(new_count));
   result["old_partial_prefix_counts"]=profile_counts(by);
   result["universal_records"]=full_counts(universal);result["universal_profile_accounting"]=full_details(universal);
   result["tables"]=full_counts(tables);result["table_profile_accounting"]=full_details(tables);
   for(int i=2;i<=7;++i)input(argv[i]);result["inputs"]=inputs;write_receipt(argv[8],result);
   std::cout<<"PASS regression old_prefixes="<<old<<" new_prefixes="<<new_count<<" old_full="<<universal.old<<'\n';
  }else if(mode=="disjoint"){
   require(argc==6,"disjoint PREFIX FULL TABLE OUT");
   U64 prefix_count=0;Json counts=Json::obj(),by=Json::obj();
   for(int i=3;i<=4;++i){
    PrefixCursor cursor(argv[2]);Lines full(argv[i]);std::optional<Key>last;U64 count=0;map<vector<int>,U64>profile;
    while(auto raw=full.next()){
     Key k=raw_key(*raw,false,i==4);if(last)require(i==4?*last<=k:*last<k,"remaining full-record order");last=k;
     require(!cursor.covering(k),"remaining full record overlaps a partial cylinder");++count;++profile[k.first];
    }
    cursor.finish();if(i==3)prefix_count=cursor.records;else require(cursor.records==prefix_count,"same prefix stream count");
    string name=i==3?"universal_records":"retained_tables";counts[name]=Json(int64_t(count));by[name]=profile_counts(profile);
   }
   result["status"]=Json("PASS_FAST_PREFIX_DISJOINT_FROM_ALL_FULL_RECORDS");result["partial_prefix_records"]=Json(int64_t(prefix_count));
   result["counts"]=counts;result["profile_counts"]=by;for(int i=2;i<=4;++i)input(argv[i]);result["inputs"]=inputs;write_receipt(argv[5],result);
   std::cout<<"PASS disjoint prefixes="<<prefix_count<<'\n';
  }else require(false,"unknown mode");
  return 0;
 }catch(const std::exception&e){std::cerr<<"FAIL: "<<e.what()<<'\n';return 1;}
}
