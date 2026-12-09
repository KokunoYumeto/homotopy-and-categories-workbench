// Memory-management control only; no census completion is inferred here.
#define main frozen_four17_bounded_main
#include "four17_bisets_bounded.cpp"
#undef main

int main(int argc,char**argv){
 if(argc!=2)return 2;
 catalog_order_limit=6;load_catalog(argv[1]);
 if(catalog[6].size()<65)throw runtime_error("Need65 distinct actual corner tables");
 biset_cache.clear();vector<shared_ptr<vector<Biset>>> kept;
 for(int i=0;i<65;i++){
  kept.push_back(bisets(catalog[6][i],6,vector<int>{0},1,1));
  if(biset_cache.size()!=size_t(i<64?i+1:1))throw runtime_error("Unexpected exact eviction state");
 }
 for(const auto&p:kept){
  if(!p||p->size()!=1)throw runtime_error("Lost live action list after cache clear");
  const auto&b=p->front();
  if(b.left!=vector<int>(6,0)||b.right!=vector<int>{0}||b.aut!=vector<int>{0}||b.orbit!=1)
   throw runtime_error("Incorrect one-state biset list");
 }
 cout<<"{\"status\":\"PASS_65_KEYS_EVICTION_AND_LIVE_SHARED_OWNERSHIP\",\"keys_inserted\":65,\"final_cache_entries\":1,\"retained_complete_lists\":65}\n";
 return 0;
}
