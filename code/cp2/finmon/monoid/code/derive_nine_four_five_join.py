#!/usr/bin/env python3
"""Derive a reviewable (9,4,5) full join from the completed root (9,5,4) join."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
parent=ROOT/'code/check_oriented18_c2_closed_root.py'
child=ROOT/'monoid/code/check_oriented18_nine_four_five_join.py'
text=parent.read_text();changes=[]
def rep(old,new):
 global text
 assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new)
 changes.append({'old':old,'new':new})
rep('Root join for the completed9/5/4 band and two C2-source pieces.',
    'Derived full join for the completed9/4/5 band and two C2-source pieces.')
rep('R=Path(__file__).resolve().parents[1]','R=Path(__file__).resolve().parents[2]')
rep("p.add_argument('--proof',required=True,type=Path);p.add_argument('--label',required=True);a=p.parse_args()",
    "p.add_argument('--proof',required=True,type=Path);p.add_argument('--label',required=True);p.add_argument('--out',required=True,type=Path);a=p.parse_args()")
rep("assert d['profile']==[9,5,4]","assert d['profile']==[9,4,5]")
rep("c2row['positive_H3']==2316","c2row['positive_H3']==1203")
rep("==(1904,412)","==(962,241)")
rep("'PASS_ROOT_COMPLETE_ORIENTED_BUDGET_WITH_COMPLETE_SEPARATE_C2_SOURCES'",
    "'PASS_DERIVED_COMPLETE_ORIENTED_BUDGET_WITH_COMPLETE_SEPARATE_C2_SOURCES'")
rep("'full_read_proof':info(a.proof.resolve())","'proof_section':info(a.proof.resolve())")
rep('The proof section was fully read. Every exact',
    'Proof review is separate from this executable join. Every exact')
rep("destination=R/'outputs'/(stem+'_root_complete_join.json')","destination=a.out.resolve();destination.parent.mkdir(parents=True,exist_ok=True)")
rep("with (R/'notes/root_check_events.tsv').open('a',newline='')as f:\n csv.writer(f,delimiter='\\t').writerow([a.label,out['utc'],'GPT-6 Astra (OpenAI, ChatGPT Pro mode), root, effort not exposed','computation or formal certificate','Complete stated oriented scope PASS; '+str(destination.relative_to(R))+' SHA256 '+sha(destination)])\n",'')
assert not child.exists();child.write_text(text)
def info(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
receipt=ROOT/'monoid/certificates/nine_four_five_join_derivation.json';assert not receipt.exists()
receipt.write_text(json.dumps({'status':'PASS_EXACT_ELEVEN_EDIT_DERIVATION','parent':info(parent),
 'new_source':info(child),'replacements':changes,'program':info(Path(__file__)),
 'scope_note':'Only profile/C2 counts, local paths, neutral result wording, and explicit output destination change. The original source/input/build/execution/count checks are unchanged; proof review and actual executor identity are recorded separately.'},indent=2)+'\n')
assert len(changes)==11
print(json.dumps(info(child)))
