#define PAIR_SQUARE_LIBRARY
#include "AUDITS_1_20261209_pair_square.cpp"

bool check_primitive(const Data&D,const vector<int>&labels,const vector<int>&x){
 vector<int>slots(D.n,-1);for(size_t j=0;j<labels.size();j++)slots[labels[j]]=j;
 auto value=[&](int m,int r,int c){return slots[m]<0?D.h[m][r*D.a+c]:x[slots[m]*D.d+r*D.a+c];};
 for(int m:labels)for(int n:labels){int mn=D.table[m][n];assert(slots[mn]>=0||D.pos[mn]<0);
  for(int i=0;i<D.b;i++)for(int j=0;j<D.a;j++){
   int left=-value(mn,i,j);for(int k=0;k<D.b;k++)left+=D.B[m][i*D.b+k]*value(n,k,j);
   for(int k=0;k<D.a;k++)left+=value(m,i,k)*D.A[n][k*D.a+j];
   if(((left-D.f[m][i]*D.g[n][j])%3+3)%3)return false;
  }
 }
 return true;
}
int main(int argc,char**argv){assert(argc==4||argc==5);ifstream in(argv[1]),certs(argv[2]);ofstream out(argv[3]);int count;in>>count;vector<Data>D(count);for(auto&z:D)z.read(in);int total;certs>>total;bool corrupt=argc==5;
 for(int rec=0;rec<total;rec++){
  int id,ambient,k;certs>>id>>ambient>>k;auto&z=D[ambient];vector<int>extra;for(int j=0;j<z.n;j++)if(z.pos[j]>=0)extra.push_back(j);
  vector<int>labels(k);for(int&v:labels){int s;certs>>s;v=extra[s];}string digits;if(k)certs>>digits;assert((int)digits.size()==k*z.d);vector<int>x;for(char c:digits){assert(c>='0'&&c<='2');x.push_back(c-'0');}
  if(corrupt&&rec==0){bool altered=false;for(size_t j=0;j<x.size();j++){int old=x[j];x[j]=(old+1)%3;if(!check_primitive(z,labels,x)){altered=true;break;}x[j]=old;}assert(altered);}
  assert(check_primitive(z,labels,x));
 }
 string trailing;assert(!(certs>>trailing));out<<"{\"explicit_square_primitives_verified\":"<<total<<",\"field\":3}\n";
}
