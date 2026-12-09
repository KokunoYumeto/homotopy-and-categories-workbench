#!/usr/bin/env python3
"""Exact guard/input successors for the pure P9/R3 seven-state frontier."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3')
BASE.mkdir(parents=True,exist_ok=True)
OUT=BASE/'derivations_and_projection.json';assert not OUT.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
deriv=[]
def derive(old,new,edits):
    old=ROOT/old;new=ROOT/new;assert not new.exists()
    text=old.read_text();original=text
    for a,b in edits:
        assert text.count(a)==1,(str(old),a);text=text.replace(a,b)
    inverse=text
    for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a)
    assert inverse==original;new.write_text(text)
    deriv.append({'parent':info(old),'new_source':info(new),'replacements':[{'old':a,'new':b} for a,b in edits]})

old_families="""families=sorted({(2,2,s) for s in range(4,10)} |
               {(r,c,s) for r,c in [(2,3),(3,2)] for s in range(4,9)} |
               {(r,c,s) for r,c in [(2,4),(4,2)] for s in range(4,7)} |
               {(3,3,s) for s in [4,5]})"""
derive('monoid/code/oriented18_band_inputs.py','monoid/code/p9_r3_nineteen_band_inputs.py',[
 ("OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs');OUT.mkdir(exist_ok=True)",
  "OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3/inputs');OUT.mkdir(exist_ok=True)"),
 (old_families,'families=[(2,4,6),(2,4,7)]'),
 ("old_roots=[Path('/tmp/FINMON_CP2_triangular_inputs'),", "old_roots=[Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs'),\n           Path('/tmp/FINMON_CP2_triangular_inputs'),")])
derive('converse/scope18/cup18_producer.hpp','monoid/code/cup19_p9_producer.hpp',[
 ('assert(n<=18&&k>=2&&k<=n);','assert(n<=19&&k>=2&&k<=n);')])
old_guard='ck(M==10&&N==3&&(S==4||S==5)&&sources.size()==44,"exact forty-four-source projection");'
new_guard='ck(M==9&&N==3&&(S==6||S==7)&&sources.size()==1&&sources[0].r==2&&sources[0].c==4,"exact pure P9 source projection");'
derive('monoid/code/triangular18_final44_bisets.cpp','monoid/code/p9_r3_nineteen_bisets.cpp',[
 ('#include "../../converse/scope18/cup18_producer.hpp"','#include "cup19_p9_producer.hpp"'),
 ('(ASize==17||ASize==18)','(ASize==18||ASize==19)'),(old_guard,new_guard)])
derive('monoid/code/triangular18_final44_scope_check.cpp','monoid/code/p9_r3_nineteen_scope_check.cpp',[
 ('(ASize==17||ASize==18)','(ASize==18||ASize==19)'),(old_guard,new_guard)])
derive('monoid/code/check_literal_bisets18_wide.cpp','monoid/code/check_literal_bisets19_p9.cpp',[
 ('check(n>=11&&n<=18&&','check(n>=11&&n<=19&&')])
derive('monoid/code/join_biset18_streaming.py','monoid/code/join_biset19_p9_streaming.py',[
 ('assert N in [17,18]','assert N in [18,19]')])

catalog=Path('/tmp/FINMON_CP2_positive_nine/sources_9.tsv');lines=catalog.read_text().splitlines();assert len(lines)==8044
line=lines[8042];z=line.split('\t');assert len(z)==8 and list(map(int,z[:4]))==[8042,9,2,4]
T=[list(map(int,z[4][9*i:9*i+9])) for i in range(9)];K=list(map(int,z[5]))
assert len(K)==8 and set(K)==set(range(1,9))
for a in range(9):
    assert T[0][a]==T[a][0]==a
    for b in range(9):
        for c in range(9):assert T[T[a][b]][c]==T[a][T[b][c]]
for i in range(2):
    for j in range(4):
        for k in range(2):
            for l in range(4):assert T[K[4*i+j]][K[4*k+l]]==K[4*i+l]
z[0]='0';source=BASE/'source_p9.tsv';flags=BASE/'source_p9_flags.tsv'
assert not source.exists() and not flags.exists()
source.write_text('\t'.join(z)+'\n');flags.write_text('source_index\tproof_mask\n0\t0\n')
widths=[]
for s in [6,7]:
    pairs=8**2+2**2+s*(8+2);triples=8**3+2**3+s*(8**2+8*2+2**2)
    assert pairs<=256 and triples<=2048 and 9+3+s<32
    widths.append({'states':s,'arrows':12+s,'normalized_pairs':pairs,'normalized_triples':triples,
                   'literal_word_bits_required':12+s,'pair_capacity':256,'producer_triple_capacity':2048})
result={'status':'PASS_EXACT_P9_R3_NINETEEN_GUARDS_AND_SOURCE_PROJECTION',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
 'source_derivations':deriv,'full_source_catalog':info(catalog),'full_source_index':8042,
 'source_projection':info(source),'proof_flags':info(flags),'literal_table':T,'minimal_band':K,
 'associativity_equations':729,'band_product_equations':64,'dimension_controls':widths,
 'existing_S6_input':info(Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs/band_r2_c4_s6.tsv')),
 'complete_target_catalog':info(ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'),
 'source_catalog_root_review':info(ROOT/'outputs/nine_three_six_complete_root_review.json'),
 'scope':'Only the pure2x4band-plus-identity source and R3 target, onS6control/S7frontier. No action, orbit, DFS, retract or bar equation changed. Bounds fit every unchanged fixed-width capacity. Full normal-form verification, reproducible builds and controlled runs remain separate.'}
OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(info(OUT)))
