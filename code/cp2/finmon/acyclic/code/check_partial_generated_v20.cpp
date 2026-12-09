// Independent V20 tagged-generated-vertex BFS and earlier prefix checker.
// Earlier frozen checker is unchanged; old singleton-record digests are preserved.
// Only shared infrastructure from our already independently reviewed checker
// is included: strict JSON, SHA256, all-vertex BFS, serialization and gzip.
// No producer/search implementation or enumeration data is imported.
#define main unused_full_universal_checker_entry
#include "../../monoid/code/check_universal_short_prunes.cpp"
#include <set>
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


struct ImageForest {int vertices=0,edges=0,count=0;bool valid=false;};
ImageForest image_forest(int vertices,const vector<vector<int>>&images){
 std::set<std::pair<int,int>>simple;
 for(const auto&image:images){
  std::set<int>values(image.begin(),image.end());require(values.size()<=2,"short image cardinality at most two");
  for(int v:values)require(v>=0&&v<vertices,"short image vertex range");
  if(values.size()==2)simple.emplace(*values.begin(),*values.rbegin());
 }
 vector<std::pair<int,int>>edges(simple.begin(),simple.end());
 int count=components(vertices,edges).second;
 require(edges.size()<size_t(INT_MAX),"simple short edge count bound");
 return{vertices,int(edges.size()),count,int(edges.size())==vertices-count};
}
struct RestrictionData {
 Matrix d2,d3;vector<unsigned char>usable;vector<int>embeddings,dimensions;
 vector<vector<U64>>kernel;int known=0;bool eligible=false;
};
vector<vector<U64>>left_pivot_kernel(const Matrix&m){
 int words=(m.cols+63)/64;vector<vector<U64>>rows(m.rows,vector<U64>(words,0));
 for(int j=0;j<m.cols;++j)for(int i=0;i<m.rows;++i)if(m.column(j)[i/64]>>(i%64)&1)rows[i][j/64]|=U64(1)<<(j%64);
 vector<int>pivots;int used=0;
 for(int j=0;j<m.cols;++j){
  int pivot=used;while(pivot<m.rows&&!bit(rows[pivot],j))++pivot;if(pivot==m.rows)continue;
  std::swap(rows[pivot],rows[used]);
  for(int i=0;i<m.rows;++i)if(i!=used&&bit(rows[i],j))for(int w=0;w<words;++w)rows[i][w]^=rows[used][w];
  pivots.push_back(j);++used;
 }
 vector<vector<U64>>out;
 for(int free=0;free<m.cols;++free)if(std::find(pivots.begin(),pivots.end(),free)==pivots.end()){
  vector<U64>v(words,0);v[free/64]|=U64(1)<<(free%64);
  for(size_t i=0;i<pivots.size();++i)if(bit(rows[i],free))v[pivots[i]/64]|=U64(1)<<(pivots[i]%64);
  out.push_back(std::move(v));
 }
 return out;
}
vector<U64>matrix_apply(const Matrix&m,const vector<U64>&v){
 vector<U64>out(m.words,0);for(int j=0;j<m.cols;++j)if(bit(v,j))for(int w=0;w<m.words;++w)out[w]^=m.column(j)[w];return out;
}
vector<U64>embed_cycle(const RestrictionData&data,const vector<U64>&v){
 vector<U64>out(data.d3.words,0);for(size_t j=0;j<data.embeddings.size();++j)if(bit(v,int(j))){int p=data.embeddings[j];out[p/64]|=U64(1)<<(p%64);}return out;
}
RestrictionData restriction_data(int X,int Y,int Z,int J,int K,const vector<int>&left,const vector<int>&right,bool left_base){
 require(std::max({int64_t(X)+Y+J,int64_t(Y)+Z+K,int64_t(X)*Y,int64_t(Y)*Z,
  int64_t(X)*Y+int64_t(X)*K+int64_t(J)*Z+int64_t(Y)*Z,int64_t(X)*Y*Z})<=4096,"restriction checker resource capacity");
 using Arrow=array<int,3>;using Pair=std::pair<Arrow,Arrow>;
 auto arrows=[](int a,int b,int count){vector<Arrow>out;for(int i=0;i<count;++i)out.push_back({a,b,i});return out;};
 auto xs=arrows(0,1,X),ys=arrows(1,2,Y),zs=arrows(2,3,Z),js=arrows(0,2,J),ks=arrows(1,3,K);
 vector<Pair>pairs;auto add_pairs=[&](const vector<Arrow>&a,const vector<Arrow>&b){for(auto x:a)for(auto y:b)pairs.emplace_back(x,y);};
 add_pairs(xs,ys);add_pairs(xs,ks);add_pairs(js,zs);add_pairs(ys,zs);
 map<Pair,int>pair_index;for(size_t i=0;i<pairs.size();++i)pair_index[pairs[i]]=int(i);
 const auto&first=left_base?xs:ys;const auto&second=left_base?ys:zs;const auto&outputs=left_base?js:ks;const auto&values=left_base?left:right;
 require(std::find(values.begin(),values.end(),-1)==values.end(),"complete restriction base map");
 vector<Arrow>edges=first;edges.insert(edges.end(),second.begin(),second.end());edges.insert(edges.end(),outputs.begin(),outputs.end());
 map<Arrow,int>edge_index;for(size_t i=0;i<edges.size();++i)edge_index[edges[i]]=int(i);
 vector<Pair>base_pairs;for(auto a:first)for(auto b:second)base_pairs.emplace_back(a,b);
 RestrictionData out;out.d2=Matrix(edges.size(),base_pairs.size());out.d3=Matrix(pairs.size(),X*Y*Z);out.usable.assign(X*Y*Z,0);
 for(size_t i=0;i<base_pairs.size();++i){auto[a,b]=base_pairs[i];auto output=outputs[values[i]];
  out.d2.flip(i,edge_index.at(a));out.d2.flip(i,edge_index.at(b));out.d2.flip(i,edge_index.at(output));out.embeddings.push_back(pair_index.at(base_pairs[i]));
 }
 int column=0;
 for(auto a:xs)for(auto b:ys)for(auto c:zs){int ab=left[a[2]*Y+b[2]],bc=right[b[2]*Z+c[2]];
  if(ab>=0&&bc>=0){out.usable[column]=1;++out.known;vector<Pair>faces{{b,c},{js[ab],c},{a,ks[bc]},{a,b}};for(const auto&face:faces)out.d3.flip(column,pair_index.at(face));}
  ++column;
 }
 out.kernel=left_pivot_kernel(out.d2);out.dimensions={out.d2.rows,out.d2.cols,out.d3.rows,out.d3.cols};
 BinarySpan span(out.d3.rows);for(int j=0;j<out.d3.cols;++j)span.add(out.d3.column(j));int old_rank=span.count;
 for(const auto&cycle:out.kernel){auto embedded=embed_cycle(out,cycle);span.add(embedded.data());}
 out.eligible=span.count==old_rank;return out;
}
Json verify_restriction_certificate(const Json&record,const RestrictionData&data,const string&side){
 const auto&flag=record.at("short_restriction_gate");require(flag.kind==Json::Bool&&flag.integer==1,"explicit short-restriction flag");
 require(record.at("restriction_side").str()==side,"restriction side");
 require(numbers(record.at("chain_dimensions"))==data.dimensions,"literal chain dimensions");
 require(record.at("known_triples").num()==data.known,"known three-simplex count");
 const auto&entries=record.at("cycle_basis_and_fillings");require(entries.kind==Json::List,"cycle/filling list");
 BinarySpan cycles(data.d2.cols);
 for(const auto&entry:entries.list){
  require(entry.kind==Json::Object&&entry.object.size()==2&&entry.object.count("cycle")&&entry.object.count("filling"),"exact cycle/filling fields");
  auto cycle=cochain(entry.at("cycle").str(),data.d2.cols),filling=cochain(entry.at("filling").str(),data.d3.cols);
  auto boundary=matrix_apply(data.d2,cycle);require(std::all_of(boundary.begin(),boundary.end(),[](U64 x){return x==0;}),"literal short two-cycle equation");
  for(int j=0;j<data.d3.cols;++j)require(data.usable[j]||!bit(filling,j),"no coefficient on unknown three-simplex");
  require(matrix_apply(data.d3,filling)==embed_cycle(data,cycle),"every literal filling coordinate");cycles.add(cycle.data());
 }
 int dimension=data.kernel.size();require(int(entries.list.size())==dimension&&cycles.count==dimension,"complete independent short kernel basis");
 Json checks=Json::obj();checks["kernel_dimension"]=Json(int64_t(dimension));checks["cycle_equations"]=Json(int64_t(dimension)*data.d2.rows);
 checks["filling_equations"]=Json(int64_t(dimension)*data.d3.rows);checks["basis_rank_checks"]=Json(int64_t(1));
 checks["unknown_coefficient_checks"]=Json(int64_t(dimension)*(data.d3.cols-data.known));return checks;
}

