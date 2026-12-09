#define PAIR_SQUARE_LIBRARY
#include "AUDITS_1_20261209_pair_square.cpp"

bool verify(Data&D,const vector<int>&labels,const vector<int>&x){
 vector<int>slot(D.n,-1);for(size_t i=0;i<labels.size();i++)slot[labels[i]]=i;
 auto h=[&](int m,int r,int c){return slot[m]<0?D.h[m][r*D.a+c]:x[slot[m]*D.d+r*D.a+c];};
 for(int m:labels)for(int n:labels)for(int r=0;r<D.b;r++)for(int c=0;c<D.a;c++){
  int v=0;for(int s=0;s<D.b;s++)v+=D.B[m][r*D.b+s]*h(n,s,c);
  for(int t=0;t<D.a;t++)v+=h(m,r,t)*D.A[n][t*D.a+c];
  v-=h(D.table[m][n],r,c);v-=D.f[m][r]*D.g[n][c];if((v%3+3)%3)return false;
 }
 return true;
}
int main(int argc,char**argv){assert(argc==4);ifstream in(argv[1]),candidates(argv[2]);ofstream out(argv[3]);assert(in&&candidates&&out);int count;in>>count;vector<Data>data(count);for(Data&D:data)D.read(in);
 int howmany;candidates>>howmany;uint64_t exactcount=0,nonexactcount=0;
 for(int i=0;i<howmany;i++){
  int record,index,len;candidates>>record>>index>>len;Data&D=data[index];vector<int>extras;for(int j=0;j<D.n;j++)if(D.pos[j]>=0)extras.push_back(j);
  vector<int>labels(len);for(int&v:labels){int k;candidates>>k;v=extras[k];}
  Solver S(D,labels);bool exact=S.run();out<<"{\"candidate_index\":"<<record<<",\"ambient_index\":"<<index<<",\"size\":"<<D.p*D.q+1+len<<",\"square_exact\":"<<(exact?"true":"false")<<",\"linear_rank\":"<<S.rank;
  if(exact){exactcount++;auto x=S.primitive();assert(verify(D,labels,x));out<<",\"primitive\":\"";for(int v:x)out<<v;out<<"\"";}else nonexactcount++;
  out<<"}\n";if(i%10000==0){out.flush();cerr<<i<<" "<<exactcount<<" "<<nonexactcount<<"\n";}
 }
 cerr<<"complete "<<howmany<<" "<<exactcount<<" "<<nonexactcount<<"\n";
}
