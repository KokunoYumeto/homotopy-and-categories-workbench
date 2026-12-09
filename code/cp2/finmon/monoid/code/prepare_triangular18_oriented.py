#!/usr/bin/env python3
"""Create the fresh, jointly oriented band-source engine through18 arrows.

This keeps every17 source and certificate immutable. Changes are explicitly
recorded: no-fixed-state inputs; restore P5 targets; exact actor-domain cache;
bounded dense composition cache; dynamic17/18 cardinality for a control run.
"""
from pathlib import Path
import hashlib,json,os
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'monoid/code'
oldpath=C/'triangular17_nine_full_retract_bisets.cpp'
old=oldpath.read_text();t=old;changes=[]
def replace(a,b,count=1):
 global t
 assert t.count(a)==count,(a[:100],t.count(a),count)
 t=t.replace(a,b);changes.append({'old':a,'new':b,'occurrences':count})
replace('// Seventeen-arrow extension with explicitly witnessed central-idempotent retract gate\n// justified by the completed one-/two-object <=16 theorem.\n// Seventeen-arrow extension of the fresh exhaustive right acts of positive-H2 rectangular-band source monoids,\n// followed by all commuting target actions. No proper-retract pruning.',
 '// Fresh jointly oriented positive-band-source scope through18 arrows.\n// Complete no-fixed-state band acts; all nonprojective opposite targets,\n// including P5. Every proper-retract omission has a literal witness.\n// Actor-domain and small dense composition caches preserve exact sets.')
replace('#include "../../code/linear17_cup_producer.hpp"','#include "../../converse/scope18/cup18_producer.hpp"')
replace('using F=array<unsigned char,7>;','using F=array<unsigned char,8>;')
replace('int S,M,N,one;','int S,M,N,one,ASize;')
replace('struct Band{int id,core,fixed;vector<int>R,ends,autos;};',
        'struct Band{int id,core,fixed;vector<int>R,ends,autos;map<string,vector<int>>domain_cache;};')
replace('int E=ends.size();ck(E<=10000,"centralizer memory bound");unordered_map<int,int>ix;',
        'int E=ends.size();unordered_map<int,int>ix;')
replace('vector<int>C(size_t(E)*E);for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[size_t(a)*E+b]=ix.at(cmp(ends[a],ends[b]));',
        'vector<int>C;if(E<=3000){C.resize(size_t(E)*E);for(int a=0;a<E;++a)for(int b=0;b<E;++b)C[size_t(a)*E+b]=ix.at(cmp(ends[a],ends[b]));}auto prod=[&](int a,int b){return C.empty()?ix.at(cmp(ends[a],ends[b])):C[size_t(a)*E+b];};')
replace('C[size_t(f)*E+f]','prod(f,f)')
replace('C[size_t(v[a])*E+v[b]]','prod(v[a],v[b])')
replace('C[size_t(f)*E+v[a]]!=C[size_t(v[a])*E+f]','prod(f,v[a])!=prod(v[a],f)')
replace('Mat CAT(17,vector<int>(17,-1));for(int a=0;a<17;++a)',
        'Mat CAT(ASize,vector<int>(ASize,-1));for(int a=0;a<ASize;++a)')
replace('array<int,7>','array<int,8>',4)
oldstart='for(int a=0;a<M;++a){if(v[a]>=0){domain[a]={v[a]};continue;}array<int,8>forced;forced.fill(-1);'
newstart='for(int a=0;a<M;++a){if(v[a]>=0){domain[a]={v[a]};continue;}string key;for(int k:A.K){int ka=position[A.T[k][a]],ak=position[A.T[a][k]];ck(ka>=0&&ak>=0,"actor cache band ideal");key+=char(ka+1);key+=char(ak+1);}auto cached=B.domain_cache.find(key);if(cached!=B.domain_cache.end()){domain[a]=cached->second;if(domain[a].empty())possible=false;continue;}bool actor_possible=true;array<int,8>forced;forced.fill(-1);'
replace(oldstart,newstart)
replace('if(forced[y]>=0&&forced[y]!=z)possible=false;','if(forced[y]>=0&&forced[y]!=z)actor_possible=false;')
replace('dfs(0);sort(domain[a].begin(),domain[a].end());if(domain[a].empty())possible=false;',
        'dfs(0);if(!actor_possible)domain[a].clear();sort(domain[a].begin(),domain[a].end());B.domain_cache.emplace(key,domain[a]);if(domain[a].empty())possible=false;')
