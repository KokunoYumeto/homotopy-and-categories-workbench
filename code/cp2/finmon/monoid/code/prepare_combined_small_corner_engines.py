#!/usr/bin/env python3
"""Exact successors combining three proved source cuts and N4 action cuts.

The graph flags stay unchanged. The new monoid reductions are checked from
each literal table independently by the two engines, with separate counts.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=BASE/'combined_small_corners';OUT.mkdir(exist_ok=False)
def info(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
common=r'''
int outside_involution(const Source&A){
 if(M!=6||A.r!=2||A.c!=2)return -1;
 for(int a=1;a<M;++a)if(find(A.K.begin(),A.K.end(),a)==A.K.end()&&A.T[a][a]==0)return a;
 return -1;
}
int nil_actor(const Mat&T){int answer=-1;for(int a=1;a<N;++a)if(T[a][a]!=a){ck(answer<0,"unique nil actor");answer=a;}ck(answer>=0,"nil actor exists");return answer;}
string source_gate(const Source&A,int graph){
 if(graph&&(N==3||S<=4))return "projective_or_local_graph_whole_source_classes";
 if(extreme_source(A)>=0)return "semicentral_retract_whole_source_classes";
 if(idempotent_pair(A).first>=0)return "integral_idempotent_pair_whole_source_classes";
 return "";
}
string target_gate(const Source&A,const Band&B,const Target&t,int graph){
 bool row_independent=A.r==2&&A.c==2&&B.R[0]==B.R[2]&&B.R[1]==B.R[3];
 if(M==5&&row_independent)return "row_independent_P5";
 if(outside_involution(A)>=0&&row_independent)return "row_independent_six_involution_source";
 if(N==4&&nil_corner(t.T)&&S<=4)return "nilpotent_four_corner_small_states";
 if(N==4&&graph&&!nil_corner(t.T))return "projective_or_local_graph_target_scopes";
 return "";
}
'''
producer_helpers=r'''
bool nil_corner(const Mat&T){if(N!=4)return false;for(int u=1;u<4;++u)for(int v=1;v<4;++v)if(u!=v){int a=6-u-v;bool ok=T[a][a]==u;for(int i:{u,v}){ok=ok&&T[a][i]==i&&T[i][a]==u;for(int j:{u,v})ok=ok&&T[i][j]==j;}if(ok)return true;}return false;}
int extreme_source(const Source&A){for(int e=1;e<M;++e)if(A.T[e][e]==e){bool ok=true;for(int a=0;a<M;++a)if(A.T[e][A.T[a][e]]!=A.T[a][e])ok=false;if(ok)return e;}return -1;}
pair<int,int>idempotent_pair(const Source&A){
 for(int a=0;a<M;++a)if(A.T[a][a]==a)for(int e=0;e<M;++e)if(a!=e&&A.T[e][e]==e&&A.T[a][e]==e&&A.T[e][a]==e){
  auto quotient=[&](int x){return x==a?e:x;};bool ok=true;
  for(int x=0;x<M;++x){
   if(quotient(A.T[a][x])!=quotient(A.T[e][x])||quotient(A.T[x][a])!=quotient(A.T[x][e]))ok=false;
   pair<int,int>left=minmax(A.T[a][x],A.T[x][e]),right=minmax(A.T[x][a],A.T[e][x]);
   if(left!=right)ok=false;
  }
  if(ok)return {a,e};
 }
 return {-1,-1};
}
'''
checker_helpers=r'''
bool nil_corner(const Mat&T){if(N!=4)return false;const array<int,16>B={0,1,2,3,1,1,2,1,2,1,2,1,3,1,2,1};array<int,4>p={0,1,2,3};do{bool ok=true;for(int i=0;i<4;++i)for(int j=0;j<4;++j)if(T[p[i]][p[j]]!=p[B[4*i+j]])ok=false;if(ok)return true;}while(next_permutation(p.begin()+1,p.end()));return false;}
int extreme_source(const Source&A){for(int e=1;e<M;++e)if(A.T[e][e]==e){set<int>Me,eMe;for(int a=0;a<M;++a){Me.insert(A.T[a][e]);eMe.insert(A.T[A.T[e][a]][e]);}if(Me==eMe)return e;}return -1;}
pair<int,int>idempotent_pair(const Source&A){
 vector<int>idem;for(int a=0;a<M;++a)if(A.T[a][a]==a)idem.push_back(a);
 for(int a:idem)for(int e:idem)if(a!=e&&A.T[a][e]==e&&A.T[e][a]==e){
  auto related=[&](int u,int v){return u==v||((u==a||u==e)&&(v==a||v==e));};bool ok=true;
  for(int x=0;x<M;++x){
   if(!related(A.T[a][x],A.T[e][x])||!related(A.T[x][a],A.T[x][e]))ok=false;
   vector<int>difference(M);++difference[A.T[a][x]];--difference[A.T[e][x]];--difference[A.T[x][a]];++difference[A.T[x][e]];
   if(any_of(difference.begin(),difference.end(),[](int coefficient){return coefficient!=0;}))ok=false;
  }
  if(ok)return {a,e};
 }
 return {-1,-1};
}
'''
records=[]
for parent_name,child_name,producer in [
 ('triangular18_graph_r3_bisets.cpp','triangular18_combined_bisets.cpp',True),
 ('triangular18_graph_r3_compact_scope_check.cpp','triangular18_combined_scope_check.cpp',False)]:
 parent=ROOT/'monoid/code'/parent_name;child=ROOT/'monoid/code'/child_name
 assert not child.exists();source=parent.read_text();changes=[]
 def change(old,new):
  global source
  assert source.count(old)==1,(parent_name,old,source.count(old))
  source=source.replace(old,new);changes.append({'old':old,'new':new})
 anchor='struct Counters{' if producer else '// This predicate checks the literal sufficient witness'
 change(anchor,(producer_helpers if producer else checker_helpers)+common+anchor)
 change('ck(N==3&&targets.size()==1&&targets[0].r==1&&targets[0].c==2&&targets[0].g==1,"only the right-zero-three graph corner");',
        'ck((N==3&&targets.size()==1&&targets[0].r==1&&targets[0].c==2&&targets[0].g==1)||(N==4&&(S==4||M==6)&&targets.size()==6&&count_if(targets.begin(),targets.end(),[](const Target&t){return nil_corner(t.T);})==1),"reviewed small-corner scope");')
 if producer:
  change('for(auto target:targets){auto&T=target->T;uint64_t',
         'for(auto target:targets){auto&T=target->T;int nonidempotent=nil_corner(T)?nil_actor(T):-1;if(nonidempotent>=0)ck(M<=11&&S>4,"H-zero action restriction scope");uint64_t')
  change('function<void(vector<int>)>dfs=[&](vector<int>v){++nodes;if(!propagate(v))return;int variable=-1,best=-1;for(int a=1;a<N',
         'function<void(vector<int>)>dfs=[&](vector<int>v){++nodes;if(!propagate(v))return;if(nonidempotent>=0&&v[nonidempotent]>=0&&prod(v[nonidempotent],v[nonidempotent])==v[nonidempotent])return;int variable=-1,best=-1;for(int a=1;a<N')
  change('for(auto&A:sources){if(graph_flags[A.id]){++gates["projective_or_local_graph_source_classes"];continue;}for(auto&B:bands[{A.r,A.c}])',
         'for(auto&A:sources){string whole=source_gate(A,graph_flags[A.id]);if(!whole.empty()){++gates[whole];continue;}for(auto&B:bands[{A.r,A.c}])')
  change('string gate;bool row_independent=M==5&&A.r==2&&A.c==2&&B.R[0]==B.R[2]&&B.R[1]==B.R[3];if(row_independent)gate="row_independent_P5";',
         'string gate=target_gate(A,B,t,graph_flags[A.id]);')
 else:
  change('for(auto target:todo){auto&T=target->T;Records',
         'for(auto target:todo){auto&T=target->T;int nonidempotent=nil_corner(T)?nil_actor(T):-1;if(nonidempotent>=0)ck(M<=11&&S>4,"H-zero action restriction scope");Records')
  change('function<void(int)>dfs=[&](int k){++nodes;if(k<N){',
         'function<void(int)>dfs=[&](int k){++nodes;if(nonidempotent>=0&&nonidempotent<k&&reverse_prod(v[nonidempotent],v[nonidempotent])==v[nonidempotent])return;if(k<N){')
  change('if(graph_flags[A.id]){ck(rr.ended||stoi(rr.row[1])>A.id,"omitted graph source has right records");++gates["projective_or_local_graph_source_classes"];continue;}',
         'string whole=source_gate(A,graph_flags[A.id]);if(!whole.empty()){ck(rr.ended||stoi(rr.row[1])>A.id,"omitted source has right records");++gates[whole];continue;}')
  change('string gate;bool row_independent=M==5&&A.r==2&&A.c==2&&B.R[0]==B.R[2]&&B.R[1]==B.R[3];\n    if(row_independent)gate="row_independent_P5";',
         'string gate=target_gate(A,B,t,graph_flags[A.id]);')
  change('vector<Target*>todo;for(auto&t:targets)todo.push_back(&t);',
         'vector<Target*>todo;for(auto&t:targets)if(target_gate(A,B,t,graph_flags[A.id]).empty())todo.push_back(&t);')
  change(' ck(rr.ended&&lr.ended,"unconsumed stream suffix");',
         ' ck(rr.ended&&lr.ended,"unconsumed stream suffix");ck(omitted_left_records==0&&omitted_left_scopes==0,"source and band gates subsume the row-sign subset");')
 change('positive_band_source_no_fixed_state_with_checked_graph_source_partition',
        'positive_band_source_with_integral_reductions_and_nonidempotent_nil_actor')
 child.write_text(source);records.append({'parent':info(parent),'new_source':info(child),'replacements':changes})
proofs=[ROOT/'monoid/sections_local_graph_sources.tex',ROOT/'monoid/sections_nilpotent_four_small_states.tex',
 ROOT/'acyclic/notes/extreme_semicentral_idempotent.tex',ROOT/'acyclic/notes/idempotent_pair_integral_reduction.tex',
 ROOT/'acyclic/notes/nilpotent_four_idempotent_action_v2.tex',ROOT/'monoid/sections_row_independent_permutation_sources.tex']
result={'status':'PASS_EXACT_COMBINED_SMALL_CORNER_ENGINE_DERIVATIONS','source_derivations':records,
 'unchanged_graph_flag_scope':info(BASE/'graph_source_r3/inputs_and_engine_derivations.json'),
 'proofs':[info(p) for p in proofs],'program':info(Path(__file__)),
 'scope_note':'N3 or N4 only. N3 source classes use graph, then semicentral, then central-idempotent-pair reductions. N4 uses the same whole-source graph cut only with at most4states; otherwise graph cuts only the five nonnil targets. Nnil is omitted entirely with at most4states, or its action search is restricted to nonidempotent images of its unique nonidempotent actor using the H=0 theorem. The six-element involution sources omit row-independent band actions by the reviewed sign theorem. Each reduction has a distinct priority/count; no runtime completion is asserted.'}
(OUT/'engine_derivations.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'replacement_counts':[len(r['replacements']) for r in records],
 'sources':[r['new_source'] for r in records]}))
