#!/usr/bin/env python3
"""Independent exact1080-bit540-to536 scope replay; no author imports."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
SCOPE=ROOT/'converse/scope19'
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/peer_reviews/linear_three_middle_scope_verified.json')

def ref(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def main():
    path=SCOPE/'linear19_three_middle_supplement.json'
    assert ref(path)['sha256']=='e8b82aa9b17c640d5dd24f8d82e1a3cfced294d2ee9151cc1da1da519dc0525f'
    d=json.loads(path.read_text())
    assert d['status']=='PASS_EXACT_THREE_MIDDLE_SMALL_INITIAL_NINETEEN_SUPPLEMENT'
    bindings=[]
    for v in d.values():
        if isinstance(v,dict) and set(v)=={'path','bytes','sha256'}:
            assert ref(v['path'])==v;bindings.append(v)
    old=json.loads(Path(d['previous_scope']['path']).read_text())
    assert old['remaining_profiles']==540 and old['new_ledger']==d['previous_ledger']
    assert d['mathematical_peer_review']['sha256']=='0ffcb120eeb12f00707b219148f488f1fe5dd37ba364212effae48180ea2235b'
    assert d['previous_scope_peer']['sha256']=='b490e89cc5acb3c56de82b6acc56875b568a40a875b8db6b326cc5617d9e634a'
    raw=Path(d['previous_ledger']['path']).read_bytes().splitlines(keepends=True)
    ids=old['remaining_original_indices']
    assert len(raw)==len(ids)==len(set(ids))==540
    label='CP2:A-three-middle-small-initial-singleton-long-nineteen'
    bits=[];cuts=[];remaining=[];lines=[]
    for pos,(oid,line) in enumerate(zip(ids,raw)):
        h=list(map(int,line.split()))
        assert len(h)==9 and sum(h)==19 and h[3]==h[6]==h[7]==0
        assert min(h[k] for k in (0,1,2,4,5,8))>=1
        witnesses=[]
        for reverse in (False,True):
            q=[h[8-3*j-i] for i in range(3) for j in range(3)] if reverse else h
            profile=[q[k] for k in (0,4,8,1,5,2)]
            hit=(q[0]==q[2]==1 and max(q[4],q[1])<=3)
            bits.append(dict(previous_index=pos,original_index=oid,opposite=reverse,
                             profile=profile,gate=label,matches=hit))
            if hit:witnesses.append(dict(opposite=reverse,profile=profile,proof=label))
        if witnesses:cuts.append(dict(previous_index=pos,original_index=oid,hom_matrix=h,witnesses=witnesses))
        else:remaining.append(oid);lines.append(line)
    assert bits==d['tested_orientation_predicates'] and len(bits)==d['predicate_boolean_count']==1080
    assert cuts==d['proved_rows'] and len(cuts)==d['proved_profiles']==4
    removed=[row['original_index'] for row in cuts]
    assert removed==[48,64,74,79] and d['gate_original_indices']=={label:removed}
    assert remaining==d['remaining_original_indices'] and len(remaining)==d['remaining_profiles']==536
    assert Path(d['new_ledger']['path']).read_bytes()==b''.join(lines)
    assert d['canonical_full_linear_profiles']==old['canonical_full_linear_profiles']==4368
    assert d['proved_profiles_total']==4368-536
    assert d['unchanged_numerical_ledger']==old['unchanged_numerical_ledger']
    capacity=json.loads(Path(d['capacity_partition']['path']).read_text())
    part,=[p for p in capacity['parts'] if p['support']=='linear']
    engineids=part['engine_original_indices']
    engine=[list(map(int,line.split())) for line in Path(d['unchanged_numerical_ledger']['path']).read_text().splitlines()]
    assert len(engineids)==len(engine)==617
    local={oid:i for i,oid in enumerate(engineids)}
    for oid,line in zip(ids,raw):
        if oid in local:assert engine[local[oid]]==list(map(int,line.split()))
    needed=[oid for oid in remaining if oid in local]
    large=[oid for oid in remaining if oid not in local]
    assert needed==d['required_numerical_original_indices'] and len(needed)==535
    assert [local[i] for i in needed]==d['required_numerical_local_indices']
    assert large==d['remaining_large_corner_original_indices']==[251]
    assert d['remaining_small_corner_capacity_original_indices']==[]
    assert [i for i in engineids if i not in set(needed)]==d['proof_redundant_numerical_original_indices']
    assert len(set(removed)&set(old['required_numerical_original_indices']))==3
    assert set(removed)&set(old['remaining_large_corner_original_indices'])=={79}
    result=dict(status='PASS_INDEPENDENT_FULL_THREE_MIDDLE_TRIANGLE_SCOPE_REPLAY',
                utc=datetime.now(timezone.utc).isoformat(),program=ref(__file__),
                producer_receipt=ref(path),bindings=bindings,old_profiles=540,
                predicate_bits=1080,removed=removed,remaining=536,numerical=535,large=large,
                exact_test_serialization_sha256=hashlib.sha256(json.dumps(bits,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                scope='All old-row/opposite predicates and witnesses, exact raw retained ledger bytes and unchanged617 numerical correspondences independently rebuilt. No finite-search completion or input change is claimed.')
    assert not OUT.exists();OUT.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(ref(OUT)))

if __name__=='__main__':main()
