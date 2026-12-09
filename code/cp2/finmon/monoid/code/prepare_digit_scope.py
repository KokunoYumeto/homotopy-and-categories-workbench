#!/usr/bin/env python3
"""Remove only the full transformation lookup allocation; preserve all logic."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/combined_digit_scope')
OUT.mkdir(exist_ok=False)
parent=ROOT/'monoid/code/triangular18_combined_scope_check.cpp'
child=ROOT/'monoid/code/triangular18_combined_digit_scope_check.cpp'
declaration='''int M,N,S,one,ASize;vector<int>pw;
struct DecodedMap{
 int code;
 int operator[](int coordinate)const{
  if(coordinate>=S)return 0;
  return S==8?((code>>(3*coordinate))&7):(code/pw[coordinate])%S;
 }
};
struct DecodedMaps{DecodedMap operator[](int code)const{return {code};}};
DecodedMaps fn;vector<int>perms;'''
changes=[('int M,N,S,one,ASize;vector<int>pw;vector<F>fn;vector<int>perms;',declaration),
 ('fn.resize(pw[S]);for(int f=0;f<pw[S];++f){int z=f;for(int x=0;x<S;++x){fn[f][x]=z%S;z/=S;}}','')]
source=parent.read_text()
for old,new in changes:assert source.count(old)==1;source=source.replace(old,new)
assert not child.exists();child.write_text(source)
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
receipt={'status':'PASS_EXACT_TWO_EDIT_BASE_DIGIT_ACCESSOR_DERIVATION','parent':info(parent),'new_source':info(child),
 'replacements':[{'old':a,'new':b} for a,b in changes],'extracted_actual_declaration':declaration,
 'proof':['For0<=f<S^S, old initialization stores the unique base-S digit floor(f/S^x)modS at0<=x<S, and zero in the remaining coordinates of its value-initialized8-byte array.',
 'The accessor returns exactly that digit. ForS=8, S^x=2^(3x), so unsigned-nonnegative integer rightshift followed by&7 equals the same division and remainder;3x<=21 andf<2^24.',
 'The complete parent uses fn only through double indexing at valid encoded functions and coordinates. No stored reference or whole-F assignment is changed. All source/target predicates, enumeration order, normal forms, group actions, stabilizers, bar equations and DFS loops remain literally unchanged.',
 'The removed S8 allocation is8*8^8=134217728bytes. Completed builds, exhaustive all-digit comparisons and old fullS7 scope regressions remain required.'],
 'program':info(Path(__file__))}
(OUT/'derivation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(info(child)))