struct GeneratedGraphData {vector<int>vertices{-1,-1},counts{-1,-1};};
GeneratedGraphData generated_graphs(const vector<int>&h,const vector<int>&P,const vector<int>&Q,const vector<int>&R){
 int A=h[0],B=h[4],C=h[7],D=h[9];GeneratedGraphData out;std::set<int>used_q;
 for(int value:Q)if(value>=0)used_q.insert(value);
 using Vertex=array<int,3>;
 if(std::find(P.begin(),P.end(),-1)==P.end()){
  std::set<int>image(P.begin(),P.end());vector<Vertex>vertices;
  for(int u:image)for(int c=0;c<C;++c)vertices.push_back({0,u,c});
  for(int a=0;a<A;++a)for(int v:used_q)vertices.push_back({1,a,v});
  map<Vertex,int>index;for(size_t i=0;i<vertices.size();++i)index.emplace(vertices[i],int(i));
  require(!vertices.empty()&&index.size()==vertices.size(),"nonempty tagged generated03 vertices");
  vector<std::pair<int,int>>edges;
  for(int a=0;a<A;++a)for(int b=0;b<B;++b)for(int c=0;c<C;++c)if(Q[b*C+c]>=0)
   edges.emplace_back(index.at({0,P[a*B+b],c}),index.at({1,a,Q[b*C+c]}));
  out.vertices[0]=vertices.size();out.counts[0]=components(out.vertices[0],edges).second;
 }
 if(std::find(R.begin(),R.end(),-1)==R.end()){
  std::set<int>image(R.begin(),R.end());vector<Vertex>vertices;
  for(int b=0;b<B;++b)for(int w:image)vertices.push_back({0,b,w});
  for(int v:used_q)for(int d=0;d<D;++d)vertices.push_back({1,v,d});
  map<Vertex,int>index;for(size_t i=0;i<vertices.size();++i)index.emplace(vertices[i],int(i));
  require(!vertices.empty()&&index.size()==vertices.size(),"nonempty tagged generated14 vertices");
  vector<std::pair<int,int>>edges;
  for(int b=0;b<B;++b)for(int c=0;c<C;++c)for(int d=0;d<D;++d)if(Q[b*C+c]>=0)
   edges.emplace_back(index.at({0,b,R[c*D+d]}),index.at({1,Q[b*C+c],d}));
  out.vertices[1]=vertices.size();out.counts[1]=components(out.vertices[1],edges).second;
 }
 return out;
}

