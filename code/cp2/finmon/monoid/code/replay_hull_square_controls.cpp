// Direct control harness for the separately frozen square-only cup producer.
// Its output is subsequently checked by an independent literal checker.
#include "cup19_hull_square_producer.hpp"
#include <zlib.h>
#include <sstream>
using namespace std;
static void require(bool v,const char*s){if(!v)throw runtime_error(s);}
static vector<string> fields(const string&s){stringstream in(s);vector<string>v;string x;while(getline(in,x,'\t'))v.push_back(x);return v;}
int main(int argc,char**argv){
 require(argc==4,"usage: replay_hull_square_controls INPUT.gz EXPECTED_REASON OUTPUT.gz");
 int expected=stoi(argv[2]);require(expected==2||expected==4,"control reason");
 gzFile in=gzopen(argv[1],"rb"),out=gzopen(argv[3],"wb3");require(in&&out,"control gzip open");
 string header="source\ttarget\tcomposition\treason\talpha\tprimitive\n";
 array<char,16384>buffer{};require(gzgets(in,buffer.data(),buffer.size()),"control header");require(string(buffer.data())==header,"control exact header");
 require(gzwrite(out,header.data(),header.size())==int(header.size()),"control header write");
 uint64_t records=0,positive_h3=0,assoc=0,cocycles=0,primitive_equations=0;int maximum_pairs=0,maximum_triples=0;
 while(gzgets(in,buffer.data(),buffer.size())){
  string line(buffer.data());require(!line.empty()&&line.back()=='\n',"control complete line");line.pop_back();auto f=fields(line);require(f.size()==6,"control fields");
  int n=f[0].size();require(f[1].size()==size_t(n)&&f[2].size()==size_t(n*n),"control dimensions");
  vector<int>s(n),t(n);vector<vector<int>>T(n,vector<int>(n));
  for(int a=0;a<n;++a){s[a]=f[0][a]-'0';t[a]=f[1][a]-'0';for(int b=0;b<n;++b)T[a][b]=f[2][n*a+b]=='.'?-1:f[2][n*a+b]-'0';}
  auto r=cup_producer::verify_category(T,s,t,2);require(r.reason==expected,"new classifier expected reason");
  require(stoi(f[3])==(expected==4?3:2),"exact historical control reason");
  require(cup_producer::hexword(r.u,r.n2)==f[4],"same literal cohomology generator");
  if(expected==4)require(r.h3>0&&f[5]=="-","all former positive-H3 controls remain frontiers");
  else require(cup_producer::hexword(r.primitive,r.n3)==f[5],"unchanged exact square primitive");
  string record=f[0]+'\t'+f[1]+'\t'+f[2]+'\t'+to_string(r.reason)+'\t'+f[4]+'\t'+f[5]+'\n';
  require(gzwrite(out,record.data(),record.size())==int(record.size()),"control record write");
  ++records;positive_h3+=r.h3>0;assoc+=r.triples;cocycles+=r.cocycle_equations;primitive_equations+=r.primitive_equations;
  maximum_pairs=max(maximum_pairs,r.n2);maximum_triples=max(maximum_triples,r.n3);
 }
 int error=0;gzerror(in,&error);require((error==Z_OK||error==Z_STREAM_END)&&gzeof(in),"control CRC/EOF");
 require(gzclose(in)==Z_OK&&gzclose(out)==Z_OK,"control gzip close");
 cout<<"{\"status\":\"PASS\",\"records\":"<<records<<",\"new_reason\":"<<expected<<",\"positive_H3\":"<<positive_h3<<",\"associativity_equations\":"<<assoc<<",\"cocycle_equations\":"<<cocycles<<",\"primitive_equations\":"<<primitive_equations<<",\"maximum_pairs\":"<<maximum_pairs<<",\"maximum_triples\":"<<maximum_triples<<"}\n";
}