replace('ck(M==9&&((N==3&&S==5)||(N==4&&S==4)),"profile");',
        'ASize=M+N+S;ck(M>=5&&M<=10&&N>=3&&N<=7&&S>=4&&S<=8&&(ASize==17||ASize==18),"oriented profile");')
replace('ck(sources.size()==size_t(8044),"source count");',
        'ck(sources.size()==size_t(M==5?1:M==6?5:M==7?43:M==8?510:M==9?8044:157131),"complete positive band-source count");')
replace('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back({ni,r,c,g,T});',
        'if(c>1)targets.push_back({ni,r,c,g,T});')
replace('ck(int(core.size())==B.core&&fixed==B.fixed,"band metadata");',
        'ck(int(core.size())==B.core&&fixed==B.fixed&&fixed==0,"no-fixed-state band metadata");')
replace('src.resize(17);dst.resize(17);','src.resize(ASize);dst.resize(ASize);')
replace('for(int a=M+N;a<17;++a)','for(int a=M+N;a<ASize;++a)')
replace('string gate;if(trivial)gate="trivial_right_side";else if(B.fixed==1)gate="unique_fixed_state";else if(t.r==1&&B.fixed)gate="acyclic_target_fixed_state";',
        'string gate;bool row_independent=M==5&&A.r==2&&A.c==2&&B.R[0]==B.R[2]&&B.R[1]==B.R[3];if(row_independent)gate="row_independent_P5";')
replace('nonprojective_targets_excluding_P5','nonprojective_targets_including_P5')
replace('\\"status\\":\\"COMPLETE\\",\\"profile\\"',
        '\\"status\\":\\"COMPLETE\\",\\"scope_mode\\":\\"positive_band_source_no_global_fixed_state\\",\\"profile\\"')
new=C/'triangular18_oriented_bisets.cpp';new.write_text(t)
out=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented');out.mkdir(parents=True,exist_ok=True)
(out/'producer_source_derivation.json').write_text(json.dumps({
 'status':'SEPARATE_ORIENTED_ENGINE_DERIVATION','old_path':str(oldpath),
 'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_path':str(new),
 'new_sha256':hashlib.sha256(t.encode()).hexdigest(),'changes':changes,
 'scope_theorems':['CP2:A-two-object-eighteen-oriented-scope','CP2:A-P5-row-independent','CP2:A-cut-retract','CP2:A-two-constant-image'],
 'scope_note':'Band sources only; all permitted P5 targets included. Restricted oriented-profile completion is not a global exclusion until every scope is joined.'},indent=2)+'\n')
mapping=ROOT/'outputs/external_working_files.json';a=json.loads(mapping.read_text())
if not any(v['path']==str(out) for v in a['roots']):
 a['roots'].append({'path':str(out),'archive_prefix':'monoid/certificates/two18_oriented_runs','purpose':'Fresh jointly oriented band-source18 searches, complete checks and preserved partials; P5 targets included. No isolated oriented receipt implies the full lower bound.'})
 q=mapping.with_suffix('.monoid_new');q.write_text(json.dumps(a,indent=2)+'\n');os.replace(q,mapping)
print(json.dumps({'status':'ORIENTED_PRODUCER_SOURCE_READY','sha256':hashlib.sha256(t.encode()).hexdigest()}))