struct PrefixChecked {Json actual;vector<int>prefix,profile;string graph;BigNatural raw;bool tree=false,forest=false,restriction=false,generated=false;};

PrefixChecked check_prefix(const Json&record,int expected){
 auto profile=numbers(record.at("profile"));require(profile.size()==10,"positive ten-hom profile");
 int64_t ambient=5;for(int x:profile){require(x>0,"positive ten-hom profile");ambient+=x;}
 if(expected>=0)require(ambient==expected,"ambient arrow count");
 require(ambient<100000,"prefix profile resource bound");
 int A=profile[0],U=profile[1],L=profile[2],B=profile[4],V=profile[5],H=profile[6],C=profile[7],W=profile[8],D=profile[9];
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
 bool tree=false,forest=false,restriction=false,generated=false;string graph,restriction_side;ImageForest forest_data;RestrictionData restriction_result;GeneratedGraphData generated_result;
 if(count03==1)graph="03";
 else if(count14==1)graph="14";
 else if(count03==2&&(U<=2||(A<=2&&B<=3))){graph="03";tree=true;}
 else if(count14==2&&(W<=2||(D<=2&&C<=3))){graph="14";tree=true;}

 if(graph.empty()&&A<=2&&L<=2&&std::find(P.begin(),P.end(),-1)==P.end()){
  vector<vector<int>>images;for(int b=0;b<B;++b){vector<int>image;for(int a=0;a<A;++a)image.push_back(P[a*B+b]);images.push_back(std::move(image));}
  auto found=image_forest(U,images);if(found.valid){graph="03";forest=true;forest_data=found;}
 }
 if(graph.empty()&&D<=2&&H<=2&&std::find(R.begin(),R.end(),-1)==R.end()){
  vector<vector<int>>images;for(int c=0;c<C;++c){vector<int>image;for(int d=0;d<D;++d)image.push_back(R[c*D+d]);images.push_back(std::move(image));}
  auto found=image_forest(W,images);if(found.valid){graph="14";forest=true;forest_data=found;}
 }

 if(graph.empty()&&std::find(P.begin(),P.end(),-1)==P.end()){
  auto found=restriction_data(A,B,C,U,V,P,Q,true);if(found.eligible){graph="03";restriction=true;restriction_side="012";restriction_result=std::move(found);}
 }
 if(graph.empty()&&std::find(R.begin(),R.end(),-1)==R.end()){
  auto found=restriction_data(B,C,D,V,W,Q,R,false);if(found.eligible){graph="14";restriction=true;restriction_side="234";restriction_result=std::move(found);}
 }
 if(graph.empty()){
  auto found=generated_graphs(profile,P,Q,R);
  if(found.counts[0]==1){graph="03";generated=true;generated_result=found;}
  else if(found.counts[1]==1){graph="14";generated=true;generated_result=found;}
 }
 require(!graph.empty()&&record.at("connected_graph").str()==graph,"singleton/tree/forest/restriction/generated full priority");
 auto flag=record.object.find("tree_stalk_gate");auto declared_counts=record.object.find("component_counts");
 if(tree){
  require(flag!=record.object.end()&&flag->second.kind==Json::Bool&&flag->second.integer==1,"explicit tree-stalk flag");
  require(declared_counts!=record.object.end(),"tree gate component counts required");
 }else require(flag==record.object.end(),"non-tree winner has no tree flag");

 if(declared_counts!=record.object.end())require(numbers(declared_counts->second)==vector<int>{count03,count14},"actual known graph component counts");
 if(forest){
  auto tag=record.object.find("short_forest_gate");require(tag!=record.object.end()&&tag->second.kind==Json::Bool&&tag->second.integer==1,"explicit completed-short-forest flag");
  require(record.at("forest_vertices").num()==forest_data.vertices,"actual forest vertices");
  require(record.at("forest_edges").num()==forest_data.edges,"actual forest edges");
  require(record.at("forest_components").num()==forest_data.count,"actual forest components");
 }else for(const auto&name:{"short_forest_gate","forest_vertices","forest_edges","forest_components"})require(record.object.find(name)==record.object.end(),"no forest fields on an older winner");

 Json restriction_checks;
 if(restriction)restriction_checks=verify_restriction_certificate(record,restriction_result,restriction_side);
 else for(const auto&name:{"short_restriction_gate","restriction_side","chain_dimensions","known_triples","cycle_basis_and_fillings"})require(record.object.find(name)==record.object.end(),"no restriction fields on an older winner");
 if(generated){
  const auto&flag=record.at("generated_long_gate");require(flag.kind==Json::Bool&&flag.integer==1,"explicit generated-long flag");
  require(numbers(record.at("generated_vertex_counts"))==generated_result.vertices,"actual generated vertex counts");
  require(numbers(record.at("generated_component_counts"))==generated_result.counts,"actual generated component counts");
 }else for(const auto&name:{"generated_long_gate","generated_vertex_counts","generated_component_counts"})require(record.object.find(name)==record.object.end(),"no generated fields on an older winner");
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

 if(forest){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["short_forest_gate"]=flag;
  actual["forest_vertices"]=Json(int64_t(forest_data.vertices));actual["forest_edges"]=Json(int64_t(forest_data.edges));actual["forest_components"]=Json(int64_t(forest_data.count));}

 if(restriction){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["short_restriction_gate"]=flag;
  actual["restriction_side"]=Json(restriction_side);actual["chain_dimensions"]=integers(restriction_result.dimensions);
  actual["known_triples"]=Json(int64_t(restriction_result.known));actual["restriction_certificate_checks"]=restriction_checks;}
 if(generated){Json flag;flag.kind=Json::Bool;flag.integer=1;actual["generated_long_gate"]=flag;
  actual["generated_vertex_counts"]=integers(generated_result.vertices);actual["generated_component_counts"]=integers(generated_result.counts);}
 return{std::move(actual),std::move(prefix),std::move(profile),std::move(graph),std::move(raw),tree,forest,restriction,generated};
}

