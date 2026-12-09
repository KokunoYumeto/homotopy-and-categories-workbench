#!/usr/bin/env python3
"""Exact adaptation of the completed ordinary-plus-C2 whole-budget join."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'monoid/code/check_oriented18_nine_four_five_join.py';q=ROOT/'monoid/code/check_oriented18_ten_four_four_join.py';assert not q.exists()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
changes=[
 ('Derived full join for the completed9/4/5 band and two C2-source pieces.','Derived full join for the completed10/4/4 band and fourteen C2-source pieces.'),
 ("stem=f'm{a.m}_n{a.n}_s{a.s}_band'","W=W/'combined_small_corners'\nstem=f'm{a.m}_n{a.n}_s{a.s}_combined'"),
 ('PASS_COMPLETE_JOINTLY_ORIENTED_BAND_SOURCE_PROFILE_PIECE','PASS_COMPLETE_ORIENTED_BAND_PIECE_WITH_COMBINED_SMALL_CORNER_PARTITION'),
 ("d['separate_C2_source_classes_still_required_for_profile']==2","d['separate_C2_source_classes_still_required_for_profile']==14"),
 ('PASS_EXACT_VERIFIED_INPUTS_AND_BUILDS_BEFORE_LAUNCH','PASS_REVIEWED_CONTROLLED_COMBINED_SMALL_CORNER_PROFILE_PRELAUNCH'),
 ("assert d['profile']==[9,4,5]","assert d['profile']==[10,4,4]\nassert d['source_class_partition']['all']==157131\nassert d['source_class_partition']['graph_whole_source']==62093\nassert d['source_class_partition']['semicentral_after_graph']==21946\nassert d['source_class_partition']['integral_pair_after_previous']==31760\nassert d['source_class_partition']['finite_source_classes']==41332\nassert len(d['source_class_partition']['retained_source_indices'])==41332"),
 ("assert c2row['source_classes']==2 and c2row['retained']==c2row['square_zero']+c2row['positive_H3']==1203","assert c2row['source_classes']==14 and c2row['retained']==c2row['square_zero']+c2row['positive_H3']==2458"),
 ("assert (c2row['square_zero'],c2row['positive_H3'])==(962,241)","assert (c2row['square_zero'],c2row['positive_H3'])==(2066,392)"),
 ("assert prod['source_monoids']==8044","assert prod['source_monoids']==157131\nassert prod['biset_state_orbits']==10551481 and prod['retained']==1189875"),
 ('The8044 band and2 C2 source classes','The157131 band and14 C2 source classes')]
s=p.read_text()
for a,b in changes:assert s.count(a)==1,a;s=s.replace(a,b)
q.write_text(s)
r={'status':'PASS_EXACT_TEN_EDIT_TEN_FOUR_FOUR_WHOLE_BUDGET_JOIN_DERIVATION','parent':info(p),'new_source':info(q),'replacements':[{'old':a,'new':b} for a,b in changes],'program':info(Path(__file__))}
out=ROOT/'monoid/certificates/ten_four_four_join_derivation.json';assert not out.exists();out.write_text(json.dumps(r,indent=2)+'\n');print(info(q))
