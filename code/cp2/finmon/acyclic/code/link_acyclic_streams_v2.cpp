// Independent literal-stream join.  Imports no search or certificate code.
// Reconstructs the original profile/product JSON from each full TSV table and
// compares it byte for byte with the corresponding search output record.
#include <array>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <map>
#include <openssl/evp.h>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <zlib.h>
using namespace std;
void require(bool b,const string&m){if(!b)throw runtime_error(m);}
struct Hash {
 EVP_MD_CTX *ctx=EVP_MD_CTX_new();
 Hash(){require(ctx&&EVP_DigestInit_ex(ctx,EVP_sha256(),nullptr)==1,"hash init");}
 void add(const string&s){require(EVP_DigestUpdate(ctx,s.data(),s.size())==1,"hash update");}
 string finish(){unsigned char bytes[EVP_MAX_MD_SIZE];unsigned len=0;require(EVP_DigestFinal_ex(ctx,bytes,&len)==1,"hash final");ostringstream out;for(unsigned i=0;i<len;i++)out<<hex<<setw(2)<<setfill('0')<<int(bytes[i]);return out.str();}
 ~Hash(){EVP_MD_CTX_free(ctx);}
};
bool line(gzFile f,string&out){array<char,16384>b{};if(!gzgets(f,b.data(),b.size()))return false;out=b.data();require(!out.empty()&&out.back()=='\n',"partial line");return true;}
void close_input(gzFile f){int error=0;gzerror(f,&error);require((error==Z_OK||error==Z_STREAM_END)&&gzeof(f),"gzip EOF/CRC");require(gzclose(f)==Z_OK,"gzip close");}
int main(int argc,char**argv){
 require(argc==3,"usage: link_acyclic_streams TABLES.jsonl.gz CERTIFICATES.tsv.gz");
 auto start=chrono::steady_clock::now();gzFile a=gzopen(argv[1],"rb"),b=gzopen(argv[2],"rb");require(a&&b,"gzip open");
 Hash ha,hb;string input,cert;require(line(b,cert)&&cert=="source\ttarget\tcomposition\treason\talpha\tprimitive\n","header");hb.add(cert);
 uint64_t records=0;map<string,uint64_t>profiles;
 while(line(a,input)){
  ha.add(input);require(line(b,cert),"certificate ended before tables");hb.add(cert);
  vector<string> f;istringstream stream(cert);string item;while(getline(stream,item,'\t'))f.push_back(item);require(f.size()==6,"field count");
  int n=f[0].size();require(n>=19&&n<=32&&f[1].size()==size_t(n)&&f[2].size()==size_t(n*n),"table shape");
  vector<int>s(n),t(n);for(int i=0;i<n;i++){s[i]=f[0][i]-'0';t[i]=f[1][i]-'0';require(s[i]>=0&&s[i]<5&&t[i]>=0&&t[i]<5,"object range");if(i<5)require(s[i]==i&&t[i]==i,"identity order");}
  string profile="[";int next=5;
  for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){
   int size=0;while(next<n&&s[next]==i&&t[next]==j){next++;size++;}require(size>0,"ordered support");if(profile.size()>1)profile+=',';profile+=to_string(size);
  }
  require(next==n,"all arrows in profile");profile+=']';
  string reconstructed="{\"profile\":"+profile+",\"products\":[";bool first=true;
  for(int i=5;i<n;i++)for(int j=5;j<n;j++)if(t[i]==s[j]){int v=f[2][j*n+i]-'0';require(v>=5&&v<n,"composition label");if(!first)reconstructed+=',';first=false;reconstructed+=to_string(v);}
  reconstructed+="]}\n";require(reconstructed==input,"literal table mismatch at record "+to_string(records+1));profiles[profile]++;records++;
 }
 require(!line(b,cert),"extra certificate record");close_input(a);close_input(b);
 cout<<"{\"status\":\"PASS\",\"records\":"<<records<<",\"tables_sha256\":\""<<ha.finish()<<"\",\"certificate_sha256\":\""<<hb.finish()<<"\",\"profile_records\":[";bool first=true;
 for(const auto&p:profiles){if(!first)cout<<',';first=false;cout<<"{\"profile\":"<<p.first<<",\"records\":"<<p.second<<'}';}
 cout<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
