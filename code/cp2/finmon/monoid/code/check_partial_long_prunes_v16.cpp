// Independent v16 fast checker for singleton/tree-stalk partial prefix certificates.
// Earlier frozen checker is unchanged; old singleton-record digests are preserved.
// Only shared infrastructure from our already independently reviewed checker
// is included: strict JSON, SHA256, all-vertex BFS, serialization and gzip.
// No producer/search implementation or enumeration data is imported.
#define main unused_full_universal_checker_entry
#include "check_universal_short_prunes.cpp"
#undef main

// Nonnegative integers of arbitrary length, in base 10^9.  All completion
// counts and their sums use this class; no 64/128-bit count truncation occurs.
struct BigNatural {
 static constexpr uint32_t base=1000000000;
 vector<uint32_t> digits;
 explicit BigNatural(uint32_t n=0){if(n)digits.push_back(n);}
 void multiply(uint32_t n){
  if(!n){digits.clear();return;}
  uint64_t carry=0;
  for(auto&d:digits){uint64_t x=uint64_t(d)*n+carry;d=x%base;carry=x/base;}
  while(carry){digits.push_back(carry%base);carry/=base;}
 }
 void add(const BigNatural&other){
  digits.resize(std::max(digits.size(),other.digits.size()),0);uint64_t carry=0;
  for(size_t i=0;i<digits.size();++i){uint64_t x=uint64_t(digits[i])+carry+(i<other.digits.size()?other.digits[i]:0);digits[i]=x%base;carry=x/base;}
  if(carry)digits.push_back(carry);
 }
 string decimal()const{
  if(digits.empty())return "0";
  string out=std::to_string(digits.back());
  for(size_t i=digits.size()-1;i-->0;){string part=std::to_string(digits[i]);out.append(9-part.size(),'0');out+=part;}
  return out;
 }
};

struct PrefixChecked {Json actual;vector<int>prefix,profile;string graph;BigNatural raw;bool tree=false;};

PrefixChecked check_prefix(const Json&record,int expected){
 auto profile=numbers(record.at("profile"));require(profile.size()==10,"positive ten-hom profile");
 int64_t ambient=5;for(int x:profile){require(x>0,"positive ten-hom profile");ambient+=x;}
 if(expected>=0)require(ambient==expected,"ambient arrow count");
 require(ambient<100000,"prefix profile resource bound");
 int A=profile[0],U=profile[1],B=profile[4],V=profile[5],C=profile[7],W=profile[8],D=profile[9];
 auto P=numbers(record.at("p")),Q=numbers(record.at("q")),R=numbers(record.at("r"));
 require(int64_t(A)*B==int64_t(P.size())&&int64_t(B)*C==int64_t(Q.size())&&int64_t(C)*D==int64_t(R.size()),"P/Q/R dimensions/range");
 for(int x:P)require(x>=-1&&x<U,"P dimensions/range");
 for(int x:Q)require(x>=-1&&x<V,"Q dimensions/range");
 for(int x:R)require(x>=-1&&x<W,"R dimensions/range");
 require(P.size()+Q.size()+R.size()<size_t(INT_MAX),"prefix size resource bound");
 vector<int>flat=P;flat.insert(flat.end(),Q.begin(),Q.end());flat.insert(flat.end(),R.begin(),R.end());
 size_t k=std::find(flat.begin(),flat.end(),-1)-flat.begin();
 for(size_t i=k;i<flat.size();++i)require(flat[i]==-1,"one global unknown suffix");
 require(record.at("prefix_length").num()==int64_t(k),"prefix length");
 for(const auto*values:{&P,&Q,&R}){
  int used=0;for(int x:*values){if(x<0)break;require(x<=used,"first-use output labels");if(x==used)++used;}
 }
 int64_t n03=int64_t(A)*V+int64_t(U)*C,n14=int64_t(B)*W+int64_t(V)*D;
 require(n03<INT_MAX&&n14<INT_MAX,"graph vertex resource bound");
 vector<int>vertices{int(n03),int(n14)};
 require(numbers(record.at("vertex_counts"))==vertices,"all-vertex graph sizes");
 vector<std::pair<int,int>>edges03,edges14;
 for(int a=0;a<A;++a)for(int b=0;b<B;++b)for(int c=0;c<C;++c)
  if(P[a*B+b]>=0&&Q[b*C+c]>=0)edges03.emplace_back(a*V+Q[b*C+c],A*V+P[a*B+b]*C+c);
 for(int b=0;b<B;++b)for(int c=0;c<C;++c)for(int d=0;d<D;++d)
  if(Q[b*C+c]>=0&&R[c*D+d]>=0)edges14.emplace_back(b*W+R[c*D+d],B*W+Q[b*C+c]*D+d);
 auto count03=components(vertices[0],edges03).second,count14=components(vertices[1],edges14).second;
 bool tree=false;string graph;
 if(count03==1)graph="03";
 else if(count14==1)graph="14";
 else if(count03==2&&(U<=2||(A<=2&&B<=3))){graph="03";tree=true;}
 else if(count14==2&&(W<=2||(D<=2&&C<=3))){graph="14";tree=true;}
 require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton03/singleton14/tree03/tree14 priority");
 auto flag=record.object.find("tree_stalk_gate");auto declared_counts=record.object.find("component_counts");
 if(tree){
  require(flag!=record.object.end()&&flag->second.kind==Json::Bool&&flag->second.integer==1,"explicit tree-stalk flag");
  require(declared_counts!=record.object.end(),"tree gate component counts required");
 }else require(flag==record.object.end(),"singleton record has no tree flag");
 if(declared_counts!=record.object.end())require(numbers(declared_counts->second)==vector<int>{count03,count14},"actual known graph component counts");
 vector<int>missing{int(std::count(P.begin(),P.end(),-1)),int(std::count(Q.begin(),Q.end(),-1)),int(std::count(R.begin(),R.end(),-1))};
 BigNatural raw(1);array<int,3>bounds{U,V,W};for(int i=0;i<3;++i)for(int j=0;j<missing[i];++j)raw.multiply(bounds[i]);
 require(record.at("raw_short_completions").str()==raw.decimal(),"exact unrestricted raw completion count");
 vector<int>prefix(flat.begin(),flat.begin()+k);Json actual=Json::obj();
 actual["prefix"]=integers(prefix);actual["vertex_counts"]=integers(vertices);
 require(edges03.size()<size_t(INT_MAX)&&edges14.size()<size_t(INT_MAX),"edge count resource bound");
 actual["known_edges"]=integers(vector<int>{int(edges03.size()),int(edges14.size())});
 actual["component_counts"]=integers(vector<int>{count03,count14});actual["connected_graph"]=Json(graph);
 actual["unassigned_cells"]=integers(missing);actual["raw_short_completions"]=Json(raw.decimal());
 if(tree){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["tree_stalk_gate"]=flag;}
 return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree};
}

