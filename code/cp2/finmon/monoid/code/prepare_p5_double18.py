#!/usr/bin/env python3
"""Create separately named P5/P5 seven/eight-state engines.

The earlier complete seventeen-arrow files remain byte-for-byte unchanged.
The only new mathematical gates are stated in sections_p5_double_eighteen.tex.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
C=ROOT/'monoid/code'
OUT=ROOT/'monoid/certificates'
changes=[]
def derive(old,new,replacements):
    text=(C/old).read_text()
    before=hashlib.sha256(text.encode()).hexdigest()
    for a,b in replacements:
        assert text.count(a)==1,(old,a,text.count(a))
        text=text.replace(a,b)
    (C/new).write_text(text)
    changes.append({'from':str((C/old).relative_to(ROOT)),
                    'from_sha256':before,'to':str((C/new).relative_to(ROOT)),
                    'to_sha256':hashlib.sha256(text.encode()).hexdigest(),
                    'replacements':[{'old':a,'new':b} for a,b in replacements]})

oldgate='if(trivial)gate="trivial_right_side";else if(fixed==1)gate="unique_fixed_state";else if(t.r==1&&fixed)gate="acyclic_target_fixed_right_state";else if(t.r==1&&core.size()==2&&fixed==0)gate="acyclic_target_single_double_core";'
newgate='if(fixed)gate="right_fixed_state_opposition_or_relative";else if(core.size()==2)gate="unique_double_core_sign";else if(int(core.size())==S)gate="full_regular_core_wedge";'
derive('p5_seventeen_targets.cpp','p5_double_eighteen.cpp',[
('// Fresh complete P5-source biset scopes at total17, with explicitly recorded\n// analytic gates. Target monoids are complete ordinary catalogs, including\n// every non-positive-H2 target. No replacement by a homotopy-equivalent monoid.',
 '// Fresh P5/P5 seven/eight-state census. Complete right normal forms;\n// no-fixed-state orientation, unique-core sign and full-core wedge gates.\n// Old seventeen-arrow engines and certificates remain unchanged.'),
('#include "../../code/linear17_cup_producer.hpp"','#include "../../converse/scope18/cup18_producer.hpp"'),
('need(S>=4&&S<=8&&N>=3&&N<=7&&5+N+S==17,"scope");','need((S==7||S==8)&&N==5,"P5/P5 scope");'),
('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back({ni,r,c,g,T});','if(r==2&&c==2&&g==1)targets.push_back({ni,r,c,g,T});'),
('F id{};iota(id.begin(),id.begin()+S,0);vector<F>perms;','need(targets.size()==1,"unique P5 target");need(rights.size()==size_t(S==7?383:1212),"complete right normal forms");\n F id{};iota(id.begin(),id.begin()+S,0);vector<F>perms;'),
 (oldgate,newgate),
 ('nonprojective_targets_excluding_double_P5','P5_targets')])
derive('p5_seventeen_scope_check.cpp','p5_double_eighteen_check.cpp',[
('// Independent P5-source seventeen-arrow scope checker. Endomorphisms are',
 '// Independent P5/P5 seven/eight-state scope checker. Endomorphisms are'),
 ('ck(S+N+5==17,"profile");','ck((S==7||S==8)&&N==5,"P5/P5 profile");'),
 ('if(c>1&&!(N==5&&r==2&&c==2&&g==1))targets.push_back({ni,r,c,g,T});','if(r==2&&c==2&&g==1)targets.push_back({ni,r,c,g,T});'),
 ('map<pair<int,int>,Records>records;','ck(targets.size()==1,"unique P5 target");\n map<pair<int,int>,Records>records;'),
 (oldgate,newgate)])
derive('check_literal_bisets_word.cpp','check_literal_p5_double18.cpp',[
 ('// Independent literal checker for arbitrary two-object tables, 11..17 arrows.',
  '// Independent literal checker for P5/P5 tables through18 arrows (pair bound checked).'),
 ('n>=11&&n<=17&&','n>=11&&n<=18&&')])
derive('join_biset_streams.py','join_biset_streams18.py',[
 ('assert total in [16,17]','assert total in [16,17,18]')])
(OUT/'p5_double18_engine_derivation.json').write_text(json.dumps({
 'status':'SEPARATE_SOURCE_DERIVATION_ONLY','changes':changes,
 'cup_header':{'path':'converse/scope18/cup18_producer.hpp',
  'sha256':hashlib.sha256((ROOT/'converse/scope18/cup18_producer.hpp').read_bytes()).hexdigest()},
 'scope':'P5/P5 at7 or8 states, with the three explicitly recorded analytic gates; no completed census claimed here.'},indent=2)+'\n')
print(json.dumps({'status':'SEPARATE_SOURCES_READY','files':len(changes)}))
