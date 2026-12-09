// Wrap the checked generic cup producer for the fresh five-object table stream.
#include "acyclic_cup_producer_v2.hpp"
#include <zlib.h>
#include <stdexcept>
using namespace std;
void ensure(bool ok,const string&m){if(!ok)throw runtime_error(m);}
vector<int> numbers(const string&s){vector<int>v;for(size_t i=0;i<s.size();){if(s[i]>='0'&&s[i]<='9'){int x=0;do{x=10*x+s[i++]-'0';}while(i<s.size()&&s[i]>='0'&&s[i]<='9');v.push_back(x);}else i++;}return v;}
void write(gzFile f,const string&s){ensure(gzwrite(f,s.data(),s.size())==int(s.size()),"gzip output failure");}
int main(int argc,char**argv){
 if(argc!=3)return 2;
 auto start=chrono::steady_clock::now();gzFile in=gzopen(argv[1],"rb"),out=gzopen(argv[2],"wb6");ensure(in&&out,"gzip open");
 write(out,"source\ttarget\tcomposition\treason\talpha\tprimitive\n");
 array<char,16384>buffer{};uint64_t count=0,zero=0,other=0,triples=0,coc=0,square=0;
 while(gzgets(in,buffer.data(),buffer.size())){
  string line(buffer.data());ensure(!line.empty()&&line.back()=='\n',"partial table record");auto vals=numbers(line);ensure(vals.size()>=10,"profile");
  vector<int>s{0,1,2,3,4},t=s;int pos=0;
  for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){int size=vals[pos++];for(int a=0;a<size;a++){s.push_back(i);t.push_back(j);}}
  int n=s.size();ensure(n<=32,"size");vector<vector<int>>T(n,vector<int>(n,-1));pos=10;
  for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(t[a]==s[b]){int v=a<5?b:b<5?a:vals.at(pos++);ensure(v<n,"product range");T[b][a]=v;}
  ensure(pos==int(vals.size()),"product count");
  auto r=cup_producer::verify_category(T,s,t,5);ensure(r.reason>=2,"input retained gate mismatch");
  string output;for(int a:s)output+=char('0'+a);output+='\t';for(int a:t)output+=char('0'+a);output+='\t';
  for(const auto&row:T)for(int a:row)output+=a<0?'.':char('0'+a);
  output+='\t';output+=to_string(r.reason);output+='\t';output+=cup_producer::hexword(r.u,r.n2);output+='\t';output+=(r.reason==2?cup_producer::hexword(r.primitive,r.n3):"-");output+='\n';write(out,output);
  count++;if(r.reason==2)zero++;else{other++;cerr<<"UNEXCLUDED record="<<count<<" reason="<<r.reason<<"\n";}
  triples+=r.triples;coc+=r.cocycle_equations;square+=r.primitive_equations;
 }
 int err=0;gzerror(in,&err);ensure((err==Z_OK||err==Z_STREAM_END)&&gzeof(in),"input gzip end");ensure(gzclose(in)==Z_OK&&gzclose(out)==Z_OK,"gzip close");
 double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<"{\"status\":\"COMPLETE\",\"records\":"<<count<<",\"square_zero\":"<<zero<<",\"unexcluded\":"<<other<<",\"associativity_equations\":"<<triples<<",\"cocycle_equations\":"<<coc<<",\"primitive_equations\":"<<square<<",\"seconds\":"<<sec<<"}\n";
}
