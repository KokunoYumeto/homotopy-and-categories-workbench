struct GeneratedGraphs{array<int,2>vertices{-1,-1},counts{-1,-1};};
GeneratedGraphs generated_graph_data(const vector<int>&P,const vector<int>&Q,const vector<int>&R,const vector<int>&h){
 const int A=h[0],U=h[1],B=h[4],V=h[5],C=h[7],W=h[8],D=h[9];
 GeneratedGraphs out;vector<unsigned char>usedQ(V,0);for(int v:Q)if(v>=0)usedQ[v]=1;
 auto count_active=[&](vector<int>&parent,const vector<unsigned char>&active,int which){
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  vector<unsigned char>seen(parent.size(),0);out.vertices[which]=0;out.counts[which]=0;
  for(size_t i=0;i<active.size();i++)if(active[i]){out.vertices[which]++;int r=root(int(i));if(!seen[r]){seen[r]=1;out.counts[which]++;}}
 };
 if(find(P.begin(),P.end(),-1)==P.end()){
  int N=A*V+U*C;vector<int>parent(N);iota(parent.begin(),parent.end(),0);vector<unsigned char>active(N,0),usedP(U,0);
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  for(int u:P)usedP[u]=1;
  for(int u=0;u<U;u++)if(usedP[u])for(int c=0;c<C;c++)active[A*V+u*C+c]=1;
  for(int a=0;a<A;a++)for(int v=0;v<V;v++)if(usedQ[v])active[a*V+v]=1;
  for(int a=0;a<A;a++)for(int b=0;b<B;b++)for(int c=0;c<C;c++)if(Q[b*C+c]>=0){
   int x=a*V+Q[b*C+c],y=A*V+P[a*B+b]*C+c;
   if(!active[x]||!active[y])throw runtime_error("Generated03 edge outside declared vertex set");
   parent[root(x)]=root(y);
  }
  count_active(parent,active,0);
 }
 if(find(R.begin(),R.end(),-1)==R.end()){
  int N=B*W+V*D;vector<int>parent(N);iota(parent.begin(),parent.end(),0);vector<unsigned char>active(N,0),usedR(W,0);
  auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
  for(int w:R)usedR[w]=1;
  for(int b=0;b<B;b++)for(int w=0;w<W;w++)if(usedR[w])active[b*W+w]=1;
  for(int v=0;v<V;v++)if(usedQ[v])for(int d=0;d<D;d++)active[B*W+v*D+d]=1;
  for(int b=0;b<B;b++)for(int c=0;c<C;c++)for(int d=0;d<D;d++)if(Q[b*C+c]>=0){
   int x=b*W+R[c*D+d],y=B*W+Q[b*C+c]*D+d;
   if(!active[x]||!active[y])throw runtime_error("Generated14 edge outside declared vertex set");
   parent[root(x)]=root(y);
  }
  count_active(parent,active,1);
 }
 return out;
}
bool generated_long_graph(const vector<int>&comp,const vector<int>&h){
 const int A=h[0],U=h[1],B=h[4],V=h[5],C=h[7],W=h[8],D=h[9];
 vector<int>P(A*B,-1),Q(B*C,-1),R(C*D,-1);
 for(int a=0;a<A;a++)for(int b=0;b<B;b++){int z=comp[hom[1][a]*n+hom[7][b]];if(z>=0)P[a*B+b]=z-hom[2][0];}
 for(int b=0;b<B;b++)for(int c=0;c<C;c++){int z=comp[hom[7][b]*n+hom[13][c]];if(z>=0)Q[b*C+c]=z-hom[8][0];}
 for(int c=0;c<C;c++)for(int d=0;d<D;d++){int z=comp[hom[13][c]*n+hom[19][d]];if(z>=0)R[c*D+d]=z-hom[14][0];}
 auto graphs=generated_graph_data(P,Q,R,h);string which;
 if(graphs.counts[0]==1)which="03";else if(graphs.counts[1]==1)which="14";else return false;
 bool unknown=false;int prefix=0;ExactCounter raw=1;
 for(auto[data,bound]:vector<pair<const vector<int>*,int>>{{&P,U},{&Q,V},{&R,W}})for(int z:*data){
  if(z<0){unknown=true;if(raw>(~ExactCounter(0))/bound)throw runtime_error("Raw generated prefix count exceeds128bits");raw*=bound;}
  else{if(unknown)throw runtime_error("Generated short assignment is not a prefix");prefix++;}
 }
 if(which=="03"){partial03++;partial_generated03++;}else{partial14++;partial_generated14++;}
 if(partial_raw>(~ExactCounter(0))-raw)throw runtime_error("Raw prefix total exceeds128bits");partial_raw+=raw;
 auto list=[&](const vector<int>&x){partial<<'[';for(size_t i=0;i<x.size();i++){if(i)partial<<',';partial<<x[i];}partial<<']';};
 partial<<"{\"profile\":";list(h);partial<<",\"p\":";list(P);partial<<",\"q\":";list(Q);partial<<",\"r\":";list(R);
 partial<<",\"connected_graph\":\""<<which<<"\",\"vertex_counts\":["<<A*V+U*C<<','<<B*W+V*D<<"],\"prefix_length\":"<<prefix<<",\"raw_short_completions\":\""<<decimal_counter(raw)<<"\"";
 partial<<",\"generated_long_gate\":true,\"generated_vertex_counts\":["<<graphs.vertices[0]<<','<<graphs.vertices[1]<<"],\"generated_component_counts\":["<<graphs.counts[0]<<','<<graphs.counts[1]<<"]}\n";
 return true;
}

