#include <vector>
#include <iostream>
#include <cstdint>
using namespace std;
int M,N,S,one,ASize;vector<int>pw;
struct DecodedMap{
 int code;
 int operator[](int coordinate)const{
  if(coordinate>=S)return 0;
  return S==8?((code>>(3*coordinate))&7):(code/pw[coordinate])%S;
 }
};
struct DecodedMaps{DecodedMap operator[](int code)const{return {code};}};
DecodedMaps fn;vector<int>perms;
int main(){
 uint64_t count=0;
 for(S=4;S<=8;++S){
  pw={1};for(int i=0;i<S;++i)pw.push_back(pw.back()*S);
  for(int f=0;f<pw[S];++f){
   int old=f;
   for(int x=0;x<8;++x){
    int expected=x<S?old%S:0;if(x<S)old/=S;
    if(fn[f][x]!=expected){cerr<<"mismatch "<<S<<' '<<f<<' '<<x<<'\n';return 1;}
    ++count;
   }
   if(old!=0)return 2;
  }
 }
 cout<<"{\"status\":\"PASS_ALL_ENCODED_DIGITS_AND_TRAILING_ZEROS\",\"comparisons\":"<<count<<"}\n";
}
