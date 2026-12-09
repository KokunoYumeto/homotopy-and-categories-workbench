// Generate a literal high-pair positive control for the separate checker.
// This producer is not imported by any independent checker.
#include "../../converse/scope18/cup18_producer.hpp"
#include <sstream>
int main(int argc,char**argv){
 using namespace std;if(argc!=2)return 2;ifstream in(argv[1]);string line;
 cout<<"source\ttarget\tcomposition\treason\talpha\tprimitive\n";
 while(getline(in,line)){
  istringstream ss(line);string a,b,c;if(!getline(ss,a,'\t')||!getline(ss,b,'\t')||!getline(ss,c,'\t'))return 3;
  int n=a.size();assert(n<=18&&b.size()==a.size()&&c.size()==size_t(n*n));
  vector<int>s(n),t(n);vector<vector<int>>T(n,vector<int>(n));
  for(int i=0;i<n;++i){s[i]=a[i]-'0';t[i]=b[i]-'0';for(int j=0;j<n;++j)T[i][j]=c[i*n+j]=='.'?-1:c[i*n+j]-'0';}
  auto z=cup_producer::verify_category(T,s,t,2);assert(z.reason==2);
  cout<<a<<'\t'<<b<<'\t'<<c<<'\t'<<z.reason<<'\t'<<cup_producer::hexword(z.u,z.n2)<<'\t'<<cup_producer::hexword(z.primitive,z.n3)<<'\n';
  cerr<<"normalized dimensions "<<z.n1<<' '<<z.n2<<' '<<z.n3<<' '<<z.n4<<'\n';
 }
}