struct PrefixTotals {U64 records=0,graph03=0,graph14=0,tree03=0,tree14=0,forest03=0,forest14=0,restriction03=0,restriction14=0,generated03=0,generated14=0;BigNatural raw;};

int main(int argc,char**argv){
 try{
  vector<fs::path>sources;fs::path output,details;int expected=-1;
  for(int i=1;i<argc;++i){string x=argv[i];if(x=="--out"||x=="--records"||x=="--expected-arrows"){
    require(i+1<argc,"missing option argument");string value=argv[++i];if(x=="--out")output=value;else if(x=="--records")details=value;else expected=std::stoi(value);
   }else{require(!x.empty()&&x[0]!='-',"unknown option");sources.emplace_back(x);}}
  require(!sources.empty()&&!output.empty(),"usage: check_partial_long_prunes SOURCES... --out RECEIPT [--expected-arrows N] [--records DETAIL.tsv.gz]");
  require(!fs::exists(output),"preserve existing receipt");if(!details.empty())require(!fs::exists(details),"preserve existing detail stream");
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
    if(actual.forest){if(actual.graph=="03"){++row.forest03;++total.forest03;}else{++row.forest14;++total.forest14;}}
    if(actual.restriction){if(actual.graph=="03"){++row.restriction03;++total.restriction03;}else{++row.restriction14;++total.restriction14;}}
    if(actual.generated){if(actual.graph=="03"){++row.generated03;++total.generated03;}else{++row.generated14;++total.generated14;}}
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
  result["tree_stalk03_pruned"]=Json(int64_t(total.tree03));result["tree_stalk14_pruned"]=Json(int64_t(total.tree14));result["short_forest03_pruned"]=Json(int64_t(total.forest03));result["short_forest14_pruned"]=Json(int64_t(total.forest14));result["short_restriction03_pruned"]=Json(int64_t(total.restriction03));result["short_restriction14_pruned"]=Json(int64_t(total.restriction14));result["generated_long03_pruned"]=Json(int64_t(total.generated03));result["generated_long14_pruned"]=Json(int64_t(total.generated14));result["gate_version"]=Json("v20_with_generated_long_connectivity");
  result["partial_long03_pruned"]=Json(int64_t(total.graph03));result["partial_long14_pruned"]=Json(int64_t(total.graph14));result["partial_raw_short_completions"]=Json(total.raw.decimal());
  Json rows=Json::arr();for(const auto&[profile,v]:profiles){Json row=Json::obj();row["profile"]=integers(profile);row["records"]=Json(int64_t(v.records));row["partial_long03_pruned"]=Json(int64_t(v.graph03));row["partial_long14_pruned"]=Json(int64_t(v.graph14));row["tree_stalk03_pruned"]=Json(int64_t(v.tree03));row["tree_stalk14_pruned"]=Json(int64_t(v.tree14));row["short_forest03_pruned"]=Json(int64_t(v.forest03));row["short_forest14_pruned"]=Json(int64_t(v.forest14));row["short_restriction03_pruned"]=Json(int64_t(v.restriction03));row["short_restriction14_pruned"]=Json(int64_t(v.restriction14));row["generated_long03_pruned"]=Json(int64_t(v.generated03));row["generated_long14_pruned"]=Json(int64_t(v.generated14));row["partial_raw_short_completions"]=Json(v.raw.decimal());rows.list.push_back(std::move(row));}result["profile_counts"]=rows;
  result["inputs"]=inputs;result["ordered_record_and_graph_comparison_sha256"]=Json(ordered.finish());
  fs::path source_file=__FILE__;result["checker_sha256"]=Json(file_sha(source_file));
  result["independent_support_source_sha256"]=Json(file_sha(source_file.parent_path()/"../../monoid/code/check_universal_short_prunes.cpp"));
  result["integer_arithmetic"]=Json("Unbounded base-10^9 nonnegative integers; raw suffix count U^rP V^rQ W^rR");
  result["scope_note"]=Json("Every supplied prefix is legal, satisfies its priority winner among singleton, two-component tree, completed-short-map forest, explicit short-cycle filling and generated-long connectivity gates, is exactly counted and prefix-free within its profile. Exhaustive subtree/remaining-record coverage is a separate scope join; this receipt alone does not claim the entire search is complete.");
  result["seconds"]=Json::number(std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
  if(!details.empty()){Json d=Json::obj();d["path"]=Json(details.string());d["sha256"]=Json(file_sha(details));result["per_record_receipt"]=d;}
  if(!output.parent_path().empty())fs::create_directories(output.parent_path());std::ofstream out(output);require(bool(out),"receipt output open");out<<result.dump()<<'\n';out.close();require(bool(out),"receipt output write");
  std::cout<<"{\"status\":\"PASS_EVERY_RECORDED_PARTIAL_LONG_PREFIX\",\"records\":"<<total.records<<",\"partial_long03_pruned\":"<<total.graph03<<",\"partial_long14_pruned\":"<<total.graph14<<",\"partial_raw_short_completions\":\""<<total.raw.decimal()<<"\"}\n";
  return 0;
 }catch(const std::exception&e){std::cerr<<"FAIL: "<<e.what()<<'\n';return 1;}
}
