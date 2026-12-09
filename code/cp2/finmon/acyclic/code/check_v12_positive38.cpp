// Positive control: the independently certified 38-arrow category must not be pruned.
#define main frozen_enumerator_main
#include "search_five_v12.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=2)return 2;
 const vector<int>h={2,4,3,1,5,6,3,4,3,2};
 const vector<int>products={10,9,8,7,9,11,13,11,11,12,11,14,14,14,10,7,10,10,8,11,13,11,13,11,13,14,14,14,11,11,13,11,14,14,14,11,13,11,11,14,14,14,11,11,11,12,14,14,14,11,13,13,13,14,14,14,14,14,14,14,14,14,20,21,21,21,26,26,26,20,20,25,24,26,26,28,20,21,25,25,26,26,28,20,23,21,23,26,27,26,22,25,22,24,28,26,28,26,26,26,26,28,28,27,26,26,28,26,28,33,33,34,33,33,35,34,35};
 n=5+accumulate(h.begin(),h.end(),0);for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)hp.push_back({i,j});hom.assign(25,{});
 for(int i=0;i<5;i++){src.push_back(i);dst.push_back(i);hom[i*5+i].push_back(i);}
 for(int j=0;j<10;j++)for(int q=0;q<h[j];q++){int id=src.size();src.push_back(hp[j].first);dst.push_back(hp[j].second);hom[hp[j].first*5+hp[j].second].push_back(id);}
 vector<int>T(n*n,-2);size_t at=0;
 for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(dst[a]==src[b]){if(a<5)T[a*n+b]=b;else if(b<5)T[a*n+b]=a;else T[a*n+b]=products.at(at++);}
 if(at!=products.size())throw runtime_error("literal product count");
 simplex.assign(5,{});for(int a=5;a<n;a++)simplex[1].push_back({a});
 for(int d=2;d<=4;d++)for(const auto&w:simplex[d-1])for(int a=5;a<n;a++)if(dst[w.back()]==src[a]){auto v=w;v.push_back(a);simplex[d].push_back(v);}
 for(int d=1;d<=4;d++)sort(simplex[d].begin(),simplex[d].end());
 pair_index.assign(n*n,-1);triple_index.assign(n*n*n,-1);full_triple_index.assign(n*n*n,-1);
 for(size_t j=0;j<simplex[2].size();j++){auto&w=simplex[2][j];pair_index[w[0]*n+w[1]]=j;}
 int r=0;for(size_t j=0;j<simplex[3].size();j++){auto&w=simplex[3][j];full_triple_index[(w[0]*n+w[1])*n+w[2]]=j;if(src[w.front()]==0&&dst[w.back()]==4)triple_index[(w[0]*n+w[1])*n+w[2]]=r++;}
 if(top_betti(T)!=1)throw runtime_error("positive control top homology");
 universal.open(argv[1]);bool prune=universal_obstruction(T,h);universal.close();
 if(prune||universal_h3||universal_h2||universal_square)throw runtime_error("Known CP2 model falsely pruned");
 cout<<"{\"status\":\"PASS_POSITIVE_38_ARROW_CONTROL\",\"universal_pruned\":false,\"top_betti\":1}\n";
}
