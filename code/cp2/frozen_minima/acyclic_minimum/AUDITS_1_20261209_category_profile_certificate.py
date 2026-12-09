#!/usr/bin/env python3
"""Exact profile coverage for the independent five-object lower bound.

The mathematical lemmas are documented in the accompanying proof. This script
enumerates every remaining cardinality profile through total 31, then records
which proved obstruction removes it. No composition table is guessed or read.
"""
import argparse
import copy
import itertools
import json
from pathlib import Path

NAMES=['a','b','c','d','e','f','g','h','i','j']
BASE=(2,2,2,2,3,2,3,2,2,1)


def parts(n,k):
    if k==1:yield(n,)
    else:
        for a in range(n+1):
            for rest in parts(n-a,k-1):yield(a,)+rest


def chi(p):
    a,b,c,d,e,f,g,h,i,j=p
    return (5-sum(p)+a*b+a*f+a*i+e*c+e*g+h*d+b*c+b*g+f*d+c*d
            -a*b*c-a*b*g-a*f*d-e*c*d-b*c*d+a*b*c*d)


def enumerate_profiles():
    enumerated=0;retained=[]
    for extra in range(6):
        for ds in parts(extra,10):
            enumerated+=1
            p=tuple(x+y for x,y in zip(BASE,ds))
            a,b,c,d,e,f,g,h,i,j=p
            if chi(p)==3 and a+b+e>=9 and c+d+g>=9:retained.append(p)
    return enumerated,retained


def obstruction(p):
    a,b,c,d,e,f,g,h,i,j=p
    if a==2 and b<=3:return 'front_two_sources_at_most_three_edges'
    if d==2 and c<=3:return 'back_two_sources_at_most_three_edges'
    if (a,b,e) in [(3,2,4),(4,2,3)]:return 'front_certified_small_prefix'
    if (d,c,g) in [(3,2,4),(4,2,3)]:return 'back_certified_small_prefix'
    if a==2 and e==3 and f==2:return 'front_connected_three_vertex_graph'
    if d==2 and g==3 and f==2:return 'back_connected_three_vertex_graph'
    return None


def verify(report):
    count,profiles=enumerate_profiles()
    assert report['weak_composition_profiles_tested']==count
    records=report['records']
    assert [tuple(x['profile']) for x in records]==profiles, 'cardinality-profile coverage'
    for rec in records:
        p=tuple(rec['profile'])
        assert rec['total_morphisms']==sum(p)+5
        assert rec['obstruction']==obstruction(p) and rec['obstruction'], 'unproved profile elimination'


def run():
    count,profiles=enumerate_profiles()
    records=[{'profile':list(p),'total_morphisms':sum(p)+5,'obstruction':obstruction(p)} for p in profiles]
    report={'profile_order':NAMES,'weak_composition_profiles_tested':count,'retained_profiles':len(records),'records':records}
    verify(report)
    candidate=(2,4,4,2,3,4,3,2,2,1)
    assert chi(candidate)==3 and sum(candidate)+5==32 and obstruction(candidate) is None
    controls=[]
    bad=copy.deepcopy(report);bad['records'].pop()
    try:verify(bad)
    except AssertionError as exc:controls.append(['omitted_profile',str(exc)])
    else:raise AssertionError('omitted-profile control accepted')
    bad=copy.deepcopy(report);bad['records'][0]['obstruction']='unproved'
    try:verify(bad)
    except AssertionError as exc:controls.append(['forged_elimination',str(exc)])
    else:raise AssertionError('forged-elimination control accepted')
    report['positive_control']='literal 32-morphism cardinalities satisfy all necessary inequalities and evade the lower-bound eliminations'
    report['must_fail_controls']=controls
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
    out=run();Path(args.output).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