struct PrefixTotals {U64 records=0,graph03=0,graph14=0,tree03=0,tree14=0;BigNatural raw;};

int main(int argc,char**argv){
 try{
  vector<fs::path>sources;fs::path output,details;int expected=-1;
  for(int i=1;i<argc;++i){string x=argv[i];if(x=="--out"||x=="--records"||x=="--expected-arrows"){
    require(i+1<argc,"missing option argument");string value=argv[++i];if(x=="--out")output=value;else if(x=="--records")details=value;else expected=std::stoi(value);
   }else{require(!x.empty()&&x[0]!='-',"unknown option");sources.emplace_back(x);}}
  require(!sources.empty()&&!output.empty(),"usage: check_partial_long_prunes SOURCES... --out RECEIPT [--expected-arrows N] [--records DETAIL.tsv.gz]");
  auto start=std::chrono::steady_clock::now();map<vector<int>,vector<int>>last;map<vector<int>,PrefixTotals>profiles;
  PrefixTotals total;Json inputs=Json::arr();Sha ordered;gzFile detail=nullptr;
  if(!details.empty()){
   if(!details.parent_path().empty())fs::create_directories(details.parent_path());detail=gzopen(details.c_str(),"wb");require(detail,"detail output open");
   require(gzputs(detail,"source_index\tline\tprofile\tprefix\tconnected_graph\tcomponents\traw_short_completions\n")>0,"detail header write");
  }
  for(size_t source_index=0;source_index<sources.size();++source_index){
   const auto&path=sources[source_index];gzFile file=gzopen(path.c_str(),"rb");require(file,"prefix input open");array<char,65536>buffer{};string pending;U64 count=0;
   while(gzgets(file,buffer.data(),buffer.size())){
    pending+=buffer.data();require(pending.size()<=16777216,"prefix record resource limit");if(pending.empty()||pending.back()!='\n')continue;
    Json record=Parser(pending).parse();PrefixChecked actual=check_prefix(record,expected);pending.clear();
    auto previous=last.find(actual.profile);
    if(previous!=last.end()){
     const auto&p=previous->second;require(p<actual.prefix,"strict per-profile lexicographic order");
     require(!(p.size()<=actual.prefix.size()&&std::equal(p.begin(),p.end(),actual.prefix.begin())),"prefix-free cylinders");
    }
    last[actual.profile]=actual.prefix;auto&row=profiles[actual.profile];++count;++total.records;++row.records;
    if(actual.graph=="03"){++row.graph03;++total.graph03;}else{++row.graph14;++total.graph14;}
    if(actual.tree){if(actual.graph=="03"){++row.tree03;++total.tree03;}else{++row.tree14;++total.tree14;}}
    row.raw.add(actual.raw);total.raw.add(actual.raw);
    Json joined=Json::obj();joined["source_index"]=Json(int64_t(source_index));joined["line"]=Json(int64_t(count));joined["prefix_record"]=record;joined["independent"]=actual.actual;
    string serialized=joined.dump();serialized+='\n';ordered.update(serialized);
    if(detail){string line=std::to_string(source_index)+'\t'+std::to_string(count)+'\t'+pretty_array(actual.profile)+'\t'+pretty_array(actual.prefix)+'\t'+actual.graph+'\t'+pretty_array(numbers(actual.actual.at("component_counts")))+'\t'+actual.raw.decimal()+'\n';require(gzwrite(detail,line.data(),line.size())==int(line.size()),"detail record write");}
    if(count%100000==0)std::cerr<<"verified "<<path.filename().string()<<' '<<count<<" prefixes\n";
   }
   require(pending.empty(),"unterminated prefix record");int error=0;gzerror(file,&error);require((error==Z_OK||error==Z_STREAM_END)&&gzeof(file),"gzip CRC or EOF");require(gzclose(file)==Z_OK,"gzip input close");
   Json input=Json::obj();input["path"]=Json(path.string());input["sha256"]=Json(file_sha(path));input["records"]=Json(int64_t(count));inputs.list.push_back(std::move(input));
  }
  if(detail)require(gzclose(detail)==Z_OK,"detail gzip close");
  Json result=Json::obj();result["status"]=Json("PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX");result["records"]=Json(int64_t(total.records));
  Json graphs=Json::obj();if(total.graph03)graphs["03"]=Json(int64_t(total.graph03));if(total.graph14)graphs["14"]=Json(int64_t(total.graph14));result["connected_graph_counts"]=graphs;
  result["tree_stalk03_pruned"]=Json(int64_t(total.tree03));result["tree_stalk14_pruned"]=Json(int64_t(total.tree14));result["gate_version"]=Json("v16_singleton_or_two_component_tree_stalk");
  result["partial_long03_pruned"]=Json(int64_t(total.graph03));result["partial_long14_pruned"]=Json(int64_t(total.graph14));result["partial_raw_short_completions"]=Json(total.raw.decimal());
  Json rows=Json::arr();for(const auto&[profile,v]:profiles){Json row=Json::obj();row["profile"]=integers(profile);row["records"]=Json(int64_t(v.records));row["partial_long03_pruned"]=Json(int64_t(v.graph03));row["partial_long14_pruned"]=Json(int64_t(v.graph14));row["tree_stalk03_pruned"]=Json(int64_t(v.tree03));row["tree_stalk14_pruned"]=Json(int64_t(v.tree14));row["partial_raw_short_completions"]=Json(v.raw.decimal());rows.list.push_back(std::move(row));}result["profile_counts"]=rows;
  result["inputs"]=inputs;result["ordered_record_and_graph_comparison_sha256"]=Json(ordered.finish());
  fs::path source_file=__FILE__;result["checker_sha256"]=Json(file_sha(source_file));
  result["independent_support_source_sha256"]=Json(file_sha(source_file.parent_path()/"check_universal_short_prunes.cpp"));
  result["integer_arithmetic"]=Json("Unbounded base-10^9 nonnegative integers; raw suffix count U^rP V^rQ W^rR");
  result["scope_note"]=Json("Every supplied prefix is legal, satisfies the singleton or two-component tree-stalk graph gate, is exactly counted and prefix-free within its profile. Exhaustive subtree/remaining-record coverage is a separate scope join; this receipt alone does not claim the entire search is complete.");
  result["seconds"]=Json::number(std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
  if(!details.empty()){Json d=Json::obj();d["path"]=Json(details.string());d["sha256"]=Json(file_sha(details));result["per_record_receipt"]=d;}
  if(!output.parent_path().empty())fs::create_directories(output.parent_path());std::ofstream out(output);require(bool(out),"receipt output open");out<<result.dump()<<'\n';out.close();require(bool(out),"receipt output write");
  std::cout<<"{\"status\":\"PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX\",\"records\":"<<total.records<<",\"partial_long03_pruned\":"<<total.graph03<<",\"partial_long14_pruned\":"<<total.graph14<<",\"partial_raw_short_completions\":\""<<total.raw.decimal()<<"\"}\n";
  return 0;
 }catch(const std::exception&e){std::cerr<<"FAIL: "<<e.what()<<'\n';return 1;}
}
