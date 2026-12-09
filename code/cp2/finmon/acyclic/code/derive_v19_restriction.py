#!/usr/bin/env python3
"""Freeze explicit short-cycle filling certificates as a separate v19 engine."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19')
PARENT=OWN/'code/search_five_v18.cpp';DEST=OWN/'code/search_five_v19.cpp'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(PARENT)=='2bb1e85624ab0e3208ac7d6a29ebbfa4d39181002515b652ae28729329af4724'
source=PARENT.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before))
 source=source.replace(before,after);changes.append({'before':before,'after':after})
replace('// V18: completed P/R simple-image forests certify explicit short-map prefix cylinders.',
        '// V19: every short two-cycle explicitly filled by known consecutive three-boundaries.\n// V18: completed P/R simple-image forests certify explicit short-map prefix cylinders.')
replace('partial_forest03=0,partial_forest14=0;',
        'partial_forest03=0,partial_forest14=0,partial_restriction03=0,partial_restriction14=0;')
new=r'''
struct RestrictionWitness{vector<Mask>cycles,fillings;array<int,4>dimensions{};int known=0;};
unordered_map<string,vector<Mask>>restriction_cycle_cache;
set<string>restriction_failed_source_cache;
string restriction_code(const vector<int>&values){string out;for(int z:values)out.push_back(char(z+1));return out;}
string restriction_hex(Mask value){string out;do{out.push_back("0123456789abcdef"[int(value&15)]);value>>=4;}while(value);reverse(out.begin(),out.end());return "0x"+out;}
vector<Mask>restriction_kernel(int X,int Y,int J,const vector<int>&P){
 if(X+Y+J>128||X*Y>128)throw runtime_error("Restriction kernel capacity exceeded");
 array<Mask,128>basis{},combination{};vector<Mask>cycles;
 for(int x=0;x<X;x++)for(int y=0;y<Y;y++){
  int j=x*Y+y;if(P[j]<0)throw runtime_error("Incomplete restriction base map");
  Mask value=(Mask(1)<<x)^(Mask(1)<<(X+y))^(Mask(1)<<(X+Y+P[j])),combo=Mask(1)<<j;
  while(value){int p=bit(value);if(!basis[p]){basis[p]=value;combination[p]=combo;break;}value^=basis[p];combo^=combination[p];}
  if(!value)cycles.push_back(combo);
 }
 return cycles;
}
bool restriction_fill(int X,int Y,int Z,int J,int K,const vector<int>&L,const vector<int>&R,bool left,RestrictionWitness&out){
 int f2=X*Y+X*K+J*Z+Y*Z,f3=X*Y*Z;
 if(f2>128||f3>128)throw runtime_error("Restriction filling capacity exceeded");
 if(left){
  string key=restriction_code(L);auto found=restriction_cycle_cache.find(key);
  if(found==restriction_cycle_cache.end())found=restriction_cycle_cache.emplace(key,restriction_kernel(X,Y,J,L)).first;
  out.cycles=found->second;
 }else out.cycles=restriction_kernel(Y,Z,K,R);
 out.dimensions={left?X+Y+J:Y+Z+K,left?X*Y:Y*Z,f2,f3};
 array<Mask,128>basis{},combination{};
 for(int x=0;x<X;x++)for(int y=0;y<Y;y++)for(int z=0;z<Z;z++)if(L[x*Y+y]>=0&&R[y*Z+z]>=0){
  out.known++;int j=(x*Y+y)*Z+z;
  Mask value=(Mask(1)<<(x*Y+y))^(Mask(1)<<(X*Y+x*K+R[y*Z+z]))
    ^(Mask(1)<<(X*Y+X*K+L[x*Y+y]*Z+z))^(Mask(1)<<(X*Y+X*K+J*Z+y*Z+z));
  Mask combo=Mask(1)<<j;
  while(value){int p=bit(value);if(!basis[p]){basis[p]=value;combination[p]=combo;break;}value^=basis[p];combo^=combination[p];}
 }
 int shift=left?0:X*Y+X*K+J*Z;
 for(Mask cycle:out.cycles){
  Mask value=cycle<<shift,fill=0;
  while(value){int p=bit(value);if(!basis[p])return false;value^=basis[p];fill^=combination[p];}
  out.fillings.push_back(fill);
 }
 return true;
}
// Only failed source(P,Q) tests and complete P kernel bases are memoized.
// Neither depends on R or on longer compositions. Eviction only recomputes.
bool short_restriction(const vector<int>&comp,const vector<int>&h){
 if(restriction_cycle_cache.size()>4096)restriction_cycle_cache.clear();
 if(restriction_failed_source_cache.size()>4096)restriction_failed_source_cache.clear();
 const int A=h[0],U=h[1],B=h[4],V=h[5],C=h[7],W=h[8],D=h[9];
 vector<int>P(A*B,-1),Q(B*C,-1),R(C*D,-1);bool completeP=true,completeR=true;
 for(int a=0;a<A;a++)for(int b=0;b<B;b++){int z=comp[hom[1][a]*n+hom[7][b]];if(z<0)completeP=false;else P[a*B+b]=z-hom[2][0];}
 for(int b=0;b<B;b++)for(int c=0;c<C;c++){int z=comp[hom[7][b]*n+hom[13][c]];if(z>=0)Q[b*C+c]=z-hom[8][0];}
 for(int c=0;c<C;c++)for(int d=0;d<D;d++){int z=comp[hom[13][c]*n+hom[19][d]];if(z<0)completeR=false;else R[c*D+d]=z-hom[14][0];}
 string which,side;RestrictionWitness witness;
 if(completeP){
  string key=restriction_code(P)+char(127)+restriction_code(Q);
  if(!restriction_failed_source_cache.count(key)){
   if(restriction_fill(A,B,C,U,V,P,Q,true,witness)){which="03";side="012";}
   else restriction_failed_source_cache.insert(key);
  }
 }
 if(which.empty()&&completeR){
  witness=RestrictionWitness{};
  if(restriction_fill(B,C,D,V,W,Q,R,false,witness)){which="14";side="234";}
 }
 if(which.empty())return false;
 bool unknown=false;int prefix=0;ExactCounter raw=1;
 for(auto[data,bound]:vector<pair<const vector<int>*,int>>{{&P,U},{&Q,V},{&R,W}})for(int z:*data){
  if(z<0){unknown=true;if(raw>(~ExactCounter(0))/bound)throw runtime_error("Raw restriction prefix count exceeds128bits");raw*=bound;}else{if(unknown)throw runtime_error("Restriction short assignment is not a prefix");prefix++;}
 }
 if(which=="03"){partial03++;partial_restriction03++;}else{partial14++;partial_restriction14++;}
 if(partial_raw>(~ExactCounter(0))-raw)throw runtime_error("Raw prefix total exceeds128bits");partial_raw+=raw;
 auto list=[&](const vector<int>&x){partial<<'[';for(size_t i=0;i<x.size();i++){if(i)partial<<',';partial<<x[i];}partial<<']';};
 partial<<"{\"profile\":";list(h);partial<<",\"p\":";list(P);partial<<",\"q\":";list(Q);partial<<",\"r\":";list(R);
 partial<<",\"connected_graph\":\""<<which<<"\",\"vertex_counts\":["<<A*V+U*C<<','<<B*W+V*D<<"],\"prefix_length\":"<<prefix<<",\"raw_short_completions\":\""<<decimal_counter(raw)<<"\"";
 partial<<",\"short_restriction_gate\":true,\"restriction_side\":\""<<side<<"\",\"chain_dimensions\":[";
 for(int i=0;i<4;i++){if(i)partial<<',';partial<<witness.dimensions[i];}
 partial<<"],\"known_triples\":"<<witness.known<<",\"cycle_basis_and_fillings\":[";
 for(size_t j=0;j<witness.cycles.size();j++){if(j)partial<<',';partial<<"{\"cycle\":\""<<restriction_hex(witness.cycles[j])<<"\",\"filling\":\""<<restriction_hex(witness.fillings[j])<<"\"}";}
 partial<<"]}\n";return true;
}

'''
marker='// Exact finite cochain calculation for the universal category only.'
replace(marker,new+marker)
replace('  if(short_map_forest(comp,h))return;',
        '  if(short_map_forest(comp,h))return;\n  if(short_restriction(comp,h))return;')
replace('array<unsigned long long,17>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14,partial_forest03,partial_forest14}',
        'array<unsigned long long,19>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14,partial_forest03,partial_forest14,partial_restriction03,partial_restriction14}')
replace(' cacheU.clear();cacheV.clear();cacheW.clear();',
        ' cacheU.clear();cacheV.clear();cacheW.clear();restriction_cycle_cache.clear();restriction_failed_source_cache.clear();')
replace(r'<<partial_forest14-before[16]<<",\"partial_raw_short_completions\":\""',
        r'<<partial_forest14-before[16]<<",\"short_restriction03_pruned\":"<<partial_restriction03-before[17]<<",\"short_restriction14_pruned\":"<<partial_restriction14-before[18]<<",\"partial_raw_short_completions\":\""')
replace(r'<<partial_forest14<<",\"partial_raw_short_completions\":\""',
        r'<<partial_forest14<<",\"short_restriction03_pruned\":"<<partial_restriction03<<",\"short_restriction14_pruned\":"<<partial_restriction14<<",\"partial_raw_short_completions\":\""')
assert not DEST.exists();DEST.write_text(source);WORK.mkdir(parents=True,exist_ok=True)
old_manifest_path=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v18/source_manifest.json')
old=json.loads(old_manifest_path.read_text())
proofs=old['proofs']+[bind(OWN/'notes/partial_short_restriction.tex')]
record={'status':'FROZEN_V19_PARTIAL_SHORT_RESTRICTION_DERIVATIVE','utc':datetime.now(timezone.utc).isoformat(),
 'source':str(DEST),'source_sha256':sha(DEST),'parent_source':bind(PARENT),'parent_source_manifest':bind(old_manifest_path),
 'derivation_source':bind(Path(__file__)),'proofs':proofs,'schema':bind(OWN/'notes/partial_short_restriction_schema_v19.md'),
 'changes':changes,'scope':'Only explicit short-cycle filling prefix gates and counters are added after all six older winners. Failed-source memoization depends only on completeP and the exact Q prefix; kernel cache depends only on completeP; both reset per profile and evict by recomputation. No existing canonical, profile, cohomology or full-table algorithm changes.'}
p=WORK/'source_manifest.json';assert not p.exists();p.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'status':record['status'],'source_sha256':sha(DEST),'manifest_sha256':sha(p)}))
